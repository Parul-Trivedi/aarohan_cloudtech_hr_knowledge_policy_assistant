"""Zero-dependency Python API server serving the built React + MUI frontend."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import mimetypes
import os
from pathlib import Path

from src.assistant import HRPolicyAssistant

POLICIES_DIR = Path(os.environ.get("POLICIES_DIR", "policies"))
FRONTEND_DIST = Path(os.environ.get("FRONTEND_DIST", Path(__file__).resolve().parent.parent / "frontend" / "dist"))
ASSISTANT = HRPolicyAssistant(POLICIES_DIR)

# Ensure common web MIME types are registered
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("image/svg+xml", ".svg")


class RequestHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = 200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _serve_static(self, rel_path: str):
        if not FRONTEND_DIST.exists():
            self._send_json(
                {"error": "Frontend build not found. Run 'npm run build' in frontend/."},
                status=503,
            )
            return

        clean_rel = rel_path.lstrip("/").split("?")[0]
        target = (FRONTEND_DIST / clean_rel).resolve() if clean_rel else (FRONTEND_DIST / "index.html").resolve()

        # Prevent path traversal and fall back to index.html for SPA routes
        if not str(target).startswith(str(FRONTEND_DIST.resolve())) or not target.is_file():
            target = (FRONTEND_DIST / "index.html").resolve()

        content_type, _ = mimetypes.guess_type(str(target))
        body = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/governance":
            self._send_json({
                "active_policies": ASSISTANT.report.active_policies,
                "excluded_policies": ASSISTANT.report.excluded_policies,
                "total_active_chunks": len(ASSISTANT.report.active_chunks),
            })
        elif self.path == "/health":
            self._send_json({"status": "ok", "active_chunks": len(ASSISTANT.report.active_chunks)})
        else:
            self._serve_static(self.path)

    def do_POST(self):
        if self.path == "/api/ask":
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8")
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                self._send_json({"error": "Invalid JSON"}, status=400)
                return
            query = data.get("query", "").strip()
            if not query:
                self._send_json({"error": "Query is required"}, status=400)
                return
            resp = ASSISTANT.answer(query)
            self._send_json(resp.to_dict())
        else:
            self._send_json({"error": "Not found"}, status=404)


def run_server(port: int = 8000):
    server = HTTPServer(("0.0.0.0", port), RequestHandler)
    print(f"HR Policy Assistant (React + MUI) running at http://localhost:{port} (100% offline-ready)")
    server.serve_forever()


if __name__ == "__main__":
    run_server(int(os.environ.get("PORT", "8000")))
