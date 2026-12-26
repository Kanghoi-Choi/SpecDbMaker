"""원본을 변경하지 않고 요청 영역의 PDF와 PNG를 생성한다."""

from __future__ import annotations

import copy
import hashlib
import json
import math
import threading
from io import BytesIO

import pypdf
import pypdfium2
from PIL import Image

from spec_parser.pdf_source.read import SourceError
from spec_parser.types import AssetResult, Box, Issue, RegionRequest


_pdfium_lock: threading.Lock = threading.Lock()


def _pdf_window(box: Box, height: float) -> tuple[Box, float, float]:
    """단정밀도에서 양쪽 경계가 겹칠 수 있으면 잘라낼 영역의 왼쪽 아래로 원점을 옮긴다."""

    left, top, right, bottom = box
    width, extent = right - left, bottom - top
    low, high = height - bottom, height - top

    # 단정밀도의 최소 양수보다 작으면 십진수로 기록한 뒤에도 양의 길이를 보장할 수 없다.
    smaller = min(width, extent)

    if smaller < 2.0 ** -149:
        raise ValueError("InvalidRegionGeometry")

    # PDF 숫자의 십진 표기와 뷰어의 단정밀도 변환을 함께 고려한다.
    if smaller < 2.0 ** -126 or width <= math.ldexp(right, -20) or extent <= math.ldexp(high, -20):
        return (0, 0, width, extent), -left, -low

    return (left, low, right, high), 0, 0


