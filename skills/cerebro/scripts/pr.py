"""Put a diagram in a comment on a GitHub pull request. Only when the user asked for it.

python -I pr.py 123 05            shows the comment and who will be able to see it. Sends nothing
python -I pr.py 123 05 --post     sends it. A second time it changes the same comment

Needs GitHub's own program, gh, signed in. The picture is stored in the repository under refs/cerebro/diagrams.
That is not a branch: it starts no build and does not show up in the branch list.
"""
import base64
import json
import pathlib
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import share  # noqa: E402
import shared as s  # noqa: E402

REF = "cerebro/diagrams"


def api(path, body=None, method=None, missing_ok=False):
    """One call to GitHub through gh, which holds the login."""
    args = ["gh", "api", path] + (["--method", method] if method else []) + (["--input", "-"] if body is not None else [])
    try:
        r = subprocess.run(args, input=json.dumps(body) if body is not None else None, capture_output=True, text=True, encoding="utf-8", timeout=90)
    except FileNotFoundError:
        sys.exit("STOP: this needs GitHub's program gh. Install it and run: gh auth login")
    except subprocess.TimeoutExpired:
        sys.exit(f"STOP: GitHub gave no answer for {path}")
    if r.returncode:
        if missing_ok and "404" in r.stderr:
            return None
        sys.exit(f"STOP: GitHub refused {path}: {r.stderr.strip()[:300]}")
    return json.loads(r.stdout) if r.stdout.strip() else None


def comment(label, note, d, picture, mark):
    lines = [mark, f"### {label}: {note['name']}, {d['name'].lower()}", "", f"![{label}: {d['name']}]({picture})", ""]
    proof = s.NOTES / f"{label[:3]} proof" / f"{label}.md"
    rows = s.read_proof(proof.read_text(encoding="utf-8")) if proof.is_file() else {}
    if rows:
        cell = lambda t: t.replace("|", "\\|")  # noqa: E731
        lines += ["<details><summary>Proof for each part</summary>", "", "| Part | Proof |", "|---|---|"]
        lines += [f"| {cell(k)} | {cell(v)} |" for k, v in rows.items()] + ["", "</details>", ""]
    return "\n".join(lines + [f"Drawn from commit {d['commit'][:7]} on {d['date']} with [Cerebro](https://github.com/ws0x/cerebro-skill). It explains the change, it doesn't approve it."])


def main():
    args = [a for a in sys.argv[1:] if a != "--post"]
    if len(args) != 2 or not all(a.isdigit() for a in args):
        sys.exit(__doc__)
    s.need_folder()
    root, repo = s.here()
    known = s.notes()
    code = s.find(known, root, repo)
    if not code or args[1] not in known[code]["diagrams"]:
        sys.exit("STOP: no saved diagram with that number in this project.")
    if "github.com" not in s.git("remote", "get-url", "origin", cwd=root):
        sys.exit("STOP: this project is not on GitHub.")
    note, label = known[code], f"{code}-{args[1]}"
    d, file = note["diagrams"][args[1]], next((f for f in s.files(code) if s.FILE.match(f.name).group(2) == args[1]), None)
    if not file:
        sys.exit("STOP: the diagram's file is gone.")
    pull = api(f"repos/{repo}/pulls/{args[0]}")
    print(f"Pull request: {repo}#{args[0]}, {pull['title']} ({pull['state']})")
    print("Who can see it:", "people with access to this private repository" if pull["base"]["repo"]["private"] else "EVERYONE. This repository is public")
    if pull["head"]["sha"] != d["commit"]:
        print(f"LOOK: the diagram is from commit {d['commit'][:7]}, the pull request is now at {pull['head']['sha'][:7]}. Is it still right?")
    mark = f"<!-- cerebro {label} -->"
    if "--post" not in sys.argv:
        print("\n" + comment(label, note, d, "the picture", mark) + "\n\nNOT SENT. Show this to the user. Add --post after their yes.")
        return
    page, wrong = share.update(code, note, [file])
    picture = s.DIAGRAMS / "_Share" / f"{file.stem}.png"
    if wrong or not picture.is_file():
        sys.exit("STOP: no picture, so nothing was sent. " + "; ".join(wrong))
    blob = api(f"repos/{repo}/git/blobs", {"content": base64.b64encode(picture.read_bytes()).decode(), "encoding": "base64"})
    old = api(f"repos/{repo}/git/ref/{REF}", missing_ok=True)
    before = old and old["object"]["sha"]
    path = f"pr-{args[0]}/{label}.png"
    tree = {"tree": [{"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]}]}
    if before:
        tree["base_tree"] = api(f"repos/{repo}/git/commits/{before}")["tree"]["sha"]
    tree = api(f"repos/{repo}/git/trees", tree)
    who = {"name": "Cerebro", "email": "cerebro@localhost"}  # not the user's address
    commit = api(f"repos/{repo}/git/commits", {"message": f"{label} for pull request {args[0]}", "tree": tree["sha"], "parents": [before] if before else [], "author": who, "committer": who})
    if before:
        api(f"repos/{repo}/git/refs/{REF}", {"sha": commit["sha"]}, "PATCH")
    else:
        api(f"repos/{repo}/git/refs", {"ref": f"refs/{REF}", "sha": commit["sha"]})
    body = {"body": comment(label, note, d, f"https://github.com/{repo}/blob/{commit['sha']}/{path}?raw=true", mark)}
    me, page = api("user")["login"], 1
    while found := api(f"repos/{repo}/issues/{args[0]}/comments?per_page=100&page={page}"):
        if ours := next((c for c in found if c["body"].startswith(mark) and c["user"]["login"] == me), None):
            print("Changed:", api(f"repos/{repo}/issues/comments/{ours['id']}", body, "PATCH")["html_url"])
            return
        page += 1
    print("Posted:", api(f"repos/{repo}/issues/{args[0]}/comments", body)["html_url"])


main()
