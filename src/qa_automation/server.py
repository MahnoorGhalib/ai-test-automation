"""Serve the fictional demo web app (demo_app/) on localhost, for tests and for trying it in a browser.

  qa-demo-app            -> http://127.0.0.1:8000/index.html  (Ctrl+C to stop)
"""

from __future__ import annotations

import argparse
import functools
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from .config import DEMO_APP_DIR


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args) -> None:  # keep test output clean
        pass


def start_server(port: int = 0, directory: str | None = None) -> tuple[ThreadingHTTPServer, str]:
    """Start the demo app in a background thread. port=0 picks a free port. Returns (server, base_url)."""
    handler = functools.partial(QuietHandler, directory=str(directory or DEMO_APP_DIR))
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description="Serve the fictional demo shop")
    p.add_argument("--port", type=int, default=8000)
    args = p.parse_args(argv)
    server, url = start_server(args.port)
    print(f"Demo shop running at {url}/index.html  (login: demo / demo123). Press Ctrl+C to stop.")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
