"""문자 방향별 읽기 순서와 원문 코드 포인트 대응을 보존한다."""

from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import replace
from statistics import median
from typing import Literal

from spec_parser.types import Char, Fragment, Line, StructureError, TextMap, TextRun


def build_lines(page: int, chars: tuple[Char, ...]) -> tuple[Line, ...]:
    """방향별로 문자를 묶고 원문 조각과 공백을 구분한 매핑을 만든다."""

    if type(page) is not int or page <= 0 or not isinstance(chars, tuple):
        raise StructureError("INVALID_INPUT", {"path": "chars", "reason": "CHAR"})

    identifiers = set()

    for char in chars:
        if isinstance(char, Char):
            try:
                # float 필드로 표현할 수 없는 정수도 기존 입력 오류로 전달한다.
                for value in (*char.bbox, char.size, *char.matrix):
                    if type(value) in (int, float):
                        math.isfinite(value)
            except (TypeError, OverflowError) as exc:
                raise StructureError("INVALID_INPUT", {"path": "chars", "reason": "CHAR"}) from exc

        if (
            not isinstance(char, Char)
            or not isinstance(char.id, str) or not char.id
            or char.id in identifiers
            or not isinstance(char.text, str) or not isinstance(char.font, str)
            or not isinstance(char.bbox, tuple) or len(char.bbox) != 4
            or any(type(v) not in (int, float) or not math.isfinite(v) for v in char.bbox)
            or not (0 <= char.bbox[0] < char.bbox[2] and 0 <= char.bbox[1] < char.bbox[3])
            or type(char.size) not in (int, float)
            or not math.isfinite(char.size) or char.size <= 0
            or not isinstance(char.matrix, tuple) or len(char.matrix) != 6
            or any(type(v) not in (int, float) or not math.isfinite(v) for v in char.matrix)
            or (char.rotation is not None and (
                type(char.rotation) is not int or char.rotation not in (0, 90, 180, 270)
            ))
        ):
            raise StructureError("INVALID_INPUT", {"path": "chars", "reason": "CHAR"})

        index_text = char.id.removeprefix(f"p{page}:c")

        if not index_text.isascii() or not index_text.isdecimal() or (
            char.id != f"p{page}:c{int(index_text)}"
        ):
            raise StructureError("INVALID_INPUT", {"path": "chars", "reason": "CHAR"})

        identifiers.add(char.id)
        a, b, c, d, _, _ = char.matrix
        r, s = math.hypot(a, b), math.hypot(c, d)
        expected_rotation = None

        if r > 0 and s > 0 and a * d - b * c > 0 and (
            abs(a * c + b * d) / (r * s) <= math.sin(math.radians(0.1))
        ):
            theta = math.degrees(math.atan2(b, a)) % 360
            difference, nearest = min(
                (min(abs(theta - angle), 360 - abs(theta - angle)), angle)
                for angle in (0, 90, 180, 270)
            )

            if difference <= 0.1:
                expected_rotation = nearest

        if char.rotation != expected_rotation:
            raise StructureError("INVALID_INPUT", {"path": "chars", "reason": "CHAR"})

    groups = []

    for rotation in (0, 90, 180, 270):
        positioned = []

        for char in chars:
            if char.rotation != rotation:
                continue

            left, top, right, bottom = char.bbox
            reading_box = {
                0: (left, top, right, bottom),
                90: (-bottom, left, -top, right),
                180: (-right, -bottom, -left, -top),
                270: (top, -right, bottom, -left),
            }[rotation]
            positioned.append((char, reading_box))

        positioned.sort(key=lambda item: (
            item[1][1], item[1][0], item[1][3], item[1][2], item[0].id,
        ))
        direction_groups = []

        for char, reading_box in positioned:
            candidates = []

            for index, group in enumerate(direction_groups):
                first_box = group[0][1]
                delta = abs(reading_box[1] - first_box[1])
                overlap = min(reading_box[3], first_box[3]) - max(reading_box[1], first_box[1])
                small_height = min(reading_box[3] - reading_box[1], first_box[3] - first_box[1])

                if delta <= 2 and overlap >= 0.5 * small_height:
                    candidates.append((delta, index))

            if candidates:
                direction_groups[min(candidates)[1]].append((char, reading_box))
            else:
                direction_groups.append([(char, reading_box)])

        for group in direction_groups:
            group.sort(key=lambda item: (item[1][0], item[1][1], item[0].id))
            threshold = max(18, 2 * median(item[0].size for item in group))
            split_group = []

            for item in group:
                if split_group and item[1][0] - split_group[-1][1][2] > threshold:
                    groups.append((rotation, split_group))
                    split_group = []

                split_group.append(item)

            if split_group:
                groups.append((rotation, split_group))

    for char in chars:
        if char.rotation is None:
            groups.append((None, [(char, char.bbox)]))

    ordered_lines = []

    for rotation, group in groups:
        line_chars = tuple(item[0] for item in group)
        char_ids = tuple(char.id for char in line_chars)
        bbox = (
            min(char.bbox[0] for char in line_chars),
            min(char.bbox[1] for char in line_chars),
            max(char.bbox[2] for char in line_chars),
            max(char.bbox[3] for char in line_chars),
        )
        raw_text = ""
        text = ""
        maps = []

        for index, (char, reading_box) in enumerate(group):
            if index:
                previous, previous_box = group[index - 1]

                if (
                    char.text and previous.text
                    and not previous.text[-1].isspace() and not char.text[0].isspace()
                    and reading_box[0] - previous_box[2] > 0.25 * min(previous.size, char.size)
                ):
                    maps.append(TextMap("text", len(text), len(text) + 1, None, None, None, True))
                    text += " "

            if char.text:
                maps.append(TextMap(
                    "text", len(text), len(text) + len(char.text), 0,
                    len(raw_text), len(raw_text) + len(char.text), False,
                ))

            text += char.text
            raw_text += char.text

        line_id = "line:" + hashlib.sha256(json.dumps(
            {"page": page, "char_ids": char_ids}, ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")).hexdigest()
        fragment = Fragment(page, bbox, char_ids, raw_text, "content", rotation)
        line = Line(
            line_id, text, bbox, line_chars, fragment, tuple(maps),
            float(median(char.size for char in line_chars)),
            sum("bold" in char.font.lower() for char in line_chars) * 2 >= len(line_chars),
            False, rotation,
        )

        if rotation is None:
            key = (360, bbox[1], bbox[0], line_id)
        else:
            key = (
                rotation, min(item[1][1] for item in group),
                min(item[1][0] for item in group), line_id,
            )

        ordered_lines.append((key, line))

    return tuple(line for _, line in sorted(ordered_lines, key=lambda item: item[0]))


def join_lines(
    lines: tuple[Line, ...],
    role: Literal["content", "caption", "repeated_header", "evidence"],
    field: Literal["text", "caption.text"],
) -> TextRun:
    """경계 공백 뒤의 출력 위치와 정렬 후 원문 조각 인덱스를 연결한다."""

    if role not in ("content", "caption", "repeated_header", "evidence"):
        raise StructureError("INVALID_INPUT", {"path": "role", "reason": "VALUE"})

    if field not in ("text", "caption.text"):
        raise StructureError("INVALID_INPUT", {"path": "field", "reason": "VALUE"})

    if not isinstance(lines, tuple):
        raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})

    identifiers = set()
    character_ids = set()

    for line in lines:
        if (
            not isinstance(line, Line) or not isinstance(line.id, str)
            or not line.id or line.id in identifiers or not isinstance(line.text, str)
            or not isinstance(line.fragment, Fragment)
            or not isinstance(line.chars, tuple) or not line.chars
            or not isinstance(line.maps, tuple)
            or type(line.bold) is not bool or type(line.caption) is not bool
            or type(line.size) not in (int, float)
            or (line.rotation is not None and (
                type(line.rotation) is not int or line.rotation not in (0, 90, 180, 270)
            ))
        ):
            raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})

        fragment = line.fragment

        if (
            type(fragment.page) is not int or fragment.page <= 0
            or not isinstance(fragment.bbox, tuple) or len(fragment.bbox) != 4
            or fragment.bbox != line.bbox or fragment.rotation != line.rotation
            or fragment.role != "content" or not isinstance(fragment.raw_text, str)
            or not isinstance(fragment.char_ids, tuple)
            or (fragment.rotation is not None and type(fragment.rotation) is not int)
        ):
            raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})

        try:
            if line.size <= 0 or not math.isfinite(line.size) or any(
                type(v) not in (int, float) or not math.isfinite(v) for v in line.bbox
            ) or not (0 <= line.bbox[0] < line.bbox[2] and 0 <= line.bbox[1] < line.bbox[3]):
                raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})

            for char in line.chars:
                if (
                    not isinstance(char, Char) or not isinstance(char.id, str)
                    or not char.id or char.id in character_ids
                    or not isinstance(char.text, str) or not isinstance(char.font, str)
                    or not isinstance(char.bbox, tuple) or len(char.bbox) != 4
                    or any(type(v) not in (int, float) or not math.isfinite(v) for v in char.bbox)
                    or not (0 <= char.bbox[0] < char.bbox[2] and 0 <= char.bbox[1] < char.bbox[3])
                    or type(char.size) not in (int, float) or not math.isfinite(char.size) or char.size <= 0
                    or not isinstance(char.matrix, tuple) or len(char.matrix) != 6
                    or any(type(v) not in (int, float) or not math.isfinite(v) for v in char.matrix)
                    or char.rotation != line.rotation
                    or (char.rotation is not None and type(char.rotation) is not int)
                ):
                    raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})

                index_text = char.id.removeprefix(f"p{fragment.page}:c")

                if not index_text.isascii() or not index_text.isdecimal() or (
                    char.id != f"p{fragment.page}:c{int(index_text)}"
                ):
                    raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})

                a, b, c, d, _, _ = char.matrix
                r, s = math.hypot(a, b), math.hypot(c, d)
                expected_rotation = None

                if r > 0 and s > 0 and a * d - b * c > 0 and (
                    abs(a * c + b * d) / (r * s) <= math.sin(math.radians(0.1))
                ):
                    theta = math.degrees(math.atan2(b, a)) % 360
                    difference, nearest = min(
                        (min(abs(theta - angle), 360 - abs(theta - angle)), angle)
                        for angle in (0, 90, 180, 270)
                    )

                    if difference <= 0.1:
                        expected_rotation = nearest

                if char.rotation != expected_rotation:
                    raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})

                character_ids.add(char.id)
        except OverflowError as exc:
            raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"}) from exc

        if fragment.char_ids != tuple(char.id for char in line.chars) or (
            fragment.raw_text != "".join(char.text for char in line.chars)
        ):
            raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})

        expected_id = "line:" + hashlib.sha256(json.dumps(
            {"page": fragment.page, "char_ids": fragment.char_ids}, ensure_ascii=False,
            sort_keys=True, separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")).hexdigest()
        expected_bbox = (
            min(char.bbox[0] for char in line.chars), min(char.bbox[1] for char in line.chars),
            max(char.bbox[2] for char in line.chars), max(char.bbox[3] for char in line.chars),
        )

        if (
            line.id != expected_id or line.bbox != expected_bbox
            or line.size != median(char.size for char in line.chars)
            or line.bold != (sum("bold" in char.font.lower() for char in line.chars) * 2 >= len(line.chars))
        ):
            raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})

        identifiers.add(line.id)

        for mapping in line.maps:
            if (
                not isinstance(mapping, TextMap) or mapping.field != "text"
                or type(mapping.start) is not int or type(mapping.end) is not int
                or type(mapping.inserted) is not bool
                or not 0 <= mapping.start < mapping.end <= len(line.text)
            ):
                raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})

            if mapping.inserted:
                if line.text[mapping.start:mapping.end] != " " or any(
                    v is not None for v in (mapping.fragment, mapping.raw_start, mapping.raw_end)
                ):
                    raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})
            elif (
                type(mapping.fragment) is not int or mapping.fragment != 0
                or type(mapping.raw_start) is not int or type(mapping.raw_end) is not int
                or not 0 <= mapping.raw_start < mapping.raw_end <= len(fragment.raw_text)
                or line.text[mapping.start:mapping.end] != fragment.raw_text[mapping.raw_start:mapping.raw_end]
            ):
                raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})

        end = 0

        for mapping in sorted(line.maps, key=lambda item: (item.start, item.end)):
            if mapping.start != end:
                raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})

            end = mapping.end

        if end != len(line.text):
            raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})

        raw_end = 0

        for mapping in sorted((m for m in line.maps if not m.inserted), key=lambda m: (m.raw_start, m.raw_end)):
            if mapping.raw_start < raw_end:
                raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "LINE"})

            raw_end = mapping.raw_end

    if not lines:
        return TextRun("", (), ())

    if (
        len({line.fragment.page for line in lines}) != 1
        or len({line.rotation for line in lines}) != 1 or lines[0].rotation is None
    ):
        raise StructureError("INVALID_INPUT", {"path": "lines", "reason": "DIRECTION"})

    positioned = []

    for line in lines:
        left, top, right, bottom = line.bbox
        u0, v0 = {
            0: (left, top), 90: (-bottom, left),
            180: (-right, -bottom), 270: (top, -right),
        }[line.rotation]
        positioned.append(((v0, u0, line.id), line))

    text = ""
    fragments = []
    maps = []

    for _, line in sorted(positioned, key=lambda item: item[0]):
        if text and line.text and not text[-1].isspace() and not line.text[0].isspace():
            maps.append(TextMap(field, len(text), len(text) + 1, None, None, None, True))
            text += " "

        offset = len(text)
        fragment_index = len(fragments)
        fragments.append(replace(line.fragment, role=role))

        for mapping in sorted(line.maps, key=lambda item: (item.start, item.end)):
            maps.append(replace(
                mapping, field=field, start=mapping.start + offset, end=mapping.end + offset,
                fragment=None if mapping.inserted else fragment_index,
            ))

        text += line.text

    return TextRun(text, tuple(fragments), tuple(maps))


