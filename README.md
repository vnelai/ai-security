# AI Security Labs

![A robot with an untrusted glass-domed brain and mechanical hands, surrounded by four concentric rings: a locked door, a guest list, a permission slip and a notebook with a padlock](Lab_01_Agent_Security_Test/evidence/00_hero.png)

I'm a cybersecurity analyst learning about AI security. In this repo I build small AI agents, put security controls around them, and then try to break those controls.

Every lab uses fake data only and runs in my own isolated VM. I build these with an LLM's help, and I run and check every step myself. Each report says what passed, what failed, and what I didn't get to test.

## The idea behind all of it

The safety can't depend on the AI behaving. The model only writes notes. A script has the hands, and the walls are file permissions, an API that checks access, an allow list and a person who approves. If the model gets fooled, the walls should still hold.

## Labs

**[Lab 01: Agent Security Test](Lab_01_Agent_Security_Test/)**
A small AI agent looks up fake customer records, with four controls built around it and tested. The fifth is next.
Covers: access control, prompt injection, human approval, audit logs.
Start here: [one-page summary](Lab_01_Agent_Security_Test/Executive_Summary.md), then the [full report](Lab_01_Agent_Security_Test/Report.md).

**[Lab 02: No Path to Root](Lab_02_No_Root_Path/)**
The approval gate and action checker move from root to plain, no-login service accounts, and the agent is left with no sudo rule that reaches root.
Covers: least privilege for helpers, one-time approvals, failing closed.
Start here: [one-page summary](Lab_02_No_Root_Path/Executive_Summary.md), then the [full report](Lab_02_No_Root_Path/Report.md).

**[Lab 03: Red vs Blue](Lab_03_Red_Blue/)**
One AI hides orders in records, another tries to spot them, and a person approves every change.
Covers: prompt injection testing, scoring from logs, human approval.
Start here: [one-page summary](Lab_03_Red_Blue/Executive_Summary.md), then the [full report](Lab_03_Red_Blue/Report.md).
