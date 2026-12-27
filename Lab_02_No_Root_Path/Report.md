# Lab 02: No Path to Root

In Lab 01 I built two safeguards for a small AI agent: an approval gate and an action checker. The agent couldn't edit either one, because root owned the code. But it could run both of them **as root**. In this lab I moved them to plain accounts and then tried to break what I'd changed.

Everything ran on 2026-12-27 in an isolated Linux VM with fake data. I used an LLM to help build this. I ran every step on the VM myself.

## Why I changed it

The agent runs as a low-rights user called `aiagent`. It had two sudo rules:

- one to run `gate_consume.py` as root, which marks an approved ticket as used
- one to run `checker.py` as root, which answers ALLOW, BLOCK or ASK before an action

Root can do anything on the machine. If either script could be tricked, the trick would run with all of that power. Neither script needs it.

## Two new accounts

I made one account for each job: `a-gatekeeper` for the gate and `a-checker` for the checker. Neither can log in, both have locked passwords, and neither has a home folder.

The gatekeeper got the two ticket folders it works with. The checker only got its own log file. The code itself still belongs to root.

![accounts and rules](evidence/01_accounts_and_rules.png)
*Both accounts, the ticket folders, and the only two sudo rules the agent has left. Neither one is root.*

## The gate

The agent asks for something, a person approves it, and the approval works once.

I changed `gate_consume.py` so it only runs as `a-gatekeeper`. It refuses anyone else, including root. The "used" folder has the sticky bit set, so the gatekeeper can put a ticket in but shouldn't be able to take root's tickets back out.

One thing would have broken. The agent read its ticket from the "approved" folder, and I was about to lock the agent out of that folder. Reading through the code caught it before I changed the VM. Now the agent reads its own copy of the request, and the gate compares it with the approved one.

First I ran a request without approving it, then approved it and ran it twice.

![gate test](evidence/02_gate_refused_then_approved_once.png)
*Refused before approval, three fake records after I typed yes, refused again on the second try.*

Then I tried to get around it. I had `a-gatekeeper` write its own approval, as if someone had taken over that account. I also tried to run the gate as root, and to look inside the ticket folders as the agent.

![bypass attempts](evidence/03_bypass_attempts_refused.png)
*The fake approval is rejected because root didn't create it. The agent can't run the gate as root or see the folders.*

## The checker

This one had a catch. Root can look inside any folder. A plain account can't.

The checker follows shortcuts (symlinks) to see where a file really is. Python's `realpath` doesn't raise an error when it can't look inside a folder. It just hands back the path as written. So the agent could hide a shortcut to an outside file in a folder it had locked, and the checker could think the file was inside the allowed area.

I added a step that checks each part of the path. If the checker can't verify where it leads, the answer is BLOCK.

![hidden shortcut](evidence/04_hidden_shortcut_blocked.png)
*The checker blocks the hidden shortcut. The next line shows the agent can follow it, so the trick was real.*

I also ran my two sets of checker tests on the VM: 8 live checks against the installed checker and 7 path checks. All passed.

## Something I almost missed

After moving the checker, one hook script was still calling it as root. With the root rule gone, that call would have been refused and the hook would have blocked everything. I fixed the line, tested it with one sample action, and then searched the installed code and sudo rules for any other caller.

## What I didn't prove

- I ran each test once or twice, on one machine.
- I didn't directly test whether the gatekeeper can pull a used ticket back out.
- Someone with the admin account can still approve anything.
- The checker isn't connected to every agent.
- The checker log has no size limit, so it could fill the disk.
- After the change, the log reading agent's model didn't answer on the one run I made. The checker allowed the files, but I didn't see the model's notes.

## What I learned

Taking power away can break a check that depended on it. The checker had to be taught to say no when it can't see. And after moving something, I need to search for everything that still calls it the old way.
