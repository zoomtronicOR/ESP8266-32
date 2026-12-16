"""Checks the web security rules on a running device. Changes nothing on it.

Usage: python tools/smoke_test.py 192.168.88.83
"""
import sys

import requests

host = sys.argv[1]
base = f"http://{host}"
ok_header = {"X-Requested-With": "wifi-monitor"}
checks = [
    # (what, method, path, extra headers, expected status)
    ("UI page", "GET", "/", {}, 200),
    ("script", "GET", "/js/app.js", {}, 200),
    ("stylesheet", "GET", "/css/style.css", {}, 200),
    ("traversal via /js", "GET", "/js/../embed.html", {}, 404),
    ("traversal via /css", "GET", "/css/../config.json", {}, 404),
    ("POST without header", "POST", "/api/alerts/ack", {}, 403),
    ("POST from foreign Host", "POST", "/api/alerts/ack", {**ok_header, "Host": "evil.example"}, 403),
    ("firmware from foreign Host", "POST", "/api/update/firmware", {**ok_header, "Host": "evil.example"}, 400),
]

failed = 0
with requests.Session() as s:
    for what, method, path, headers, want in checks:
        # prepare by hand so "../" reaches the device unnormalized
        req = s.prepare_request(requests.Request(method, base + path, headers=headers,
                                                 files={"file": ("x.bin", b"x")} if "update" in path else None))
        req.url = base + path
        got = s.send(req, timeout=10).status_code
        mark = "ok  " if got == want else "FAIL"
        failed += got != want
        print(f"{mark} {what}: {method} {path} -> {got} (want {want})")

sys.exit(1 if failed else 0)
