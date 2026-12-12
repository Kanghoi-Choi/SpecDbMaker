"""PDF 원문 추출과 영역 자료 생성의 공개 호출 경계."""

from __future__ import annotations

from pathlib import Path

from spec_parser.pdf_source.read import read_source
from spec_parser.pdf_source.render import render_assets
from spec_parser.types import AssetResult, RegionRequest, SourceDocument


def read_pdf(source_path: Path) -> SourceDocument:
    return read_source(source_path)


def render_regions(
    source_bytes: bytes, regions: tuple[RegionRequest, ...]
) -> tuple[AssetResult, ...]:
    return render_assets(source_bytes, regions)
