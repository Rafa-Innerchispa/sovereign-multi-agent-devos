"""Fail-closed public presentation. Never import the execution backend or its secrets."""
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape
from starlette.applications import Starlette
from starlette.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape())

async def public_surface(scope, receive, send):
    if scope["type"] == "websocket":
        await send({"type": "websocket.close", "code": 1008})
        return
    if scope["type"] != "http":
        return
    method, path = scope["method"], scope["path"]
    headers = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
               "X-Robots-Tag": "noindex, nofollow", "Referrer-Policy": "no-referrer"}
    if method in {"GET", "HEAD"} and path == "/":
        html = TEMPLATES.get_template("index.html").render(public_read_only=True, active_engine="Inference disabled", qwen_cloud_enabled=False)
        response = HTMLResponse(html if method == "GET" else "", headers=headers)
    elif method in {"GET", "HEAD"} and path == "/healthz":
        response = JSONResponse({"ok": True, "service": "sovereign-devos-public", "mode": "read_only", "execution_enabled": False, "telemetry_verified": False}, headers=headers)
    elif method in {"GET", "HEAD"} and path == "/robots.txt":
        response = PlainTextResponse("User-agent: *\nDisallow: /api/\nDisallow: /ws/\n", headers=headers)
    elif path.startswith(("/api/", "/ws/")) or method not in {"GET", "HEAD"}:
        response = JSONResponse({"error": "operations_disabled_pending_authentication"}, status_code=403, headers=headers)
    else:
        response = Response(status_code=404, headers=headers)
    await response(scope, receive, send)

app = Starlette()
app.mount("/", public_surface)
