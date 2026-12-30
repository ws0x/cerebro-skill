"""Pictures and one page for people who don't have Excalidraw.

python -I share.py          every diagram of this project, again

Writes to _Share in the diagrams folder: a PNG per diagram, and one web page that holds them all, so it can be sent
as a single file. publish.py keeps both up to date. Run this after you edited a diagram by hand.
The .excalidraw file stays the real diagram. Nothing is sent or uploaded.
"""
import base64
import html
import pathlib
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared as s  # noqa: E402

ASKS = {
    "architecture": "What are the parts and how do they talk?", "structure": "How is the code divided, and what depends on what?",
    "lifecycle": "What happens from start to answer, and when it fails?", "data": "Where does data live, who reads it, how long is it kept?",
    "start": "Where does a new person begin?", "product": "What can people do with it today?",
    "operations": "How does it go live, stay up and recover?", "business": "How does the work move between people?",
    "change": "What does this change touch?", "impact": "What breaks if this is changed or removed?", "audit": "Which design choices will hurt later?", "security": "Who can get in, and what stops them?",
    "performance": "Where does the time go?", "incident": "What went wrong, and why did nothing stop it?", "tests": "Which promises do the tests protect?", "design": "How should we build this, and why?",
    "blueprint": "What are we going to build, for whom, and in which order?", "tickets": "What work is left, and where does each piece stand?", "next": "What is worth doing now, in all projects?",
}
PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name}: diagrams</title>
<style>
body{{margin:0;background:#f8f9fa;color:#1e1e1e;font:16px/1.5 system-ui,sans-serif}}
main{{max-width:1240px;margin:0 auto;padding:40px 20px 80px}}
h1{{font-size:30px;margin:0}} .sub{{color:#5c636a;margin:4px 0 28px}}
nav a{{display:flex;gap:14px;padding:9px 4px;border-top:1px solid #dee2e6;color:inherit;text-decoration:none}}
nav a:hover{{background:#fff}} nav b{{min-width:74px;color:#1d4ed8}} nav span{{color:#5c636a}}
section{{margin-top:48px}} h2{{font-size:21px;margin:0}} p{{margin:2px 0 12px;color:#5c636a}}
img{{display:block;width:100%;height:auto;background:#fff;border:1px solid #dee2e6;border-radius:10px}}
@media(max-width:600px){{nav span{{display:none}}}}
@media print{{section{{break-before:page}}nav{{display:none}}}}
</style></head><body><main>
<h1>{name}</h1><p class="sub">{count}. Dashed means planned, missing or not confirmed. Select a picture to see it in full size.</p>
<nav>{links}</nav>{sections}
</main></body></html>
"""


def update(code, note, only=None, allow=()):
    """Make the pictures (all, or only these files) and the page. Returns the page, or why there is none."""
    folder, there = s.DIAGRAMS / "_Share", s.files(code)
    small = lambda f: s.NOTES / f"{code} proof" / f"{code}-{s.FILE.match(f.name).group(2)}.webp"  # noqa: E731  what the page holds
    sys.path.insert(0, str(s.KIT))
    import render
    wrong, names = [], s.people(s.here()[0], note["name"])
    for f in list(there):  # a person may have typed a phone number into the drawing since it was saved
        number = s.FILE.match(f.name).group(2)
        try:
            words = "\n".join(e["text"] for e in s.json.loads(f.read_text(encoding="utf-8"))["elements"] if e["type"] == "text" and not e.get("isDeleted"))
        except (ValueError, KeyError):
            words = None
        if words is None or (shown := s.private(words, names, [*allow, *note["diagrams"].get(number, {}).get("allow", [])])):
            wrong.append(f"{code}-{number} " + ("can't be read" if words is None else f"shows {shown[0]}. Not exported. Ask the user: take it out, or show it with share.py --allow \"exact text\""))
            there.remove(f)
    held = {f"{f.stem}" for f in s.files(code)} - {f.stem for f in there}
    wanted = [f for f in there if only is None or f in only or not (folder / f"{f.stem}.png").is_file() or not small(f).is_file()]
    folder.mkdir(exist_ok=True)
    older = set()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:  # a failed run leaves the old pictures alone
        wrong += render.render(t, wanted, scale=2, share=True) if wanted else []
        for f in wanted:
            if (made := pathlib.Path(t) / f"{f.stem}.png").is_file():
                small(f).parent.mkdir(parents=True, exist_ok=True)
                s.write(small(f), made.with_suffix(".webp").read_bytes())
                s.write(folder / made.name, made.read_bytes())
            else:
                older.add(f)
    names = {f"{f.stem}.png" for f in there}
    for old in [p for p in folder.glob(f"{code}-*.png") if p.name not in names and p.stem not in held]:
        old.unlink()  # a renamed or deleted diagram
    links, sections = "", ""
    for f in there:
        picture, number = folder / f"{f.stem}.png", s.FILE.match(f.name).group(2)
        if not picture.is_file() or not small(f).is_file():
            continue
        d = note["diagrams"].get(number, {})
        title = html.escape(d.get("name") or f.stem)
        ask, label = html.escape(ASKS.get(d.get("mode"), "")), f"{code}-{number}"
        links += f'<a href="#{label}"><b>{label}</b>{title}<span>{ask}</span></a>'
        data = "data:image/webp;base64," + base64.b64encode(small(f).read_bytes()).decode()
        when = "This picture is older than the diagram: the last one could not be made." if f in older else f"Drawn {d['date']}." if d.get("date") else ""
        sections += (f'<section id="{label}"><h2>{label}: {title}</h2><p>{ask} {when}</p>'
                     f'<img src="{data}" alt="{label}: {title}" onclick="this.style.width=this.style.width?\'\':\'auto\'"></section>')
    if not sections:
        return None, wrong
    page = s.share_page(code, note)
    for old in folder.glob(f"{code} - * - All Diagrams.html"):
        if old != page:
            old.unlink()
    count = sections.count("<section")
    s.write(page, PAGE.format(name=html.escape(note["name"]), count=f"{count} diagram{'s' * (count > 1)}", links=links, sections=sections))
    return page, wrong


def main():
    allow = [b for a, b in zip(sys.argv[1:], sys.argv[2:]) if a == "--allow"]
    if len(sys.argv) != 1 + 2 * len(allow):
        sys.exit(__doc__)
    s.need_folder()
    root, repo = s.here()
    known = s.notes()
    code = s.find(known, root, repo)
    if not code:
        sys.exit("STOP: this project has no code yet. Run project.py new first.")
    if allow:  # the user said yes, so nobody asks again at the next save
        finish = s.my_turn()
        known = s.notes()
        for f in s.files(code):
            text, d = f.read_text(encoding="utf-8"), known[code]["diagrams"].get(s.FILE.match(f.name).group(2))
            if d and (new := [t for t in allow if s.json.dumps(t, ensure_ascii=False)[1:-1] in text and t not in d.get("allow", [])]):
                d["allow"] = d.get("allow", []) + new
        s.save_note(code, known[code])
        finish()
    page, wrong = update(code, known[code], allow=allow)
    for w in wrong:
        print("NO PICTURE:", w)
    print(f"Page: {page}\nPictures: {page.parent}" if page else "No page: there are no pictures yet.")
    sys.exit(bool(wrong) or not page)


if __name__ == "__main__":
    main()
