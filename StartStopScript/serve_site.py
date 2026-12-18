"""
Small web server for the skills site on this laptop: serves only SkillsSite/ (the generated pages), on 127.0.0.1.
Run:  python serve_site.py [port]      (started by start.bat)
"""
import http.server
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = (HERE.parent / "SkillsSite").resolve()
SERVE = {"index.html", "skills"}  # nothing else of the folder (no scripts, no Vercel files)


class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].split("#", 1)[0].lstrip("/") or "index.html"
        target = (SITE / clean).resolve()
        if SITE not in target.parents or target.relative_to(SITE).parts[0] not in SERVE:
            return str(HERE / "no-such-file")
        return str(target)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

    def list_directory(self, path):
        self.send_error(404)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8090
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
