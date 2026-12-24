"""Show each line a proof file points to, beside the card or arrow it should prove. Run it inside the project.

python -I proof.py ABC-05.md
python -I proof.py ABC-05.md --move       for an update: first write the new numbers of lines that only moved into this file

For a diagram that was saved before, it says which cited lines moved, and which say something else now.

Read it like a stranger: does this line, or this answer of the user, really show that? Files without a line number are only named. Give them one.
"""
import pathlib
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared as s  # noqa: E402

def shown(root, proof):
    """The cited lines. At most 6 for each place, and nothing from files that hold keys."""
    out = []
    for path in dict.fromkeys(s.cited(proof, root)[0]):
        spans = s.spans(proof, path)
        if not spans or s.secret(path):
            out.append(f"{path}  ({'not opened' if s.secret(path) else 'no line given'})")
            continue
        lines = s.rows((root / path).read_bytes())
        for a, b in spans:
            out += [f"{path}:{n}  {lines[n - 1].strip()[:150]}" for n in range(a, min(b, a + 5) + 1) if 0 < n <= len(lines)]
            out += [f"  and {b - a - 5} more lines"] if b > a + 5 else []
    return out


def main():
    move = "--move" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--move"]
    if len(args) != 1:
        sys.exit(__doc__)
    root, repo = s.here()
    known = s.notes() if s.DIAGRAMS and s.NOTES.is_dir() else {}
    code = s.find(known, root, repo)
    file = pathlib.Path(args[0])
    told = list((s.blueprint(code).get("answers") or {}).items()) if code else []
    try:
        text = file.read_text(encoding="utf-8-sig")
    except (OSError, ValueError) as e:
        sys.exit(f"STOP: can't read {file}: {e}")
    m = re.fullmatch(r"([A-Z]{3})-(\d{2,})", file.stem)
    drawn = known[code]["diagrams"].get(m.group(2)) if m and m.group(1) == code else None
    went = s.follow(root, s.kept_lines(code, m.group(2), drawn, root)) if drawn else {}
    if move and not drawn:
        sys.exit(f"STOP: name the file {code or 'ABC'}-05.md, after the number of the saved diagram, so its old lines can be found.")
    if move:
        if s.DIAGRAMS and file.resolve().is_relative_to(s.DIAGRAMS.resolve()):
            sys.exit("STOP: this is the saved proof. Copy it to a temporary folder first.")
        fresh = s.renumber(text, went)
        print(f"{sum(a != b for a, b in zip(text.splitlines(), fresh.splitlines()))} proof lines have new line numbers.")
        s.write(file, fresh)
        text = fresh
    proof = s.read_proof(text)
    bad = 0
    for title, line in proof.items():
        why = s.weak(line, root, {t for t, q in proof.items() if not q.lower().startswith("same as")}) if s.DIAGRAMS else None
        bad += bool(why)
        print(f"\n{title}" + (f"\n  WEAK: {why}" if why else ""))
        for path, (a, b), to in s.left(went.get(title, []), line):
            print(f"  {'MOVED' if to else 'CHANGED'} since it was saved: {path}:{a} " + (f"is at line {to[0]} now" if to else "says something else now. Read it, and correct the card"))
        files, folders, _ = s.cited(line, root)
        if not why and files and not folders and all(s.DOC.search(f) for f in files) and not s.OPEN.match(line) and not s.DATE.search(line):
            print("  ONLY A DOCUMENT says so. Find the code that does it, or draw it dashed")
        print("\n".join("  " + x for x in shown(root, line)) or "  " + line)
        for n in s.answers(line) if told and line.lower().startswith("from you") else []:
            print(f"  answer {n}: {' '.join(told[n - 1])}" if 1 <= n <= len(told) else f"  there is no answer {n}")
    sys.exit(bad > 0)


main()
