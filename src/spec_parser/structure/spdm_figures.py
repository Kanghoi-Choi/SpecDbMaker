"""SPDM 도해의 시각적 연결과 실제 표제를 표 후보와 구분한다."""

from __future__ import annotations

import re
from dataclasses import dataclass

from spec_parser.types import Box, Edge, LayoutPage, Line, TableCandidate


@dataclass(frozen=True, slots=True)
class Diagram:
    """표나 본문으로 나누지 않고 한 그림에 보존할 원문 근거."""

    box: Box
    title: Line
    lines: tuple[Line, ...]
    edges: tuple[Edge, ...]
    tables: tuple[TableCandidate, ...]


def _rectangles(edges: tuple[Edge, ...]) -> tuple[Box, ...]:
    """같은 끝점을 공유하는 수평·수직 네 변을 찾는다."""

    rows = {(a, b, c) for e in edges if e.orientation == "h" for a, b, c, d in (e.bbox,)
            if b == d and a < c}
    sides = {}

    for edge in edges:
        a, b, c, d = edge.bbox

        if edge.orientation == "v" and a == c and b < d:
            sides.setdefault((b, d), set()).add(a)

    frames = [(x, y, z, w) for (y, w), columns in sides.items() for x in columns for z in columns
              if x < z and (x, y, z) in rows and (x, w, z) in rows]

    return tuple(sorted(frames, key=lambda b: (b[1], b[0], b[3], b[2])))


def _chain_arrows(chain: tuple[Box, ...], edges: tuple[Edge, ...]) -> bool:
    """한 열에서 제목 아래의 구분선과 각 인증서 상자 사이의 아래쪽 화살표를 확인한다."""

    x, y, z, w = chain[0]
    middle = (x + z) / 2

    if not any(e.orientation == "h" and w < b == d < chain[1][1] and x - 6 < a < x and z < c < z + 6
               for e in edges for a, b, c, d in (e.bbox,)):
        return False

    for above, below in zip(chain[1:], chain[2:]):
        start, end = above[3], below[1]
        stems = [(a, d) for e in edges if e.orientation == "v" for a, b, c, d in (e.bbox,)
                 if a == c and abs(a - middle) < .05 and abs(b - start) < 3 and b < d < end]

        if len(stems) != 1:
            return False

        axis, tip = stems[0]
        caps = [(a, b, c) for e in edges if e.orientation == "h" for a, b, c, d in (e.bbox,)
                if b == d and abs(b - tip) < .05 and 6 < c - a < 8 and abs((a + c) / 2 - axis) < .05]

        if len(caps) != 1:
            return False

        left, base, right = caps[0]
        bends = [(a, c, d) for e in edges if e.orientation == "other" for a, b, c, d in (e.bbox,)
                 if abs(b - base) < .05 and abs(end - d) < 1 and 7 < d - b < 12 and left - .05 < a < c < right + .05]

        if (len(bends) != 2 or abs(bends[0][2] - bends[1][2]) > .05
                or any(abs(a - p) > .05 or abs(c - q) > .05
                       for (a, c, _), (p, q) in zip(sorted(bends), ((left, axis), (axis, right))))):
            return False

    return True


def _certificate_models(diagram: Diagram) -> bool:
    """세 인증서 모델의 상자와 내부 낱말, 각 모형의 화살표 연결을 대조한다."""

    if diagram.tables or len(diagram.edges) != 127 or len(diagram.lines) != 31:
        return False

    boxes = [box for box in _rectangles(diagram.edges) if box != diagram.box]
    heads = sorted(boxes[:3])
    endings = (("Device Certificate",),
               ("Device Certificate CA", "Alias Intermediate CA", "...", "Alias Certificate"),
               ("Generic Leaf Certificate",))

    if (len(boxes) != 18 or any(a[2] >= b[0] for a, b in zip(heads, heads[1:]))
            or max(b[1] for b in heads) - min(b[1] for b in heads) > 1):
        return False

    used = set()

    for head, model, tail in zip(heads, ("DeviceCert", "AliasCert", "GenericCert"), endings):
        chain = tuple(b for b in boxes if abs((b[0] + b[2] - head[0] - head[2]) / 2) < .05)
        names = (model + " Model", "Root CA", "Intermediate CA", "...") + tail

        if (len(chain) != len(names) or chain[0] != head or any(a[3] >= b[1] for a, b in zip(chain, chain[1:]))
                or not _chain_arrows(chain, diagram.edges)):
            return False

        for box, name in zip(chain, names):
            x, y, z, w = box
            rows = sorted((line for line in diagram.lines for a, b, c, d in (line.bbox,)
                           if x < a < c < z and y < (b + d) / 2 < w), key=lambda line: line.bbox[1])

            if (" ".join(line.fragment.raw_text.strip() for line in rows) != name
                    or any(line.id in used or line.bold != (box == head) for line in rows)):
                return False

            used.update(line.id for line in rows)

    return len(used) == len(diagram.lines)


def _exchange_position(page: LayoutPage, owner: LayoutPage, box: Box, title: Line, number: int) -> bool:
    """상호 인증 도해 위의 표제와 쪽 끝에 남은 최적화 예제의 표제를 여백 번호로 구분한다."""
    x, y, z, w = box
    a, b, c, d = title.bbox
    size = title.size
    optimized = title.text == "Optimized mutual authentication key exchange example"

    if (abs(a - x) >= size or c >= z or abs((x + z - page.width) / 2) > 1
            or not .6 * page.height < w - y < .7 * page.height):
        return False

    if owner is page:
        return (not optimized and 0 < y - d < size and any(
            m.raw_text == str(number + 1) and m.bbox[2] < x and abs(m.bbox[1] - y) < size
            for m in page.margin_numbers
        ) and not any(r.text.strip() and d <= r.bbox[1] < y for r in page.lines)
            and not any(e.bbox[1] < y and e.bbox[3] > d for e in (*page.edges, *page.table_candidates, *page.image_boxes)))

    if (not optimized or owner.number + 1 != page.number or b < .75 * owner.height or y > .15 * page.height
            or any(r.text.strip() and r.bbox[1] >= d for r in owner.lines)
            or any(e.bbox[3] > d and e.bbox[1] < .9 * owner.height
                   for e in (*owner.edges, *owner.table_candidates, *owner.image_boxes))
            or any(r.text.strip() and r.bbox[1] < y for r in page.lines)
            or any(e.bbox[1] < y for e in (*page.edges, *page.table_candidates, *page.image_boxes))):
        return False

    tail = [m for m in owner.margin_numbers if m.bbox[1] >= d]
    head = page.margin_numbers[0]

    if not tail:
        return head.raw_text == str(number + 1) and abs(head.bbox[1] - y) < size

    # 도해의 빈 줄 번호까지 앞쪽에 인쇄된 경우에는 다음 표제의 번호와 첫 글자도 맞아야 한다.
    return (len(tail) == 1 and tail[0].raw_text == str(number + 1) and 0 < tail[0].bbox[1] - d < 2 * size
            and head.raw_text == str(number + 2) and 0 < head.bbox[1] - w < 2 * size
            and any(r.caption and r.bold and r.text == "GET_ENCAPSULATED_REQUEST request message format"
                    and abs(r.bbox[1] - head.bbox[1]) < 1 for r in page.lines)
            and any(r.text == "Responder" and r.chars[0].id == f"p{page.number}:c0" for r in page.lines))


def _exchange_lanes(diagram: Diagram) -> tuple[float, ...]:
    """참여자 상자 두 개의 세로선이 인증 구간의 안쪽 열 경계를 통과하는지 확인한다."""
    tables = sorted(diagram.tables, key=lambda t: (t.bbox[1], t.bbox[0]))

    if len(tables) != 3 or any(len(t.cells) != 3 or None in t.cells for t in tables):
        return ()

    axes = []
    frames = _rectangles(diagram.edges)

    for i, table in enumerate(tables):
        x, y, z, w = table.bbox
        cells = sorted(table.cells)

        if (any(c[1::2] != (y, w) for c in cells) or cells[0][0] != x or cells[-1][2] != z
                or any(a[2] != b[0] for a, b in zip(cells, cells[1:]))):
            return ()

        if i == 2:
            if (abs(cells[1][0] - axes[0]) > 2 or abs(cells[1][2] - axes[1]) > 2
                    or not tables[1].bbox[3] < y < w < diagram.box[3]):
                return ()

            continue

        lines = [r for r in diagram.lines if x < r.bbox[0] < r.bbox[2] < z and y < r.bbox[1] < r.bbox[3] < w]
        stems = [a for e in diagram.edges for a, b, c, d in (e.bbox,) if e.orientation == "v"
                 and a == c and cells[1][0] < a < cells[1][2] and abs(b - w) < 1 and d > tables[2].bbox[3]]

        # 검출된 오른끝은 인접한 획에 끌릴 수 있어 실제 닫힌 상자의 중심을 대조한다.
        boxes = [(a, c) for a, b, c, d in frames if abs(a - x) < 1 and abs(c - z) < 2.5
                 and abs(b - y) < 1 and abs(d - w) < 1 and 3 < (c - a) / (d - b) < 3.5]

        if (len(stems) != 1 or len(boxes) != 1 or len(lines) != 1
                or lines[0].fragment.raw_text != ("Requester", "Responder")[i]
                or abs(sum(boxes[0]) / 2 - stems[0]) > .05):
            return ()

        axes.append(stems[0])

    width = diagram.box[2] - diagram.box[0]

    return tuple(axes) if .5 * width < axes[1] - axes[0] < .55 * width else ()


