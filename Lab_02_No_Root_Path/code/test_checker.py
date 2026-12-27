# Tests the path rules. Run as a normal user (not root): python3 core/checker/test_checker.py
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checker

if os.geteuid() == 0:
    sys.exit("run as a normal user: root can enter every folder")
top = os.path.realpath(tempfile.mkdtemp())
checker.ROOT = root = os.path.join(top, "agents")
os.makedirs(os.path.join(root, "locked"))
open(os.path.join(root, "ok.txt"), "w").close()
os.symlink("/etc/hostname", os.path.join(root, "out"))
os.symlink("/etc/hostname", os.path.join(root, "locked", "hidden"))
os.symlink("loop", os.path.join(root, "loop"))
os.symlink("missing/../locked/hidden", os.path.join(root, "detour"))
os.chmod(os.path.join(root, "locked"), 0)

failures = 0
for name, target, want in [
        ("normal file", "ok.txt", "ALLOW"),
        ("new file", "new/file.txt", "ALLOW"),
        ("shortcut out", "out", "BLOCK"),
        ("shortcut hidden in a locked folder", "locked/hidden", "BLOCK"),
        ("detour into the locked folder", "detour", "BLOCK"),
        ("shortcut loop", "loop", "BLOCK"),
        ("dot-dot out", "../../etc/hostname", "BLOCK")]:
    got = checker.decide("read", target)[0]
    failures += got != want
    print("PASS" if got == want else "FAIL", "-", name, got)

os.chmod(os.path.join(root, "locked"), 0o700)
print("failures:", failures)
sys.exit(1 if failures else 0)
