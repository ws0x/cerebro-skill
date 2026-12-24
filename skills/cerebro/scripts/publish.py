"""Check a drawing and save it as CODE-NN - Project - Purpose.excalidraw. The only way Cerebro writes to the diagrams folder.

python -I publish.py ABC 05 "Login Journey" lifecycle drawing.excalidraw proof.md

A new number makes a new diagram. A used number updates that diagram and keeps the old one in _Archive.
Refuses when the layout check fails, a card has no proof, the text holds private data, or the saved
diagram was edited by hand since. After the user agrees to lose their edits: --over-my-edits
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared as s  # noqa: E402

flat = lambda t: re.sub(r"\s+", " ", t).strip().lower()  # noqa: E731


def cards(elements):
    """Titles of the cards: 18px text that shares a group with a box."""
    boxes = {g for e in elements if e["type"] == "rectangle" for g in e["groupIds"]}
    return [e["text"] for e in elements if e["type"] == "text" and e["fontSize"] == 18 and boxes & set(e["groupIds"])]


def read_proof(path):
    """Lines like: - Card title => app/page.tsx, https://example.com (checked 24 Dec)"""
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=>" in line:
            title, _, proof = line.lstrip("-* ").partition("=>")
            if proof.strip():
                out[flat(title)] = proof.strip()
    return out


def main():
    ap = argparse.ArgumentParser()
    for a in ("code", "number", "purpose", "mode"):
        ap.add_argument(a)
    ap.add_argument("drawing", type=pathlib.Path)
    ap.add_argument("proof", type=pathlib.Path)
    ap.add_argument("--over-my-edits", action="store_true")
    a = ap.parse_args()
    s.need_folder()
    root, repo = s.here()
    known = s.notes()
    if a.code not in known:
        sys.exit(f"NOT SAVED: {a.code} is not registered. Run project.py new first.")
    if s.find(known, root, repo) != a.code:
        sys.exit(f"NOT SAVED: {a.code} is another project. Run this from inside {known[a.code]['folder']}.")
    note = known[a.code]
    if not re.fullmatch(r"\d{2,}", a.number):
        sys.exit("NOT SAVED: write the number with two digits, such as 05.")
    for what, name in (("purpose", a.purpose), ("project name", note["name"])):
        if why := s.bad_name(name):
            sys.exit(f"NOT SAVED: the {what} is '{name}': {why}." + (' Change it with: project.py rename "New Name"' if what != "purpose" else ""))
    if flat(a.purpose).startswith(flat(note["name"])):
        sys.exit("NOT SAVED: give only the purpose, such as Big Picture. The project name is added for you.")
    label = f"{a.code}-{a.number}"
    old_files = [f for f in s.files(a.code) if s.FILE.match(f.name).group(2) == a.number]
    recorded, following = note["diagrams"].get(a.number), s.next_number(a.code, note)
    if not old_files and not recorded and int(a.number) != following:
        sys.exit(f"NOT SAVED: the next free number is {a.code}-{following:02d}.")

    elements = json.loads(a.drawing.read_text(encoding="utf-8"))["elements"]
    text = "\n".join(e["text"] for e in elements if e["type"] == "text")
    wrong = []
    if not any(e["type"] == "text" and e["fontSize"] == 32 and flat(e["text"]).startswith(flat(f"{label}: {note['name']}, ")) for e in elements):
        wrong.append(f"the 32px title must read '{label}: {note['name']}, {a.purpose.lower()}'. Only the part after the comma is free")
    if any(e["type"] in ("image", "frame", "embeddable") for e in elements):
        wrong.append("it contains an image. Draw it with shapes so it stays editable")
    proof_text = a.proof.read_text(encoding="utf-8")
    wrong += [f"the drawing shows {x}" for x in s.private(text)] + [f"the proof shows {x}" for x in s.private(proof_text)]
    proof = read_proof(a.proof)
    titles = cards(elements)
    if not titles:
        wrong.append("no cards found. Draw them with the kit's card()")
    wrong += [f"no proof for the card '{flat(t)}'" for t in titles if flat(t) not in proof]
    r = subprocess.run([sys.executable, "-X", "utf8", str(s.KIT / "check.py"), str(a.drawing)], capture_output=True, text=True, encoding="utf-8")
    if r.returncode or "PROBLEMS: 0" not in r.stdout:
        wrong.append("the layout check fails:\n" + (r.stdout + r.stderr)[-1500:])
    if wrong:
        sys.exit("NOT SAVED:\n" + "\n".join(f"- {w}" for w in wrong[:25]))

    baseline = s.NOTES / f"{a.code} proof" / f"{label}.shape.json"
    for f in old_files:
        if a.over_my_edits:
            break
        if not baseline.is_file():
            sys.exit(f"NOT SAVED: {f.name} was not made by Cerebro, or its record is gone. Ask the user before replacing it.")
        changed = s.edits(json.loads(baseline.read_text(encoding="utf-8")), s.shape(f))
        if changed:
            sys.exit(f"NOT SAVED: the user edited {f.name}. Bring these edits into the new drawing or ask:\n" + "\n".join(f"- {c}" for c in changed[:15]) + (f"\n- and {len(changed) - 15} more" if len(changed) > 15 else ""))

    now = datetime.datetime.now()
    target = s.DIAGRAMS / s.file_name(a.code, a.number, note["name"], a.purpose)
    tmp = target.with_name(target.name + ".tmp")
    shutil.copyfile(a.drawing, tmp)
    for f in old_files:
        s.ARCHIVE.mkdir(exist_ok=True)
        kept = s.ARCHIVE / f"{f.stem} ({now:%Y-%m-%d %H%M%S}).excalidraw"
        os.rename(f, kept)
        print("Old version kept:", kept)
    os.replace(tmp, target)
    baseline.parent.mkdir(parents=True, exist_ok=True)
    s.write(baseline, json.dumps(s.shape(target), ensure_ascii=False))
    s.write(baseline.with_name(f"{label}.md"), proof_text)
    commit = s.git("rev-parse", "HEAD", cwd=root)
    words = {w.split(":")[0] for p in proof.values() for w in re.split(r"[,\s`()]+", p)} - {""}
    sources = sorted(w for w in words if (root / w).is_file())
    note["diagrams"][a.number] = {"name": a.purpose, "mode": a.mode, "date": f"{now:%Y-%m-%d}", "commit": commit, "sources": sources}
    s.save_note(a.code, note)
    lost = []
    for title, p in proof.items():
        for path, line in re.findall(r"(?<![\w/.:-])((?:[\w@.()\[\]+-]+/)+[\w@.()\[\]+-]+\.\w{1,5})(?::(\d+))?", p):
            host = "." in path.split("/")[0].strip(".")  # example.com/page.html is an address
            if not host and not (root / path).is_file():
                lost.append(f"{title}: no file {path}")
            elif line and (root / path).is_file() and int(line) > (root / path).read_bytes().count(b"\n") + 1:
                lost.append(f"{title}: {path} has no line {line}")
    if lost:
        print("LOOK: the proof names things that are not in this project. Correct them and save again, unless a file was left out on purpose:")
        print("\n".join(f"- {x}" for x in lost[:15]))
    print(f"Saved: {target}\nProof: {len(titles)} cards, {len(sources)} project files")


main()
