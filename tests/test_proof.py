"""Proof, private data and kept drawing scripts: python -X utf8 tests/test_proof.py"""
from saved import *
w("src/b/gap.ts","one()\n\nthree()\n");w("deploy/prod.tfvars","k = 1\n");w(".env.example","KEY=\n")
for (name,_,good),(c,o) in each([("trust me","trust me",0),("only a day","trust me 24 Dec 2026",0),("nothing","",0),("reason missing","planned: soon",0),("solid but planned","planned: a failed email must not lose it",0),("folder","src/app/",1),("folder that is not there","src/gone/",0),("route file","`src/app/(shop)/[id]/page.tsx`:2",1),("route file, no quotes","src/app/(shop)/[id]/page.tsx line 2",1),("line past the end in words","src/b/x.ts lines 1, 40",0),("in brackets","the form (src/b/x.ts)",1),("top file","README.md",1),("dated check","live address answered 200 (24 Dec 2026)",1),("owner said so","from you: 24 Dec",1),("other diagram","the findings of TST-01",1),("unknown diagram","the findings of ZZZ-01",0),("web page only","example.com/a.html",0),("removed but never there","removed: src/never.ts",0),("removed","removed: srv/main.go",1),("and/or","this and/or that",0),("outside","../secret/x.ts",0),("one past the end","src/b/x.ts:2",0),("an empty line","src/b/gap.ts:2",0),("lines that aren't all empty","src/b/gap.ts:1-2",1),("a key file","deploy/prod.tfvars",0),("a line of a key file and a day","deploy/prod.tfvars:1, seen 24 Dec 2026",0),("an empty line and a day","src/b/gap.ts:2, seen 2026-12-24",0),("an empty line beside a folder","src/app/ and src/b/gap.ts:2",0),("in brackets with brackets","the page (src/app/(shop)/[id]/page.tsx:2)",1),("the way Windows writes it","src\\b\\x.ts:1",1),("the way GitHub writes it","src/b/x.ts#L1",1),("line and column","src/b/x.ts:1:4",1)]+[("one wrong place beside a good one: "+x,"src/b/x.ts:1 and "+x,0) for x in ("(src/gone.ts:12)","src/gone.ts#L12","src/gone.ts:12:4","src\\gone.ts:9","gone.ts:9","src/b/gap.ts:2–90","src/b/gap.ts:1,900")]+[("upper case","SRC/b/X.ts:1",0),("a key file beside the code that reads it","src/b/x.ts:1 reads deploy/prod.tfvars",1),("what was checked about a key file","git ls-files doesn't list deploy/prod.tfvars (24 Dec 2026)",1),("addresses with a port","localhost:3000 and example.com:443 answered with 200 (24 Dec 2026)",1),("an example of settings",".env.example:1",1)],lambda n,x: pub("03",A,f"- Aa => {x[1]}",at=aside(n))):
    ok("proof: "+name,(c==0)==bool(good) and "Traceback" not in o,o)
P1="- Aa => src/b/x.ts\n- Bb => src/b/x.ts\n"
c,o=pub("03",A+","+B,P1,arrow="blue");ok("arrow needs proof",c!=0 and "no proof for the arrow 'aa -> bb'" in o,o)
c,o=pub("03",A+","+B,P1+"- Bb -> Aa => src/b/x.ts",arrow="blue");ok("arrow the other way round",c!=0 and "other way round" in o,o)
c,o=pub("03",A+","+B,P1+"- Aa -> Bb => planned: it will call it later",arrow="blue");ok("planned arrow must be dashed",c!=0 and "draw it dashed" in o,o)
c,o=pub("03",A+","+B+',K("blue","code","Cc","x")',P1+"- Cc => same as Aa\n- Aa -> Bb -> Cc => src/b/x.ts:1\n- Old => src/b/x.ts",arrow="blue");ok("one line proves a chain, spare lines are named",c==0 and "2 arrows" in o and "match nothing in the drawing: old" in o,o)
c,o=pub("03",A+","+A,"- Aa => src/b/x.ts");ok("same title twice",c!=0 and "two cards are called" in o,o)
c,o=pub("03",'K("red","warn","Aa","x")',"- Aa => planned: only seen when opened",mode="design");ok("a design may argue in red",c==0,o)
git("add","-A");subprocess.run(["git","-c","user.name=Mona Adel","-c","user.email=m@t.t","commit","-qm","m"],cwd=P,check=True)
KEY="XK4PQ-ABCDE-12345-FGHIJ-67890"
for (name,seen),(c,o) in each([("phone","Call +20 100 555 1234"),("local phone","01005551234"),("licence key",KEY),("card","4242-4242-4242-4242"),("token","Aq3"*10),("person","Asks mona adel first")],lambda n,x: pub("03",A,"- Aa => src/b/x.ts",seen=x[1],at=aside(n))):
    ok("private: "+name,c!=0 and "the drawing shows" in o and seen not in o,o)
