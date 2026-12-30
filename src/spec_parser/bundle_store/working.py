"""확인할 저장 묶음의 사본과 추가 세대 지문."""

from __future__ import annotations

import hashlib
import json
import re
import stat
from dataclasses import asdict
from pathlib import Path

from spec_parser.bundle_store import read_bundle
from spec_parser.types import AssetEntry, AssetResult, Snapshot, StoreError, StoredSnapshot


def _encode(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def _read_file(root: Path, relative: str, digest: str) -> bytes:
    path = root / relative

    try:
        for component, kind in ((path.parent, stat.S_ISDIR), (path, stat.S_ISREG)):
            info = component.lstat()

            if (
                not kind(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
                or not component.resolve(strict=True).is_relative_to(root)
            ):
                raise StoreError("STORE_INTEGRITY", {"reason": "PATH"})

        data = path.read_bytes()

        if hashlib.sha256(data).hexdigest() != digest:
            raise StoreError("STORE_INTEGRITY", {"reason": "DIGEST"})

        return data
    except OSError as exc:
        raise StoreError("STORE_IO", {"reason": "READ"}) from exc


def _envelope(root: Path, generation: int, identifier: str, source: str) -> dict:
    try:
        if type(generation) is not int or generation < 1 or not re.fullmatch("[0-9a-f]{64}", identifier):
            raise ValueError

        data = _read_file(root, f"snapshots/{generation:08d}-{identifier}.json", identifier)
        value = json.loads(data.decode("utf-8"))
        keys = {"schema_version", "generation", "parent_id", "source_sha256", "snapshot", "asset_manifest"}

        if (
            type(value) is not dict or value.keys() != keys or _encode(value) != data
            or type(value["schema_version"]) is not int or value["schema_version"] != 1
            or type(value["generation"]) is not int or value["generation"] != generation
            or value["source_sha256"] != source or type(value["asset_manifest"]) is not list
            or type(value["snapshot"]) is not dict
            or (value["parent_id"] is not None if generation == 1 else not re.fullmatch("[0-9a-f]{64}", value["parent_id"]))
        ):
            raise ValueError

        return value
    except (TypeError, ValueError, RecursionError, OverflowError) as exc:
        raise StoreError("STORE_INTEGRITY", {"reason": "ENVELOPE"}) from exc


def _separate(original: Path, target: Path) -> None:
    try:
        if (
            not isinstance(target, Path) or not target.is_absolute() or "\x00" in str(target)
            or ".." in target.parts
        ):
            raise ValueError

        for parent in reversed(target.parents):
            info = parent.lstat()

            if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise ValueError

        resolved = target.resolve(strict=False)

        if resolved.is_relative_to(original) or original.is_relative_to(resolved):
            raise ValueError
    except (ValueError, RuntimeError) as exc:
        raise StoreError("STORE_INTEGRITY", {"reason": "SEPARATE_COPY"}) from exc
    except OSError as exc:
        raise StoreError("STORE_IO", {"reason": "PATH"}) from exc


def _write_new(path: Path, data: bytes) -> None:
    with path.open("xb") as stream:
        if stream.write(data) != len(data):
            raise OSError

    if path.read_bytes() != data:
        raise OSError


def _copy_assets(original: Path, target: Path, manifest: list[AssetEntry], seen: set[str]) -> None:
    for entry in manifest:
        if entry["status"] == "failed":
            continue

        fmt, digest, size = entry["format"], entry["sha256"], entry["size"]

        if (
            entry["status"] != "ok" or fmt not in ("pdf", "png") or type(size) is not int or size < 1
            or not re.fullmatch("[0-9a-f]{64}", digest) or entry["path"] != f"assets/{digest}.{fmt}"
        ):
            raise ValueError

        relative = f"assets/{digest}.{fmt}"

        if relative in seen:
            if (target / relative).stat().st_size != size:
                raise ValueError

            continue

        data = _read_file(original, relative, digest)

        if len(data) != size:
            raise ValueError

        _write_new(target / relative, data)
        seen.add(relative)


def _copy_history(base: StoredSnapshot, target: Path) -> None:
    _write_new(target / "source.pdf", base.source_bytes)

    for name in ("assets", "snapshots", ".pending"):
        (target / name).mkdir()

    identifier = base.snapshot_id
    seen = set()

    for number in range(base.generation, 0, -1):
        value = _envelope(base.bundle_dir, number, identifier, base.snapshot.document.doc_id)
        _copy_assets(base.bundle_dir, target, value["asset_manifest"], seen)
        _write_new(target / "snapshots" / f"{number:08d}-{identifier}.json", _encode(value))
        identifier = value["parent_id"]
        del value

    # 과거 세대와 원본 자료까지 모두 확인한 사본에만 현재 포인터를 둔다.
    _write_new(target / "CURRENT", _encode({
        "generation": base.generation, "snapshot_id": base.snapshot_id,
        "path": f"snapshots/{base.generation:08d}-{base.snapshot_id}.json",
    }))


def create_working_copy(original_dir: Path, bundle_dir: Path) -> StoredSnapshot:
    """원본 이력을 보존하는 별도 디렉터리를 새로 만든다. 기존 폴더는 덮어쓰지 않는다."""
    base = read_bundle(original_dir)
    _separate(base.bundle_dir, bundle_dir)
    identifier = base.snapshot_id

    try:
        bundle_dir.mkdir()
        _copy_history(base, bundle_dir)
        del base
        result = read_bundle(bundle_dir)

        if result.snapshot_id != identifier:
            raise ValueError

        return result
    except OSError as exc:
        raise StoreError("STORE_IO", {"reason": "COPY"}) from exc
    except (ValueError, KeyError, TypeError, OverflowError, RecursionError) as exc:
        raise StoreError("STORE_INTEGRITY", {"reason": "COPY"}) from exc


def read_working_copy(original_dir: Path, bundle_dir: Path) -> StoredSnapshot:
    """보호할 원본에서 이어진 작업 사본을 확인해 현재 상태만 반환한다."""
    return _lineage(original_dir, bundle_dir)[0]


def expected_id(base: StoredSnapshot, candidate: Snapshot, assets: tuple[AssetResult, ...]) -> str:
    """반환된 저장 ID 이외에도 후보 전체와 실제 생성 자료로 독립적인 대조값을 만든다."""
    if not assets and candidate == base.snapshot:
        return base.snapshot_id

    source = base.snapshot.document.doc_id
    entries = _envelope(base.bundle_dir, base.generation, base.snapshot_id, source)["asset_manifest"]

    try:
        manifest = {(item["asset_id"], item["format"]): item for item in entries}

        for asset in assets:
            if asset.issue is not None or not asset.data:
                raise ValueError

            digest = hashlib.sha256(asset.data).hexdigest()
            manifest[asset.asset_id, asset.format] = {
                "asset_id": asset.asset_id, "format": asset.format, "status": "ok", "sha256": digest,
                "path": f"assets/{digest}.{asset.format}", "size": len(asset.data),
            }

        keys = sorted((request.asset_id, fmt) for request in candidate.document.asset_requests for fmt in request.formats)
        data = _encode({
            "schema_version": 1, "generation": base.generation + 1, "parent_id": base.snapshot_id,
            "source_sha256": source, "snapshot": asdict(candidate), "asset_manifest": [manifest[key] for key in keys],
        })

        return hashlib.sha256(data).hexdigest()
    except (KeyError, TypeError, ValueError, RecursionError, OverflowError) as exc:
        raise StoreError("STORE_INTEGRITY", {"reason": "EXPECTED_ID"}) from exc


def _lineage(original_dir: Path, bundle_dir: Path) -> tuple[StoredSnapshot, int, str, str | None]:
    """다른 판이나 다른 계보의 저장본이 원본의 작업 사본으로 연결되는 것을 막는다."""
    original = read_bundle(original_dir)
    generation, expected = original.generation, original.snapshot_id
    source, spec = original.snapshot.document.doc_id, original.snapshot.document.spec
    _separate(original.bundle_dir, bundle_dir)
    del original
    base = read_bundle(bundle_dir)
    document = base.snapshot.document

    if base.generation < generation or document.doc_id != source or document.spec != spec:
        raise StoreError("STORE_INTEGRITY", {"reason": "DIFFERENT_SOURCE"})

    identifier = base.snapshot_id

    parent = None

    for number in range(base.generation, generation, -1):
        identifier = _envelope(base.bundle_dir, number, identifier, source)["parent_id"]

        if number == base.generation:
            parent = identifier

    if identifier != expected:
        raise StoreError("STORE_INTEGRITY", {"reason": "DIFFERENT_HISTORY"})

    return base, generation, expected, parent