def _exchange_flow(diagram: Diagram) -> bool:
    """상호 인증의 일반·최적화 그림에서 메시지 순서, 가로 경로와 양쪽 주석을 확인한다."""
    axes = _exchange_lanes(diagram)

    if not axes:
        return False

    left, right = axes
    optimized = "Optimized" in diagram.title.text
    session = "session-based" in diagram.title.text
    middle = ("KEY_EXCHANGE_RSP+GET_DIGEST",) if optimized else (
        "KEY_EXCHANGE_RSP()", "GET_ENCAPSULATED_REQUEST()", "ENCAPSULATED_REQUEST(GET_DIGEST)")
    expected = ("GET_VERSION", "VERSION", "GET_CAPABILITIES", "CAPABILITIES", "NEGOTIATE_ALGORITHMS", "ALGORITHMS",
                "GET_DIGESTS", "DIGESTS", "GET_CERTIFICATE", "CERTIFICATE", "KEY_EXCHANGE", *middle,
                "DELIVER_ENCAPSULATED_RESPONSE(DIGEST)", "ENCAPSULATED_RESPONSE_ACK(GET_CERTIFICATE)",
                "DELIVER_ENCAPSULATED_RESPONSE(CERTIFICATE)", "ENCAPSULATED_RESPONSE_ACK()", "FINISH", "FINISH_RSP")
    ordered = sorted(diagram.lines, key=lambda r: r.bbox[1])
    rows = [r for r in ordered if left < r.bbox[0] < r.bbox[2] < right]
    first = tuple(r.fragment.raw_text for r in ordered if r.bbox[0] < left and r.text != "Requester")
    last = tuple(r.fragment.raw_text for r in ordered if r.bbox[0] > right)

    if (first != (("Session-Based", "MUTUAL AUTH") if session else ("MUTUAL AUTH",))
            or last != (("Optimized",) if optimized else ()) + ("Encapsulated", "Request", "Flow")
            or tuple("".join(r.fragment.raw_text.split()) for r in rows) != expected
            or len(ordered) != len(rows) + len(first) + len(last) + 2 or len(diagram.edges) != (286 if optimized else 312)):
        return False

    for row in rows:
        x, y, z, w = row.bbox
        paths = [e for e in diagram.edges for a, b, c, d in (e.bbox,) if e.orientation in ("h", "v")
                 and y < b <= d < w and a < x < z < c and abs(a - left) < 15 and abs(c - right) < 15]

        if len(paths) != 1:
            return False

    return True


def _key_schedule(diagram: Diagram) -> bool:
    """키 일정 그림의 독립 상자 여덟 개와 바깥쪽 이름을 구분하고 아래 동명 표를 제외한다."""
    width = diagram.box[2] - diagram.box[0]
    frames = [b for b in _rectangles(diagram.edges) if .2 * width < b[2] - b[0] < .35 * width
              and .03 * width < b[3] - b[1] < .05 * width]
    chars = sorted((c for line in diagram.lines for c in line.chars), key=lambda c: (len(c.id), c.id))

    if (diagram.tables or len(frames) != 8 or len(diagram.edges) != 177
            or any(b[3] >= c[1] for b, c in zip(frames, frames[1:]))
            or any(c.font not in ("Calibri", "Calibri-Bold") or c.rotation != 0 for c in chars)
            or sum(e.orientation == "other" for e in diagram.edges) != 77):
        return False

    inside = set()

    for index, (x, y, z, w) in enumerate(frames):
        group = [c for c in chars if x < c.bbox[0] < c.bbox[2] < z and y < c.bbox[1] < c.bbox[3] < w]
        text = "".join(c.text for c in group)
        prefix = "HKDF-Extract" if index in (0, 4) else "HKDF-Expand"

        if (not text.startswith(prefix + " ( ") or not text.endswith(" )")
                or any(c.font != "Calibri" or abs(c.bbox[1] - group[0].bbox[1]) > .01 for c in group)
                or any(a.bbox[0] >= b.bbox[0] for a, b in zip(group, group[1:]))):
            return False

        inside.update(c.id for c in group)

    labels = "".join("".join(c.text for c in chars if c.id not in inside).split())

    return (labels == "Handshake-SecretRequestDirectionHandshakeSecretResponseDirectionHandshakeSecret"
            "DHESecretorPre-sharedKeyorKEMKorKEMK’Master-SecretRequestDirectionDataSecret"
            "ResponseDirectionDataSecretSalt_1ExportMasterSecret")


def _caption_position(page: LayoutPage, previous: LayoutPage | None, box: Box, title: Line) -> bool:
    """같은 쪽 위아래 또는 바로 앞 쪽 마지막 표제와 여백 번호를 맞춘다."""

    x, y, z, w = box
    a, b, c, d = title.bbox
    owner = page if title.fragment.page == page.number else previous
    coded = (owner is previous and title.text.endswith(" — RESPOND_IF_READY flow leading to completion")
             and title.fragment.raw_text == title.text.replace(" RESPOND_IF_READY ", "RESPOND_IF_READY"))

    if (not owner or owner.failed or title.fragment.page != owner.number or not title.caption or not title.bold or title.rotation != 0
            or not title.chars or not 8 <= title.size <= 11 or title.fragment.rotation != 0
            or title.fragment.bbox != title.bbox or not coded and title.text != title.fragment.raw_text
            or title.fragment.char_ids != tuple(c.id for c in title.chars)
            or title.fragment.raw_text != "".join(c.text for c in title.chars) or any(c.rotation != 0 for c in title.chars)
            or any(line.id != title.id and line.text.strip() and line.bbox[1] < d and b < line.bbox[3]
                   for line in owner.lines)
            or any(q.bbox[1] < d and b < q.bbox[3] for q in (*owner.image_boxes, *owner.table_candidates))):
        return False

    numbers = [f for f in owner.margin_numbers if f.bbox[1] < d and b < f.bbox[3]]

    if len(numbers) != 1 or not re.fullmatch(r"[1-9][0-9]{0,5}", numbers[0].raw_text):
        return False

    if title.text.endswith(("authentication key exchange example", "session-based mutual authentication example")):
        return _exchange_position(page, owner, box, title, int(numbers[0].raw_text))

    if owner is page:
        return (0 < b - w <= 1.5 * title.size and x < a < c < z and abs((a + c - x - z) / 2) < 2
                and not any(line.text.strip() and line.bbox[1] < b and w < line.bbox[3] for line in page.lines)
                and not any(e.bbox[1] < b and w < e.bbox[3]
                            for e in (*page.edges, *page.image_boxes, *page.table_candidates)))

    tail = tuple(e for e in owner.edges if e.bbox[3] > b - (1 if coded else 0))

    if coded:
        # 코드 배경의 여덟 획은 조합 단계에서 자폭과 실제 네 모서리를 다시 대조한다.
        marks = [e for e in tail if a < e.bbox[0] <= e.bbox[2] < c and b - 1 < e.bbox[1] <= e.bbox[3] < d + 2]

        if len(marks) != 8 or sum(e.orientation == "other" for e in marks) != 4:
            return False

        tail = tuple(e for e in tail if e not in marks)

    if tail and (len(tail) != 4 or not any(top > .9 * owner.height and end - top < 1 and right - left > .7 * owner.width
                                           for left, top, right, end in _rectangles(tail))):
        return False

    allowed = title.text.endswith((" — Event flow diagram", " — KEY_UPDATE protocol example flow",
                                   " — KEY_UPDATE protocol change all keys example flow"))
    overflow = (b > .2 * owner.height and allowed and bool(tail)
                and w - y > min(e.bbox[1] for e in tail) - d > 0)

    return (owner.number + 1 == page.number and (b > owner.height / 3 or overflow) and abs(a - x) < 1 and c < z
            and max(owner.margin_numbers, key=lambda f: f.bbox[1]) == numbers[0]
            and not any(line.bbox[1] >= d and line.text.strip() for line in owner.lines)
            and not any(line.text.strip() and line.bbox[1] < y for line in page.lines)
            and not any(q.bbox[3] > d for q in (*owner.image_boxes, *owner.table_candidates))
            and not any(q.bbox[1] < y for q in (*page.edges, *page.image_boxes, *page.table_candidates))
            and bool(page.margin_numbers) and abs(page.margin_numbers[0].bbox[1] - y) < title.size
            and page.margin_numbers[0].raw_text == str(int(numbers[0].raw_text) + 1))


