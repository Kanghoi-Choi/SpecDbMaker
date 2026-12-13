"""규격 문서 묶음의 최초 저장·읽기·추가 저장을 공개한다."""

from __future__ import annotations

import hashlib
from pathlib import Path

from spec_parser.bundle_store.load import load_bundle
from spec_parser.bundle_store.publish import publish_bundle
from spec_parser.types import AssetResult, DocumentData, Snapshot, SourceDocument, StoreError, StoredSnapshot


def read_bundle(bundle_dir: Path) -> StoredSnapshot:
    return load_bundle(bundle_dir)


def commit_snapshot(
    bundle_dir: Path,
    expected_snapshot_id: str,
    snapshot: Snapshot,
    assets: tuple[AssetResult, ...],
) -> StoredSnapshot:
    return publish_bundle(bundle_dir, expected_snapshot_id, None, snapshot, assets)


def create_bundle(
    output_dir: Path,
    source: SourceDocument,
    snapshot: Snapshot,
    assets: tuple[AssetResult, ...],
) -> StoredSnapshot:
    if (
        type(source) is not SourceDocument or type(source.source_bytes) is not bytes
        or type(snapshot) is not Snapshot or type(snapshot.document) is not DocumentData
        or hashlib.sha256(source.source_bytes).hexdigest() != source.sha256
        or source.sha256 != snapshot.document.doc_id
    ):
        raise StoreError("STORE_INTEGRITY", {"reason": "SOURCE"})

    return publish_bundle(output_dir, None, source.source_bytes, snapshot, assets)
