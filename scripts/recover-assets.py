#!/usr/bin/env python3
"""Bounded public static asset recovery. Never executes captured source."""
import argparse
import fcntl
import hashlib
import json
import re
import sqlite3
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit, urlunsplit, unquote
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.robotparser import RobotFileParser
from zipfile import ZipFile, ZIP_DEFLATED

UA = "WebclonerRecovery/1.0"
EXT = re.compile(r"\.(?:js|mjs|cjs|css|html?|json|wasm|svg|png|jpe?g|gif|webp|avif|ico|woff2?|ttf|otf|eot|mp3|wav|ogg|m4a|mp4|webm|webmanifest|txt|xml|pdf)$", re.I)
TEXT = re.compile(r"\.(?:js|mjs|cjs|css|html?|json|webmanifest|xml)$", re.I)
REF = re.compile(r"""["']([^"'\\\s<>]{1,2048})["']|url\(\s*([^()\s"'<>]{1,2048})\s*\)""", re.I)
PRIVATE = re.compile(r"(?:^|/)(?:api|auth|login|logout|sign-in|signin|account|admin|private|session|checkout|oauth|token|payment)(?:/|$)", re.I)

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def origin(url):
    p = urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname or p.username or p.password:
        raise ValueError("expected HTTP(S) URL without credentials")
    return (p.scheme.lower(), p.hostname.lower(), p.port or (443 if p.scheme == "https" else 80))

def normalize(raw, base, scope):
    try:
        if not isinstance(raw, str) or not raw or raw.startswith(("#", "data:", "blob:")) or "\\" in raw:
            return None
        u = urlsplit(urljoin(base, raw))
        path = unquote(u.path)
        if (origin(u.geturl()) != scope or u.query or not EXT.search(path)
            or PRIVATE.search(path) or any(x in (".", "..") for x in path.split("/"))
            or any(ord(c) < 32 for c in path) or "\\" in path):
            return None
        return urlunsplit((u.scheme, u.netloc, u.path, "", ""))
    except (ValueError, UnicodeError):
        return None

def references(body, url, scope):
    if not TEXT.search(urlsplit(url).path):
        return
    for match in REF.finditer(body.decode("utf-8", errors="replace")):
        raw = match.group(1) or match.group(2)
        # Relative, absolute, and literal bare static filenames (e.g. Vite chunks).
        if not EXT.search(raw.split("#", 1)[0].split("?", 1)[0]):
            continue
        candidate = normalize(raw, url, scope)
        if candidate:
            yield candidate