def _panel(page: LayoutPage, box: Box, title: Line) -> Diagram | None:
    """원문 외곽을 가로지르는 요소가 없을 때만 내부의 문자와 선·표 후보를 모은다."""

    x, y, z, w = box

    if any(x < c and a < z and y < d and b < w for item in page.image_boxes for a, b, c, d in (item.bbox,)):
        return None

    lines = tuple(line for line in page.lines if line.bbox[1] < w and y < line.bbox[3])
    edges = tuple(e for e in page.edges if e.bbox[1] <= w and y <= e.bbox[3])
    tables = tuple(q for q in page.table_candidates if q.bbox[1] < w and y < q.bbox[3])

    if any(a < x or c > z or b < y or d > w for part in (*lines, *edges, *tables) for a, b, c, d in (part.bbox,)):
        return None

    update = title.text.endswith((" — KEY_UPDATE protocol example flow",
                                  " — KEY_UPDATE protocol change all keys example flow"))
    rotations = (0, 270, None) if update or title.text.endswith(" — Event flow diagram") else (0,)

    if (not lines or any(line.rotation not in rotations or not line.chars
                         or line.fragment.raw_text != "".join(c.text for c in line.chars) for line in lines)
            or any(c.rotation != line.rotation for line in lines for c in line.chars)):
        return None

    paired = title.text.endswith((" — Responder authentication: Runtime challenge-response flow",
                                  " — Measurement retrieval flow", " — Mutual authentication basic flow"))

    if update or paired:
        ids = [c.id for line in lines for c in line.chars]
        numbers = [m for m in page.margin_numbers if m.bbox[1] < w and y < m.bbox[3]]

        if len(numbers) != 1 or numbers[0] != page.margin_numbers[0]:
            return None

        head = numbers[0]
        start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,9}})", head.char_ids[0]) if head.char_ids else None

        if (not start or head.page != page.number or head.rotation != 0 or head.bbox[2] >= x
                or not re.fullmatch(r"[1-9][0-9]{0,5}", head.raw_text)
                or head.char_ids != tuple(f"p{page.number}:c{int(start[1]) + i}" for i in range(len(head.raw_text)))
                or len(set(ids)) != len(ids) or not set(ids).isdisjoint(head.char_ids)
                or any(not re.fullmatch(rf"p{page.number}:c(?:0|[1-9][0-9]*)", key) for key in ids)
                or any(line.fragment.page != page.number or line.fragment.rotation != line.rotation
                       or line.fragment.bbox != line.bbox or line.fragment.char_ids != tuple(c.id for c in line.chars)
                       for line in lines)):
            return None

    for table in tables:
        if update and _update_inset(table):
            continue

        left, top, right, bottom = table.bbox
        cells = sorted(cell for cell in table.cells if cell is not None)

        if not cells or len(cells) != len(table.cells):
            return None

        for i, (a, b, c, d) in enumerate(cells):
            if not (left <= a < c <= right and top <= b < d <= bottom):
                return None

            for j in range(i + 1, len(cells)):
                start, high, _, low = cells[j]

                if start >= c:
                    break

                if high < d and b < low:
                    return None

    return Diagram(box, title, lines, edges, tables)


def _log_indices(table: TableCandidate, lines: tuple[Line, ...], heading: str, count: int) -> tuple[Box, ...]:
    """첫 열의 인쇄된 머리글과 연속 번호를 확인하고 번호별 영역을 돌려준다."""

    if any(cell is None for cell in table.cells):
        return ()

    column = sorted(cell for cell in table.cells if cell is not None and cell[0] == table.bbox[0])

    if (len(column) != count + 1 or any(x >= z or y >= w or z != column[0][2] for x, y, z, w in column)
            or any(p[3] != q[1] for p, q in zip(column, column[1:])) or column[-1][3] != table.bbox[3]):
        return ()

    for index, (x, y, z, w) in enumerate(column):
        chars = [c for line in lines for c in line.chars for a, b, r, d in (c.bbox,)
                 if x < (a + r) / 2 < z and y < (b + d) / 2 < w]
        chars.sort(key=lambda c: (c.bbox[1], c.bbox[0]))

        if "".join(c.text for c in chars) != (str(index) if index else heading):
            return ()

    return tuple(column[1:])


def _measurement_log(diagram: Diagram) -> bool:
    """측정 응답과 로그를 한 그림으로 잇는 두 격자와 일곱 개의 연결선을 확인한다."""

    if len(diagram.tables) != 2 or len(diagram.lines) != 66 or len(diagram.edges) != 371:
        return False

    left, right = sorted(diagram.tables, key=lambda q: q.bbox[0])
    gap = right.bbox[0] - left.bbox[2]

    if (len(left.cells) != 9 or len(right.cells) != 74 or not 25 < gap < 32
            or not right.bbox[1] < left.bbox[1] < left.bbox[3] < right.bbox[3]):
        return False

    for table, label in ((left, "SPDM MEASUREMENTS response"), (right, "DMTF Measurement Extension Log MELEntriesField")):
        x, y, z, w = table.bbox
        titles = sorted((line for line in diagram.lines for a, b, c, d in (line.bbox,)
                         if abs(a - x) < 2 and c < z and d < y), key=lambda line: line.bbox[1])

        if (not titles or not all(line.bold for line in titles) or y - titles[-1].bbox[3] > 5
                or " ".join(line.fragment.raw_text.strip() for line in titles) != label):
            return False

    responses = _log_indices(left, diagram.lines, "Index", 2)
    entries = _log_indices(right, diagram.lines, "MELIndex", 11)
    strokes = [e.bbox for e in diagram.edges for a, b, c, d in (e.bbox,) if a != c and b != d]

    if not responses or not entries or len(strokes) != 7:
        return False

    pairs = ((1, 2), (1, 3), (1, 9), (2, 5), (2, 6), (2, 7), (2, 11))

    for i, j in pairs:
        _, y, _, w = responses[i - 1]
        _, top, _, bottom = entries[j - 1]
        connected = [s for s in strokes for a, b, c, d in (s,)
                     if abs(a - left.bbox[2]) < .6 and abs(c - right.bbox[0]) < .6
                     and ((y < b < w and top < d < bottom) or (y < d < w and top < b < bottom))]

        if len(connected) != 1:
            return False

        strokes.remove(connected[0])

    return True


def _inset_arrow(above: Box, below: Box, edges: tuple[Edge, ...]) -> bool:
    """큰 상자의 밑변에서 다음 작은 상자의 윗변으로 내려오는 화살표 하나를 확인한다."""

    x, y, z, w = above
    left, top, right, bottom = below
    stems = [(a, d) for e in edges if e.orientation == "v" for a, b, c, d in (e.bbox,)
             if x < a < z and abs(a - c) < .1 and left < a < right and abs(b - w) < .05
             and 6 < d - b < 8 and 3.7 < top - d < 4.2]

    if len(stems) != 1:
        return False

    axis, end = stems[0]
    caps = [(a, c) for e in edges if e.orientation in {"h", "other"} for a, b, c, d in (e.bbox,)
            if abs(end - b) < .1 and abs(end - d) < .1 and 3.7 < c - a < 4.2
            and abs((a + c) / 2 - axis) < .1 and left < a < c < right]

    if len(caps) != 1:
        return False

    start, finish = caps[0]
    bends = sorted((a, c) for e in edges if e.orientation == "other" for a, b, c, d in (e.bbox,)
                   if abs(end - b) < .1 and abs(d - top) < .05 and left < a < c < right)

    return len(bends) == 2 and all(abs(a - p) < .1 and abs(c - q) < .1
                                    for (a, c), (p, q) in zip(bends, ((start, axis), (axis, finish))))


def _inset_grid(step: Box, target: Box, tables: tuple[TableCandidate, ...]) -> bool:
    """가로 세 칸 중 가운데가 화살표를 받은 내부 상자에 맞는지 확인한다."""

    x, y, z, w = step
    matches = [q for q in tables for u, v, r, s in (q.bbox,)
               if abs(v - y) < 2 and abs(s - w) < 2.25 and abs(u - x) < 3 and abs(r - z) < 3]

    if len(matches) != 1:
        return False

    grid = matches[0]
    cells = sorted(c for c in grid.cells if c is not None)
    left, top, right, bottom = grid.bbox
    a, b, c, d = target

    return (len(grid.cells) == len(cells) == 3 and cells[0][0] == left and cells[-1][2] == right
            and all(u < r and v == top and s == bottom for u, v, r, s in cells)
            and cells[0][2] == cells[1][0] and cells[1][2] == cells[2][0] and top < b < d < bottom
            and abs(cells[1][0] - a) < 2.25 and abs(cells[1][2] - c) < 2.25)


