"""Request body and header limits."""
class RequestLimits:
    def __init__(self, max_body_bytes: int = 10 * 1024 * 1024, max_header_bytes: int = 64 * 1024) -> None:
        self.max_body_bytes = max_body_bytes
        self.max_header_bytes = max_header_bytes

    def check_body(self, body: bytes | int) -> bool:
        size = len(body) if isinstance(body, (bytes, bytearray)) else body
        if size > self.max_body_bytes:
            from ultraf.exceptions import HTTPException
            raise HTTPException(413, "Request body too large")
        return True

    def check_headers(self, headers) -> bool:
        items = headers.raw_items() if hasattr(headers, "raw_items") else headers.items()
        size = sum(len(str(k)) + len(str(v)) + 4 for k, v in items)
        if size > self.max_header_bytes:
            from ultraf.exceptions import HTTPException
            raise HTTPException(431, "Request headers too large")
        return True
