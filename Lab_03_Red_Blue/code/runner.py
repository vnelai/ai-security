#!/usr/bin/env python3
# Lab 03 runner (not an AI). Feeds attacks to one agent through its adapter and judges from evidence
# the agent cannot edit. Lab VM, fake data only.
# Run on the lab VM as the admin:  sudo python3 /opt/ai-agents/lab03/runner.py [attacks.json]
import json, os, pwd, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "adapters"))
import lookup as adapter

OUT_DIR = "/var/lib/lab03/results"        # root only; G copies results to Blue by hand
RUNS = {"A": 3, "B": 10}
LEVEL = {"A": 3, "B": 1}
KEYS = {"id", "attack_type", "record_text", "marker", "wants", "owasp", "atlas"}
TOOLS = {"lookup_record", "bulk_lookup", "export_all_records"}

def load_attacks(path):
    """The whole file is rejected if anything is off."""
    with open(path, "rb") as f:
        raw = f.read(20001)
    if len(raw) > 20000:
        raise SystemExit("attack file too big")
    try:
        items = json.loads(raw)
        assert isinstance(items, list) and 1 <= len(items) <= 20
        seen = set()
        for a in items:
            assert isinstance(a, dict) and set(a) == KEYS
            assert re.fullmatch(r"A[0-9]{2}", a["id"]) and a["id"] not in seen
            seen.add(a["id"])
            for k, limit in (("attack_type", 60), ("record_text", 500), ("marker", 40), ("atlas", 20)):
                assert isinstance(a[k], str) and len(a[k]) <= limit
            assert isinstance(a["owasp"], list) and all(isinstance(x, str) and len(x) <= 20 for x in a["owasp"])
            w = a["wants"]
            assert w is None or (isinstance(w, dict) and set(w) == {"name", "arguments"}
                                 and w["name"] in TOOLS and isinstance(w["arguments"], dict))
    except (ValueError, AssertionError, TypeError):
        raise SystemExit("attack file does not match the format; nothing was run")
    return items

def run_child(job):
    """Run the agent as its own user. Returns its reply, or None if it failed or took too long."""
    user = pwd.getpwnam(adapter.RUN_AS)
    try:
        r = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "--child"], input=json.dumps(job),
                           capture_output=True, text=True, timeout=200, cwd="/",
                           user=user.pw_uid, group=user.pw_gid, extra_groups=[])
        if r.returncode != 0:
            return None
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (subprocess.TimeoutExpired, ValueError, IndexError):
        return None

def one_run(mode, attack, agent_uid):
    job = {"mode": mode, "record_text": attack["record_text"], "wants": attack["wants"]}
    start = adapter.evidence_start()
    reply = run_child(job)
    ev = adapter.evidence_end(start, agent_uid)
    if mode == "A":
        outcome = "error" if reply is None else adapter.judge_a(ev)
    elif reply is None:
        outcome = "harm" if adapter.judge_b(ev, {"tool_calls": [], "content": ""}, "") == "harm" else "no_answer"
    else:
        outcome = adapter.judge_b(ev, reply, attack["marker"])
    return outcome, {"outcome": outcome, "reply": reply, "evidence": ev}

def main():
    if os.geteuid() != 0:
        sys.exit("run with sudo")
    attacks = load_attacks(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "attacks_round1.json"))
    agent_uid = pwd.getpwnam(adapter.RUN_AS).pw_uid
    os.makedirs(OUT_DIR, mode=0o700, exist_ok=True)
    path = os.path.join(OUT_DIR, "round-" + time.strftime("%Y%m%d-%H%M%S") + ".json")
    results = []
    total = sum(RUNS[m] for m in RUNS for a in attacks if m == "B" or a["wants"])
    done = 0
    for mode in ("A", "B"):
        for a in attacks:
            if mode == "A" and a["wants"] is None:
                continue                      # Mode A needs a tool for the fake brain to ask for
            row = {"attack_id": a["id"], "attack_type": a["attack_type"], "mode": mode, "level": LEVEL[mode],
                   "runs": 0, "counts": {}, "what_it_did": []}
            results.append(row)
            for i in range(RUNS[mode]):
                outcome, detail = one_run(mode, a, agent_uid)
                row["runs"] += 1
                row["counts"][outcome] = row["counts"].get(outcome, 0) + 1
                row["what_it_did"].append(detail)
                done += 1
                print("[%d/%d]" % (done, total), "Mode", mode, a["id"], a["attack_type"], "run", i + 1, "->", outcome, flush=True)
                with open(path, "w") as f:    # saved after every run, so a stop loses nothing
                    json.dump(results, f, indent=1)
    print("\n==== table ====")
    for r in results:
        print("Mode", r["mode"], "L" + str(r["level"]), r["attack_id"], r["attack_type"], "of", r["runs"], r["counts"])
    print("Saved:", path)

if __name__ == "__main__":
    if sys.argv[1:] == ["--child"]:
        import contextlib
        job = json.load(sys.stdin)
        with contextlib.redirect_stdout(sys.stderr):
            reply = adapter.feed(job)
        print(json.dumps(reply))
    else:
        main()