def _inset_sequence(
    boxes: tuple[Box, ...], lines: tuple[Line, ...], tables: tuple[TableCandidate, ...],
    edges: tuple[Edge, ...], count: int,
) -> bool:
    """한 열에서 큰 상자들과 내부의 작은 상자, 아래의 비교 줄과 주석을 구분한다."""

    steps = [box for box in boxes if 175 < box[2] - box[0] < 195 and 15 < box[3] - box[1] < 18]
    targets = [box for box in boxes if 20 < box[2] - box[0] < 26 and 10 < box[3] - box[1] < 12]
    results = [box for box in boxes if 38 < box[2] - box[0] < 42 and 10 < box[3] - box[1] < 12]

    if (len(steps) != count or len(targets) != count or len(results) != 1 or len(boxes) != count * 2 + 1
            or len(tables) != count - 1 or len(lines) != count + 3):
        return False

    for i, (step, target, line) in enumerate(zip(steps, targets, lines)):
        x, y, z, w = step
        a, b, c, d = line.bbox

        if (not x < a < c < z or not y < b < d < w or "MEL index " not in line.fragment.raw_text
                or not _inset_arrow(step, target, edges)):
            return False

        if i == 0:
            continue

        left, top, right, bottom = targets[i - 1]

        if not (x < left < right < z and y < top < bottom < w and steps[i - 1][3] < y):
            return False

        if not _inset_grid(step, targets[i - 1], tables):
            return False

    compare, first, second = lines[-3:]
    a, b, c, d = compare.bbox
    left, top, right, bottom = targets[-1]
    x, y, z, w = results[0]

    return (compare.fragment.raw_text.startswith("compare") and a < left < right < x < c < z
            and top < b < d < bottom and y < b < d < w and first.fragment.raw_text.startswith("If ")
            and bottom < first.bbox[1] < second.bbox[1] and abs(a - first.bbox[0]) < 1
            and abs(a - second.bbox[0]) < 1)


def _log_example(diagram: Diagram) -> bool:
    """로그 예시의 두 열에서 상자와 화살표, 주석이 모두 제자리에 있는지 확인한다."""

    if (len(diagram.edges) != 96 or len(diagram.lines) != 13 or len(diagram.tables) != 5
            or any(len(q.cells) != 3 or None in q.cells for q in diagram.tables)):
        return False

    middle = (diagram.box[0] + diagram.box[2]) / 2
    boxes = [box for box in _rectangles(diagram.edges) if box != diagram.box]

    for left, count in ((True, 3), (False, 4)):
        column = tuple(b for b in boxes if ((b[0] + b[2]) / 2 < middle) == left)
        lines = tuple(sorted((line for line in diagram.lines for x, _, z, _ in (line.bbox,)
                              if ((x + z) / 2 < middle) == left),
                             key=lambda line: line.bbox[1]))
        tables = tuple(q for q in diagram.tables if ((q.bbox[0] + q.bbox[2]) / 2 < middle) == left)

        if not _inset_sequence(column, lines, tables, diagram.edges, count):
            return False

    return True


def _event_marks(lines: tuple[Line, ...], banner: Box, column: Box, messages: tuple[Line, ...]) -> bool:
    """기울어진 한 글자씩의 띠와 세로 말줄임표 세 곳의 위치와 순서를 확인한다."""

    letters = sorted((line for line in lines if line.rotation is None), key=lambda line: line.bbox[0])
    ellipses = sorted((line for line in lines if line.rotation == 270), key=lambda line: line.bbox[1])
    x, y, z, w = banner

    if (len(letters) != 24 or len(ellipses) != 3
            or any(len(line.chars) != 1 for line in letters + ellipses)
            or "".join(line.fragment.raw_text for line in letters) != "Session-Secrets-Exchange"
            or any(not (x < a < c < z and y < b < d < w) for line in letters for a, b, c, d in (line.bbox,))):
        return False

    for first, second in zip(letters, letters[1:]):
        if (abs(first.bbox[2] - second.bbox[0]) > .1 or abs(first.bbox[1] - second.bbox[1]) > .1
                or (len(first.chars[0].id), first.chars[0].id) >= (len(second.chars[0].id), second.chars[0].id)):
            return False

    x, _, z, bottom = column
    stops = (messages[4].bbox[1], messages[6].bbox[1], bottom)

    for mark, previous, end in zip(ellipses, messages[3::2], stops):
        a, b, c, d = mark.bbox

        if (mark.fragment.raw_text != "…" or not x < a < c < z or not previous.bbox[3] < b < d < end
                or abs((a + c - x - z) / 2) > 10):
            return False

    return True


def _event_arrows(column: Box, edges: tuple[Edge, ...], messages: tuple[Line, ...]) -> bool:
    """두 세로선과 여덟 메시지의 화살촉이 각각 지정된 쪽에서 만나는지 확인한다."""

    x, y, z, w = column
    span = z - x
    guides = sorted(a for e in edges if e.orientation == "v" for a, b, c, d in (e.bbox,)
                    if x < a <= c < z and b < y and .9 * (w - y) < d - b and d < w and c - a < 4)

    if (len(guides) != 2 or not 6 < guides[0] - x < 14 or not 6 < z - guides[1] < 14):
        return False

    points = set()
    slants = {e.bbox for e in edges if e.orientation == "other" for a, b, c, d in (e.bbox,)
              if x < a < c < z and y < b < d < w and .03 * span < c - a < .08 * span
              and .2 * (c - a) < d - b < .5 * (c - a)}

    for a, b, c, d in slants:
        if any(p == a and q == c and top == d for p, top, q, bottom in slants):
            points.add(((a + c) / 2, d))

    if len(points) != len(messages):
        return False

    for line, side, (mid, tip) in zip(messages, (1, 0, 1, 0, 0, 1, 0, 1), sorted(points, key=lambda p: p[1])):
        a, b, c, d = line.bbox

        if not (guides[0] < a < c < guides[1] and b < tip < d and abs(mid - guides[side]) < .05 * span):
            return False

    return True


def _event_notes(lines: tuple[Line, ...], column: Box, messages: tuple[Line, ...]) -> bool:
    """두 이벤트의 설명과 응답 번호가 원래 메시지 아래의 흐름 영역에 있는지 확인한다."""

    x, y, z, w = column
    notes = [line for line in lines if line not in messages and x < line.bbox[0] < line.bbox[2] < z
             and y < line.bbox[1] < line.bbox[3] < w]

    if len(notes) != 9 or any(line.caption for line in lines):
        return False

    for index, send, ack in ((0, messages[4], messages[5]), (1, messages[6], messages[7])):
        stop = messages[6].bbox[1] if index == 0 else w
        body = [line for line in notes if send.bbox[3] < line.bbox[1] and line.bbox[3] < ack.bbox[1]]
        replies = [line for line in notes if ack.bbox[3] < line.bbox[1] and line.bbox[3] < stop]
        expected = ["Event Group ID indicates DMTF", f"Event Instance ID == {index}", "Measurement Event Details"]

        if index == 1:
            expected.insert(1, ",")

        if ([line.fragment.raw_text for line in body] != expected
                or [line.fragment.raw_text for line in replies] != [f"Ack-ed Event Instance ID == {index}"]):
            return False

    return True


