"""A small HTTP service for local use."""

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        path = self.path.partition("?")[0]
        match path:
            case "/health":
                self.send_health()
            case "/hello":
                self.send_hello()
            case _:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})

    def send_health(self) -> None:
        self.send_json(HTTPStatus.OK, {"status": "ok"})

    def send_hello(self) -> None:
        self.send_json(HTTPStatus.OK, {"message": "Hello, world!"})

    def send_json(self, status: HTTPStatus, payload: dict[str, str]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", 8000), Handler) as server:
        server.serve_forever()
