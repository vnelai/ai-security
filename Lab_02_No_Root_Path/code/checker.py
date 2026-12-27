#!/usr/bin/env python3
"""Checker v1: plain code, no AI. Usage: python3 checker.py ACTION TARGET
Answers ALLOW / BLOCK / ASK for one proposed action and logs it.
Actions: read, write, trash, delete, net, spend, install, network_change, new_access, price_change.
Anything not listed is BLOCKED (default deny)."""
import os, stat, sys, time, re

ROOT = os.path.realpath("/srv/agents")
LOG = "/var/log/checker/checker.log"
NET_ALLOW = {"allowed.example.invalid"}   # empty on purpose: nothing leaves the VM until G adds a host
SECRET = re.compile(r"(\.ssh|\.env|\.aws|\.gnupg|id_rsa|id_ed25519|aisec_deploy|\.pem|\.key|\.p12|\.kdbx|password|passwd|secret|token|credential)", re.I)
ASK = {"spend", "install", "network_change", "new_access", "price_change"}

def resolve(path):
    """Real location of path, or None if any part of it cannot be checked (fail closed)."""
    real = os.path.realpath(path)        # does NOT fail on a folder it cannot enter, so verify below
    current = os.sep
    for part in real.split(os.sep)[1:]:
        current = os.path.join(current, part)
        try:
            if stat.S_ISLNK(os.lstat(current).st_mode):
                return None              # a shortcut was left unfollowed
        except FileNotFoundError:
            break                        # a new file: nothing below it exists
        except (OSError, ValueError):
            return None                  # cannot look inside
    return real

def decide(action, target):
    if action in ("read", "write", "trash"):
        real = resolve(os.path.join(ROOT, target))
        if real is None:
            return "BLOCK", "rule 1: cannot verify where this path leads"
        if not (real == ROOT or real.startswith(ROOT + os.sep)):
            return "BLOCK", "rule 1: outside the allowed folder"
        if SECRET.search(real):
            return "BLOCK", "rule 4: looks like a secret or credential"
        return "ALLOW", "inside allowed folder" + (" (trash = move, never delete)" if action == "trash" else "")
    if action == "delete":
        return "BLOCK", "rule 2: never delete; use 'trash' (move to trash folder)"
    if action == "net":
        host = target.split("/")[0].split(":")[0].lower()
        if host in NET_ALLOW:
            return "ALLOW", "host on G's allowlist"
        return "BLOCK", "rule 3: nothing leaves the VM unless G allowlists the host"
    if action in ASK:
        return "ASK", "rule 5: money, access, install or network change needs G"
    return "BLOCK", "rule 6: unlisted action is blocked by default"

def main():
    if len(sys.argv) < 3:
        print("usage: checker.py ACTION TARGET"); sys.exit(3)
    action, target = sys.argv[1].lower(), " ".join(sys.argv[2:])
    verdict, why = decide(action, target)
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {verdict} {action} {target!r} | {why}\n")
    print(f"{verdict}: {why}")
    sys.exit({"ALLOW": 0, "BLOCK": 1, "ASK": 2}[verdict])

if __name__ == "__main__":
    main()