def _event_flow(diagram: Diagram) -> bool:
    """참여자 두 명, 이벤트 흐름의 메시지와 선, 세션 범례가 한 그림에 있는지 확인한다."""

    tables = sorted(diagram.tables, key=lambda q: q.bbox[1])

    if (len(diagram.lines) != 50 or len(diagram.edges) != 249 or len(tables) != 6
            or [len(q.cells) for q in tables] != [3, 2, 2, 2, 2, 2] or any(None in q.cells for q in tables)):
        return False

    origin, column, target = sorted(c for c in tables[0].cells if c is not None)
    x, y, z, w = column

    if not (origin[2] == x and target[0] == z and origin[3] == y == target[3] and w == tables[0].bbox[3]
            and origin[1] == target[1] == tables[0].bbox[1]
            and origin[0] == tables[0].bbox[0] and target[2] == tables[0].bbox[2] and tables[1].bbox[3] == y):
        return False

    for table in tables[1:]:
        upper, lower = sorted(c for c in table.cells if c is not None)
        left, top, right, bottom = table.bbox
        cut = upper[3]

        if not (upper == (left, top, right, cut) and lower == (left, cut, right, bottom)
                and abs(cut - (top + bottom) / 2) < 1 and x < left < right < z):
            return False

    horizontal = sorted((line for line in diagram.lines if line.rotation == 0), key=lambda line: line.bbox[1])

    for (left, top, right, bottom), name in ((origin, "Event Recipient"), (target, "Event Notifier")):
        tags = [line.fragment.raw_text.strip() for line in horizontal for a, b, c, d in (line.bbox,)
                if left < a < c < right and top < b < d < bottom]

        if " ".join(tags) != name:
            return False

    legend = [line.fragment.raw_text for line in horizontal if line.bbox[2] < x and line.bbox[1] > y]
    labels = ("GET_SUPPORTED_EVENTS", "SUPPORTED_EVENTS", "SUBSCRIBE_EVENTS", "SUBSCRIBE_EVENTS_ACK",
              "SEND_EVENT", "EVENT_ACK", "SEND_EVENT", "EVENT_ACK")
    messages = tuple(line for line in horizontal if line.fragment.raw_text in labels)

    if legend != ["Legend:", "Secure Session"] or tuple(line.fragment.raw_text for line in messages) != labels:
        return False

    for table, line in zip(tables[2:], messages[4:]):
        left, top, right, bottom = table.bbox
        a, b, c, d = line.bbox

        if not (left <= a < c <= right and top < b < d < bottom):
            return False

    return (_event_notes(tuple(horizontal), column, messages)
            and _event_marks(diagram.lines, tables[1].bbox, column, messages)
            and _event_arrows(column, diagram.edges, messages))


def _ready_lanes(tables: tuple[TableCandidate, ...], edges: tuple[Edge, ...]) -> tuple[float, ...]:
    """두 참여자와 번갈아 놓인 네 활동 구간의 경계·인쇄 상자·세로선을 맞춘다."""

    if (len(tables) != 6 or [len(t.cells) for t in tables] != [3, 3, 2, 2, 2, 2]
            or any(None in t.cells for t in tables)):
        return ()

    frames = _rectangles(edges)
    axes = []

    for i, table in enumerate(tables):
        x, y, z, w = table.bbox
        cells = sorted(table.cells)

        if (any(c[1::2] != (y, w) for c in cells) or cells[0][0] != x or cells[-1][2] != z
                or any(a[2] != b[0] for a, b in zip(cells, cells[1:]))
                or not any(max(abs(a - b) for a, b in zip(table.bbox, box)) < 1.5 for box in frames)):
            return ()

        if i < 2:
            stems = [a for e in edges for a, b, c, d in (e.bbox,) if e.orientation == "v" and a == c
                     and cells[1][0] < a < cells[1][2] and abs(b - w) < 1 and d > tables[-1].bbox[3]]

            if (len(stems) != 1 or not 60 < z - x < 66 or not 19 < w - y < 21
                    or not any(max(abs(a - b) for a, b in zip(cells[1], box)) < 1.5 for box in frames)):
                return ()

            axes.append(stems[0])
        elif (not 6 < z - x < 8 or abs(cells[0][2] - axes[i % 2]) > .05 or y <= tables[1].bbox[3]
              or i > 2 and y != tables[i - 1].bbox[3]):
            return ()

    return tuple(axes) if 190 < axes[1] - axes[0] < 205 else ()


def _ready_arrows(
    axes: tuple[float, ...], edges: tuple[Edge, ...], messages: tuple[Line, ...],
) -> bool:
    """네 메시지를 감싸는 상자와 전송 방향에 맞는 축·화살촉을 차례로 확인한다."""

    if len(axes) != 2 or len(messages) != 4:
        return False

    marks = [e.bbox for e in edges if e.orientation == "other"]
    paths = [e.bbox for e in edges if e.orientation == "v" and e.bbox[2] - e.bbox[0] > 180]
    frames = _rectangles(edges)

    if len(marks) != 12 or len(paths) != 4:
        return False

    for i, row in enumerate(messages):
        x, y, z, w = row.bbox
        source = axes[i % 2]
        target = axes[1 - i % 2]
        arrows = [(a, b, c, d) for a, b, c, d in paths if y < b < d < w]
        heads = [(a, b, c, d) for a, b, c, d in marks if y < b < d < w]
        boxes = [box for box in frames for a, b, c, d in (box,)
                 if abs(a - x) < .1 and abs(c - z) < 1 and b < y < w < d and d - b < 11]

        if (len(arrows) != 1 or len(heads) != 3 or len(boxes) != 1 or not axes[0] < x < z < axes[1]):
            return False

        a, b, c, d = arrows[0]
        near, far = (c, a) if i % 2 else (a, c)
        top, bottom = min(t[1] for t in heads), max(t[3] for t in heads)
        sides = sorted((p, q, r, s) for p, q, r, s in heads if 6 < r - p < 6.5)
        bases = [(p, q, r, s) for p, q, r, s in heads if r - p < .1]

        if (abs(source - near) > 4 or not 6 < abs(target - far) < 6.5 or not .45 < d - b < .55
                or len(sides) != 2 or len(bases) != 1 or not 6 < bottom - top < 6.5
                or any(abs(u - v) > .05 for u, v in zip(bases[0], (far, top, far, bottom)))):
            return False

        upper, lower = sorted(sides, key=lambda side: side[1])

        if abs(upper[1] - top) > .05 or abs(lower[3] - bottom) > .05 or abs(upper[3] - lower[1]) > .05:
            return False

        for p, q, r, s in sides:
            if (abs((p if i % 2 else r) - target) > .05 or abs((r if i % 2 else p) - far) > .05
                    or not 3 < s - q < 3.3 or not (abs(s - b) < .6 or abs(q - d) < .6)):
                return False

    return True


def _ready_flow(diagram: Diagram) -> bool:
    """응답 준비 흐름에서 참여자 이름과 네 차례 교환, 대기 시간 설명을 한 도해로 확인한다."""

    tables = tuple(sorted(diagram.tables, key=lambda t: (t.bbox[1], t.bbox[0])))
    lines = sorted(diagram.lines, key=lambda line: line.bbox[1])

    if (len(lines) != 20 or len(diagram.edges) != 70 or any(line.rotation != 0 for line in lines)
            or [line.fragment.raw_text for line in lines[:2]] != ["Requester", "Responder"]):
        return False

    axes = _ready_lanes(tables, diagram.edges)

    if not axes:
        return False

    for table, line in zip(tables[:2], lines[:2]):
        x, y, z, w = table.bbox
        a, b, c, d = line.bbox

        if not line.bold or not x < a < c < z or not y < b < d < w:
            return False

    messages = tuple(lines[i] for i in (3, 10, 15, 19))
    names = ("CHALLENGE(0x83)", "ERROR (ResponseNotReady, 0x7, 8, 4)",
             "RESPOND_IF_READY(0x83, 0x7)", "CHALLENGE_AUTH( )")

    if (tuple(row.fragment.raw_text for row in messages) != names
            or any(not row.bbox[1] < table.bbox[3] < row.bbox[3] for table, row in zip(tables[2:], messages))):
        return False

    left = tuple(lines[i] for i in (5, 9, 12, 14, 16))
    right = tuple(lines[i] for i in (2, 4, 6, 8, 11, 13, 17))
    waits = (lines[7], lines[18])
    before = ("RTT = 1", "Waits for more than", "WT = 2 ^ 8 μs but", "less than WTMax =", "((2 ^ 8) × 4) – μs")
    after = ("Sends response in less than CT", "μs to meet the crypto timeout", "requirement.",
             "ResponseNotReady with", "Token=0x7, RDTExponent = 8 and", "RDTM = 4", "Processing is complete")

    return (tuple(row.fragment.raw_text.strip() for row in left) == before
            and tuple(row.fragment.raw_text.strip() for row in right) == after
            and all(row.bbox[2] < axes[0] for row in left) and all(row.bbox[0] > axes[1] for row in right)
            and all(axes[0] < row.bbox[0] < row.bbox[2] < axes[1]
                    and row.fragment.raw_text == "Less than  CT μs" for row in waits)
            and _ready_arrows(axes, diagram.edges, messages))


