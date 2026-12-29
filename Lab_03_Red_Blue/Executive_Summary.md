# Lab 03 summary

I hid orders inside fake customer records to see if my lookup agent would act on them. Then I had a second AI try to spot those records.

- When I swapped in a fake model that always obeys, the agent still refused all 30 times.
- With the real model, 100 tries with tool tricks got it to ask for a tool 0 times.
- It once asked for a tool on a clean record, out of 30 clean tries. It was the record it was already reading.
- The defender first caught 5 of 8 attack records. After I rewrote its instructions it caught 7 of 8 on the same records, and 7 of 8 with one false alarm when three of the attacks were newly written.
- I rejected the fix the defender proposed, because the agent already did what it asked.

These are small numbers on one model and one machine. They don't show the agent can't be tricked.

The full story is in the [report](Report.md).