for (name,_),(c,o) in each([("version and date","v1.12.3 on 2026-12-24, 20261224143059_init.sql"),("names of settings","SMTP_PASSWORD and STRIPE_SECRET_KEY_2"),("a commit","77d09c9f1b2a3c4d5e6f77d09c9f1b2a3c4d5e6f"),("numbers","1,000 to 20,000 a day, 10 000 000 rows")],lambda n,x: pub("03",A,"- Aa => src/b/x.ts",seen=x[1],at=aside(n))):
    ok("not private: "+name,c==0,o)
c,o=pub("03",A,"- Aa => src/b/x.ts","lifecycle","--allow","+20 100 555 1234",seen="Call +20 100 555 1234");ok("a phone number the user agreed to",c==0,o)
c,o=pub("03",A,"- Aa => src/b/x.ts","lifecycle","--allow",KEY,seen=KEY);ok("a key is never agreed to",c!=0,o)
# --- cited lines beside their card
w("src/c/y.ts","one()\n  two()\nthree()\n");w(".env.local","K=canary\n");m=T/"c.md"
m.write_text("- Aa => src/c/y.ts:2\n- Bb => src/c/y.ts lines 1 to 3\n- Cc => .env.local:1\n- Dd => src/c/y.ts\n","utf-8");c,o=run("proof.py",m)
ok("cited lines are shown",c!=0 and "WEAK: .env.local holds keys" in o and "aa\n  src/c/y.ts:2  two()" in o and "src/c/y.ts:3  three()" in o and "(no line given)" in o,o);ok("key files are not opened","canary" not in o and "(not opened)" in o,o)
m.write_text("- Aa => trust me","utf-8");c,o=run("proof.py",m);ok("weak proof is named early",c!=0 and "WEAK" in o,o);c,o=run("proof.py",T/"nope.md");ok("no such proof file",c!=0 and "Traceback" not in o,o)
# --- the drawing script is kept, repeats, and can only draw
kept=D/"_Cerebro"/"TST proof"/"TST-03.py";ok("script is kept",kept.is_file() and "from kit" in kept.read_text("utf-8"))
again=T/"again";again.mkdir();(again/"TST-03.py").write_bytes(kept.read_bytes());env.pop("CEREBRO_BROWSER") if not BROWSER else env.update(CEREBRO_BROWSER=BROWSER);c,o=run("draw.py",again/"TST-03.py");env["CEREBRO_BROWSER"]="none"
ok("kept script makes the same drawing",json.loads((again/"TST-03.excalidraw").read_text("utf-8"))==json.loads(next(D.glob("TST-03*")).read_text("utf-8")),o)
if READY: ok("draw.py checks and previews",c==0 and "PROBLEMS: 0" in o and (again/"TST-03.png").is_file(),o)
for (name,_),(c,o) in each([("import",'import os'),("open",'open("x","w")'),("exec",'exec("1")'),("inner names",'D.save.__globals__'),("frames",'(i for i in [1]).gi_frame'),("module",'json'),("path",'d.save("../out.excalidraw")'),("two drawings",'d.save("b.excalidraw")')],lambda n,x: run("draw.py",script("evil",x[1],aside(n)))):
    ok("drawing script refused: "+name,c!=0 and "STOP: evil.py" in o and "Traceback" not in o,o)
ok("nothing written outside",not (T.parent/"out.excalidraw").exists() and not (P/"x").exists())
done()
