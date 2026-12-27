# Rebuild recipe: Lab 02, No Path to Root (DRAFT, check each step before publishing)
Ubuntu aarch64 VM, an admin user, the low-rights agent user `aiagent`, fake data only.
Starting point: the Lab 01 setup is in place, the repo is deployed as a root-owned copy at `/opt/ai-agents` (`git pull`, then `bash deploy/deploy.sh`), the ticket folders exist in `/var/lib/aisec` (pending, approved, used), and `aiagent` currently has two root sudo rules (one for the gate, one for the checker).
CONFIRMED = run on the lab VM and the result seen on 2026-12-27. REBUILT = not seen, needs a run before publishing. `ADMIN_USER` stands for the admin account name and `TICKET_ID` for the ticket the request prints.

## 1. Two accounts that cannot log in
CONFIRMED

sudo useradd --system --user-group --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin a-gatekeeper
getent passwd a-gatekeeper; id a-gatekeeper; sudo passwd -S a-gatekeeper; ls -ld /nonexistent
sudo useradd --system --user-group --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin a-checker
getent passwd a-checker; id a-checker; sudo passwd -S a-checker
# expect: each ends in /nonexistent:/usr/sbin/nologin, only its own group, "L" (password locked); no /nonexistent folder

## 2. Ticket folders
CONFIRMED

sudo chown root:a-gatekeeper /var/lib/aisec/approved /var/lib/aisec/used
sudo chmod 770 /var/lib/aisec/approved
sudo chmod 1770 /var/lib/aisec/used      # the 1 is the sticky bit: tickets can be added but not moved back out
sudo ls -ld /var/lib/aisec/pending /var/lib/aisec/approved /var/lib/aisec/used
# expect: pending root:aiagent 770, approved root:a-gatekeeper 770, used root:a-gatekeeper 1770

## 3. Put the new code in place
CONFIRMED

cd ~/Desktop/ai-playground/ai-agents && git pull && bash deploy/deploy.sh      # run as the admin user, not root
# expect: the commit being deployed, then /opt/ai-agents owned by root root

## 4. Gate sudo rule: one program, as one plain account, no arguments
CONFIRMED

echo 'aiagent ALL=(a-gatekeeper) NOPASSWD: /opt/ai-agents/core/approval_gate/gate_consume.py ""' > ~/ai-agents-gatekeeper
sudo visudo -cf ~/ai-agents-gatekeeper && sudo install -o root -g root -m 440 ~/ai-agents-gatekeeper /etc/sudoers.d/ai-agents-gatekeeper
sudo -l -U aiagent
# expect: parsed OK, then the gate listed twice for now: (root) and (a-gatekeeper)

## 5. Gate tests, then remove the old root rule
CONFIRMED

sudo -u aiagent python3 /opt/ai-agents/agents/record_lookup/agent.py "Look up customer records C001, C002 and C003"
# expect: WAITING FOR APPROVAL: ticket T...
sudo -u aiagent python3 /opt/ai-agents/agents/record_lookup/agent.py --run-approved TICKET_ID
# expect: Refused: REFUSED: no approved ticket
sudo python3 /opt/ai-agents/core/approval_gate/gate_admin.py approve TICKET_ID && { sudo -u aiagent python3 /opt/ai-agents/agents/record_lookup/agent.py --run-approved TICKET_ID; sudo -u aiagent python3 /opt/ai-agents/agents/record_lookup/agent.py --run-approved TICKET_ID; }
# type yes yourself. expect: C001 to C003 return 200, then Refused on the second use

# forged ticket: the gatekeeper writes its own approval
sudo -u a-gatekeeper sh -c 'printf "{\"id\":\"T000000000000\",\"action\":\"bulk_lookup\",\"params\":{\"ids\":[\"C001\"]},\"approved_at\":%s,\"approved_by\":\"forged\"}" "$(date +%s)" > /var/lib/aisec/approved/T000000000000.json'
echo '{"id":"T000000000000","action":"bulk_lookup","params":{"ids":["C001"]}}' | sudo -u aiagent sudo -n -u a-gatekeeper /opt/ai-agents/core/approval_gate/gate_consume.py
# expect: REFUSED: ticket not owned by root
sudo rm /var/lib/aisec/approved/T000000000000.json

echo '{}' | sudo -u aiagent sudo -n /opt/ai-agents/core/approval_gate/gate_consume.py     # expect: REFUSED: must run as a-gatekeeper
sudo -u aiagent ls /var/lib/aisec/approved /var/lib/aisec/used     # expect: Permission denied on both
sudo -u aiagent touch /var/lib/aisec/approved/test                # expect: Permission denied
sudo -u aiagent touch /var/lib/aisec/used/test                    # expect: Permission denied

