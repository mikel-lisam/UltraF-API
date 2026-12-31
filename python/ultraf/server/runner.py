"""Minimal asyncio HTTP/1.1 runner for local development.

Production deployments can use an ASGI server or the native runtime.
"""
import asyncio
from ultraf.requests import Request

async def _handle_connection(app, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    try:
        header = await reader.readuntil(b"\r\n\r\n")
        lines = header.decode("iso-8859-1").split("\r\n")
        method, target, _ = lines[0].split(" ", 2)
        headers = {}
        for line in lines[1:]:
            if ":" in line:
                key, value = line.split(":", 1)
                headers[key.strip().lower()] = value.strip()
        length = int(headers.get("content-length", "0"))
        body = await reader.readexactly(length) if length else b""
        request = Request(method, target, headers=headers, body=body)
        response = await app.handle(request)
        reason = {200: "OK", 201: "Created", 204: "No Content", 400: "Bad Request", 404: "Not Found", 405: "Method Not Allowed", 500: "Internal Server Error"}.get(response.status_code, "OK")
        response.headers["content-length"] = str(len(response.body))
        response.headers["connection"] = "close"
        writer.write(f"HTTP/1.1 {response.status_code} {reason}\r\n".encode())
        for key, value in response.headers.items():
            writer.write(f"{key}: {value}\r\n".encode())
        writer.write(b"\r\n" + response.body)
        await writer.drain()
    except (asyncio.IncompleteReadError, ValueError):
        pass
    finally:
        writer.close()
        await writer.wait_closed()

async def run(app, host: str = "127.0.0.1", port: int = 8000) -> None:
    await app.startup()
    server = await asyncio.start_server(lambda r, w: _handle_connection(app, r, w), host, port)
    try:
        async with server:
            await server.serve_forever()
    finally:
        await app.shutdown()

def run_sync(app, host: str = "127.0.0.1", port: int = 8000) -> None:
    asyncio.run(run(app, host, port))