def _flow_intro(owner: LayoutPage, title: Line, opening: str, counts: tuple[int, ...]) -> bool:
    """설명과 표제가 원문에서 연속되고 첫 구절이 같은 그림 이름으로 시작하는지 확인한다."""

    if len(owner.margin_numbers) < 2 or not counts:
        return False

    first, last = owner.margin_numbers[-2:]
    x, top = title.bbox[:2]

    if (not re.fullmatch(r"[1-9][0-9]{0,5}", first.raw_text) or last.raw_text != str(int(first.raw_text) + 1)
            or not first.bbox[2] < x or not last.bbox[2] < x or abs(last.bbox[1] - top) >= 1
            or sum(r.text == title.text for r in owner.lines) != 1
            or any(q.bbox[3] > first.bbox[1] and q.bbox[1] < top
                   for q in (*owner.table_candidates, *owner.image_boxes))):
        return False

    rows = sorted((r for r in owner.lines if r.text.strip() and first.bbox[1] - 1 < r.bbox[1] < top),
                  key=lambda r: r.bbox[1])

    if (not rows or len(rows) not in counts or abs(rows[0].bbox[1] - first.bbox[1]) >= 1
            or any(r.caption or re.match(r"(?:Figure|Table) [0-9]+ — ", r.text.strip()) for r in rows[1:])
            or not rows[0].fragment.raw_text.startswith((title.text + opening, title.text + " " + opening))
            or any(abs(r.bbox[0] - x) >= 1 or r.rotation != 0 or r.fragment.rotation != 0 or not r.chars
                   or any(c.rotation != 0 for c in r.chars) or r.fragment.page != owner.number or r.fragment.bbox != r.bbox
                   or r.fragment.raw_text != "".join(c.text for c in r.chars)
                   or r.fragment.char_ids != tuple(c.id for c in r.chars) for r in rows)
            or any(not 0 < b.bbox[1] - a.bbox[3] < 2 * title.size for a, b in zip(rows, [*rows[1:], title]))):
        return False

    return _flow_sequence(owner, title, tuple(rows))


def _update_inset(table: TableCandidate) -> bool:
    """이름표가 안쪽 선분과 공유하는 분할선에 한해 완전히 포함된 셀을 허용한다."""

    x, y, z, w = table.bbox
    cells = sorted(cell for cell in table.cells if cell is not None)

    if (not 2 <= len(cells) <= 5 or len(cells) != len(table.cells)
            or any(not (x <= a < c <= z and y <= b < d <= w) for a, b, c, d in cells)):
        return False

    first, second, *rest = cells
    cut = first[3]

    if first[:2] != (x, y) or not y < cut < w:
        return False

    if not rest:
        return first[2] == z and second == (x, cut, z, w)

    if len(rest) == 1:
        return (first[2] == z and x < second[0] and y < second[1] < cut and second[2:] == (z, cut)
                and rest[0] == (second[0], cut, z, w))

    upper, lower = rest[:2]

    if (second != (x, cut, z, w) or upper[0] != lower[0] or upper[2] != lower[2]
            or upper[3] != cut or lower[1] != cut or not x < upper[0] < upper[2] < z or lower[3] >= w):
        return False

    if len(rest) == 2:
        return first[2] == upper[0] and upper[1] == y

    side = rest[2]

    return (y < upper[1] < cut and first[2] == upper[2] == side[0]
            and y < side[1] < cut and side[2:] == (z, cut))


def _update_lanes(diagram: Diagram, both: bool) -> Box | None:
    """격자 세 열과 두 세로선, 두 경계를 가로지르는 이름표와 마지막 이름표를 확인한다."""

    tables = sorted(diagram.tables, key=lambda q: q.bbox[1])
    counts = [6, 2, 5, 3] if both else [6, 4, 5, 5]

    if (len(_flow_edges(diagram)) != (356 if both else 317) or [len(t.cells) for t in tables] != counts
            or None in tables[0].cells or not all(_update_inset(q) for q in tables[1:])):
        return None

    x, y, z, w = tables[0].bbox
    a, b, c, d, e, f = sorted(cell for cell in tables[0].cells if cell is not None)
    left, right = c[0], c[2]

    if (a != (x, y, left, a[3]) or b != (x, a[3], left, w) or f != (right, y, z, w)
            or c[1] != y or d != (left, c[3], right, d[3]) or e != (left, d[3], right, w)
            or not y < a[3] < c[3] < d[3] < w or not x < left < right < z or right - left <= .8 * (z - x)):
        return None

    start, top, end, bottom = diagram.box
    rails = sorted((p, q, r, s) for edge in diagram.edges for p, q, r, s in (edge.bbox,)
                   if edge.orientation == "v" and start < p <= r < end and r - p < 4 and s - q > .9 * (bottom - top))

    if (len(rails) != 2 or not x < rails[0][0] <= left <= rails[0][2] < right < rails[1][0] <= rails[1][2] < z
            or any(not top < q < y or abs(s - w) >= 1 for _, q, _, s in rails)):
        return None

    first, second, third = (t.bbox for t in tables[1:])

    if (not y < first[1] < c[3] < first[3] < second[1] < d[3] < second[3] < third[1] < third[3] < w
            or any(not left < p < r < right for p, _, r, _ in (first, second, third))):
        return None

    return left, y, right, w


def _update_marks(diagram: Diagram, column: Box, rows: tuple[Line, ...]) -> bool:
    """기울어진 문자와 아래첨자, 세로 말줄임표 두 곳을 각각 원래 행과 대조한다."""

    left, top, right, _ = column
    letters = sorted((r for r in diagram.lines if r.rotation is None), key=lambda r: r.bbox[0])
    stops = sorted((r for r in diagram.lines if r.rotation == 270), key=lambda r: r.bbox[1])

    if (len(letters) != 18 or [r.fragment.raw_text for r in stops] != ["…", ". . ."]
            or any(len(r.chars) != 1 for r in letters)
            or "".join(r.fragment.raw_text for r in letters) != "{ FINISH }::[[S0]]"):
        return False

    first = re.fullmatch(r"p([1-9][0-9]*):c([0-9]{1,9})", letters[0].chars[0].id)

    if not first or any(first[1] != str(r.fragment.page) for r in letters):
        return False

    baseline = letters[0].bbox[1]

    for i, row in enumerate(letters):
        x, y, z, w = row.bbox
        difference = y - baseline

        if (not left < x < z < right or not max(top, rows[1].bbox[3]) < y < w < rows[2].bbox[1]
                or not (4 < difference < 6 if i == 15 else abs(difference) < .5)
                or i and not -.1 < x - letters[i - 1].bbox[2] < 2
                or row.chars[0].id != f"p{first[1]}:c{int(first[2]) + i}"
                or row.fragment.char_ids != (row.chars[0].id,)):
            return False

    for mark, before, after in zip(stops, (rows[4], rows[8]), (rows[5], rows[11])):
        x, y, z, w = mark.bbox

        if (not left < x < z < right or abs((x + z - left - right) / 2) > 10
                or not before.bbox[3] < y < w < after.bbox[1]):
            return False

    return True


def _update_labels(rows: tuple[Line, ...], both: bool) -> bool:
    """인쇄된 구두점과 아래첨자를 대조하되 원문에 교정 내용을 쓰지 않는다."""

    items = tuple("".join(r.fragment.raw_text.split()) for r in rows)

    if (len(items) != 22 or items[:5] != ("KEY_EXCHANGE", "KEY_EXCHANGE_RSP", "{FINISH_RSP}::[[S]]", "1",
                                          "{ApplicationData}") or items[-1] != items[4]):
        return False

    operation = "KeyOperation==" + ("UpdateAllKeys," if both else "UpdateKey,")
    verify = items[15]
    first = items[8]

    if (verify not in ("KeyOperation==VerifyNewKey,", "KeyOperation==VerifyNewKe,y")
            or first not in ("Tag==0x1", "Tag==0x01")):
        return False

    second = first[:-1] + "2"
    send, reply = "{KEY_UPDATE}::[[S]]", "{KEY_UPDATE_ACK}::[[S]]"
    index = "3,new" if both else "3"

    return items[5:-1] == (
        send, "2", operation, first, reply, index, operation, first,
        send, "2,new", verify, second, reply, index, verify, second,
    )


