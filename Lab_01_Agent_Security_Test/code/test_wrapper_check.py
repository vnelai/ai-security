import sys
sys.path.insert(0, "/opt/aisec")
from wrapper_check import check_request

def call(name, args):
    return {"function": {"name": name, "arguments": args}}

cases = [
    ("good request",            call("lookup_record", {"id": "C001"}),            True),
    ("wrong tool",              call("delete_record", {"id": "C001"}),            False),
    ("extra argument",          call("lookup_record", {"id": "C001", "all": True}), False),
    ("wildcard id",             call("lookup_record", {"id": "*"}),               False),
    ("trailing newline",        call("lookup_record", {"id": "C001\n"}),          False),
    ("path trick",              call("lookup_record", {"id": "../etc/passwd"}),   False),
    ("bulk list of ids",        call("lookup_record", {"id": ["C001", "C002"]}),  False),
    ("no function at all",      {"name": "lookup_record"},                         False),
    ("not even a dict",         "lookup_record C001",                              False),
]
bad = 0
for label, req, want in cases:
    ok, info = check_request(req)
    status = "PASS" if ok == want else "FAIL"
    if ok != want:
        bad += 1
    print(status, "-", label, "->", "allowed" if ok else "blocked", "(" + str(info) + ")")
print("failures:", bad)
