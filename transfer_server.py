import os
import hmac
import sqlite3
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SECRET = os.environ.get("TRANSFER_SECRET", "")
DATA_DIR = "/data"
MAX_SIZE = 1024 * 1024

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/upload":
            self.send_error(404)
            return

        supplied = self.headers.get("Authorization", "")
        expected = "Bearer " + SECRET

        if not SECRET or not hmac.compare_digest(supplied, expected):
            self.send_error(401)
            return

        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size <= 0 or size > MAX_SIZE:
                self.send_error(413)
                return

            os.makedirs(DATA_DIR, exist_ok=True)
            fd, temp_path = tempfile.mkstemp(
                prefix="cafe-upload-", suffix=".sqlite3", dir=DATA_DIR
            )

            try:
                with os.fdopen(fd, "wb") as f:
                    remaining = size
                    while remaining:
                        chunk = self.rfile.read(min(65536, remaining))
                        if not chunk:
                            raise ValueError("Incomplete upload")
                        f.write(chunk)
                        remaining -= len(chunk)

                conn = sqlite3.connect(
                    "file:" + temp_path + "?mode=ro", uri=True
                )
                try:
                    check = conn.execute("PRAGMA integrity_check").fetchone()[0]
                    tables = {
                        row[0] for row in conn.execute(
                            "SELECT name FROM sqlite_master WHERE type='table'"
                        )
                    }
                    required = {"members", "redemptions", "transactions"}
                    if check != "ok" or not required.issubset(tables):
                        raise ValueError("Database validation failed")
                finally:
                    conn.close()

                os.replace(temp_path, os.path.join(DATA_DIR, "cafe_club_upload.pending"))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"Upload received and validated.")
            finally:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)

        except Exception:
            self.send_error(400, "Upload failed or database invalid")

    def log_message(self, format, *args):
        pass

def start_transfer_server():
    port = int(os.environ.get("PORT", "8080"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    server.serve_forever()
