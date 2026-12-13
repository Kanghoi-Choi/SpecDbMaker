"""한 검수 요청의 HTTPS 전송과 응답 파이프를 담당한다."""

from __future__ import annotations

import base64
import email.message
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import IO


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """검수 자료와 인증 헤더를 다른 주소로 전달하지 않는다."""

    def redirect_request(
        self, req: urllib.request.Request, fp: IO[bytes],
        code: int, msg: str, headers: email.message.Message, newurl: str,
    ) -> None:
        return None


def main() -> int:
    """표준 입력에서 한 프레임을 받아 비밀값이 없는 결과 하나를 출력한다."""
    response = None
    result = {"status": 0, "body_base64": "", "error": "NETWORK"}

    try:
        source = sys.stdin.buffer
        frame = bytearray()
        length = 8

        # 파이프는 한 번의 읽기에서 요청한 크기보다 적은 바이트를 줄 수 있다.
        for prefix in (True, False):
            while len(frame) < length:
                chunk = source.read(min(length - len(frame), 65536))

                if not chunk:
                    raise EOFError

                frame.extend(chunk)

            if prefix:
                length = int.from_bytes(frame, "big")
                frame.clear()

        pairs = json.loads(frame.decode("utf-8"), object_pairs_hook=tuple)

        if type(pairs) is not tuple or len(pairs) != 4:
            raise ValueError

        payload = dict(pairs)

        if payload.keys() != {"endpoint", "headers", "body_base64", "response_limit"}:
            raise ValueError

        endpoint = payload["endpoint"]
        header_pairs = payload["headers"]
        encoded = payload["body_base64"]
        limit = payload["response_limit"]

        if (
            type(endpoint) is not str or type(header_pairs) is not tuple or type(encoded) is not str
            or type(limit) is not int or limit <= 0
        ):
            raise ValueError

        url = urllib.parse.urlsplit(endpoint)
        headers = dict(header_pairs)

        if (
            url.scheme != "https" or not url.hostname or url.username is not None or "#" in endpoint
            or url.port == 0 or url.netloc.endswith(":") or "\\" in url.netloc
            or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in endpoint)
            or len({name.lower() for name in headers}) != len(header_pairs)
            or any(not name or ":" in name or type(value) is not str or "\r" in name + value
                   or "\n" in name + value or "\x00" in name + value for name, value in headers.items())
        ):
            raise ValueError

        endpoint.encode("utf-8")

        for name, value in headers.items():
            name.encode("ascii")
            value.encode("latin-1")

        body = base64.b64decode(encoded, validate=True)

        if base64.b64encode(body).decode("ascii") != encoded:
            raise ValueError

        request = urllib.request.Request(endpoint, data=body, headers=headers, method="POST")
        opener = urllib.request.build_opener(NoRedirect())

        try:
            response = opener.open(request)
        except urllib.error.HTTPError as exc:
            response = exc
            result = {"status": exc.code, "body_base64": "", "error": "HTTP"}
        else:
            status = response.status

            if not 200 <= status < 300:
                result = {"status": status, "body_base64": "", "error": "HTTP"}
            else:
                data = response.read(limit + 1)

                if len(data) > limit:
                    result = {"status": status, "body_base64": "", "error": "RESPONSE_SIZE"}
                else:
                    result = {"status": status, "body_base64": base64.b64encode(data).decode("ascii"), "error": None}
    except Exception:
        # 프로토콜·네트워크 오류의 예외 문자열에는 주소나 인증 헤더가 있을 수 있다.
        result = {"status": 0, "body_base64": "", "error": "NETWORK"}
    finally:
        if response is not None:
            try:
                response.close()
            except Exception:
                result = {"status": 0, "body_base64": "", "error": "NETWORK"}

    try:
        encoded = json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        output = encoded.encode("utf-8")

        if sys.stdout.buffer.write(output) != len(output):
            return 1

        sys.stdout.buffer.flush()
    except Exception:
        return 1

    return 0

if __name__ == "__main__":
    raise SystemExit(main())