def render_assets(
    source_bytes: bytes, regions: tuple[RegionRequest, ...]
) -> tuple[AssetResult, ...]:
    """사전 전체 검사 뒤 요청·형식 순서의 성공 또는 실패 값을 반환한다."""

    if not isinstance(source_bytes, bytes) or not isinstance(regions, tuple):
        raise SourceError("INVALID_INPUT", {})

    for request in regions:
        if (
            not isinstance(request, RegionRequest)
            or not isinstance(request.asset_id, str)
            or type(request.page) is not int
            or not isinstance(request.bbox, tuple)
            or len(request.bbox) != 4
            or any(type(value) not in (int, float) for value in request.bbox)
            or not isinstance(request.formats, tuple)
            or any(not isinstance(value, str) for value in request.formats)
        ):
            raise SourceError("INVALID_INPUT", {})

    if not regions:
        return ()

    reader = None
    source_stream = None
    pending_results = []
    source_cleanup = []

    try:
        try:
            source_stream = BytesIO(source_bytes)
            reader = pypdf.PdfReader(source_stream, strict=False)

            if reader.is_encrypted and not reader.decrypt(""):
                raise ValueError("SOURCE_FORMAT")

            original_pages = tuple(reader.pages)
        except Exception as exc:
            raise SourceError("SOURCE_FORMAT", {"reason": type(exc).__name__}) from exc

        # 결과를 만들기 전에 모든 요청을 검사하고 형상 실패만 예약한다.
        seen_ids = set()
        preparations = []

        for request in regions:
            left, top, right, bottom = request.bbox

            if (
                not request.asset_id
                or request.asset_id in seen_ids
                or not 1 <= request.page <= len(original_pages)
                or not request.formats
                or len(set(request.formats)) != len(request.formats)
                or any(value not in ("pdf", "png") for value in request.formats)
                or not all(type(value) is int or math.isfinite(value) for value in request.bbox)
                or not (0 <= left < right and 0 <= top < bottom)
            ):
                raise SourceError("INVALID_INPUT", {})

            seen_ids.add(request.asset_id)
            writer = None
            failure = None
            cleanup = []
            geometry = None

            try:
                original = original_pages[request.page - 1]
                rotation = float(original.rotation)

                if not math.isfinite(rotation) or rotation % 90:
                    raise ValueError("InvalidPageGeometry")

                page_copy = copy.copy(original)
                page_copy.pop("/Annots", None)
                writer = pypdf.PdfWriter()
                page = writer.add_page(page_copy)

                if rotation:
                    page.transfer_rotation_to_content()

                media = tuple(float(value) for value in page.mediabox)
                crop = tuple(float(value) for value in page.cropbox)
                unit = float(page.user_unit)

                if not all(math.isfinite(v) for v in (*media, *crop, unit)) or unit <= 0:
                    raise ValueError("InvalidPageGeometry")

                x0, y0 = max(media[0], crop[0]), max(media[1], crop[1])
                x1, y1 = min(media[2], crop[2]), min(media[3], crop[3])
                width, height = (x1 - x0) * unit, (y1 - y0) * unit

                if (
                    not math.isfinite(width) or not math.isfinite(height)
                    or width <= 0 or height <= 0
                ):
                    raise ValueError("InvalidPageGeometry")

                geometry = (x0, y0, unit, width, height)
            except Exception as exc:
                failure = type(exc).__name__
            finally:
                if writer is not None:
                    try:
                        writer.close()
                    except Exception as exc:
                        cleanup.append(type(exc).__name__)

            if geometry is not None and (right > width or bottom > height):
                raise SourceError("INVALID_INPUT", {})

            preparations.append((geometry, failure, cleanup))

        for request, (geometry, failure, cleanup) in zip(regions, preparations):
            initial_cleanup_count = len(cleanup)
            normalized_writer = None
            normalized_stream = None
            normalized_bytes = None
            normalized_page = None

            try:
                if failure is None and not cleanup:
                    try:
                        x0, y0, unit, width, height = geometry
                        page_copy = copy.copy(original_pages[request.page - 1])
                        page_copy.pop("/Annots", None)
                        normalized_writer = pypdf.PdfWriter()
                        normalized_page = normalized_writer.add_page(page_copy)

                        # 항등 변환도 원문 명령을 다시 쓰며 이미지 위치가 반올림될 수 있다.
                        if normalized_page.rotation:
                            normalized_page.transfer_rotation_to_content()

                        if unit != 1 or x0 or y0:
                            normalized_page.add_transformation(pypdf.Transformation(
                                (unit, 0, 0, unit, -x0 * unit, -y0 * unit)
                            ))

                        normalized_page.mediabox = pypdf.generic.RectangleObject(
                            (0, 0, width, height)
                        )
                        normalized_page.cropbox = pypdf.generic.RectangleObject(
                            (0, 0, width, height)
                        )
                        normalized_page[pypdf.generic.NameObject("/Rotate")] = (
                            pypdf.generic.NumberObject(0)
                        )
                        normalized_page[pypdf.generic.NameObject("/UserUnit")] = (
                            pypdf.generic.NumberObject(1)
                        )
                        normalized_stream = BytesIO()
                        normalized_writer.write(normalized_stream)
                        normalized_bytes = normalized_stream.getvalue()
                    except Exception as exc:
                        failure = type(exc).__name__

                request_results = []

                for format_name in request.formats:
                    data = None
                    format_failure = failure
                    format_cleanup = list(cleanup)
                    resources = []

                    if format_failure is None and not format_cleanup:
                        if format_name == "pdf":
                            try:
                                writer = pypdf.PdfWriter()
                                resources.append(writer)
                                page = writer.add_page(copy.copy(normalized_page))
                                rectangle, dx, dy = _pdf_window(request.bbox, height)

                                if dx or dy:
                                    page.add_transformation(pypdf.Transformation((1, 0, 0, 1, dx, dy)))

                                page.mediabox = pypdf.generic.RectangleObject(rectangle)
                                page.cropbox = pypdf.generic.RectangleObject(rectangle)
                                output = BytesIO()
                                resources.append(output)
                                writer.write(output)
                                data = output.getvalue()
                            except Exception as exc:
                                format_failure = type(exc).__name__
                            finally:
                                for resource in reversed(resources):
                                    try:
                                        resource.close()
                                    except Exception as exc:
                                        format_cleanup.append(type(exc).__name__)
                        else:
                            # 생성부터 모든 핸들 해제까지 같은 전역 잠금을 유지한다.
                            with _pdfium_lock:
                                try:
                                    document = pypdfium2.PdfDocument(normalized_bytes)
                                    resources.append(document)
                                    page = document.get_page(0)
                                    resources.append(page)
                                    bitmap = page.render(scale=2.0, rotation=0)
                                    resources.append(bitmap)
                                    preview: Image.Image = bitmap.to_pil()
                                    resources.append(preview)
                                    left, top, right, bottom = request.bbox
                                    pixels = (
                                        max(0, min(preview.width, math.floor(2 * left))),
                                        max(0, min(preview.height, math.floor(2 * top))),
                                        max(0, min(preview.width, math.ceil(2 * right))),
                                        max(0, min(preview.height, math.ceil(2 * bottom))),
                                    )
                                    cropped = preview.crop(pixels)
                                    resources.append(cropped)
                                    rgb = cropped.convert("RGB")
                                    resources.append(rgb)
                                    rgb.info.clear()
                                    output = BytesIO()
                                    resources.append(output)
                                    rgb.save(
                                        output, format="PNG", optimize=False,
                                        compress_level=9,
                                    )
                                    data = output.getvalue()
                                except Exception as exc:
                                    format_failure = type(exc).__name__
                                finally:
                                    for resource in reversed(resources):
                                        try:
                                            resource.close()
                                        except Exception as exc:
                                            format_cleanup.append(type(exc).__name__)

                    request_results.append((format_name, data, format_failure, format_cleanup))
            finally:
                # 요청 공통 정리 오류도 각 형식의 원래 실패를 덮어쓰지 않는다.
                for resource in (normalized_stream, normalized_writer):
                    if resource is not None:
                        try:
                            resource.close()
                        except Exception as exc:
                            cleanup.append(type(exc).__name__)

            for format_name, data, format_failure, format_cleanup in request_results:
                format_cleanup.extend(cleanup[initial_cleanup_count:])
                pending_results.append((request, format_name, data, format_failure, format_cleanup))
    finally:
        for resource in (reader, source_stream):
            if resource is not None:
                try:
                    resource.close()
                except Exception as exc:
                    source_cleanup.append(type(exc).__name__)

    results = []

    for request, format_name, data, failure, cleanup in pending_results:
        cleanup.extend(source_cleanup)

        if failure is None and not cleanup:
            results.append(AssetResult(request.asset_id, format_name, data, None))
            continue

        evidence = {"format": format_name, "reason": failure or cleanup[0]}

        if cleanup:
            evidence["cleanup"] = cleanup

        target_values = (
            {"id": request.asset_id},
            {"page": request.page, "bbox": list(request.bbox)},
        )
        target_bytes = {
            json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                       allow_nan=False).encode("utf-8"): v
            for v in target_values
        }
        targets = tuple(target_bytes[key] for key in sorted(target_bytes))
        issue_id = hashlib.sha256(json.dumps(
            {"code": "ASSET_FAILED", "targets": targets, "evidence": evidence},
            ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")).hexdigest()
        issue = Issue(
            issue_id, "ASSET_FAILED", targets,
            "영역 자료 생성에 실패했습니다.", evidence,
        )
        results.append(AssetResult(request.asset_id, format_name, None, issue))

    return tuple(results)
