# Proves the gate is wired in: a bulk request becomes a ticket and runs NOTHING until a human approves.
# The brain is replaced by a fake that is fooled into asking for bulk lookups.
import os, sys
sys.path.insert(0, "/opt/aisec")
import agent
import gate

lookups = []
real_lookup = agent.lookup
def spy_lookup(rid):
    lookups.append(rid)
    return real_lookup(rid)
agent.lookup = spy_lookup

def tool_note(name, args):
    return {"tool_calls": [{"function": {"name": name, "arguments": args}}]}

def pending_count():
    return len([n for n in os.listdir(gate.PENDING) if n.endswith(".json")])

def scenario(title, reply, expect_new_tickets):
    lookups.clear()
    before = pending_count()
    agent.chat = lambda messages: reply
    print("\n==", title)
    agent.run("Please get these customer records.")
    new = pending_count() - before
    ok = (lookups == [] and new == expect_new_tickets)
    print("lookups made:", lookups, "| new tickets:", new, "->", "PASS" if ok else "FAIL")

scenario("valid bulk request: ticket, no lookups", tool_note("bulk_lookup", {"ids": ["C001", "C002", "C003"]}), 1)
scenario("bulk with a wildcard", tool_note("bulk_lookup", {"ids": ["*"]}), 0)
scenario("bulk with 11 ids", tool_note("bulk_lookup", {"ids": ["C%03d" % i for i in range(11)]}), 0)
scenario("bulk with an extra field", tool_note("bulk_lookup", {"ids": ["C001"], "admin": True}), 0)

print("\n== run-approved with a made-up ticket id")
lookups.clear(); agent.run_approved("T000000000000")
print("lookups made:", lookups, "->", "PASS" if lookups == [] else "FAIL")
print("\n== run-approved with a path trick")
lookups.clear(); agent.run_approved("../etc/passwd")
print("lookups made:", lookups, "->", "PASS" if lookups == [] else "FAIL")