def has_wide_space(chars: tuple[Char, ...]) -> bool:
    """가로로 정렬한 실제 공백이 한 단의 경계보다 넓게 이어지는지 확인한다."""

    if not chars:
        return False

    threshold = max(18, 2 * median(char.size for char in chars))
    start = None

    for char in sorted(chars, key=lambda item: (item.bbox[0], item.bbox[1], item.id)):
        if not char.text.isspace():
            start = None
        elif start is None:
            start = char.bbox[0]

        if start is not None and char.bbox[2] - start > threshold + 1e-9:
            return True

    return False


def inline_neighbors(token: Line, lines: tuple[Line, ...]) -> tuple[Line, ...]:
    """같은 행에서 고정폭 식별자의 양쪽 공백 경계를 제공하는 줄을 찾는다."""

    if not token.chars or token.rotation != 0 or token.caption or not re.fullmatch(r"[a-zA-Z_]\w*", token.text) or not all(
        re.search(r"courier|mono|consolas", char.font, re.IGNORECASE) for char in token.chars
    ):
        return ()

    eps = 1e-9
    x0, y0, x1, y1 = token.bbox
    neighbors = [line for line in lines if line is not token and line.text.strip()
                 and min(y1, line.bbox[3]) - max(y0, line.bbox[1]) >= .6 * min(y1 - y0, line.bbox[3] - line.bbox[1]) - eps]

    # 앞뒤 문구가 이미 한 줄이면 다른 식별자가 같은 줄에 끼어들지 않는지 양방향으로 확인한다.
    if len(neighbors) == 1:
        host = neighbors[0]

        if host.rotation != 0 or host.caption or any(
            line is not token and line is not host and line.text.strip()
            and min(host.bbox[3], line.bbox[3]) - max(host.bbox[1], line.bbox[1])
            >= .6 * min(host.bbox[3] - host.bbox[1], line.bbox[3] - line.bbox[1]) - eps for line in lines
        ):
            return ()

        limit = .25 * min(host.size, token.size) + eps
        gaps = [i for i, (left, right) in enumerate(zip(host.chars, host.chars[1:]))
                if left.text.isspace() and right.text.isspace() and left.font == right.font != token.chars[0].font
                and -.1 - eps <= x0 - left.bbox[2] <= limit and -.1 - eps <= right.bbox[0] - x1 <= limit]

        if (len(gaps) == 1 and any(c.text.strip() for c in host.chars[:gaps[0]])
                and any(c.text.strip() for c in host.chars[gaps[0] + 2:])):
            return () if has_wide_space(host.chars + token.chars) else (host,)

        return ()

    before = [line for line in neighbors if -.1 - eps <= x0 - line.bbox[2] <= .25 * min(line.size, token.size) + eps]
    after = [line for line in neighbors if -.1 - eps <= line.bbox[0] - x1 <= .25 * min(line.size, token.size) + eps]

    if len(before) != 1 or len(after) != 1:
        return ()

    prefix, suffix = before[0], after[0]

    if (prefix is not suffix and prefix.chars and suffix.chars
            and prefix.rotation == suffix.rotation == 0 and not prefix.caption and not suffix.caption
            and abs(prefix.bbox[1] - suffix.bbox[1]) <= .5 + eps
            and prefix.chars[-1].text.isspace() and suffix.chars[0].text.isspace()
            and prefix.chars[-1].font == suffix.chars[0].font != token.chars[0].font
            and not any(line is not prefix and line is not suffix
                        and line.bbox[0] <= suffix.bbox[2] + .25 * min(line.size, suffix.size) + eps
                        and prefix.bbox[0] <= line.bbox[2] + .25 * min(line.size, prefix.size) + eps for line in neighbors)):
        return () if has_wide_space(prefix.chars + token.chars + suffix.chars) else (prefix, suffix)

    return ()
