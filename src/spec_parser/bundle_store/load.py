"""현재 포인터가 가리키는 한 세대의 원본·문서·자료를 읽는다."""

from __future__ import annotations

import hashlib
import json
import re
import stat
from dataclasses import fields, is_dataclass
from pathlib import Path
from types import UnionType
from typing import TypeAliasType, get_args, get_origin, get_type_hints

from spec_parser.structure import validate_document
from spec_parser.types import (
    DocumentData, Element, FigureContent, Snapshot, StoreError, StoredSnapshot,
    StructureError, TableContent, TextContent, check_snapshot_records,
)


def load_bundle(bundle_dir: Path) -> StoredSnapshot:
    """포인터를 한 번만 읽고 그 세대의 검증된 값과 원본 바이트를 반환한다."""
    return _load_version(bundle_dir, None)


def _load_version(bundle_dir: Path, version: tuple[int, str] | None) -> StoredSnapshot:
    """이전 세대는 확인한 이력의 번호와 ID만 받아 같은 경로·자료 검사를 적용한다."""
    reason = "INPUT"
    path = "."

    if not isinstance(bundle_dir, Path) or not bundle_dir.is_absolute() or "\x00" in str(bundle_dir):
        raise StoreError("STORE_IO", {"path": path, "reason": reason})

    try:
        for component in (*reversed(bundle_dir.parents), bundle_dir):
            info = component.lstat()

            if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise StoreError("STORE_INTEGRITY", {"path": path, "reason": "PATH"})

        root = bundle_dir.resolve(strict=True)

        if not root.is_dir():
            raise StoreError("STORE_IO", {"path": path, "reason": reason})

        reason = "CURRENT"
        path = "CURRENT"

        if version is None:
            pointer = root / path
            info = pointer.lstat()

            if not stat.S_ISREG(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise StoreError("STORE_INTEGRITY", {"path": path, "reason": "PATH"})

            # 배열과 구별되는 키·값 쌍으로 읽어 같은 키가 두 번 나온 경우도 거부한다.
            pairs = json.loads(pointer.read_bytes().decode("utf-8"), object_pairs_hook=tuple)

            if type(pairs) is not tuple or len(pairs) != 3:
                raise ValueError

            current = dict(pairs)
        else:
            if (
                type(version) is not tuple or len(version) != 2 or type(version[0]) is not int
                or version[0] < 1 or type(version[1]) is not str
            ):
                raise ValueError

            number, identifier = version
            current = {
                "generation": number, "snapshot_id": identifier,
                "path": f"snapshots/{number:08d}-{identifier}.json",
            }

        if current.keys() != {"generation", "snapshot_id", "path"}:
            raise ValueError

        generation = current["generation"]
        snapshot_id = current["snapshot_id"]
        digest = re.compile("[0-9a-f]{64}")

        if (
            type(generation) is not int or generation < 1 or not digest.fullmatch(snapshot_id)
            or current["path"] != f"snapshots/{generation:08d}-{snapshot_id}.json"
        ):
            raise ValueError

        reason = "PATH"
        path = current["path"]
        location = root / path

        for component in (location.parent, location):
            info = component.lstat()

            if (
                getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
                or not (stat.S_ISDIR(info.st_mode) if component == location.parent else stat.S_ISREG(info.st_mode))
                or not component.resolve(strict=True).is_relative_to(root)
            ):
                raise ValueError

        reason = "ENVELOPE"
        data = location.read_bytes()

        if hashlib.sha256(data).hexdigest() != snapshot_id:
            raise ValueError

        envelope = json.loads(data.decode("utf-8"))
        encoder = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

        # 정규 바이트와의 일치는 중복 키·비표준 숫자·다른 공백을 함께 걸러 낸다.
        if (
            encoder.encode(envelope).encode("utf-8") != data or type(envelope) is not dict
            or envelope.keys() != {
                "schema_version", "generation", "parent_id", "source_sha256", "snapshot", "asset_manifest",
            }
            or type(envelope["schema_version"]) is not int or envelope["schema_version"] != 1
            or type(envelope["generation"]) is not int or envelope["generation"] != generation
            or (envelope["parent_id"] is not None if generation == 1 else not digest.fullmatch(envelope["parent_id"]))
        ):
            raise ValueError

        del data
        reason = "SOURCE"
        path = "source.pdf"
        source = root / path
        info = source.lstat()

        if (
            not stat.S_ISREG(info.st_mode)
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            or not source.resolve(strict=True).is_relative_to(root)
        ):
            raise StoreError("STORE_INTEGRITY", {"path": path, "reason": "PATH"})

        source_bytes = source.read_bytes()
        values = envelope["snapshot"]

        if hashlib.sha256(source_bytes).hexdigest() != envelope["source_sha256"]:
            raise ValueError

        path = current["path"]
        reason = "DOCUMENT"

        if type(values) is not dict or values.keys() != {field.name for field in fields(Snapshot)}:
            raise ValueError

        if values["document"]["doc_id"] != envelope["source_sha256"]:
            raise StoreError("STORE_INTEGRITY", {"path": "source.pdf", "reason": "SOURCE"})

        # 문서부터 복원·검사한다. 선언된 자료형과 튜플만 변환하고 자유 JSON은 그대로 둔다.
        schemas = {}

        for name, cls in (("document", DocumentData), ("snapshot", Snapshot)):
            pending = [(envelope if cls is Snapshot else values, name, cls, False)]

            while pending:
                parent, key, record_type, complete = pending.pop()
                record = parent[key]

                if complete:
                    for field_name, (array, child_type, nullable) in schemas[record_type].items():
                        if array and record[field_name] is not None:
                            record[field_name] = tuple(record[field_name])

                    parent[key] = record_type(**record)
                    continue

                if record_type not in schemas:
                    schema = {}

                    for field_name, annotation in get_type_hints(record_type).items():
                        nullable = get_origin(annotation) is UnionType and type(None) in get_args(annotation)

                        if nullable:
                            annotation = next(option for option in get_args(annotation) if option is not type(None))

                        if isinstance(annotation, TypeAliasType):
                            annotation = annotation.__value__

                        array = get_origin(annotation) is tuple

                        if array:
                            annotation = get_args(annotation)[0]

                        schema[field_name] = (array, annotation if is_dataclass(annotation) else None, nullable)

                    schemas[record_type] = schema

                if type(record) is not dict or record.keys() != schemas[record_type].keys():
                    raise ValueError

                pending.append((parent, key, record_type, True))

                for field_name, (array, child_type, nullable) in reversed(schemas[record_type].items()):
                    value = record[field_name]

                    if record_type is Snapshot and field_name == "document" or value is None and nullable:
                        continue

                    if record_type is Element and field_name == "content":
                        child_type = {"table": TableContent, "figure": FigureContent}.get(record["kind"], TextContent)

                    if array:
                        if type(value) is not list:
                            raise ValueError

                        if child_type is not None:
                            pending.extend((value, index, child_type, False) for index in reversed(range(len(value))))
                    elif child_type is not None:
                        pending.append((record, field_name, child_type, False))

            if cls is DocumentData:
                validate_document(values["document"])
                reason = "REVIEW"

        snapshot = envelope["snapshot"]
        check_snapshot_records(snapshot)
        reason = "ASSET"
        manifest = envelope["asset_manifest"]
        requests = sorted((request.asset_id, fmt)
                          for request in snapshot.document.asset_requests for fmt in request.formats)
        issue_ids = {issue.id for issue in snapshot.issues}

        if type(manifest) is not list or len(requests) != len(manifest) or len(set(requests)) != len(requests):
            raise ValueError

        for entry, (asset_id, fmt) in zip(manifest, requests):
            path = current["path"]

            if type(entry) is not dict or entry["asset_id"] != asset_id or entry["format"] != fmt:
                raise ValueError

            if entry["status"] == "failed":
                if entry.keys() != {"asset_id", "format", "status", "issue_id"} or entry["issue_id"] not in issue_ids:
                    raise ValueError

                continue

            if (
                entry.keys() != {"asset_id", "format", "status", "sha256", "path", "size"}
                or entry["status"] != "ok" or not digest.fullmatch(entry["sha256"])
                or type(entry["size"]) is not int or entry["size"] <= 0
                or entry["path"] != f"assets/{entry['sha256']}.{fmt}"
            ):
                raise ValueError

            path = entry["path"]
            asset = root / path

            for component in (asset.parent, asset):
                info = component.lstat()

                if (
                    getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
                    or not (stat.S_ISDIR(info.st_mode) if component == asset.parent else stat.S_ISREG(info.st_mode))
                    or not component.resolve(strict=True).is_relative_to(root)
                ):
                    raise ValueError

            data = asset.read_bytes()

            if len(data) != entry["size"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
                raise ValueError

        return StoredSnapshot(root, snapshot_id, generation, snapshot, source_bytes)
    except OSError as exc:
        raise StoreError("STORE_IO", {"path": path, "reason": reason}) from exc
    except (ValueError, TypeError, KeyError, IndexError, OverflowError, RecursionError, StructureError) as exc:
        raise StoreError("STORE_INTEGRITY", {"path": path, "reason": reason}) from exc
