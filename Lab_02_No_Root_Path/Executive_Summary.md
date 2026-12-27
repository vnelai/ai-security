# Lab 02: No Path to Root, in one page

## What was built

Two small helper programs that an AI agent must call to get anything risky done, a human-approval gate and an action checker, were moved from running as the all-powerful root account to running as plain, no-login accounts. Each change was tested by trying to break it. All data is fake and everything ran in an isolated virtual machine.

## Why it matters

In Lab 01 the agent could not edit its safeguards, but it could ask the system to run two of them as root. A root-level helper is a door: if an attacker ever tricked it, the result would be full control of the machine. The goal of this lab is that the agent has no route to root at all, so a tricked helper can only do the one small job it owns.

## How it is protected

- **Plain accounts with one job.** The gate runs as `a-gatekeeper` and the checker as `a-checker`. Neither can log in, neither has a password, neither has a home folder, and each owns only its own files.
- **Walls stay root-owned.** The code is root-owned and cannot be edited by the agent or by the helpers. Root still exists; the agent just has no door to it.
- **One narrow sudo rule each.** The agent may run exactly one program as exactly one helper. The old rules that ran programs as root were removed.
- **A used approval cannot come back.** Approvals are consumed by moving them into a folder the gatekeeper can add to but cannot take back out of.
- **A forged approval is rejected.** Only the root-run admin tool can create a valid approval, so a taken-over gatekeeper cannot approve its own requests.
- **The checker blocks what it cannot verify.** A plain account cannot see inside every folder, so the checker now answers BLOCK for any path it cannot confirm.

## What the testing found

Testing turned up four real problems, and each was fixed and re-tested: the agent read its own ticket from a folder the plan was about to lock, a checker running without root could be fooled by a shortcut hidden inside a folder it could not enter, a hook script still called the checker as root, and one permission test hid a second result behind the first.

## What is not proven

Each test was run once on one machine. A compromised administrator account could still approve requests. The checker is wired into the log reader but not into every agent. The checker log has no size cap. After the move, the log reader's model did not answer in the one run that was made, so that part is not re-verified.

## What comes next

Add a size cap to the checker log, wire the checker into the remaining agent, run the model-side tests again, and run a red team and blue team loop where one agent attacks and another proposes fixes, with a person approving every change.