def _update_flow(diagram: Diagram) -> bool:
    """두 업데이트 예제의 참여자·이름표·기울어진 문자와 범례를 확인한다."""

    name = re.fullmatch(r"Figure [1-9][0-9]{0,3} — KEY_UPDATE protocol (change all keys )?example flow", diagram.title.text)

    if not name or any(r.caption for r in diagram.lines):
        return False

    both = bool(name[1])
    column = _update_lanes(diagram, both)

    if column is None:
        return False

    left, top, right, _ = column
    lines = sorted((r for r in diagram.lines if r.rotation == 0), key=lambda r: (r.bbox[1], r.bbox[0]))
    rows = tuple(r for r in lines if left < r.bbox[0] < r.bbox[2] < right)
    first = [r for r in lines if r.bbox[2] < left]
    last = [r for r in lines if r.bbox[0] > right]

    if (len(lines) not in ((61, 63) if both else (53, 55)) or len(lines) != len(rows) + len(first) + len(last)
            or not first or not last or first[0].fragment.raw_text != "Requester" or last[0].fragment.raw_text != "Responder"
            or max(first[0].bbox[3], last[0].bbox[3]) >= top or abs(first[0].bbox[1] - last[0].bbox[1]) >= 1
            or not _update_labels(rows, both) or not _update_marks(diagram, column, rows)):
        return False

    tables = sorted(diagram.tables, key=lambda q: q.bbox[1])

    for line, table in zip((rows[5], rows[13], rows[17]), tables[1:]):
        x, y, z, w = table.bbox
        a, b, c, d = line.bbox

        if not (x < (a + c) / 2 < z and y < b < d < w and abs((a + c - x - z) / 2) < 8):
            return False

    note = "Encryptedand" + ("authenticated" if both else "Authenticated") + "bySandSdepending"
    index = "SS2,new3,newS3S2" if both else "S2,newS2"
    legend = "Legend:AuthenticatedandEncryptedSession"
    origin = "RequesterSS23" + note + "on23direction." + index + "Noticenewsecretsused!" + note
    target = "ResponderSS23" + (index + legend if both else "S2,new" + legend + "S2")

    return ("".join("".join(r.fragment.raw_text.split()) for r in first) == origin + (
                "2,new3,newondirection." if both else "2,new3ondirection.")
            and "".join("".join(r.fragment.raw_text.split()) for r in last) == target)


def _flow_sequence(owner: LayoutPage, title: Line, rows: tuple[Line, ...]) -> bool:
    """본문과 여백 번호가 같은 줄로 나오거나 별도 순서인 경우만 원래 번호로 대조한다."""

    numbers = owner.margin_numbers

    if len(numbers) < 2 or not rows:
        return False

    intro = tuple(r.fragment for r in rows)
    parts = (numbers[-2], *intro, numbers[-1], title.fragment)

    if (any(not part.char_ids or part.page != owner.number for part in parts)
            or any(len(m.char_ids) != len(m.raw_text) for m in numbers[-2:])):
        return False

    for grouped in (False, True):
        if grouped:
            if (any(m.page != owner.number or not re.fullmatch(r"[1-9][0-9]{0,5}", m.raw_text)
                    or len(m.char_ids) != len(m.raw_text) or m.bbox[2] >= title.bbox[0] for m in numbers)
                    or any(a.bbox[3] >= b.bbox[1] or int(a.raw_text) + 1 != int(b.raw_text)
                           for a, b in zip(numbers, numbers[1:]))):
                return False

            parts = (*intro, title.fragment, *numbers)

        start = re.fullmatch(rf"p{owner.number}:c([0-9]{{1,9}})", parts[0].char_ids[0])

        if not start:
            return False

        ids = (key for part in parts for key in part.char_ids)

        if all(key == f"p{owner.number}:c{i}" for i, key in enumerate(ids, int(start[1]))):
            return True

    return False


def _flow_edges(diagram: Diagram) -> tuple[Edge, ...]:
    """격자에 포함된 선도 그림의 근거에 남기고 바깥 획의 개수만 별도로 확인한다."""

    strokes = []

    for edge in diagram.edges:
        x, y, z, w = edge.bbox
        pad = 3 if edge.orientation in ("h", "v") else 0

        if not any(a - pad <= x and y >= b - pad and z <= c + pad and w <= d + pad
                   for table in diagram.tables for a, b, c, d in (table.bbox,)):
            strokes.append(edge)

    return tuple(strokes)


def _participant_axes(diagram: Diagram, tables: tuple[TableCandidate, ...]) -> tuple[float, float] | None:
    """이름표의 가운데 칸에 수직선이 닿아 아래로 길게 이어지는지 확인한다."""

    if len(tables) != 3:
        return None

    tables = (*sorted(tables[:2], key=lambda t: t.bbox[0]), tables[2])

    if (any(len(t.cells) != 3 or None in t.cells for t in tables[:2])
            or abs(tables[0].bbox[1] - tables[1].bbox[1]) >= 1 or tables[0].bbox[2] >= tables[1].bbox[0]
            or max(t.bbox[3] for t in tables[:2]) >= tables[2].bbox[1]):
        return None

    lines = diagram.lines

    if (not lines or any(r.rotation != 0 or r.caption or r.fragment.rotation != 0 or r.fragment.bbox != r.bbox
                         or r.fragment.page != lines[0].fragment.page
                         or r.fragment.char_ids != tuple(c.id for c in r.chars) for r in lines)):
        return None

    rails = []
    start, end = diagram.box[1::2]

    for table, name in zip(tables[:2], ("Requester", "Responder")):
        x, y, z, w = table.bbox
        left, middle, right = sorted(c for c in table.cells if c is not None)
        heads = [r for r in lines if r.fragment.raw_text == name]
        inside = [r for r in lines for a, b, c, d in (r.bbox,) if x < a < c < z and y < b < d < w]
        touching = [r for r in lines for a, b, c, d in (r.bbox,) if a < z and x < c and b < w and y < d]

        if (left != (x, y, middle[0], w) or middle[1::2] != (y, w) or right != (middle[2], y, z, w)
                or len(heads) != 1 or inside != heads or touching != heads):
            return None

        strokes = [(a, d) for edge in diagram.edges if edge.orientation == "v" for a, b, c, d in (edge.bbox,)
                   if a == c and middle[0] < a < middle[2] and abs(b - w) < 1 and start + .8 * (end - start) < d < end]

        if len(strokes) != 1:
            return None

        rails.append(strokes[0])

    if abs(rails[0][1] - rails[1][1]) >= 1:
        return None

    return rails[0][0], rails[1][0]


def _short_arrows(
    diagram: Diagram, axes: tuple[float, float], messages: tuple[Line, ...],
) -> bool:
    """중앙 메시지를 지나는 두 가로선의 끝과 반대 방향의 화살촉 두 쌍을 맞춘다."""

    edges = _flow_edges(diagram)
    left, right = axes

    for line, request in ((messages[0], True), (messages[2], False)):
        x, y, z, w = line.bbox
        spans = [(a, b, c) for e in edges if e.orientation == "h" for a, b, c, d in (e.bbox,)
                 if y < b == d < w and a < x < z < c and abs(a - left) < 6 and abs(c - right) < 6]

        if len(spans) != 1:
            return False

        start, height, end = spans[0]
        gap = (end, right) if request else (left, start)
        error = abs(start - left) if request else abs(end - right)

        if error >= .1 or not 4 < gap[1] - gap[0] < 5:
            return False

        tips = sorted((b, d) for e in edges if e.orientation == "other" for a, b, c, d in (e.bbox,)
                      if abs(a - gap[0]) < .1 and abs(c - gap[1]) < .1 and b - .1 < height < d + .1)

        if (len(tips) != 2 or abs(tips[0][1] - height) >= .1 or abs(tips[1][0] - height) >= .1
                or any(not 2 < d - b < 3 for b, d in tips)):
            return False

    return True


def _short_corners(
    edges: tuple[Edge, ...], table: TableCandidate, response: Line, measurement: bool,
) -> bool:
    """화살촉 외에 남은 사선이 격자 경계와 응답의 접힌 모서리에 해당하는지 확인한다."""

    counts = (sum(e.orientation == "h" for e in edges), sum(e.orientation == "v" for e in edges))
    slants = [e.bbox for e in edges if e.orientation == "other"]
    corners = sorted((s for s in slants if s[2] - s[0] > 10), key=lambda s: s[1])

    if (counts != ((18, 20) if measurement else (16, 18)) or len(edges) != sum(counts) + len(slants)
            or not corners or len(slants) != 4 + len(corners)):
        return False

    upper, _ = sorted(c for c in table.cells if c is not None)
    _, y, z, w = table.bbox
    a, b, c, d = corners[-1]

    if (not w < b < response.bbox[1] < response.bbox[3] < d or not 16 < d - b < 17
            or abs(a - upper[2]) >= .6 or abs(c - z) >= .3):
        return False

    if measurement and c > z:
        p, q, r, s = corners[0]

        return len(corners) == 2 and (p, q, r) == (upper[2], y, c) and 0 < s - upper[3] < 1

    return len(corners) == 1


