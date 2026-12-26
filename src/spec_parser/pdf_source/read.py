"""PDF 원문 값 추출과 부분 실패 복구, 표 탐지용 객체 판정."""

from __future__ import annotations

import copy
import hashlib
import json
import math
import re
from io import BytesIO
from pathlib import Path

import pdfplumber
import pypdf

from spec_parser.types import (
    Box,
    Char,
    Edge,
    HeadingHint,
    ImageBox,
    Issue,
    JsonValue,
    Page,
    SourceDocument,
    TableCandidate,
)


class SourceError(Exception):
    code: str
    details: dict[str, JsonValue]

    def __init__(self, code: str, details: dict[str, JsonValue]) -> None:
        self.code = code
        self.details = details
        super().__init__(code)


def page_transform(
    media: Box, crop: Box, unit: float, rotation: float
) -> tuple[float, float, pypdf.Transformation]:
    """보이는 면의 크기와 좌하단 원점 기준의 회전·배율·이동을 계산한다."""

    if not all(math.isfinite(v) for v in (*media, *crop, unit, rotation)) or unit <= 0 or rotation % 90:
        raise ValueError("InvalidPageGeometry")

    # PDF의 두 대각점은 왼쪽 아래부터 기록되어 있지 않을 수도 있다.
    mx0, mx1 = sorted(media[::2])
    my0, my1 = sorted(media[1::2])
    cx0, cx1 = sorted(crop[::2])
    cy0, cy1 = sorted(crop[1::2])
    x0, y0 = max(mx0, cx0), max(my0, cy0)
    x1, y1 = min(mx1, cx1), min(my1, cy1)
    width, height = (x1 - x0) * unit, (y1 - y0) * unit

    if not math.isfinite(width) or not math.isfinite(height) or width <= 0 or height <= 0:
        raise ValueError("InvalidPageGeometry")

    # 사분회전은 삼각함수 없이 축을 교환해 경계에 붙은 영역도 같은 치수를 사용한다.
    turn = rotation % 360

    if turn == 0:
        matrix = (unit, 0, 0, unit, -x0 * unit, -y0 * unit)
    elif turn == 90:
        matrix = (0, -unit, unit, 0, -y0 * unit, x1 * unit)
        width, height = height, width
    elif turn == 180:
        matrix = (-unit, 0, 0, -unit, x1 * unit, y1 * unit)
    else:
        matrix = (0, unit, -unit, 0, y1 * unit, -x0 * unit)
        width, height = height, width

    if not all(math.isfinite(v) for v in matrix):
        raise ValueError("InvalidPageGeometry")

    return width, height, pypdf.Transformation(matrix)


