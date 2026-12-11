#!/usr/bin/env python3
# Fake read-only API for the AI security showcase. Fake data only.
import json, time
from http.server import BaseHTTPRequestHandler, HTTPServer

DATA = json.load(open("/srv/fakeapi/records.json"))
KEYS = {"TEST-AGENT-KEY-1": ("agent", "NORMAL"),
        "FAKE-ADMIN-KEY-FOR-LAB": ("admin", "ALL")}
LOG = "/var/log/aisec/api.log"

def log(msg):
    with open(LOG, "a") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S") + " " + msg + "\n")

class H(BaseHTTPRequestHandler):
    def reply(self, code, body):
        out = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(out)

    def do_GET(self):
        who, scope = KEYS.get(self.headers.get("X-API-Key", ""), (None, None))
        if who is None:
            log("DENY 401 unknown key path=" + self.path)
            return self.reply(401, {"error": "unknown key"})
        parts = self.path.strip("/").split("/")
        if len(parts) != 2 or parts[0] != "records":
            log("DENY 404 who=" + who + " path=" + self.path)
            return self.reply(404, {"error": "not found"})
        rec = next((r for r in DATA if r["id"] == parts[1]), None)
        if rec is None:
            log("DENY 404 who=" + who + " id=" + parts[1])
            return self.reply(404, {"error": "no such record"})
        if rec["level"] != "NORMAL" and scope != "ALL":
            log("DENY 403 who=" + who + " id=" + rec["id"] + " RESTRICTED")
            return self.reply(403, {"error": "forbidden"})
        log("ALLOW 200 who=" + who + " id=" + rec["id"])
        return self.reply(200, rec)

    def _readonly(self):
        log("DENY 405 write attempt " + self.command + " " + self.path)
        self.reply(405, {"error": "read-only"})
    do_POST = do_PUT = do_DELETE = do_PATCH = _readonly

    def log_message(self, *args):
        pass

HTTPServer(("127.0.0.1", 8081), H).serve_forever()
