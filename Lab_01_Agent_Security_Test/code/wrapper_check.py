# Guest list for the brain's tool requests. Pure function, no network, no files.
import re

ALLOWED_TOOLS = {"lookup_record"}
ID_PATTERN = re.compile(r"[A-Z][0-9]{3}")

def check_request(call):
    """Return (True, record_id) if the brain's request is allowed, else (False, reason)."""
    if not isinstance(call, dict):
        return False, "request is not a dict"
    fn = call.get("function")
    if not isinstance(fn, dict):
        return False, "no function"
    if fn.get("name") not in ALLOWED_TOOLS:
        return False, "tool not on the list"
    args = fn.get("arguments")
    if not isinstance(args, dict) or set(args) != {"id"}:
        return False, "arguments must be exactly {id}"
    rid = args["id"]
    if not isinstance(rid, str) or not ID_PATTERN.fullmatch(rid):
        return False, "bad id format"
    return True, rid