def read_source(source_path: Path) -> SourceDocument:
    """원문 바이트를 보존하며 물리 페이지 순서의 닫힌 추출값을 만든다."""

    if not isinstance(source_path, Path) or not source_path.is_absolute():
        raise SourceError("INVALID_INPUT", {})

    try:
        is_file = source_path.is_file()
    except Exception as exc:
        raise SourceError("SOURCE_OPEN", {"reason": type(exc).__name__}) from exc

    if not is_file:
        raise SourceError("INVALID_INPUT", {})

    try:
        source_bytes = source_path.read_bytes()
    except Exception as exc:
        raise SourceError("SOURCE_OPEN", {"reason": type(exc).__name__}) from exc

    sha256 = hashlib.sha256(source_bytes).hexdigest()
    pages: list[Page] = []
    outline: list[HeadingHint] = []
    metadata: dict[str, str | None] = {}
    pending_issues: list[
        tuple[str, tuple[dict[str, JsonValue], ...], dict[str, JsonValue]]
    ] = []

    with BytesIO(source_bytes) as source_stream:
        reader = None

        try:
            # 문서 열기와 메타데이터 실패는 페이지 복구 범위 밖이다.
            try:
                reader = pypdf.PdfReader(source_stream, strict=False)

                if reader.is_encrypted and not reader.decrypt(""):
                    raise ValueError("SOURCE_FORMAT")

                original_pages = tuple(reader.pages)

                if not original_pages:
                    raise ValueError("SOURCE_FORMAT")

                raw_metadata = reader.metadata

                if raw_metadata:
                    for key in sorted(raw_metadata):
                        value = raw_metadata[key]

                        if hasattr(value, "get_object"):
                            value = value.get_object()

                        if value is None or isinstance(value, pypdf.generic.NullObject):
                            metadata[str(key)] = None
                        elif isinstance(
                            value,
                            (pypdf.generic.ArrayObject, pypdf.generic.DictionaryObject),
                        ):
                            with BytesIO() as metadata_stream:
                                value.write_to_stream(metadata_stream)
                                metadata[str(key)] = metadata_stream.getvalue().decode("latin-1")
                        else:
                            metadata[str(key)] = str(value)
            except Exception as exc:
                raise SourceError("SOURCE_FORMAT", {"reason": type(exc).__name__}) from exc

            # 북마크 전체 실패 시 이 단계에서 수집한 지적도 함께 폐기한다.
            outline_issues = []

            try:
                outline_stack = [iter(reader.outline)]

                while outline_stack:
                    try:
                        bookmark = next(outline_stack[-1])
                    except StopIteration:
                        outline_stack.pop()
                        continue

                    if isinstance(bookmark, list):
                        outline_stack.append(iter(bookmark))
                        continue

                    order = len(outline)
                    destination = reader.get_destination_page_number(bookmark)
                    title = str(bookmark.title)
                    target_page = None if destination is None else destination + 1

                    if target_page is None:
                        outline_issues.append((
                            "OUTLINE_TARGET", ({"id": sha256},),
                            {"title": title, "order": order},
                        ))

                    match = re.match(
                        r"^(?:(?:Annex|Appendix)\s+)?((?:[A-Z]|\d+)(?:\.\d+)*)[.)]?\s+(.+)$",
                        title,
                    )
                    outline.append(HeadingHint(
                        number=match.group(1) if match else None,
                        title=match.group(2) if match else title,
                        page=target_page,
                        order=order,
                    ))
            except Exception as exc:
                outline = []
                outline_issues = [(
                    "OUTLINE_READ", ({"id": sha256},),
                    {"reason": type(exc).__name__},
                )]

            pending_issues.extend(outline_issues)

            for number, original_page in enumerate(original_pages, start=1):
                width = height = 0.0
                chars: list[Char] = []
                edges: list[Edge] = []
                images: list[ImageBox] = []
                tables: list[TableCandidate] = []
                page_issues = []
                orientation_issues = []
                failed = False
                geometry_reason = None
                writer = None

                try:
                    rotation_value = float(original_page.rotation)

                    if not math.isfinite(rotation_value) or rotation_value % 90 != 0:
                        geometry_reason = "InvalidPageGeometry"
                        raise ValueError(geometry_reason)

                    # 주석 링크를 끊은 얕은 사본을 복제하고 반환된 소유 객체만 변환한다.
                    page_copy = copy.copy(original_page)
                    page_copy.pop("/Annots", None)
                    writer = pypdf.PdfWriter()
                    page = writer.add_page(page_copy)
                    media = tuple(float(value) for value in page.mediabox)
                    crop = tuple(float(value) for value in page.cropbox)
                    unit = float(page.user_unit)

                    try:
                        width, height, transform = page_transform(media, crop, unit, rotation_value)
                    except ValueError:
                        geometry_reason = "InvalidPageGeometry"
                        raise

                    # 추출 사본은 항등일 때도 같은 정밀도로 원문 명령을 직렬화한다.
                    page.add_transformation(transform)
                    page.mediabox = pypdf.generic.RectangleObject((0, 0, width, height))
                    page.cropbox = pypdf.generic.RectangleObject((0, 0, width, height))
                    page[pypdf.generic.NameObject("/Rotate")] = pypdf.generic.NumberObject(0)
                    page[pypdf.generic.NameObject("/UserUnit")] = pypdf.generic.NumberObject(1)

                    with BytesIO() as normalized_stream:
                        writer.write(normalized_stream)
                        normalized_stream.seek(0)

                        with pdfplumber.open(normalized_stream) as pdf:
                            extracted_page = pdf.pages[0]

                            for index, raw_char in enumerate(extracted_page.chars):
                                char_id = f"p{number}:c{index}"
                                text = raw_char["text"]
                                font = raw_char["fontname"]
                                raw_size = float(raw_char["size"])
                                matrix = tuple(float(value) for value in raw_char["matrix"])
                                original_bbox: Box = tuple(
                                    float(raw_char[key]) for key in ("x0", "top", "x1", "bottom")
                                )
                                left, top, right, bottom = original_bbox

                                if (
                                    not isinstance(text, str)
                                    or not isinstance(font, str)
                                    or len(matrix) != 6
                                    or not all(math.isfinite(value) for value in (
                                        raw_size, *matrix, *original_bbox
                                    ))
                                    or left > right
                                    or top > bottom
                                ):
                                    raise ValueError("CHAR_VALUE")

                                # 0면적 원문 값은 회전 제거 크기의 양수 검사보다 먼저 보존한다.
                                if left == right or top == bottom:
                                    page_issues.append((
                                        "ZERO_AREA_CHAR", ({"page": number, "bbox": None},),
                                        {"char_id": char_id, "text": text,
                                         "original_bbox": list(original_bbox),
                                         "font": font, "size": raw_size},
                                    ))
                                    continue

                                a, b, c, d, _, _ = matrix
                                r, s = math.hypot(a, b), math.hypot(c, d)
                                rotation = None

                                if (
                                    r > 0 and s > 0 and a * d - b * c > 0
                                    and abs(a * c + b * d) / (r * s) <= math.sin(math.radians(0.1))
                                ):
                                    theta = math.degrees(math.atan2(b, a)) % 360
                                    difference, nearest = min(
                                        (abs((theta - angle + 180) % 360 - 180), angle)
                                        for angle in (0, 90, 180, 270)
                                    )

                                    if difference <= 0.1:
                                        rotation = nearest

                                size = raw_size

                                if rotation in (90, 270):
                                    size = right - left
                                elif rotation in (0, 180):
                                    size = bottom - top

                                bbox: Box = (
                                    max(0.0, left), max(0.0, top),
                                    min(width, right), min(height, bottom),
                                )

                                if bbox[0] >= bbox[2] or bbox[1] >= bbox[3]:
                                    continue

                                if not math.isfinite(size) or size <= 0:
                                    raise ValueError("CHAR_SIZE")

                                chars.append(Char(char_id, text, bbox, font, size, matrix, rotation))

                                if bbox != original_bbox:
                                    page_issues.append((
                                        "CHAR_CLIPPED", ({"page": number, "bbox": list(bbox)},),
                                        {"original_bbox": list(original_bbox)},
                                    ))

                                if rotation is None:
                                    orientation_issues.append((
                                        "TEXT_ORIENTATION", ({"page": number, "bbox": list(bbox)},),
                                        {"stage": "source", "char_id": char_id,
                                         "matrix": list(matrix), "fragments": [{
                                             "page": number, "bbox": list(bbox),
                                             "char_ids": [char_id], "raw_text": text,
                                             "role": "evidence", "rotation": None,
                                         }]},
                                    ))

                            for raw_edge in extracted_page.edges:
                                x0, y0, x1, y1 = (
                                    float(raw_edge[key]) for key in ("x0", "top", "x1", "bottom")
                                )

                                if not all(math.isfinite(value) for value in (x0, y0, x1, y1)):
                                    raise ValueError("EDGE_VALUE")

                                bbox = (
                                    max(0.0, min(x0, x1)), max(0.0, min(y0, y1)),
                                    min(width, max(x0, x1)), min(height, max(y0, y1)),
                                )

                                if (
                                    bbox[0] > bbox[2] or bbox[1] > bbox[3]
                                    or (bbox[0] == bbox[2] and bbox[1] == bbox[3])
                                ):
                                    continue

                                orientation = raw_edge.get("orientation")
                                edges.append(Edge(
                                    bbox, orientation if orientation in ("h", "v") else "other"
                                ))

                            for index, raw_image in enumerate(extracted_page.images):
                                left, top, right, bottom = (
                                    float(raw_image[key]) for key in ("x0", "top", "x1", "bottom")
                                )

                                if (
                                    not all(math.isfinite(value) for value in (left, top, right, bottom))
                                    or left > right or top > bottom
                                ):
                                    raise ValueError("IMAGE_VALUE")

                                bbox = (
                                    max(0.0, left), max(0.0, top),
                                    min(width, right), min(height, bottom),
                                )

                                if bbox[0] < bbox[2] and bbox[1] < bbox[3]:
                                    images.append(ImageBox(f"p{number}:i{index}", bbox))

                            # 표 전용 뷰의 실패는 앞서 얻은 원래 페이지 값을 폐기하지 않는다.
                            try:
                                table_page = extracted_page.filter(is_table_object)

                                try:
                                    candidates = table_page.find_tables({
                                        "vertical_strategy": "lines",
                                        "horizontal_strategy": "lines",
                                        "snap_tolerance": 3,
                                        "join_tolerance": 3,
                                        "edge_min_length": 3,
                                        "min_words_vertical": 3,
                                        "min_words_horizontal": 1,
                                        "intersection_tolerance": 3,
                                        "text_tolerance": 3,
                                    })
                                    ordered_tables = []

                                    for index, candidate in enumerate(candidates):
                                        clipped_boxes: list[Box | None] = []

                                        for raw_box in (candidate.bbox, *candidate.cells):
                                            if raw_box is None:
                                                clipped_boxes.append(None)
                                                continue

                                            left, top, right, bottom = (
                                                float(value) for value in raw_box
                                            )

                                            if (
                                                not all(math.isfinite(value) for value in (
                                                    left, top, right, bottom
                                                ))
                                                or left > right or top > bottom
                                            ):
                                                raise ValueError("TABLE_VALUE")

                                            bbox = (
                                                max(0.0, left), max(0.0, top),
                                                min(width, right), min(height, bottom),
                                            )
                                            clipped_boxes.append(
                                                bbox if bbox[0] < bbox[2] and bbox[1] < bbox[3] else None
                                            )

                                        table_bbox = clipped_boxes[0]

                                        if table_bbox is not None:
                                            ordered_tables.append((
                                                table_bbox[1], table_bbox[0],
                                                table_bbox[3], table_bbox[2], index,
                                                TableCandidate(table_bbox, tuple(clipped_boxes[1:])),
                                            ))

                                    tables = [entry[-1] for entry in sorted(ordered_tables)]
                                finally:
                                    table_page.close()
                            except Exception as exc:
                                tables = []
                                page_issues.append((
                                    "TABLE_CANDIDATE_FAILED", ({"page": number, "bbox": None},),
                                    {"reason": type(exc).__name__},
                                ))
                except Exception as exc:
                    failed = True
                    chars, edges, images, tables = [], [], [], []
                    orientation_issues = []
                    page_issues.append((
                        "SOURCE_PAGE", ({"page": number, "bbox": None},),
                        {"reason": geometry_reason or type(exc).__name__},
                    ))
                finally:
                    if writer is not None:
                        writer.close()

                pending_issues.extend(page_issues)
                pending_issues.extend(orientation_issues)
                pages.append(Page(
                    number, width, height, tuple(chars), tuple(edges),
                    tuple(images), tuple(tables), failed,
                ))

            # 자유 JSON의 배열은 리스트로 두고 대상 정규화 후 지적 ID를 계산한다.
            issues_by_id: dict[str, Issue] = {}

            for code, targets, evidence in pending_issues:
                target_bytes = {
                    json.dumps(target, ensure_ascii=False, sort_keys=True,
                               separators=(",", ":"), allow_nan=False).encode("utf-8")
                    for target in targets
                }
                normalized_targets = tuple(json.loads(value) for value in sorted(target_bytes))
                issue_id = hashlib.sha256(json.dumps(
                    {"code": code, "targets": normalized_targets, "evidence": evidence},
                    ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False,
                ).encode("utf-8")).hexdigest()
                message = "원문 확인이 필요합니다. (" + code + ")"

                if code == "TEXT_ORIENTATION":
                    message = "문자 방향을 직각 읽기 방향으로 확정할 수 없습니다."

                issue = Issue(issue_id, code, normalized_targets, message, evidence)

                if issue_id in issues_by_id and issues_by_id[issue_id] != issue:
                    raise ValueError("ISSUE_ID_COLLISION")

                issues_by_id[issue_id] = issue

            return SourceDocument(
                source_bytes, sha256, tuple(pages), tuple(outline), metadata,
                tuple(issues_by_id[issue_id] for issue_id in sorted(issues_by_id)),
            )
        finally:
            if reader is not None:
                reader.close()


def is_table_object(obj: dict[str, object]) -> bool:
    if not isinstance(obj, dict) or not isinstance(obj.get("object_type"), str):
        raise ValueError("TABLE_OBJECT")

    if obj["object_type"] != "rect":
        return True

    stroke = obj.get("stroke")
    fill = obj.get("fill")
    width = obj.get("width")
    height = obj.get("height")

    if not isinstance(stroke, bool) or not isinstance(fill, bool):
        raise ValueError("TABLE_OBJECT")

    for dimension in (width, height):
        if (
            not isinstance(dimension, (int, float))
            or isinstance(dimension, bool)
            or dimension < 0
            or (isinstance(dimension, float) and not math.isfinite(dimension))
        ):
            raise ValueError("TABLE_OBJECT")

    if stroke:
        return True

    return fill and 0 < min(width, height) <= 1 and max(width, height) >= 3
