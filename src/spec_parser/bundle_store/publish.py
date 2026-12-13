"""원본과 자료를 보존하고 완성된 스냅숏을 현재 세대로 게시한다."""

from __future__ import annotations

import errno
import hashlib
import json
import os
import re
import stat
from dataclasses import asdict
from pathlib import Path

from spec_parser.bundle_store.load import load_bundle
from spec_parser.structure import validate_document
from spec_parser.types import (
    AssetEntry, AssetResult, Current, Issue, Snapshot, StoreError, StoredSnapshot,
    StructureError, check_snapshot_records,
)

if os.name == "nt":
    import msvcrt
else:
    import fcntl


def publish_bundle(
    bundle_dir: Path,
    expected_id: str | None,
    source_bytes: bytes | None,
    snapshot: Snapshot,
    assets: tuple[AssetResult, ...],
) -> StoredSnapshot:
    """잠금 안에서 기준 세대를 확인하고 CURRENT 교체 후 저장 결과를 재확인한다."""
    creating = expected_id is None
    reason = "INPUT"
    path = "."
    lock = None
    locked = False
    temporary = set()
    encoder = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

    try:
        if (
            not isinstance(bundle_dir, Path) or not bundle_dir.is_absolute()
            or creating and (type(source_bytes) is not bytes or not source_bytes)
            or not creating and (source_bytes is not None or not re.fullmatch("[0-9a-f]{64}", expected_id))
            or type(snapshot) is not Snapshot or type(assets) is not tuple
        ):
            raise ValueError

        snapshot_value = asdict(snapshot)
        encoder.encode(snapshot_value).encode("utf-8")
        results = {}

        for asset in assets:
            if (
                type(asset) is not AssetResult or type(asset.asset_id) is not str or not asset.asset_id
                or asset.format not in ("pdf", "png") or (asset.asset_id, asset.format) in results
                or asset.issue is None and (type(asset.data) is not bytes or not asset.data)
                or asset.issue is not None and (
                    type(asset.issue) is not Issue or asset.issue.code != "ASSET_FAILED" or asset.data is not None
                )
            ):
                raise ValueError

            results[asset.asset_id, asset.format] = asset

        reason = "DOCUMENT"
        validate_document(snapshot.document)
        reason = "REVIEW"
        check_snapshot_records(snapshot)
        reason = "PATH"

        for directory in reversed(bundle_dir.parents):
            info = directory.lstat()

            if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise ValueError

        if creating:
            bundle_dir.mkdir(exist_ok=False)

        for directory in (bundle_dir, bundle_dir / "snapshots", bundle_dir / "assets", bundle_dir / ".pending"):
            if creating and directory != bundle_dir:
                directory.mkdir(exist_ok=False)

            info = directory.lstat()

            if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise ValueError

        root = bundle_dir.resolve(strict=True)
        pointer = root / "CURRENT"
        next_pointer = root / "CURRENT.next"
        lock_path = root / ".lock"
        path = ".lock"

        try:
            info = lock_path.lstat()
        except FileNotFoundError:
            pass
        else:
            if (
                not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            ):
                raise ValueError

        reason = "LOCK"
        lock = lock_path.open("a+b")

        if lock.tell() == 0:
            lock.write(b"\x00")
            lock.flush()

        lock.seek(0)

        try:
            if os.name == "nt":
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            if exc.errno in (errno.EACCES, errno.EAGAIN, errno.EDEADLK) or getattr(exc, "winerror", None) == 33:
                raise StoreError("STORE_BUSY", {"path": path, "reason": reason}) from exc

            raise

        locked = True
        doc_id = snapshot.document.doc_id
        previous = {}
        previous_requests = {}
        path = "CURRENT"
        reason = "CURRENT"

        if creating:
            if os.path.lexists(pointer):
                raise ValueError

            path = "source.pdf"
            reason = "SOURCE"

            if hashlib.sha256(source_bytes).hexdigest() != doc_id:
                raise ValueError

            generation = 1
        else:
            base = load_bundle(bundle_dir)

            if base.snapshot_id != expected_id:
                raise StoreError("STALE_SNAPSHOT", {"path": path, "reason": reason})

            if base.snapshot.document.doc_id != doc_id:
                raise StoreError("STORE_INTEGRITY", {"path": "source.pdf", "reason": "SOURCE"})

            generation = base.generation + 1
            previous_requests = {request.asset_id: request for request in base.snapshot.document.asset_requests}
            reason = "ENVELOPE"
            path = f"snapshots/{base.generation:08d}-{expected_id}.json"
            previous_bytes = (root / path).read_bytes()

            if hashlib.sha256(previous_bytes).hexdigest() != expected_id:
                raise ValueError

            previous = {(entry["asset_id"], entry["format"]): entry
                        for entry in json.loads(previous_bytes)["asset_manifest"]}
            del base, previous_bytes

        # 새 요청에 해당하는 항목만 다음 세대에 유지한다.
        reason = "ASSET"
        path = "assets"
        requests = {(request.asset_id, fmt): request
                    for request in snapshot.document.asset_requests for fmt in request.formats}
        issues = {issue.id: issue for issue in snapshot.issues}
        manifest: list[AssetEntry] = []
        writes = {}

        if creating:
            writes["source.pdf"] = (source_bytes, doc_id)

        for key, request in sorted(requests.items()):
            asset_id, fmt = key
            asset = results.get(key)

            if asset is None:
                if key not in previous or previous_requests.get(asset_id) != request:
                    raise ValueError

                entry = previous[key]

                if entry["status"] == "failed" and entry["issue_id"] not in issues:
                    raise ValueError
            elif asset.issue is not None:
                if issues.get(asset.issue.id) != asset.issue:
                    raise ValueError

                entry = {"asset_id": asset_id, "format": fmt, "status": "failed", "issue_id": asset.issue.id}
            else:
                digest = hashlib.sha256(asset.data).hexdigest()
                relative = f"assets/{digest}.{fmt}"
                writes[relative] = (asset.data, digest)
                entry = {
                    "asset_id": asset_id, "format": fmt, "status": "ok", "sha256": digest,
                    "path": relative, "size": len(asset.data),
                }

            manifest.append(entry)

        reason = "ENVELOPE"
        envelope = {
            "schema_version": 1, "generation": generation, "parent_id": expected_id,
            "source_sha256": doc_id, "snapshot": snapshot_value, "asset_manifest": manifest,
        }
        encoded = encoder.encode(envelope).encode("utf-8")
        del envelope, snapshot_value
        snapshot_id = hashlib.sha256(encoded).hexdigest()
        snapshot_path = f"snapshots/{generation:08d}-{snapshot_id}.json"
        writes[snapshot_path] = (encoded, snapshot_id)
        current: Current = {"generation": generation, "snapshot_id": snapshot_id, "path": snapshot_path}
        pointer_bytes = encoder.encode(current).encode("utf-8")

        # 검증한 임시 파일만 같은 파일시스템의 최종 경로로 옮긴다.
        for path, (data, digest) in writes.items():
            reason = "SOURCE" if path == "source.pdf" else "ENVELOPE" if path == snapshot_path else "ASSET"
            final = root / path
            name = f"source-{doc_id}.pdf.tmp" if path == "source.pdf" else final.name + ".tmp"
            temp = root / ".pending" / name

            for component in (temp, final):
                try:
                    info = component.lstat()
                except FileNotFoundError:
                    continue

                if (
                    not stat.S_ISREG(info.st_mode) or component == temp and info.st_nlink != 1
                    or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
                    or not component.resolve(strict=True).is_relative_to(root)
                ):
                    raise StoreError("STORE_INTEGRITY", {"path": path, "reason": "PATH"})

            with temp.open("wb") as output:
                temporary.add(temp)

                if output.write(data) != len(data):
                    raise OSError

                output.flush()
                os.fsync(output.fileno())

            checked = temp.read_bytes()

            if len(checked) != len(data) or hashlib.sha256(checked).hexdigest() != digest:
                raise ValueError

            if final.exists():
                checked = final.read_bytes()

                if len(checked) != len(data) or hashlib.sha256(checked).hexdigest() != digest:
                    raise ValueError
            else:
                os.replace(temp, final)
                temporary.discard(temp)

        # 새 세대에서 재사용한 자료까지 전부 확인한 뒤에만 포인터를 바꾼다.
        files = {"source.pdf": doc_id, snapshot_path: snapshot_id}
        files.update((entry["path"], entry["sha256"]) for entry in manifest if entry["status"] == "ok")
        del writes, encoded, data, checked

        for path, digest in files.items():
            reason = "SOURCE" if path == "source.pdf" else "ENVELOPE" if path == snapshot_path else "ASSET"
            final = root / path
            info = final.lstat()

            if (
                not stat.S_ISREG(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
                or not final.resolve(strict=True).is_relative_to(root)
                or hashlib.sha256(final.read_bytes()).hexdigest() != digest
            ):
                raise ValueError

        path = "CURRENT.next"
        reason = "CURRENT"

        try:
            info = next_pointer.lstat()
        except FileNotFoundError:
            pass
        else:
            if (
                not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            ):
                raise StoreError("STORE_INTEGRITY", {"path": path, "reason": "PATH"})

        with next_pointer.open("wb") as output:
            if output.write(pointer_bytes) != len(pointer_bytes):
                raise OSError

            output.flush()
            os.fsync(output.fileno())

        if os.name == "posix":
            for directory in (root, root / "assets", root / "snapshots"):
                fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)

                try:
                    os.fsync(fd)
                finally:
                    os.close(fd)

        path = "CURRENT"

        try:
            os.replace(next_pointer, pointer)

            if os.name == "posix":
                fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)

                try:
                    os.fsync(fd)
                finally:
                    os.close(fd)

            stored = load_bundle(bundle_dir)

            if stored.snapshot_id != snapshot_id:
                raise ValueError

            return stored
        except Exception as exc:
            # 교체 호출이 예외를 내도 이미 게시됐을 수 있다. 포인터와 내용을 한 번만 재확인한다.
            details = {"path": path, "reason": reason}

            try:
                info = pointer.lstat()

                if not stat.S_ISREG(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                    raise ValueError

                pairs = json.loads(pointer.read_bytes().decode("utf-8"), object_pairs_hook=tuple)

                if type(pairs) is not tuple or len(pairs) != 3:
                    raise ValueError

                observed = dict(pairs)

                if type(observed.get("generation")) is not int:
                    raise ValueError

                if observed == current:
                    stored = load_bundle(bundle_dir)

                    if stored.snapshot_id != snapshot_id:
                        raise ValueError

                    return stored

                if creating or observed != {
                    "generation": generation - 1, "snapshot_id": expected_id,
                    "path": f"snapshots/{generation - 1:08d}-{expected_id}.json",
                }:
                    details["commit_state"] = "unknown"
            except FileNotFoundError:
                if not creating or os.path.lexists(pointer):
                    details["commit_state"] = "unknown"
            except Exception:
                details["commit_state"] = "unknown"

            raise StoreError("STORE_IO", details) from exc
    except OSError as exc:
        raise StoreError("STORE_IO", {"path": path, "reason": reason}) from exc
    except (ValueError, TypeError, AttributeError, KeyError, OverflowError, RecursionError, StructureError) as exc:
        raise StoreError("STORE_INTEGRITY", {"path": path, "reason": reason}) from exc
    finally:
        # 잠금 안에서 이번 호출이 쓴 임시 파일만 정리한다.
        for temp in temporary:
            try:
                temp.unlink(missing_ok=True)
            except OSError:
                pass

        if lock is not None:
            try:
                if locked:
                    lock.seek(0)

                    if os.name == "nt":
                        msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
                    else:
                        fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
            except OSError:
                pass
            finally:
                try:
                    lock.close()
                except OSError:
                    pass
