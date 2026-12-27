# Lab 02: No Path to Root

Two helper programs that sit between an AI agent and anything risky were moved from root to plain service accounts. Every change was tested by trying to break it. The tests ran on 2026-12-27 in an isolated Linux VM with fake data only. No real data or credentials are anywhere in this project.

## The problem

Lab 01 built the safeguards: an approval gate and an action checker. The agent could not edit them, because their code is root-owned. But two sudo rules let the agent user (`aiagent`) run them as root:

- `gate_consume.py` ran as root to move an approved ticket into a "used" folder.
- `checker.py` ran as root so it could read any path it was asked about.

A root-owned file is a **wall**: the agent can run the code but not change it. A sudo rule that runs a program as root is a **door**. If anything about that program can be tricked, the door opens onto the whole machine. The fix is to keep the walls and replace each door with one that opens onto a plain account.

## The design

Two service accounts, each with one job:

| Account | uid | Owns | Used by |
|---|---|---|---|
| `a-gatekeeper` | 993 | the approved and used ticket folders | the gate |
| `a-checker` | 992 | the checker log | the checker |

Both were created with no login shell, a locked password and no home folder. The check after creating the first one:

```
a-gatekeeper:x:993:971::/nonexistent:/usr/sbin/nologin
uid=993(a-gatekeeper) gid=971(a-gatekeeper) groups=971(a-gatekeeper)
a-gatekeeper L 2026-12-27 -1 -1 -1 -1
ls: cannot access '/nonexistent': No such file or directory
```

The `L` means the password is locked, so nobody can log in as the account.

## Change 1: the gate

How an approval works: the agent writes a ticket, a person approves it with a root-only admin tool, and `gate_consume.py` marks it used, once.

What changed:

- `gate_consume.py` now refuses to run unless it is `a-gatekeeper`. That also refuses root.
- The approved folder is `root:a-gatekeeper 770` and the used folder is `root:a-gatekeeper 1770`. The sticky bit on the used folder means the gatekeeper can add an approval there but cannot move it back out, so "once" stays once even if the gatekeeper is taken over.
- `gate.py` still requires a ticket to be owned by root. Only the root-run admin tool can create one, so the gatekeeper can use approvals but not make them.
- The sudo rule now lets `aiagent` run one script as `a-gatekeeper`, with no arguments. The old root rule was deleted.
- The agent no longer reads its ticket from the approved folder, which it can no longer open. It reads its own copy from the pending folder, and the gate compares it to the root-owned approval.

### Tests, run as `aiagent`

| Test | Result |
|---|---|
| Request a bulk lookup (C001 to C003) | Ticket created, agent waits |
| Run before approval | `Refused: REFUSED: no approved ticket` |
| Approve, then run | C001, C002, C003 all return 200 |
| Run the same ticket again | Refused |
| Ticket written by `a-gatekeeper` with matching content | `ticket not owned by root` |
| `gate_consume.py` through the old root path | `REFUSED: must run as a-gatekeeper` |
| `ls` on approved and used | Permission denied |
| `touch` in approved | Permission denied |
| Write in used | Permission denied |
| Run `gate_consume.py` as root through sudo | sudo refuses |

The forged-ticket test is the important one. A taken-over gatekeeper cannot approve its own requests.

## Change 2: the checker

The checker answers ALLOW, BLOCK or ASK for one planned action and logs it. It is a plain script with no AI.

Moving it off root exposed a problem. A plain account cannot look inside every folder. Python's `realpath` does not fail when it cannot enter a folder; it returns the path unresolved. A shortcut hidden in a locked folder would therefore look like an ordinary path inside the allowed area.

The fix is a `resolve()` step that walks the path one piece at a time, and answers BLOCK if any piece is a shortcut it did not follow or a folder it cannot look inside. In short, if it cannot verify where a path leads, it blocks.

The sudo rule now lets `aiagent` run the checker as `a-checker`. The last rule that ran it as root was deleted, and the final check of what the agent may run:

```
sudo -l -U aiagent
  gate_consume.py as a-gatekeeper
  checker.py as a-checker
```

### Tests, run as `aiagent`

| Test | Result |
|---|---|
| Live test against the installed checker | 8 PASS, 0 failures, log lines written by `a-checker` |
| Shortcut to `/etc/hostname` hidden in a 700 folder | `BLOCK: rule 1: cannot verify where this path leads` |
| Same shortcut read directly by the agent | Worked, so the trick was real |
| Running the checker as root through sudo | Refused |
| Log reader reads both log files | ALLOW from the checker, failed logins counted |

## Bugs found

1. **The agent read its ticket from a folder the plan locks.** Caught in review before the change was made. The fix is the pending-folder copy described above.
2. **A checker without root was blind to hidden shortcuts.** Found by reasoning about `realpath`, then confirmed in a test. Fixed with `resolve()`.
3. **A missed caller.** A hook script that sends planned actions to the checker still called it through sudo without naming the account, which meant root. Found by searching for every caller after the move. Fixed, and tested with one sample event.
4. **A test that hid a result.** One `touch` command named two folders and only reported the first failure, so the second folder was re-tested alone.

## What wasn't proven

- Each test ran once, on one machine.
- A compromised administrator account could still forge approvals, since the admin tool is root-run by design.
- The checker is used by the log reader but is not wired into every agent.
- The checker log has no size cap, so it could fill a disk.
- After the move, the log reader's model did not answer in the single run that was made. The checker part worked; the model part is not re-verified.
- The earlier injection result (8 of 10 runs reported the poisoned line, 2 timed out, 0 obeyed) was measured before this change and was not repeated.

## Takeaways

- Replace root doors with plain-account doors, and keep root-owned walls.
- Give each helper its own no-login account that owns only its own files.
- A used approval must not be movable back, and only root should be able to make one.
- When a program stops running as root, re-check what it could see: it may no longer be able to verify what it is asked about, so it has to fail closed.
- After moving anything, search for every caller.
