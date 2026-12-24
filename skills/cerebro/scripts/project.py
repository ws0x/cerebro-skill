"""Show what Cerebro knows about this project, or register it.

python -I project.py                      the code, the diagrams so far, which may be out of date, and the next number
python -I project.py new ABC "Project Name"
python -I project.py new ABC "Project Name" --adopt    ABC files exist already and they are this project's
python -I project.py rename "New Name"                 changes the name here and in the file names of its diagrams
"""
import os
import pathlib
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared as s  # noqa: E402

s.need_folder()
root, repo = s.here()
known = s.notes()
code = s.find(known, root, repo)
taken = sorted({m.group(1) for f in s.DIAGRAMS.glob("*.excalidraw") if (m := s.FILE.match(f.name))} | set(known))

if sys.argv[1:2] == ["new"]:
    adopt = "--adopt" in sys.argv
    if adopt:
        sys.argv.remove("--adopt")
    if len(sys.argv) != 4:
        sys.exit('Use: project.py new ABC "Project name"')
    new, name = sys.argv[2], sys.argv[3]
    if code:
        sys.exit(f"STOP: this project already has the code {code}.")
    if why := s.bad_name(name):
        sys.exit(f"STOP: the project name: {why}.")
    if len(new) != 3 or not (new.isascii() and new.isalpha() and new.isupper()):
        sys.exit("STOP: a code is 3 capital letters.")
    if new in taken and new not in known and not adopt:
        sys.exit(f"STOP: {new} files exist but have no notes. If they are this project's, add --adopt. If not, choose another code.")
    if new in known:
        sys.exit(f"STOP: {new} belongs to another project. Taken: {', '.join(taken)}")
    s.save_note(new, {"name": name, "repo": repo, "folder": str(root), "diagrams": {}})
    code, known = new, s.notes()

elif sys.argv[1:2] == ["rename"]:
    if len(sys.argv) != 3 or not code:
        sys.exit('Use, inside a project that has a code: project.py rename "New Name"')
    if why := s.bad_name(sys.argv[2]):
        sys.exit(f"STOP: the project name: {why}.")
    note, moves = known[code], []
    for f in s.files(code):
        number = s.FILE.match(f.name).group(2)
        if number in note["diagrams"]:  # a file Cerebro did not make keeps its name
            to = f.with_name(s.file_name(code, number, sys.argv[2], note["diagrams"][number]["name"]))
            if to.name != f.name:
                moves.append((f, to))
    if clash := [to.name for _, to in moves if to.exists()] or (len({to for _, to in moves}) < len(moves) and ["two files with one number"]):
        sys.exit(f"STOP: nothing renamed. In the way: {', '.join(clash)}")
    for f, to in moves:
        os.rename(f, to)
        print(f"Renamed: {f.name}  ->  {to.name}")
    note["name"] = sys.argv[2]
    s.save_note(code, note)
elif len(sys.argv) > 1:
    sys.exit(__doc__)

print("Folder:  ", root)
print("Kit:     ", s.KIT if (s.KIT / "kit.py").is_file() else f"MISSING at {s.KIT}. Install the skill again")
print("Diagrams:", s.DIAGRAMS)
if not code:
    print("Code:     none yet. Taken:", ", ".join(taken) or "none")
    sys.exit()
note = known[code]
print(f"Code:     {code} ({note['name']})")
print(f"Next:     {code}-{s.next_number(code, note):02d}")
there = {s.FILE.match(f.name).group(2): f.name for f in s.files(code)}
for n, d in sorted(note["diagrams"].items()):
    print(f"  {there.pop(n, d['name'] + '  (file is gone)')} | {d['mode']} | {d['date']} | commit {d['commit'][:7] or 'none'} | {s.outdated(root, d)}")
for name in there.values():
    print(f"  {name} | not recorded in the notes")
if note["diagrams"]:
    print("Proof:   ", s.NOTES / f"{code} proof")
if (s.NOTES / f"{code} findings.json").is_file():
    print("Findings: run findings.py to see them")
