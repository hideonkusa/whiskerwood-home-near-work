"""Send a Python script to the running editor (via ue_watcher) and print its output.

Usage: python uerun.py script.py   |   python uerun.py -c "print(1)"
"""
import os, sys, time, uuid

BASE = os.path.dirname(os.path.abspath(__file__))
INBOX = os.path.join(BASE, "ue_inbox")
OUTBOX = os.path.join(BASE, "ue_outbox")


def run(code, timeout=300):
    code = f"TOOLS_DIR = {BASE!r}\n" + code  # lets job scripts find ue_lib.py
    name = "job_" + uuid.uuid4().hex[:8]
    tmp = os.path.join(INBOX, name + ".tmp")
    with open(tmp, "w", encoding="utf8") as f:
        f.write(code)
    os.replace(tmp, os.path.join(INBOX, name + ".py"))
    out = os.path.join(OUTBOX, name + ".out")
    t0 = time.time()
    while not os.path.exists(out):
        if time.time() - t0 > timeout:
            raise TimeoutError("editor did not pick up " + name)
        time.sleep(0.2)
    time.sleep(0.1)
    text = open(out, encoding="utf8").read()
    os.remove(out)
    return text


if __name__ == "__main__":
    if sys.argv[1] == "-c":
        code = sys.argv[2]
    else:
        code = open(sys.argv[1], encoding="utf8").read()
    print(run(code))
