"""Check that this computer is ready to draw, and choose where the diagrams go.

python -I setup.py                     what is ready and what is missing
python -I setup.py folder "PATH"       save the diagrams there. Makes the folder when it is new
"""
import pathlib
import sys

if sys.version_info < (3, 11):
    sys.exit(f"STOP: Cerebro needs Python 3.11 or newer. This is {sys.version.split()[0]}.")
sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared as s  # noqa: E402

args = sys.argv[1:]
if args[:1] == ["folder"] and len(args) == 2 and args[1].strip():
    folder = pathlib.Path(args[1]).expanduser().resolve()
    if folder.is_file():
        sys.exit(f"STOP: {folder} is a file, not a folder.")
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        sys.exit(f"STOP: can't make {folder}: {e}")
    s.write(s.SETTINGS, s.json.dumps(s.settings() | {"diagrams": str(folder)}, ensure_ascii=False, indent=1) + "\n")
    s.DIAGRAMS = s.diagrams_folder()
elif args:
    sys.exit(__doc__)

sys.path.insert(0, str(s.KIT))
problems = []
print("Python:  ", sys.version.split()[0])
if (s.KIT / "kit.py").is_file() and (s.KIT / "renderer" / "b.js").is_file():
    import render
    print("Kit:     ", s.KIT)
    found = render.browser()
    print("Preview: ", found or "MISSING. Install Edge, Chrome or Chromium, or set CEREBRO_BROWSER to its path")
    problems += [] if found else ["preview"]
else:
    print("Kit:      MISSING. Install the skill again")
    problems.append("kit")
if not s.DIAGRAMS:
    print("Diagrams: NOT CHOSEN. Ask the user where, then run: setup.py folder \"PATH\"")
    problems.append("folder")
elif not s.DIAGRAMS.is_dir():
    print(f"Diagrams: {s.DIAGRAMS} IS NOT THERE. Is the drive connected?")
    problems.append("folder")
else:
    print("Diagrams:", s.DIAGRAMS)
print("READY" if not problems else "NOT READY: " + ", ".join(problems))
sys.exit(1 if problems else 0)
