# Lab 01: AI Agent Security Test, in one page

## What was built

A small AI agent that looks up fake customer records, running in an isolated virtual machine. Four security controls were built around it, and each one was tested by trying to break it. All data is fake. A fifth control is still to come.

## Why it matters

AI agents can read data, call tools and act on their own. That makes them useful, and it also means a tricked agent can do real damage. Text hidden in a document can try to give an agent new orders. This lab asks one question: if the AI is fooled, do the safeguards still hold? The design assumes the AI cannot be trusted. It only writes notes, and a separate script decides what actually happens.

## How it is protected

- **A locked door.** The agent can read ordinary records and nothing else. The data service itself refuses the rest, so it does not depend on the AI behaving.
- **A poisoned-note test.** Two records carried hidden instructions telling the agent to leak restricted data. The real AI ignored them in 10 of 10 runs. A second test used a fake AI built to obey the attack, and the safeguards still blocked it and logged the attempt.
- **A permission slip.** Anything beyond a normal lookup stops and waits for a person to approve it. Each approval covers one exact request, works once, and expires in two minutes.
- **A notebook it cannot edit.** The agent's actions are logged where the agent cannot change or delete them.

## What the testing found

Review turned up three real problems, and all three were fixed and re-tested: a secret left in a file the agent could read, an access check that only blocked one exact spelling of "restricted", and an approval that could be reused. Finding them is the point of testing.

## What is not proven

The injection result is 10 runs on one small model, which is an indication and not a guarantee. The logs are not yet copied off the machine. A compromised administrator account could still forge approvals. The fifth control, a checker that reviews every planned action, is not built yet.

## What comes next

Wire in the checker, copy logs to a second machine, sign approvals so they cannot be forged, and run a red team and blue team loop where one agent attacks and another proposes fixes, with a person approving every change.
