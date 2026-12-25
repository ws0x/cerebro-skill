"""Ten bugs from the audit after 1.3.0. Each failed before: python -X utf8 tests/test_last.py"""
from saved import *
load=lambda f: json.loads(f.read_text("utf-8"));sys.path.insert(0,str(SK/"scripts"));os.environ["CEREBRO_DIAGRAMS"]=str(D);import shared as s
OKP="- Aa => src/a/one.ts:1";PF=D/"_Cerebro/TST proof";drawing=lambda n: next(D.glob(f"TST-{n}*.excalidraw"))
# --- proof that proves nothing
for t in ("src/a/one.ts:0","src/a/one.ts:0-1"): ok("line 0: "+t,"no line 0" in (s.weak(t,P) or ""),str(s.weak(t,P)))
for t,why in [("2099-01-01","to come"),("24 Dec 2099","to come"),("2026-13-45","no day"),("99 Dec","no day"),("24 Dec 2026",None),("2024-02-29",None),("29 Feb",None),("2099-01-01 and 24 Dec 2024",None)]:
    got=s.weak("looked at the live site "+t,P);ok("day: "+t,why in (got or "") if why else got is None,str(got))
ok("a day to come beside a file is fine",s.weak("src/a/one.ts:1, starts 1 Jan 2099",P) is None);ok("from you, on a day to come",bool(s.weak("from you: 24 Dec 2099",P)))
# --- keys of more services
z="aB3dE5fG7h"
for name,text,bad_ in [("Linear","lin_api_"+z*4,1),("Linear sign-in","lin_oauth_"+"a1b2c3d4"*8,1),("Notion","ntn_"+"1234567890"+z*3,1),("Figma","figd_"+z*4,1),("Shopify","shpat_"+"a1b2c3d4"*4,1),("Docker","dckr_pat_"+z*2+"abcd",1),("PyPI","pypi-AgEI"+z*5,1),("Google sign-in","ya29."+z*4,1),("Sentry","sntrys_"+z*4,1),("Resend","re_"+z[:8]+"_"+z*2+"abcd",1),
  ("a table","lin_api_calls",0),("a name","re_order_confirmation_message",0),("a package","pypi-publish",0)]: ok("secret: "+name,bool(s.private(text))==bool(bad_),str(s.private(text)))
