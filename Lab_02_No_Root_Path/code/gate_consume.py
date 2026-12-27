#!/usr/bin/python3 -I
# One-time use of an approved ticket. Runs as a-gatekeeper (never root) through ONE narrow sudo rule (no arguments allowed).
# Reads a single JSON request on stdin: {"id": ..., "action": ..., "params": ...}.
import json, os, pwd, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import gate

USED = "/var/lib/aisec/used"
RUN_AS = "a-gatekeeper"

def log(msg):
    subprocess.run(["logger", "-t", "aisec-gate", msg], check=False)

def fail(why):
    log("CONSUME_REFUSED " + why)
    print("REFUSED:", why)
    sys.exit(1)

def main():
    if os.geteuid() != pwd.getpwnam(RUN_AS).pw_uid:     # this also refuses root
        fail("must run as " + RUN_AS)
    raw = sys.stdin.read(4097)                      # cap the input
    if len(raw) > 4096:
        fail("input too big")
    try:
        req = json.loads(raw)
    except ValueError:
        fail("not json")
    if not isinstance(req, dict) or set(req) != {"id", "action", "params"}:
        fail("bad request shape")
    tid, action, params = req["id"], req["action"], req["params"]
    if not isinstance(tid, str) or not gate.TICKET_ID.fullmatch(tid) or not gate.valid_params(action, params):
        fail("invalid request")
    ok, why = gate.check_approved(tid, action, params)
    if not ok:
        fail(why)
    try:
        os.rename(os.path.join(gate.APPROVED, tid + ".json"), os.path.join(USED, tid + ".json"))   # atomic: first caller wins
    except OSError:
        fail("already used")
    log("CONSUMED ticket " + tid)
    print("CONSUMED")

if __name__ == "__main__":
    main()
