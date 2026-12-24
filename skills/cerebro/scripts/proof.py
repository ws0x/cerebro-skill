"""Show each line a proof file points to, beside the card or arrow it should prove. Run it inside the project.

python -I proof.py ABC-05.md

Read it like a stranger: does this line, or this answer of the user, really show that? Files without a line number are only named. Give them one.
"""
import pathlib
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared as s  # noqa: E402

SECRET = re.compile(r"(^|/)(\.env[^/]*|[^/]*\.(pem|key|p12|pfx|keystore|jks)|id_(rsa|ed25519)|credentials[^/]*|secrets?\.[^/]*)$", re.I)


def shown(root, proof):
    """The cited lines. At most 6 for each place, and nothing from files that hold keys."""
    out = []
    for path in dict.fromkeys(s.cited(proof, root)[0]):
        spans = [(int(a), int(b or a)) for a, b in re.findall(re.escape(path) + r"`?:(\d+)(?:-(\d+))?", proof)]
        for said in re.findall(re.escape(path) + r"`?\s+lines?\s+(\d+(?:(?:\s*(?:,|-|to|and)\s*)+\d+)*)", proof):
            spans += [(int(a), int(b or a)) for a, b in re.findall(r"(\d+)(?:\s*(?:-|to)\s*(\d+))?", said)]
        if not spans or SECRET.search(path):
            out.append(f"{path}  ({'not opened' if SECRET.search(path) else 'no line given'})")
            continue
        lines = (root / path).read_text(encoding="utf-8", errors="replace").splitlines()
        for a, b in spans:
            out += [f"{path}:{n}  {lines[n - 1].strip()[:150]}" for n in range(a, min(b, a + 5) + 1) if 0 < n <= len(lines)]
            out += [f"  and {b - a - 5} more lines"] if b > a + 5 else []
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root, repo = s.here()
    code = s.find(s.notes(), root, repo) if s.DIAGRAMS and s.NOTES.is_dir() else None
    told = list((s.blueprint(code).get("answers") or {}).items()) if code else []
    try:
        proof = s.read_proof(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    except OSError as e:
        sys.exit(f"STOP: can't read {sys.argv[1]}: {e}")
    bad = 0
    for title, line in proof.items():
        why = s.weak(line, root, {t for t, q in proof.items() if not q.lower().startswith("same as")}) if s.DIAGRAMS else None
        bad += bool(why)
        print(f"\n{title}" + (f"\n  WEAK: {why}" if why else ""))
        print("\n".join("  " + x for x in shown(root, line)) or "  " + line)
        for n in s.answers(line) if told and line.lower().startswith("from you") else []:
            print(f"  answer {n}: {' '.join(told[n - 1])}" if 1 <= n <= len(told) else f"  there is no answer {n}")
    sys.exit(bad > 0)


main()