# --- short commands without a script behind them. Each in its own copy of the folder
w("package.json",json.dumps({"scripts":{"build":"x"}}));w("api/composer.json",json.dumps({"scripts":{"test":"phpunit"}}))
def cmd(n,row): at=aside(f"c{n}");return pub("03",f'K("blue","code","Aa","{row[0]}")',OKP,"start",at=at)
for (t,good),(c,o) in each([("npm test",0),("npm start",0),("pnpm test",0),("yarn start",0),("npm t",0),("npm run-script nope",0),("npm run build",1),("npm install",1),("composer test",1)],cmd): ok("start: "+t,(c==0)==bool(good) and (good or "no file of this project defines" in o),o)
w("package.json",json.dumps({"scripts":{"test":"x"}}));w("server.js","1\n")
for (t,),(c,o) in each([("npm test",),("npm t",),("npm start",)],cmd): ok("start, defined: "+t,c==0,o)
# --- decisions
j=T/"d.json";base={"status":"chosen","question":"q?","choice":"a","because":"3 orders a minute","checks":["the order is saved before the mail goes out"]}
def dec(x,*a): j.write_text(json.dumps(x),"utf-8");return run("decisions.py",*a,j)
state=lambda n="02": load(D/"_Cerebro/TST decisions.json")[n]
done_=lambda: dec({"results":[{"check":1,"state":"done","proof":"src/a/one.ts:1"}]},"check","02")
dec(base,"save","02");done_();ok("built",state()["status"]=="built")
dec(base|{"because":"4 orders a minute"},"save","02");ok("a better reason keeps the check",state()["status"]=="built" and "checked" in state())
c,o=dec(base|{"choice":"another way"},"save","02");ok("another choice is not built yet",state()["status"]=="chosen" and "checked" not in state() and "Check the build again" in o,o)
done_();c,o=dec(base|{"choice":"another way","status":"open"},"save","02");ok("an open one is open",state()["status"]=="open" and "checked" not in state(),o)
c,o=dec(base,"save","77");ok("a decision on a number far away",c!=0 and "03" in o,o)
pub("03",A,OKP,"data");c,o=dec(base,"save","03");ok("a decision on another kind of diagram",c!=0 and "not a design" in o and "04" in o,o)
c,o=dec(base|{"status":"open"},"save","04");ok("a decision before its drawing",c==0,o);c,o=run("project.py");ok("its number is kept free","Next:     TST-05" in o,o)
c,o=pub("04",A,OKP,"data");ok("no other diagram takes it",c!=0 and "TST-05" in o,o);c,o=pub("04",A,OKP,"design");ok("its own drawing does",c==0,o)
# --- one damaged file of fingerprints
L=PF/"TST-03.lines.json";L.write_text("{","utf-8");c,o=run("project.py","right","03");ok("confirm with damaged fingerprints",c==0 and "Traceback" not in o and "can't read" in o,o)
L.write_text("{","utf-8");c,o=pub("03",A,OKP,"data",seen="n");ok("save with damaged fingerprints",c==0 and load(L)["places"],o)
f=T/"au.json";f.write_text(json.dumps({"checked":["ownership"],"findings":[{"kind":"two-writers","parts":["P"],"title":"t","evidence":"src/a/one.ts:1","breaks":"","main_path":False,"objection":"o","fix":"f"}]}),"utf-8");c,o=run("findings.py","add",f);ok("a finding",c==0,o)
L=PF/"findings.lines.json";k=L.read_text("utf-8");L.write_text("{","utf-8");c,o=run("project.py");ok("look with damaged evidence",c==0 and "can't read" in o,o);c,o=run("findings.py","add",f);ok("it is not wiped",c!=0 and "Traceback" not in o and L.read_text("utf-8")=="{",o);L.write_text(k,"utf-8")
# --- something private in a link the user made
def link(to): d=load(drawing("03"));next(e for e in d["elements"] if e["type"]=="rectangle" and e["width"]>60)["link"]=to;drawing("03").write_text(json.dumps(d),"utf-8")
link("https://ann:hunter2pw@db.firm.com/x");c,o=pub("03",A,OKP,"data",seen="m");ok("a login in a link by hand",c!=0 and "login inside an address" in o,o)
link("https://example.org/wiki");c,o=pub("03",A,OKP,"data",seen="m");ok("a plain link stays",c==0 and "example.org/wiki" in drawing("03").read_text("utf-8"),o)
# --- a drawing that is open elsewhere (only Windows holds it), and a damaged one
B=PF/"TST-03.before.json";was=B.read_text("utf-8")
if os.name=="nt":
    with open(drawing("03"),"rb"): c,o=run("project.py","back","03")
    ok("back while it is open changes nothing",c!=0 and "nothing changed" in o and "Traceback" not in o and B.read_text("utf-8")==was,o)
    names=sorted(x.name for x in D.glob("*.excalidraw"))
    with open(drawing("03"),"rb"): c,o=run("project.py","rename","Tiny Shop")
    ok("rename while one is open changes nothing",c!=0 and "nothing renamed" in o and "Traceback" not in o and sorted(x.name for x in D.glob("*.excalidraw"))==names and load(nf)["name"]=="Big Shop",o)
c,o=run("project.py","back","03");ok("back works after that",c==0 and B.read_text("utf-8")!=was,o)
drawing("02").write_text("{","utf-8");c,o=run("project.py","rename","Tiny Shop");ok("rename beside a damaged drawing",c==0 and "Traceback" not in o and load(nf)["name"]=="Tiny Shop",o)
done()
