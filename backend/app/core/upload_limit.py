"""Bound total multipart request bytes, including absent/false Content-Length."""
from starlette.responses import JSONResponse
from starlette.exceptions import HTTPException


class UploadLimitMiddleware:
    def __init__(self, app, max_bytes: int):
        self.app, self.max_bytes = app, max_bytes

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        total = 0

        async def limited_receive():
            nonlocal total
            message = await receive()
            if message["type"] == "http.request":
                total += len(message.get("body", b""))
                if total > self.max_bytes:
                    raise HTTPException(413, "Request exceeds upload limit")
            return message

        try:
            await self.app(scope, limited_receive, send)
        except HTTPException as exc:
            if exc.status_code != 413:
                raise
            await JSONResponse(status_code=413, content={"error": {
                "code": "http_413", "message": "Request exceeds upload limit",
            }})(scope, receive, send)
