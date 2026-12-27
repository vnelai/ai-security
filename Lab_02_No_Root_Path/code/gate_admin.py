#!/usr/bin/env python3
# Admin tool: list and approve tickets. Must run as root (sudo). The agent cannot run this usefully.
import grp, json, os, stat, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import gate

MAX_BYTES = 4096

def read_ticket(tid):
    """Read a pending ticket safely: the agent controls this file, and we are root."""
    if not gate.TICKET_ID.fullmatch(tid):
        sys.exit("bad ticket id")
    path = os.path.join(gate.PENDING, tid + ".json")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)             # refuse symlinks
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            sys.exit("not a regular file")
        data = os.read(fd, MAX_BYTES + 1)
    finally:
        os.close(fd)
    if len(data) > MAX_BYTES:
        sys.exit("ticket too big")
    t = json.loads(data)
    if t.get("id") != tid or not gate.valid_params(t.get("action"), t.get("params")):
        sys.exit("ticket is not a valid request")
    return t

def log(msg):
    subprocess.run(["logger", "-t", "aisec-gate", msg], check=False)

def main():
    if os.geteuid() != 0:
        sys.exit("run with sudo")
    if len(sys.argv) >= 2 and sys.argv[1] == "list":
        for name in sorted(os.listdir(gate.PENDING)):
            if name.endswith(".json"):
                try:
                    t = read_ticket(name[:-5])
                    print(t["id"], t["action"], t["params"])
                except SystemExit as e:
                    print(name, "INVALID:", e)
    elif len(sys.argv) == 3 and sys.argv[1] == "approve":
        t = read_ticket(sys.argv[2])                              # read ONCE; approve exactly what is shown
        print("Ticket", t["id"], "wants:", t["action"], t["params"])
        if input("Type yes to approve (anything else cancels): ").strip() != "yes":
            print("Not approved.")
            log("DENIED ticket " + t["id"])
            return
        t["approved_at"] = int(time.time())
        t["approved_by"] = os.environ.get("SUDO_USER", "root")
        path = os.path.join(gate.APPROVED, t["id"] + ".json")
        with open(path, "x") as f:
            json.dump(t, f)
        os.chown(path, 0, grp.getgrnam("a-gatekeeper").gr_gid)
        os.chmod(path, 0o640)
        log("APPROVED ticket " + t["id"] + " by " + t["approved_by"])
        print("Approved for", gate.TTL_SECONDS, "seconds, one use.")
    else:
        print("usage: sudo python3 gate_admin.py list | approve TICKET_ID")

if __name__ == "__main__":
    main()
