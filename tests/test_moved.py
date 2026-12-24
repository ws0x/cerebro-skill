"""What moved since a diagram was drawn: python -X utf8 tests/test_moved.py"""
from saved import *
# --- what moved since
def state(n="03"): o=run("project.py")[1];return next((l for l in o.splitlines() if l.strip().startswith(f"TST-{n}")),o)
w("src/b/x.ts","let a = 1\nlet b = 2\n")
c,o=pub("03",A+","+B,"- Aa => src/b/x.ts\n- Bb => src/app/");ok("ready to compare",c==0 and state().endswith("its files are unchanged"),o+state())
w("src/b/x.ts","// why\r\n\r\n/* long\r\n story */\r\nlet a = 1\r\nlet b = 2\r\n");ok("comments, blank lines and line ends don't count",state().endswith("its files are unchanged"),state())
w("src/b/x.ts","let a = 1 // why\nlet b = 3\n");ok("a real change counts","LOOK AGAIN: 1 of 1 files changed: src/b/x.ts" in state(),state())
w("src/b/x.ts","// @ts-nocheck\nlet a = 1\nlet b = 2\n");ok("a comment with an effect counts","LOOK AGAIN" in state(),state())
w("src/b/x.ts","let a = 1\nlet b = 2\n");w("src/b/new.ts","1");w("src/b/new.test.ts","1");w("src/b/pic.png","1");ok("new file beside",state().endswith("its files are unchanged, but new beside them: src/b/new.ts"),state())
w("src/app/cart/page.tsx","1");ok("new file in a folder it shows","LOOK AGAIN: new in a folder it shows: src/app/cart/page.tsx" in state(),state())
(P/"src/app/cart/page.tsx").unlink();(P/"src/app/(shop)/[id]/page.tsx").unlink();ok("gone from a folder it shows","gone from a folder it shows: src/app/(shop)/[id]/page.tsx" in state(),state())
(P/"src/b/x.ts").unlink();ok("deleted file","src/b/x.ts (gone)" in state(),state())
sys.path.insert(0,str(SK/"scripts"));os.environ["CEREBRO_HOME"]=str(T/"home");import shared as sh
same=lambda n,a,b: sh.meaning(n,a.encode())==sh.meaning(n,b.encode())
ok("meaning: python indent counts",not same("a.py","if x:\n  a\n  b\n","if x:\n  a\nb\n"))
ok("meaning: text in a template counts",not same("a.ts","x=`\n// one\n`","x=`\n// two\n`") and not same("a.py",'x="""\n# one\n"""','x="""\n# two\n"""'))
ok("meaning: headings in notes count",not same("a.md","# One\n","# Two\n"));ok("meaning: code after a comment counts",not same("a.ts","/* x */ let a=1","/* x */ let a=2"));ok("meaning: an address counts",not same("a.ts",'u="http://a"','u="http://b"'))
# an older note without fingerprints still works, and now sees route folders
note=json.loads(nf.read_text("utf-8"));git("add","-A");git("commit","-qm","m2");w("src/app/(shop)/p.tsx","1\n");git("add","-A");git("commit","-qm","m3")
head=subprocess.run(["git","rev-parse","HEAD"],cwd=P,capture_output=True,text=True).stdout.strip()
note["diagrams"]["03"]=dict(name="Probe",mode="data",date="2026-01-01",commit=head,sources=["src/a/three.ts"]);nf.write_text(json.dumps(note),"utf-8");(D/"_Cerebro"/"TST proof"/"TST-03.md").write_text("- Aa => src/app/(shop)/p.tsx, src/a/three.ts","utf-8")
ok("older note: unchanged",state().endswith("its files are unchanged"),state());w("src/app/(shop)/p.tsx","2\n");ok("older note: change seen","LOOK AGAIN: 1 of 2" in state(),state())
done()