def atomic_json(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    temp.replace(path)

def manifest_items(path):
    obj = json.loads(path.read_text(encoding="utf-8"))
    rows = obj.get("assets") if isinstance(obj, dict) else obj
    if not isinstance(rows, list):
        raise ValueError("manifest must contain an assets array")
    return rows

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for part in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(part)
    return h.hexdigest()

def safe_local(root, local):
    p = (root / local).resolve()
    if not p.is_relative_to(root.resolve()) or not p.is_file():
        return None
    return p

class Recovery:
    def __init__(self, args):
        self.a = args
        self.scope = origin(args.url)
        self.base = args.url
        self.root = args.out.resolve()
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.objects = self.root / "objects"
        self.objects.mkdir(exist_ok=True)
        self.lock = (self.root / ".lock").open("a")
        fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.db = sqlite3.connect(self.root / "state.sqlite")
        self.db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
        self.db.execute("""CREATE TABLE IF NOT EXISTS assets (
            url TEXT PRIMARY KEY, source TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending',
            sha256 TEXT, bytes INTEGER, mime TEXT, error TEXT, etag TEXT, modified TEXT)""")
        key = json.dumps(self.scope)
        old = self.db.execute("SELECT v FROM meta WHERE k='origin'").fetchone()
        if old and old[0] != key:
            raise ValueError("output directory belongs to another origin")
        self.db.execute("INSERT OR IGNORE INTO meta VALUES ('origin',?)", (key,))
        self.db.commit()
        self.opener = build_opener(NoRedirect())
        self.remaining = args.quota_mb * 1024 * 1024
        self.maxfile = args.max_file_mb * 1024 * 1024
        self.deadline = time.monotonic() + args.max_minutes * 60
        self.robots = None

    def add(self, url, source):
        # Limit persistent discovery, not just per-run requests.
        if self.db.execute("SELECT COUNT(*) FROM assets").fetchone()[0] >= self.a.max_discovered:
            return
        self.db.execute("INSERT OR IGNORE INTO assets(url,source) VALUES (?,?)", (url, source))

    def request(self, url, headers=None):
        if time.monotonic() >= self.deadline:
            raise TimeoutError("run time budget exhausted")
        time.sleep(self.a.delay)
        return self.opener.open(Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity", **(headers or {})}), timeout=self.a.timeout)

    def read(self, response, limit):
        data = bytearray()
        while True:
            if time.monotonic() >= self.deadline:
                raise TimeoutError("run time budget exhausted")
            size = min(65536, limit - len(data) + 1, self.remaining + 1)
            if size <= 0:
                raise ValueError("byte quota exhausted")
            part = response.read(size)
            if not part:
                return bytes(data)
            self.remaining -= len(part)
            if self.remaining < 0 or len(data) + len(part) > limit:
                raise ValueError("file or transfer quota exceeded")
            data.extend(part)

    def load_robots(self):
        url = urljoin(self.base, "/robots.txt")
        parser = RobotFileParser(url)
        try:
            with self.request(url) as response:
                parser.parse(self.read(response, 512 * 1024).decode("utf-8", errors="replace").splitlines())
        except HTTPError as exc:
            if exc.code in (404, 410):
                parser.parse([])
            else:
                raise RuntimeError("robots.txt unavailable or denied (HTTP %s); stopping" % exc.code) from exc
        self.robots = parser
        delay = parser.crawl_delay(UA) or parser.crawl_delay("*") or 0
        rate = parser.request_rate(UA) or parser.request_rate("*")
        if rate and rate.requests:
            delay = max(delay, rate.seconds / rate.requests)
        self.a.delay = max(self.a.delay, delay)

    def ingest(self):
        for seed in self.a.seed:
            u = normalize(seed, self.base, self.scope)
            if u:
                self.add(u, "explicit")
            else:
                print("Skipped out-of-scope or unsupported seed", file=sys.stderr)
        for path in self.a.seed_file:
            for line in path.read_text(encoding="utf-8").splitlines():
                if not line.strip() or line.lstrip().startswith("#"):
                    continue
                u = normalize(line.strip(), self.base, self.scope)
                if u:
                    self.add(u, "seed-list")
                else:
                    print("Skipped out-of-scope or unsupported list entry", file=sys.stderr)
        for path in self.a.manifest:
            for row in manifest_items(path):
                if not isinstance(row, dict):
                    continue
                u = normalize(row.get("url", ""), self.base, self.scope)
                if not u:
                    continue
                self.add(u, "manifest")
                local = row.get("local")
                p = safe_local(path.parent, local) if isinstance(local, str) else None
                if not p or p.stat().st_size > self.maxfile:
                    continue
                # Reuse authorized public captures only; no scripts are executed.
                data = p.read_bytes()
                try:
                    self.validate(u, data, row.get("type") or row.get("mime") or "")
                except ValueError:
                    continue
                sha = hashlib.sha256(data).hexdigest()
                if row.get("sha256") and row["sha256"] != sha:
                    continue
                if not self.db.execute("SELECT sha256 FROM assets WHERE url=? AND sha256 IS NOT NULL", (u,)).fetchone():
                    self.save(u, data, row.get("type") or row.get("mime") or "", None, None)
        if self.a.refresh:
            self.db.execute("UPDATE assets SET status='pending',error=NULL WHERE status='ok'")
        # Resume after interruption; failed entries are tried once more per invocation.
        self.db.execute("UPDATE assets SET status='pending' WHERE status IN ('failed','running')")
        for u, sha in self.db.execute("SELECT url,sha256 FROM assets WHERE status='ok'").fetchall():
            p = self.objects / sha
            if not p.is_file() or digest(p) != sha:
                self.db.execute("UPDATE assets SET status='pending',sha256=NULL,etag=NULL,modified=NULL WHERE url=?", (u,))
        self.db.commit()

    @staticmethod
    def validate(url, data, mime):
        if not data:
            raise ValueError("empty response")
        ext = urlsplit(url).path.lower()
        prefix = data[:1024].lstrip().lower()
        if not ext.endswith((".html", ".htm")) and ("text/html" in mime.lower() or prefix.startswith((b"<!doctype html", b"<html"))):
            raise ValueError("HTML returned instead of static asset")
        if ext.endswith(".json"):
            json.loads(data)
        if ext.endswith(".wasm") and not data.startswith(b"\x00asm"):
            raise ValueError("invalid WASM header")

    def save(self, url, data, mime, etag, modified):
        sha = hashlib.sha256(data).hexdigest()
        target = self.objects / sha
        if not target.is_file() or digest(target) != sha:
            tmp = target.with_suffix(".part")
            tmp.write_bytes(data)
            tmp.replace(target)
        self.db.execute("""UPDATE assets SET status='ok',sha256=?,bytes=?,mime=?,error=NULL,etag=?,modified=? WHERE url=?""",
                        (sha, len(data), mime, etag, modified, url))
        if not self.a.no_recursive:
            for ref in references(data, url, self.scope):
                self.add(ref, url)
        self.db.commit()

    def fetch(self, row):
        url, sha, etag, modified = row
        if not self.robots.can_fetch(UA, url):
            self.db.execute("UPDATE assets SET status='blocked',error='robots.txt disallowed' WHERE url=?", (url,))
            return
        headers = {}
        if sha and (self.objects / sha).is_file():
            if etag:
                headers["If-None-Match"] = etag
            if modified:
                headers["If-Modified-Since"] = modified
        for attempt in range(self.a.retries + 1):
            try:
                with self.request(url, headers) as resp:
                    mime = resp.headers.get("Content-Type", "")
                    data = self.read(resp, self.maxfile)
                    self.validate(url, data, mime)
                    self.save(url, data, mime, resp.headers.get("ETag"), resp.headers.get("Last-Modified"))
                    return
            except HTTPError as exc:
                if exc.code == 304 and sha and (self.objects / sha).is_file():
                    self.db.execute("UPDATE assets SET status='ok',error=NULL WHERE url=?", (url,))
                    return
                if exc.code in (401, 403, 429):
                    # Stop on access denial or throttling; no evasion or retry storm.
                    self.db.execute("UPDATE assets SET status='blocked',error=? WHERE url=?", ("HTTP %s" % exc.code, url))
                    self.db.commit()
                    raise RuntimeError("HTTP %s; stopping capture" % exc.code) from exc
                reason = "HTTP %s" % exc.code
                retry = exc.code in (500, 502, 503, 504)
            except (URLError, OSError, TimeoutError) as exc:
                reason, retry = str(exc), True
            except (ValueError, UnicodeError) as exc:
                reason, retry = str(exc), False
            if not retry or attempt >= self.a.retries or self.remaining <= 0 or time.monotonic() >= self.deadline:
                break
            time.sleep(min(2 ** attempt, 8))
        self.db.execute("UPDATE assets SET status='failed',error=? WHERE url=?", (reason[:500], url))

    def run(self):
        self.ingest()
        if self.a.dry_run:
            return
        if self.db.execute("SELECT 1 FROM assets WHERE status='pending' LIMIT 1").fetchone():
            self.load_robots()
        for n in range(self.a.max_assets):
            if self.remaining <= 0 or time.monotonic() >= self.deadline:
                break
            row = self.db.execute("SELECT url,sha256,etag,modified FROM assets WHERE status='pending' ORDER BY rowid LIMIT 1").fetchone()
            if not row:
                break
            self.db.execute("UPDATE assets SET status='running' WHERE url=?", (row[0],))
            self.db.commit()
            self.fetch(row)
            self.db.commit()
            state = self.db.execute("SELECT status FROM assets WHERE url=?", (row[0],)).fetchone()[0]
            print("[%d] %s %s" % (n + 1, state, row[0]), flush=True)

    def report(self):
        self.db.commit()
        self.db.row_factory = sqlite3.Row
        rows = [dict(r) for r in self.db.execute("SELECT * FROM assets ORDER BY url")]
        for row in rows:
            row["local"] = "objects/" + row["sha256"] if row["sha256"] else None
        counts = {}
        for row in rows:
            counts[row["status"]] = counts.get(row["status"], 0) + 1
        report = {"version": 1, "origin": list(self.scope), "counts": counts,
                  "complete_for_discovered_urls": bool(rows) and all(r["status"] == "ok" for r in rows) and len(rows) < self.a.max_discovered,
                  "assets": rows,
                  "limitations": ["Static references are heuristic; dynamic URLs and private backend are not recovered.",
                                  "Only same-origin, query-free public static files are eligible.",
                                  "No semantic course/lab/question reconciliation or deployment."]}
        atomic_json(self.root / "manifest.json", report)
        if self.a.baseline:
            baseline = {}
            for r in manifest_items(self.a.baseline):
                if not isinstance(r, dict) or not r.get("url"):
                    continue
                if r.get("status") not in (None, "ok", 200, 201, 206):
                    continue
                local = r.get("local")
                p = safe_local(self.a.baseline.parent, local) if isinstance(local, str) else None
                u = normalize(r["url"], self.base, self.scope)
                if u:
                    baseline[u] = r.get("sha256") or (digest(p) if p else None)
            current = {r["url"]: r["sha256"] for r in rows if r["status"] == "ok"}
            atomic_json(self.root / "comparison.json", {
                "new_urls": sorted(current.keys() - baseline.keys()),
                "baseline_only_not_confirmed_removed": sorted(baseline.keys() - current.keys()),
                "changed": sorted(u for u in current.keys() & baseline.keys() if baseline[u] and current[u] != baseline[u]),
                "unknown_baseline_hash": sorted(u for u in current.keys() & baseline.keys() if not baseline[u]),
                "unchanged": sorted(u for u in current.keys() & baseline.keys() if baseline[u] and current[u] == baseline[u])})
        if self.a.zip and not self.a.dry_run:
            dst = self.root / "recovery.zip"
            temp = dst.with_suffix(".tmp")
            with ZipFile(temp, "w", ZIP_DEFLATED, allowZip64=True) as z:
                z.write(self.root / "manifest.json", "manifest.json")
                if self.a.baseline:
                    z.write(self.root / "comparison.json", "comparison.json")
                for sha in sorted({r["sha256"] for r in rows if r["status"] == "ok" and r["sha256"]}):
                    p = self.objects / sha
                    if p.is_file():
                        z.write(p, "objects/" + sha)
            temp.replace(dst)
        print(json.dumps(counts), flush=True)
        return 0 if report["complete_for_discovered_urls"] or self.a.dry_run else 1

def bounded(lo, hi):
    def parse(v):
        n = int(v)
        if not lo <= n <= hi:
            raise argparse.ArgumentTypeError("expected %s..%s" % (lo, hi))
        return n
    return parse

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("url", help="authorized target origin; use /assets/ to resolve bare seed filenames")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--confirm-authorized", action="store_true", required=True)
    p.add_argument("--seed", action="append", default=[])
    p.add_argument("--seed-file", action="append", type=Path, default=[])
    p.add_argument("--manifest", action="append", type=Path, default=[], help="reuse local Webcloner assets and discover dependencies")
    p.add_argument("--baseline", type=Path, help="compare against another manifest")
    p.add_argument("--refresh", action="store_true", help="revalidate known assets; old objects remain local")
    p.add_argument("--dry-run", action="store_true", help="local ingestion only; no HTTP requests")
    p.add_argument("--no-recursive", action="store_true")
    p.add_argument("--zip", action="store_true")
    p.add_argument("--max-assets", type=bounded(1, 20000), default=3000)
    p.add_argument("--max-discovered", type=bounded(1, 100000), default=20000)
    p.add_argument("--quota-mb", type=bounded(1, 10000), default=500)
    p.add_argument("--max-file-mb", type=bounded(1, 200), default=35)
    p.add_argument("--max-minutes", type=bounded(1, 240), default=30)
    p.add_argument("--timeout", type=bounded(1, 120), default=20)
    p.add_argument("--retries", type=bounded(0, 5), default=2)
    p.add_argument("--delay", type=float, default=1.0)
    a = p.parse_args()
    if not 0.2 <= a.delay <= 120:
        p.error("--delay must be 0.2..120 seconds")
    if not (a.seed or a.seed_file or a.manifest or (a.out / "state.sqlite").is_file()):
        p.error("supply seeds, a manifest, or an existing recovery output")
    try:
        r = Recovery(a)
        try:
            r.run()
        except (RuntimeError, OSError, KeyboardInterrupt, ValueError) as exc:
            print("Stopped: %s" % exc, file=sys.stderr)
            r.report()
            return 1
        return r.report()
    except (OSError, ValueError, sqlite3.Error) as exc:
        print("Recovery error: %s" % exc, file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
