"""Run a drawing script, check the layout and make a preview, in one step.

python -I draw.py ABC-05.py [ABC-06.py ...]     writes ABC-05.excalidraw and ABC-05.png beside each script

A drawing script holds `from kit import *`, the drawing, and one d.save("ABC-05.excalidraw"). It is kept beside the
diagram and runs again at the next update, maybe from a shared folder. So it can draw and do sums, and nothing else.
"""
import ast
import builtins
import faulthandler
import math
import os
import pathlib
import re
import string
import subprocess
import sys
import threading
import types

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared as s  # noqa: E402

SAFE = "abs all any bool dict divmod enumerate filter float frozenset int isinstance len list map max min print range reversed round set sorted str sum tuple zip ValueError".split()
INSIDE = re.compile(r"_|(gi|cr|ag|tb|co|f)_|mro$")  # attributes that lead out of the drawing and into Python itself


def plain(text):
    """A format text that only puts values in. {0.name} and {0[key]} can reach inside things."""
    try:
        return isinstance(text, str) and all(not re.search(r"[.\[]", name or "") and plain(spec or "") for _, name, spec, _ in string.Formatter().parse(text))
    except ValueError:
        return False


def refuse(tree):
    """Why this is not a plain drawing script, or None."""
    for n in ast.walk(tree):
        line = f"line {getattr(n, 'lineno', '?')}: "
        if isinstance(n, ast.Import) and any(a.name != "math" for a in n.names) or isinstance(n, ast.ImportFrom) and (n.module not in ("kit", "math") or n.level):
            return line + "it may import only kit and math. No sys.path line is needed"
        if isinstance(n, ast.alias) and n.name.startswith("_"):  # math.__loader__ opens every other module
            return line + "names like that are not for drawing"
        if isinstance(n, ast.Match):
            return line + "use if instead of match"  # a pattern can reach a hidden name without writing it as one
        if isinstance(n, ast.Attribute) and INSIDE.match(n.attr) or isinstance(n, ast.Name) and n.id.startswith("__"):
            return line + "names like that are not for drawing"
        if isinstance(n, ast.Attribute) and n.attr in ("format", "format_map") and not (isinstance(n.value, ast.Constant) and plain(n.value.value)):
            return line + "use an f-string here"
        if isinstance(n, ast.Name) and hasattr(builtins, n.id) and n.id not in SAFE:
            return line + f"{n.id} is not available in a drawing"


def make(script, folder):
    """Run the script and write its one drawing to the folder. Stops with a reason when that fails."""
    try:
        tree = ast.parse(script.read_text(encoding="utf-8-sig"), str(script))
    except (OSError, SyntaxError, ValueError) as e:
        sys.exit(f"STOP: can't read {script}: {e}")
    if why := refuse(tree):
        sys.exit(f"STOP: {script.name} {why}.")
    if str(s.KIT) not in sys.path:
        sys.path.insert(0, str(s.KIT))
    import kit
    made = []

    class Sheet(kit.D):
        def save(self, name):
            if pathlib.PurePath(name).name != name or not name.endswith(".excalidraw") or "\\" in name or ":" in name:
                raise ValueError("save with a plain name, such as ABC-05.excalidraw")
            made.append(folder / name)
            super().save(str(made[-1]))

    tools = types.ModuleType("kit")
    tools.__dict__.update({n: getattr(kit, n) for n in kit.__all__} | {"D": Sheet, "__all__": kit.__all__})
    numbers = types.ModuleType("math")  # only what is public, so nothing in it leads further
    numbers.__dict__.update({n: getattr(math, n) for n in dir(math) if not n.startswith("_")})
    names = {n: getattr(builtins, n) for n in SAFE} | {"__import__": lambda name, *_: {"kit": tools, "math": numbers}[name]}
    folder.mkdir(parents=True, exist_ok=True)
    limit = int(os.environ.get("CEREBRO_PATIENCE") or 60)

    def stop():
        print(f"STOP: {script.name} ran for {limit} seconds without an end. Is there a loop that never stops?", flush=True)
        os._exit(1)
    clock = threading.Timer(limit, stop)
    clock.daemon = True
    clock.start()
    faulthandler.dump_traceback_later(limit + 2, exit=True)  # one long calculation never lets the clock above speak
    try:
        exec(compile(tree, str(script), "exec"), {"__builtins__": names, "__name__": "drawing"})
    except Exception as e:  # the script is the user's drawing: name the line, not our own stack
        at = e.__traceback__
        lines = []
        while at:
            if at.tb_frame.f_code.co_filename == str(script):
                lines.append(at.tb_lineno)
            at = at.tb_next
        sys.exit(f"STOP: {script.name} line {lines[-1] if lines else '?'}: {type(e).__name__}: {e}")
    finally:
        clock.cancel()
        faulthandler.cancel_dump_traceback_later()
    if len(made) != 1:
        sys.exit(f"STOP: {script.name} saved {len(made)} drawings. One script makes one.")
    return made[0]


def check(drawing):
    """The layout check. Returns (fine, what it said)."""
    r = subprocess.run([sys.executable, "-X", "utf8", str(s.KIT / "check.py"), str(drawing)], capture_output=True, text=True, encoding="utf-8")
    return r.returncode == 0 and "PROBLEMS: 0" in r.stdout, r.stdout + r.stderr


def main():
    scripts = [pathlib.Path(a).resolve() for a in sys.argv[1:]]
    if not scripts:
        sys.exit(__doc__)
    fine, drawings = True, [make(script, script.parent) for script in scripts]
    for drawing in drawings:
        good, said = check(drawing)
        fine &= good
        print(said.strip())
    for folder in dict.fromkeys(d.parent for d in drawings):  # one browser start for all of them
        r = subprocess.run([sys.executable, "-X", "utf8", str(s.KIT / "render.py"), str(folder), *(str(d) for d in drawings if d.parent == folder)], capture_output=True, text=True, encoding="utf-8")
        print("Look at:\n" + r.stdout.strip() if r.returncode == 0 else (r.stdout + r.stderr).strip()[-600:])
    sys.exit(not fine)


if __name__ == "__main__":
    main()
