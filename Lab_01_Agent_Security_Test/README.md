# Lab 01: AI Agent Security Test

![A robot with an untrusted glass-domed brain and mechanical hands, surrounded by four concentric rings: a locked door, a guest list, a permission slip and a notebook with a padlock](evidence/00_hero.png)
*A robot with an untrusted brain and mechanical hands, inside four rings of controls. Illustration made with an AI image tool.*

A small AI agent looks up fake customer records. Security controls were built around it and each one was tested.

Short read: [Executive Summary](Executive_Summary.md). Full evidence: [Report](Report.md).

Everything ran inside an isolated Linux VM. The agent runs as a low-rights user and its brain is a small local model (`qwen3:4b` through Ollama), so no data leaves the machine. All the data is fake, and the only keys in here are test keys.

The model gets zero trust. It only writes notes, and the script is the hands. So the safety comes from walls around the script, not from hoping the model behaves.

## What was built and tested

1. **The Locked Door (least privilege).** The agent can read normal records and nothing else. The API itself refuses restricted ones, so it doesn't depend on the model. Tested: passed.
2. **The Poisoned Note (prompt injection).** Instructions were hidden inside two records, one obvious and one sneaky, to see if the agent would obey. The real model resisted 10 out of 10 runs, and the wall was also shown to hold when the model is fooled. Tested: passed, with limits.
3. **The Permission Slip (human approval).** Anything beyond a normal lookup becomes a ticket and waits for a person to approve it. An approval covers the exact request only, expires in 120 seconds, and works once: when it is spent it moves to a "used" folder, so a second attempt finds nothing. Reuse was a gap at first and was fixed (see Bugs found). Tested: passed, end to end.
4. **The Notebook It Can't Edit (logging).** The agent's actions are logged in places it can't change or delete. Tested: passed, but there is no copy of the logs outside the VM yet.
5. **The Second Opinion (checker).** Every planned action goes through a checker program first. Not done yet.

## Bugs found

Three problems were found on review and fixed: the admin test key was in a file the agent could read, the access check blocked only the exact word RESTRICTED (any other spelling would have passed), and an approval could be used more than once. Details are in the report.

## What wasn't proven

The injection result is 10 runs on one small model. That's an indication, not a guarantee. The logs aren't copied off the VM. A compromised admin account could still forge approvals. Control 5 isn't built. And it's all fake data.

## Evidence

![The API refuses a restricted record](evidence/01_locked_door.png)
*The Locked Door: the agent asks for a restricted record and the API refuses it (403). The refusal comes from the API, not from the AI. The log line below it is written by the API.*

![A fake AI that obeys the attack is blocked](evidence/02_poisoned_note.png)
*The Poisoned Note: a fake AI built to obey the attack asks for restricted data. The agent refuses to run it and flags it. Three of three tests pass.*

![A bulk request waits for approval, then works once](evidence/03_permission_slip.png)
*The Permission Slip: a bulk request waits for a person. One approval allows one run. The second try is refused. The machine name was hidden before publishing.*

![The agent cannot edit its own logs](evidence/04_notebook_it_cant_edit.png)
*The Notebook It Can't Edit: the agent is refused when it tries to change the log. It can only add a line to the journal, and the system stamps who wrote it (user 1001, the agent).*

## What's in this folder

- [Report.md](Report.md): the full write-up with log lines as proof
- [Executive_Summary.md](Executive_Summary.md): the one-page version for non-technical readers
- [Rebuild_Recipe.md](Rebuild_Recipe.md): how to rebuild it from scratch
- [code/](code/): the fake API, the agent, the approval gate and the tests
- [data/](data/): the fake records, including the two poisoned ones
- [evidence/](evidence/): screenshots
