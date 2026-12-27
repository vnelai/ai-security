# Lab 02: No Path to Root, in one page

## What I did

My AI agent has to go through two small programs before anything risky: one asks a person for approval, and one checks the action. Both used to run as root, the account that can do anything on the machine. I moved each one to its own plain account that can't log in. Then I removed the agent's root permissions for them and tried to break the result. All data is fake, in an isolated VM.

## Why it matters

The agent couldn't edit those programs, but it could run them with full power. If one of them had a flaw, someone could use it to take over the machine. Now a flaw would only reach what that one account owns.

## What happened when I tried to break it

- Running a request without approval was refused.
- An approval worked once. The second try was refused.
- A fake approval written by the gate's own account was rejected.
- The agent couldn't run the gate as root or look in the ticket folders.
- A shortcut hidden in a locked folder was blocked.

## What I had to fix

A checker without root couldn't see inside locked folders, so it could have been fooled. It now blocks anything it can't verify. I also found a hook script that was still calling the checker as root.

## What I didn't prove

I ran each test only once or twice, on one machine. An admin account can still approve anything. The checker isn't connected to every agent, and its log has no size limit.