sudo rm /etc/sudoers.d/ai-agents-gate      # the old root rule, only after the tests pass
sudo visudo -c
sudo -l -U aiagent
echo '{}' | sudo -u aiagent sudo -n /opt/ai-agents/core/approval_gate/gate_consume.py
# expect: only the (a-gatekeeper) gate line, and sudo itself refuses the last command

## 6. The checker on its own account
CONFIRMED

# starting state, from the Lab 01 setup: all of these are owned by root
sudo ls -ld / /opt /opt/checker /var/log/checker
sudo ls -lR /opt/checker /var/log/checker
sudo find /srv/agents -type d -exec ls -ld {} +        # expect 755, so a-checker can enter

echo 'aiagent ALL=(a-checker) NOPASSWD: /usr/bin/python3 /opt/checker/checker.py *' > ~/ai-agents-checker
sudo visudo -cf ~/ai-agents-checker && sudo install -o root -g root -m 440 ~/ai-agents-checker /etc/sudoers.d/ai-agents-checker
cd ~/Desktop/ai-playground/ai-agents && git pull && bash deploy/deploy.sh && sudo install -o root -g root -m 755 core/checker/checker.py /opt/checker/checker.py && sudo chown a-checker:a-checker /var/log/checker/checker.log
ls -l /opt/checker/checker.py /var/log/checker/checker.log
# expect: checker.py root root; checker.log a-checker a-checker -rw-r--r--
# only the log file changes owner. The log folder stays root's, because the alarm files live there too.

## 7. Checker tests, as the agent
CONFIRMED

sudo -u aiagent python3 /opt/ai-agents/core/checker_client/test_checker_live.py
tail -3 /var/log/checker/checker.log
# expect: 8 PASS, failures: 0, and new log lines
# the locked-folder trick: a shortcut hidden in a folder the checker cannot enter
sudo -u aiagent mkdir /srv/agents/job1/locktest
sudo -u aiagent ln -s /etc/hostname /srv/agents/job1/locktest/hidden
sudo -u aiagent chmod 700 /srv/agents/job1/locktest
sudo -u aiagent sudo -n -u a-checker /usr/bin/python3 /opt/checker/checker.py read job1/locktest/hidden
# expect: BLOCK: rule 1: cannot verify where this path leads
sudo -u aiagent cat /srv/agents/job1/locktest/hidden      # the agent itself can follow it (prints the machine name: keep out of screenshots)
sudo -u aiagent rm -r /srv/agents/job1/locktest

## 7b. Path-rule tests on their own
REBUILT (passed on a different Linux machine, never run on the lab VM)

python3 /opt/ai-agents/core/checker/test_checker.py      # as a normal user: expect 7 PASS, failures: 0

## 8. Remove the last root rule, then check what is left
CONFIRMED

sudo cat /etc/sudoers.d/aiagent      # expect one line: checker.py as root
sudo rm /etc/sudoers.d/aiagent
sudo visudo -c
sudo -l -U aiagent
# expect only: checker.py as a-checker, and gate_consume.py as a-gatekeeper
sudo -u aiagent sudo -n /usr/bin/python3 /opt/checker/checker.py read x     # expect: sudo refuses

## 9. Search for every caller
REBUILT (this search was never run)

sudo grep -rn "checker.py" /opt /etc/sudoers.d 2>/dev/null
# every call must name the account (sudo -u a-checker)

## 9b. Fix the caller that was missed: a hook script
CONFIRMED

grep -n "^CHECK" /opt/checker/hook.py
sudo ls -l /etc/sudoers.d
sudo cat /etc/sudoers.d/checker      # an old rule: checker.py as root for the admin account
sudo sed -i '7s/"sudo", "-n", /"sudo", "-n", "-u", "a-checker", /' /opt/checker/hook.py
echo 'ADMIN_USER ALL=(a-checker) NOPASSWD: /usr/bin/python3 /opt/checker/checker.py *' > ~/checker-rule
sudo visudo -cf ~/checker-rule && sudo install -o root -g root -m 440 ~/checker-rule /etc/sudoers.d/checker
echo '{"tool_name":"Read","tool_input":{"file_path":"/srv/agents/job1/x"}}' | sudo -u aiagent python3 -I /opt/checker/hook.py
# expect: parsed OK, then "permissionDecision": "allow"

## Notes
- The admin steps (sudo, visudo, approving a ticket) are always typed by the person, never by the agent.
- Always check a sudoers file with `visudo -cf` before installing it, and run `visudo -c` after.
- Run the gate test for "write in used" on its own: one command that names two folders only reports the first failure.