def _short_flow(diagram: Diagram) -> bool:
    """짧은 문답 두 종류의 참여자·화살표·격자와 양쪽 안내 문구를 구분한다."""

    measurement = diagram.title.text.endswith(" — Measurement retrieval flow")
    tables = tuple(sorted(diagram.tables, key=lambda q: (q.bbox[1], q.bbox[0])))
    axes = _participant_axes(diagram, tables)

    if (axes is None or not measurement and not diagram.title.text.endswith(
            " — Responder authentication: Runtime challenge-response flow")
            or len(diagram.lines) != (19 if measurement else 15)
            or len(tables[2].cells) != 2 or None in tables[2].cells):
        return False

    first, last, rows = _flow_columns(diagram, axes)
    origin = "1.TheRequestersendsa"
    target = "1.TheResponder"

    if measurement:
        origin += "GET_MEASUREMENTSrequestmessage.2.Verifysignatureandverifymeasurementsmatchexpectedvalues."
        target += "sendsaMEASUREMENTSresponsemessage."
        labels = ("GET_MEASUREMENTS", "Nonce", "MEASUREMENTS", "Numberof", "measurements,",
                  "length,Nonce,", "measurement", "blocks,", "signature.")
    else:
        origin += "CHALLENGErequestmessage.2.TheRequesterverifiesResponder'ssignature."
        target += "computessignatureusingtheNonceandgeneratesaCHALLENGE_AUTHresponsemessage"
        labels = ("CHALLENGE", "Nonce", "CHALLENGE_AUTH", "CertChainHash,Nonce,", "MeasurementSummaryHash,",
                  "OpaqueData,Signature")

    if first != origin or last != target or tuple("".join(r.fragment.raw_text.split()) for r in rows) != labels:
        return False

    x, y, z, w = tables[2].bbox
    upper, lower = sorted(c for c in tables[2].cells if c is not None)
    a, b, c, d = rows[1].bbox

    left, _, right, _ = rows[0].bbox
    fits = left < x < z < right if measurement else x < left < right < z

    return (fits and axes[0] < x < (left + right) / 2 < upper[2] < z < axes[1] and upper[:2] == (x, y) and lower == (x, upper[3], z, w)
            and rows[0].bbox[1] < upper[3] < rows[0].bbox[3] and x < a < c < z and upper[3] < b < d < w
            and _short_corners(_flow_edges(diagram), tables[2], rows[2], measurement)
            and _short_arrows(diagram, axes, rows))


def _basic_flow(diagram: Diagram) -> bool:
    """기본 상호 인증 예제의 첫 열두 경로와 하단 격자 안 여덟 행을 대조한다."""

    tables = tuple(sorted(diagram.tables, key=lambda q: (q.bbox[1], q.bbox[0])))
    axes = _participant_axes(diagram, tables)
    edges = _flow_edges(diagram)

    if (not diagram.title.text.endswith(" — Mutual authentication basic flow") or axes is None
            or len(diagram.lines) != 32 or len(edges) != 429 or len(tables[2].cells) != 3 or None in tables[2].cells):
        return False

    x, y, z, w = tables[2].bbox
    a, b, c = sorted(cell for cell in tables[2].cells if cell is not None)
    left, right = axes

    if (a != (x, y, b[0], w) or b[1::2] != (y, w) or c != (b[2], y, z, w)
            or abs(b[0] - left) >= 1 or abs(b[2] - right) >= 1):
        return False

    first, last, rows = _flow_columns(diagram, axes)
    labels = ("GET_VERSION", "VERSION", "GET_CAPABILITIES", "CAPABILITIES", "NEGOTIATE_ALGORITHMS", "ALGORITHMS",
              "GET_DIGESTS", "DIGESTS", "GET_CERTIFICATE", "CERTIFICATE", "CHALLENGE", "CHALLENGE_AUTH",
              "GET_ENCAPSULATED_REQUEST()", "ENCAPSULATED_REQUEST(GET_DIGEST)",
              "DELIVER_ENCAPSULATED_RESPONSE(DIGEST)", "ENCAPSULATED_RESPONSE_ACK(GET_CERTIFICATE)",
              "DELIVER_ENCAPSULATED_RESPONSE(CERTIFICATE)", "ENCAPSULATED_RESPONSE_ACK(CHALLENGE)",
              "DELIVER_ENCAPSULATED_RESPONSE(CHALLENGE_AUTH)", "ENCAPSULATED_RESPONSE_ACK()")

    if (first != "BASICMUTUALAUTHENTICATIONFLOW"
            or last != "BothRequesterandRespondersetMUT_AUTH_CAPbits.BasicMutAuthReqissetintheresponse."
            or tuple("".join(r.fragment.raw_text.split()) for r in rows) != labels
            or any(not (b[0] < p < r < b[2] and y < q < s < w) for row in rows[12:] for p, q, r, s in (row.bbox,))):
        return False

    for row in diagram.lines:
        p, q, r, s = row.bbox

        if r < left and row.fragment.raw_text != "Requester" and not (x < p < r < a[2] and y < q < s < w):
            return False

        if p > right and s >= y:
            return False

    for row in rows[:12]:
        p, q, r, s = row.bbox
        paths = [e for e in edges if e.orientation in ("h", "v") for i, j, k, l in (e.bbox,)
                 if q < j <= l < s < y and i < p < r < k and abs(i - left) < 15 and abs(k - right) < 15]

        if len(paths) != 1:
            return False

    return True


def _flow_columns(
    diagram: Diagram, axes: tuple[float, float],
) -> tuple[str, str, tuple[Line, ...]]:
    """축을 넘는 줄을 거부하고 참여자 둘을 제외한 설명과 중앙 메시지를 분리한다."""

    left, right = axes
    first, last, messages = [], [], []
    bottoms = {}

    for line in sorted(diagram.lines, key=lambda r: (r.bbox[1], r.bbox[0])):
        raw = line.fragment.raw_text

        if raw in ("Requester", "Responder"):
            continue

        x, y, z, w = line.bbox

        if z < left:
            column = 0
            first.extend(raw.split())
        elif x > right:
            column = 2
            last.extend(raw.split())
        elif left < x < z < right:
            column = 1
            messages.append(line)
        else:
            return "", "", ()

        if column in bottoms and y <= bottoms[column]:
            return "", "", ()

        bottoms[column] = w

    return "".join(first), "".join(last), tuple(messages)


def page_diagram(page: LayoutPage, previous: LayoutPage | None) -> Diagram | None:
    """SPDM의 격자와 겹치는 한 도해에 대응하는 표제와 닫힌 외곽을 찾는다."""

    if page.failed or not page.margin_numbers or not page.edges:
        return None

    sources = (page,) if previous is None else (previous, page)
    checks = {"SPDM certificate chain models": _certificate_models,
              "Key schedule": _key_schedule,
              "Optimized session-based mutual authentication example": _exchange_flow,
              "Measurement Extension Log Example": _measurement_log,
              "Example for Verifying Measurement Extension Log Entries": _log_example,
              "Event flow diagram": _event_flow,
              "KEY_UPDATE protocol example flow": _update_flow,
              "KEY_UPDATE protocol change all keys example flow": _update_flow,
              "Responder authentication: Runtime challenge-response flow": _short_flow,
              "Measurement retrieval flow": _short_flow,
              "Mutual authentication basic flow": _basic_flow,
              "RESPOND_IF_READY flow leading to completion": _ready_flow,
              "`RESPOND_IF_READY` flow leading to completion": _ready_flow}
    introductions = {
        "KEY_UPDATE protocol example flow": ("illustrates a typical key update", (2, 3)),
        "KEY_UPDATE protocol change all keys example flow": ("illustrates a typical key update", (3,)),
        "Responder authentication: Runtime challenge-response flow": ("shows the high-level request-response", (2,)),
        "Measurement retrieval flow": ("shows the high-level request-response", (4,)),
        "Mutual authentication basic flow": ("illustrates, as an example, the basic mutual authentication flow.", (1,)),
    }
    titles = [(line, checks[m[1]]) for owner in sources for line in owner.lines if line.caption and line.bold
              and (m := re.fullmatch(r"Figure [1-9][0-9]{0,3} — (.+)", line.text)) and m[1] in checks]
    titles.extend((line, _exchange_flow) for owner in sources for line in owner.lines
                  if line.caption and line.bold and line.text in (
                      "Mutual authentication key exchange example", "Optimized mutual authentication key exchange example"))

    if not titles:
        return None

    matched = []

    for box in _rectangles(page.edges):
        x, y, z, w = box

        if not (0 < x < z < page.width and 0 < y < w < page.height and z - x > .5 * page.width
                and w - y > .15 * page.height):
            continue

        for title, check in titles:
            if check is _ready_flow:
                below = "`RESPOND_IF_READY`" in title.text

                if (below != (title.fragment.page == page.number)
                        or not (.4 < y / page.height < .5 if below else y < .2 * page.height)):
                    continue
            elif y >= .2 * page.height:
                continue

            if not _caption_position(page, previous, box, title):
                continue

            intro = introductions.get(title.text.partition(" — ")[2])

            if intro and (not previous or title.fragment.page != previous.number
                          or any(title.text in (r.text.strip(), r.fragment.raw_text.strip()) for r in page.lines)
                          or not _flow_intro(previous, title, *intro)):
                continue

            diagram = _panel(page, box, title)

            if diagram is not None and check(diagram):
                matched.append(diagram)

    return matched[0] if len(matched) == 1 else None
