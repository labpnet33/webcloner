"""Offline integration tests. Run: python3 -m unittest discover -s scripts/tests -p 'test_recovery.py'."""
import hashlib
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from zipfile import ZipFile

SCRIPT = Path(__file__).resolve().parents[1] / "recover-assets.py"

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.hits.append(self.path)
        if self.path == "/robots.txt":
            body = b"User-agent: *\nDisallow: /assets/blocked.js\n"
            mime = "text/plain"
        elif self.path == "/assets/root.js":
            if self.headers.get("If-None-Match") == '"v1"':
                self.send_response(304)
                self.end_headers()
                return
            body = b'import "./child.js"; const chunks=["lazy-A1b2.js","blocked.js","missing.js","fake.js","/api/private.json","https://example.invalid/x.js"];'
            mime = "application/javascript"
        elif self.path in ("/assets/child.js", "/assets/lazy-A1b2.js"):
            body, mime = b"export const n=42;", "application/javascript"
        elif self.path == "/assets/fake.js":
            body, mime = b"<html>login</html>", "text/html"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        if self.path == "/assets/root.js":
            self.send_header("ETag", '"v1"')
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass

class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.hits = []
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = "http://127.0.0.1:%d/assets/" % self.server.server_port

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.temp.cleanup()

    def run_cli(self, *args, expected=0, out=None):
        dest = out or self.root / "out"
        cmd = [sys.executable, str(SCRIPT), self.url, "--out", str(dest),
               "--confirm-authorized", "--delay", "0.2", "--retries", "0", *args]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        return json.loads((dest / "manifest.json").read_text())

    def test_recursion_resume_refresh_and_zip(self):
        m = self.run_cli("--seed", "root.js", "--max-assets", "1", expected=1)
        self.assertEqual(m["counts"]["ok"], 1)
        self.assertEqual(m["counts"]["pending"], 5)
        m = self.run_cli("--zip", expected=1)
        self.assertEqual(m["counts"], {"blocked": 1, "ok": 3, "failed": 2})
        self.assertEqual(self.server.hits.count("/assets/root.js"), 1)
        self.assertNotIn("/assets/blocked.js", self.server.hits)
        self.assertNotIn("/api/private.json", self.server.hits)
        ok = [r for r in m["assets"] if r["status"] == "ok"]
        with ZipFile(self.root / "out/recovery.zip") as z:
            for row in ok:
                self.assertEqual(hashlib.sha256(z.read(row["local"])).hexdigest(), row["sha256"])
        m = self.run_cli("--refresh", expected=1)
        self.assertEqual(m["counts"]["ok"], 3)
        self.assertEqual(self.server.hits.count("/assets/root.js"), 2)

    def test_offline_manifest_and_comparison(self):
        captured = self.root / "captured"
        captured.mkdir()
        (captured / "one.js").write_bytes(b'export const x = 1;')
        manifest = captured / "manifest.json"
        manifest.write_text(json.dumps({"assets": [{"url": self.url + "one.js", "local": "one.js", "type": "application/javascript"}]}))
        m = self.run_cli("--manifest", str(manifest), "--baseline", str(manifest), "--dry-run")
        self.assertEqual(m["counts"]["ok"], 1)
        self.assertEqual(self.server.hits, [])
        comparison = json.loads((self.root / "out/comparison.json").read_text())
        self.assertEqual(comparison["unchanged"], [self.url + "one.js"])

if __name__ == "__main__":
    unittest.main()
