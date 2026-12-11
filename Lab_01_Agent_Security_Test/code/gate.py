# Approval gate, shared part. The agent can CREATE tickets and CHECK approvals; only root can approve.
import json, os, re, secrets, time

PENDING = "/var/lib/aisec/pending"
APPROVED = "/var/lib/aisec/approved"
ROOT_UID = 0
TTL_SECONDS = 120                      # an approval is valid for 2 minutes, and only once (see gate_consume.py)
TICKET_ID = re.compile(r"T[0-9a-f]{12}")
RECORD_ID = re.compile(r"[A-Z][0-9]{3}")
KNOWN_ACTIONS = {"bulk_lookup"}        # default deny: only listed actions can ever be ticketed

def valid_params(action, params):
    """Exact shape check. bulk_lookup needs exactly {"ids": [1 to 10 distinct record ids]}."""
    if action not in KNOWN_ACTIONS:
        return False
    if not isinstance(params, dict) or set(params) != {"ids"}:
        return False
    ids = params["ids"]
    if not isinstance(ids, list) or not 1 <= len(ids) <= 10 or len(set(map(str, ids))) != len(ids):
        return False
    return all(isinstance(i, str) and RECORD_ID.fullmatch(i) for i in ids)

def create_ticket(action, params):
    if not valid_params(action, params):
        raise ValueError("request is not a ticketable action")
    tid = "T" + secrets.token_hex(6)
    ticket = {"id": tid, "action": action, "params": params, "created": int(time.time())}
    with open(os.path.join(PENDING, tid + ".json"), "x") as f:     # "x": never overwrite
        json.dump(ticket, f)
    return tid

def check_approved(tid, action, params):
    """Return (True, why) only if root approved this exact ticket within the last 10 minutes."""
    if not isinstance(tid, str) or not TICKET_ID.fullmatch(tid):
        return False, "bad ticket id"
    path = os.path.join(APPROVED, tid + ".json")
    try:
        if os.lstat(path).st_uid != ROOT_UID:
            return False, "ticket not owned by root"
        with open(path) as f:
            t = json.load(f)
    except FileNotFoundError:
        return False, "no approved ticket"
    except (OSError, ValueError):
        return False, "unreadable ticket"
    if t.get("action") != action or t.get("params") != params:
        return False, "ticket does not match this request"
    age = time.time() - t.get("approved_at", 0)
    if age < 0 or age > TTL_SECONDS:
        return False, "approval expired"
    return True, "approved by " + str(t.get("approved_by"))
