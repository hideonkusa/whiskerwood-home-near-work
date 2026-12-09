# Runs inside the Unreal editor: executes *.py files dropped into INBOX on the game thread
# and writes their output to OUTBOX/<name>.out. Started with -ExecutePythonScript.
import io, os, traceback, contextlib
import unreal

BASE = os.path.dirname(os.path.abspath(__file__))
INBOX = os.path.join(BASE, "ue_inbox")
OUTBOX = os.path.join(BASE, "ue_outbox")
os.makedirs(INBOX, exist_ok=True)
os.makedirs(OUTBOX, exist_ok=True)
_state = {"t": 0.0}


def _tick(dt):
    _state["t"] += dt
    if _state["t"] < 0.5:
        return
    _state["t"] = 0.0
    for name in sorted(os.listdir(INBOX)):
        if not name.endswith(".py"):
            continue
        src = os.path.join(INBOX, name)
        try:
            code = open(src, encoding="utf8").read()
        except OSError:
            continue
        os.remove(src)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            try:
                exec(compile(code, name, "exec"), {"unreal": unreal, "__name__": "__ue_inbox__"})
                print("<<OK>>")
            except Exception:
                traceback.print_exc()
                print("<<ERROR>>")
        with open(os.path.join(OUTBOX, name[:-3] + ".out"), "w", encoding="utf8") as f:
            f.write(buf.getvalue())


unreal.register_slate_post_tick_callback(_tick)
unreal.log("ue_watcher: watching " + INBOX)
