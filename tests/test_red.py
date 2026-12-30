"""Which cards to read again, and red cards that become findings: python -X utf8 tests/test_red.py"""
from saved import *
state=lambda n="03": next((l for l in run("project.py")[1].splitlines() if l.strip().startswith(f"TST-{n}")),"")
CODE="import a\n\nexport function pay(){\n  check()\n  charge()\n  tell()\n}\n\nfunction other(){\n  log()\n}\n"
w("src/pay.ts",CODE);w("src/log.ts","log()\n")
c,o=pub("03",A+","+B+',K("blue","code","Cc","x")',"- Aa => src/pay.ts:4\n- Bb => src/pay.ts:10\n- Cc => src/log.ts");ok("saved",c==0,o)
# --- only the cards whose lines changed
def after(text,f="src/pay.ts"): w(f,text);l=state();w("src/pay.ts",CODE);w("src/log.ts","log()\n");return l
l=after(CODE.replace("log()","write()"));ok("the card whose line changed",l.endswith("LOOK AGAIN: 1 of 2 files changed: src/pay.ts; cards to read, 1 of 3: Bb"),l)
l=after(CODE.replace("import a","import a\nimport b\nimport c"));ok("lines that only moved ask for nothing","LOOK AGAIN" not in l and "lines its cards name are unchanged, though 1 of 2 files changed elsewhere: src/pay.ts" in l,l)
l=after(CODE.replace("  check()","  if(!user) return\n  check()"));ok("a new line right above counts",l.endswith("cards to read, 1 of 3: Aa"),l)
l=after(CODE.replace("  check()\n","  check()\n  skip()\n"));ok("and right below",l.endswith("cards to read, 1 of 3: Aa"),l)
l=after("log2()\n","src/log.ts");ok("a card that names no line is always read",l.endswith("cards to read, 1 of 3: Cc"),l)
(P/"src/pay.ts").unlink();l=state();w("src/pay.ts",CODE);ok("a file that is gone","src/pay.ts (gone)" in l and l.endswith("2 of 3: Aa, Bb"),l)
kept=D/"_Cerebro"/"TST proof"/"TST-03.lines.json";was=kept.read_bytes();kept.write_text('{"places": {}, "files": {}}',"utf-8");l=after(CODE.replace("import a","import a\nimport b"));kept.write_bytes(was);ok("nobody kept the lines, so all are read",l.endswith("2 of 3: Aa, Bb"),l)
kept.write_text("{","utf-8");w("src/pay.ts",CODE.replace("log()","write()"));c,o=run("project.py");kept.write_bytes(was);w("src/pay.ts",CODE);ok("damaged lines don't stop it","Traceback" not in o and "LOOK AGAIN: 1 of 2" in o,o)
# --- a red card is a finding, or normal
RED='K("red","warn","No backup","x")';P_="- No backup => src/pay.ts:4\n";H="\n## Red cards\n"
c,o=pub("04",RED,P_,mode="operations");ok("a red card nobody explains stops the save",c!=0 and "'no backup'" in o and "findings.py add" in o,o)
c,o=pub("04",RED,P_+H+"- No backup | one-copy--database",mode="operations");ok("a finding that isn't saved",c!=0 and "no finding called 'one-copy--database'" in o,o)
def add(f,**top): p=T/"f.json";p.write_text(json.dumps(top|dict(findings=[f])),"utf-8");return run("findings.py","add",p)
F=dict(kind="one-copy",parts=["Database"],title="The database has no second copy",evidence="looked for a backup job in the hosting account, 24 Dec 2026",breaks="",main_path=False,objection="it is small",fix="a copy each night")
c,o=add(F,diagram="4");ok("a wrong number",c!=0 and "number of the drawing" in o,o);c,o=add(F,diagram="04",checked=["running"]);ok("one or the other",c!=0 and "instead of 'checked'" in o,o);c,o=add(F);ok("neither",c!=0 and "'checked' must name" in o,o)
c,o=add(F,diagram="04");book=lambda: json.loads((D/"_Cerebro"/"TST findings.json").read_text("utf-8"))
ok("what exists once is fixed now","[fix now] The database has no second copy" in o,o);ok("it knows its drawing, and is no audit",book()["findings"]["one-copy--database"]["diagram"]=="TST-04" and not book()["audits"] and "Not seen" not in o,str(book()))
c,o=pub("04",RED,P_+H+"- No backup | one-copy--databas",mode="operations");ok("a finding spelled wrong",c!=0 and "Is it one-copy--database?" in o,o)
c,o=pub("04",RED,P_+H+"- No backup | one-copy--database",mode="operations");ok("then it saves",c==0,o)
c,o=pub("05",RED,P_+H+"- No backup | normal: ok",mode="operations");ok("normal needs a reason",c!=0 and "why it is normal" in o,o)
c,o=pub("05",RED+',K("red","warn","Late: too late","x")',P_+"- Late: too late => src/pay.ts:5\n"+H+"- No backup; Late: too late | normal: the user is told at once",mode="lifecycle");ok("several normal ones in one line",c==0,o)
c,o=pub("05",RED+","+A,P_+"- Aa => src/pay.ts:5\n"+H+"- No backup; Aa | normal: the user is told at once",mode="lifecycle");ok("a card that isn't red",c!=0 and "'aa' stands under" in o,o)
for mode in ("design","tests","change"): c,o=pub("06",RED,P_,mode=mode);ok("free in "+mode,"red card" not in o,o)
c,o=pub("07",'K("red","warn","No backup","x",gap=True)',"- No backup => not confirmed: found no job in the code",mode="operations");ok("not confirmed is not a finding yet",c==0,o)
# --- proof.py knows it before the save
f=T/"TST-04.md";f.write_text(P_,"utf-8");script("TST-04",f'd.head("lock","blue","TST-04: Big Shop, probe","x");d.zrow(0,"blue","Z",[{RED}])')
c,o=run("proof.py",f);ok("proof.py says it too",c!=0 and "STILL TO DO" in o and "'no backup'" in o,o)
# --- later
c,o=add(F|dict(main_path=True),checked=["running"]);ok("an audit keeps the drawing",book()["findings"]["one-copy--database"].get("diagram")=="TST-04" and len(book()["audits"])==1,o)
c,o=run("findings.py","fixed","one-copy--database","src/pay.ts:4 copies it now");ok("fixed",c==0,o)
c,o=pub("04",RED,P_+H+"- No backup | one-copy--database",mode="operations");ok("a fixed problem can't stay in the picture",c!=0 and "marked fixed" in o,o)
done()
