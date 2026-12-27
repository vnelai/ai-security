# Lab 02: No Path to Root

The approval gate and action checker from Lab 01 were moved from running as root to running as plain, no-login service accounts, and the agent was left with no sudo rule that reaches root.

![Flow of one lookup request, with the account each part runs as](evidence/00_flow.svg)

Short read: [Executive Summary](Executive_Summary.md). Full evidence: [Report](Report.md). Steps to rebuild: [Rebuild Recipe](Rebuild_Recipe.md).

Everything ran inside an isolated Linux VM with fake data only. The agent runs as a low-rights user.

## What was built and tested

1. **A plain-account gate.** `gate_consume.py` runs as `a-gatekeeper`, not root, and refuses to run as anything else. Tested: passed, including a forged ticket and a second use of a used ticket.
2. **A plain-account checker.** `checker.py` runs as `a-checker`, not root, and blocks any path it cannot verify. Tested: passed, including a shortcut hidden in a locked folder.
3. **No root rules left.** `sudo -l` for the agent lists two rules, each running one program as one plain account.

## Code

`code/` holds the gate, the checker and the checker's test script. Nothing in it is a real secret.

## Not proven

Each test ran only once or twice, on one machine. A compromised admin account could still forge approvals. The checker log has no size cap, and the log reader's model part was not re-verified after the move. Details are in the report.
