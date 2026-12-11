# AI Security Labs

I'm a cybersecurity analyst moving into AI security. This repo is where I learn it in public: I build a small AI agent, put security controls around it, and then try to break those controls.

Every lab uses fake data only and runs in my own isolated VM. I build these with an LLM's help, and I run and check every step myself. Each report says what passed, what failed, and what I didn't get to test.

## Labs

**[Lab 01: Agent Security Test](Lab_01_Agent_Security_Test/)**
A small AI agent looks up fake customer records. I built walls around it (least privilege, prompt injection defence, a human approval step, logs it can't edit) and tested each one. Four of five controls are built and tested. The fifth is next.

**Lab 02 (planned):** a red team agent attacks and a blue team agent proposes fixes, with a human approving every change.

## The idea behind all of it

The safety can't depend on the AI behaving. The model only writes text. A script has the hands, and the walls are file permissions, an API that checks access, an allow list and a person who approves. If the model gets fooled, the walls should still hold.
