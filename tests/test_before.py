"""What is known before saving: the drawing beside its proof, typing mistakes, evidence: python -X utf8 tests/test_before.py"""
from saved import *
# --- proof.py reads the drawing beside the proof
def beside(cards,proof,arrow=None,n_="03",head="probe"):
    f=T/"both";f.mkdir(exist_ok=True);script(f"TST-{n_}",f'd.head("lock","blue","TST-{n_}: Big Shop, {head}","Sub");r,_=d.zrow(0,"blue","Z",[{cards}],{arrow!r})',f)
    (f/f"TST-{n_}.md").write_text(proof,"utf-8");return run("proof.py",f/f"TST-{n_}.md")
c,o=beside(A.replace('"x"','"Sends 5 mails, then stops"')+","+B,"- Aa => src/b/x.ts:1\n- Bb => src/b/x.ts:1",arrow="blue")
ok("the card's words stand above its line","aa\n  says: Sends 5 mails, then stops\n  src/b/x.ts:1  1" in o,o);ok("a missing arrow is known before saving",c!=0 and "no proof for the arrow 'aa -> bb'" in o,o)
c,o=beside(A+","+B,"- Aa => src/b/x.ts:1\n- Bb => src/b/x.ts:1\n- Aa -> Bb => src/b/x.ts:1",arrow="blue");ok("all proved",c==0 and "STILL TO DO" not in o,o)
c,o=beside(A,"- Aa => trust me");ok("weak is said once",c!=0 and o.count("name a file of this project")==1,o)
c,o=beside('K("red","warn","Aa","x")',"- Aa => planned: only seen when opened");ok("a design may argue in red here too",c==0,o)
c,o=beside('K("blue","nope","Aa","x")',"- Aa => src/b/x.ts:1");ok("a broken script says so",c!=0 and "STOP: TST-03.py" in o and "Traceback" not in o,o)
ok("nothing is left beside the script",sorted(f.name for f in (T/"both").iterdir())==["TST-03.md","TST-03.py"])
# --- typing mistakes
for mode,said in (("lifecyle","Did you mean lifecycle?"),("x","The modes are: architecture, audit")):
    c,o=pub("03",A,"- Aa => src/b/x.ts:1",mode=mode);ok("no such mode: "+mode,c!=0 and said in o and "Traceback" not in o,o)
for (name,proof,said),(c,o) in each([("a card that isn't there","- Aa => src/b/x.ts:1\n- Bb => src/b/x.ts:1\n- Aa -> Bb => src/b/x.ts:1\n- Old thing => src/b/x.ts:1","the proof line 'old thing' has no card. Remove"),
    ("a title spelled wrong","- Aa => src/b/x.ts:1\n- Bbb => src/b/x.ts:1\n- Aa -> Bb => src/b/x.ts:1","the proof line 'bbb' has no card. Is it 'bb'?"),
    ("an arrow from nowhere","- Aa => src/b/x.ts:1\n- Bb => src/b/x.ts:1\n- Aa -> Bb => src/b/x.ts:1\n- Aa -> Cc => src/b/x.ts:1","'aa -> cc' has no arrow: no card is called 'cc'"),
    ("an arrow the other way","- Aa => src/b/x.ts:1\n- Bb => src/b/x.ts:1\n- Bb -> Aa => src/b/x.ts:1","drawn the other way round")],lambda n,x: pub("03",A+","+B,x[1],arrow="blue",at=aside(n))):
    ok("refused: "+name,c!=0 and said in o,o)
c,o=pub("03",A,"- Aa => src/b/x.ts:1\n- Sub words => src/b/x.ts:1",seen="Sub words");ok("a chip or subtitle may have proof",c==0,o)
# --- findings need evidence
book=D/"_Cerebro"/"TST findings.json";w("src/pay.ts","open()\npay()\n")
def F(**k): return dict(dict(kind="two-writers",parts=["Orders","Import"],title="Both write",evidence="src/pay.ts:2",breaks="",main_path=False,objection="rare",fix="one owner"),**k)
def add(*fs):
    f=T/"a.json";f.write_text(json.dumps(dict(checked=["ownership"],findings=fs)),"utf-8");return run("findings.py","add",f)
for name,f,said in (("a file that isn't there",F(evidence="src/nothing.ts:999"),"no file or folder src/nothing.ts"),("words only",F(evidence="everybody knows"),"evidence: name a file"),("a guess",F(evidence="assumed: two jobs run at once"),"Write it in 'unknown'"),("loses_data as text",F(loses_data="yes"),"true or false"),("a name",F(fix="ask Mona Adel"),"the name of someone")):
    if "Mona" in f["fix"]: w("z.md","z");git("add","-A");subprocess.run(["git","-c","user.name=Mona Adel","-c","user.email=m@t.t","commit","-qm","m"],cwd=P,check=True)
    c,o=add(f);ok("finding refused: "+name,c!=0 and said in o and not book.is_file(),o)
c,o=add(F());ok("just noted","[just note it]" in o,o);c,o=add(F(loses_data=True));ok("lost data comes first","[fix now]" in o and "[just note it]" not in o,o)
ID="two-writers--import+orders"
c,o=add(F(parts=["Order service","Nightly import"]));ok("the same thing under another name",c!=0 and f"looks like {ID} (open)" in o and "Orders, Import" in o,o)
c,o=add(F(),F(parts=["Order service","Stock"],new=True));ok("really another one",c==0 and o.count("Both write")==2,o)
c,o=run("project.py");ok("project.py counts them","Findings: 2 open, 0 to fix now (" in o,o)
w("src/pay.ts","new()\nopen()\npay()\n");c,o=run("findings.py");ok("moved is not changed","LOOK AGAIN" not in o,o)
w("src/pay.ts","open()\npayOnce()\n");c,o=run("findings.py");ok("changed evidence is marked",o.count("LOOK AGAIN: src/pay.ts:2 says something else now")==2,o)
c,o=run("project.py");ok("project.py says so too","LOOK AGAIN at 2" in o,o)
for name,text,good in (("trust me","trust me",0),("later","planned: next week we fix it",0),("later, with a commit","planned: next week, after commit "+subprocess.run(["git","rev-parse","HEAD"],cwd=P,capture_output=True,text=True).stdout.strip()[:9],0),("a commit nobody knows","commit abcdef1",0),("an empty reason","  ",0),("a commit","commit "+subprocess.run(["git","rev-parse","HEAD"],cwd=P,capture_output=True,text=True).stdout.strip()[:9],1),("a line","src/pay.ts:2 pays once now",1),("tried it","ran the import twice, one row (24 Dec 2026)",1)):
    before=book.read_bytes();c,o=run("findings.py","fixed",ID,text);ok("fixed by "+name,(c==0)==bool(good) and (good or before==book.read_bytes()) and "Traceback" not in o,o)
# --- what the gatekeeper asked for after batch 1
w("src/g.ts","one()\ntwo()\nthree()\n");c,o=pub("03",A,"- Aa => src/g.ts:1, src/g.ts:3");w("src/g.ts","new()\none()\ntwo()\nthree()\n")
f=T/"both"/"TST-03.md";f.write_text("- Aa => src/g.ts:3","utf-8");c,o=run("proof.py",f,"--move");ok("one of two places dropped","src/g.ts:4" in f.read_text("utf-8"),f.read_text("utf-8"))
c,o=pub("03",A.replace('"x"','"new words"'),"- Aa => src/g.ts:1, src/g.ts:3");ok("new words don't correct a line number",c!=0 and "is at line 2 now" in o,o)
sys.path.insert(0,str(SK/"scripts"));import shared as s
ten="".join(f"l{n}()\n" for n in range(1,21));w("src/i.ts",ten);kept_=s.quotes(P,"- Aa => src/i.ts:2, :3, :9");w("src/i.ts","new()\n"+ten);to=s.follow(P,kept_)
for old,new in ((":2, :3, :20",":3, :4, :20"),(":2, :3",":3, :4"),(":3, :9",":4, :10"),(":2, :3, :9",":3, :4, :10")): ok("moved once"+old,(one:=s.renumber("- Aa => src/i.ts"+old,to))=="- Aa => src/i.ts"+new,one)
for right_ in (":3, :4, :20",":3, :4",":3, :4, :10"): ok("a corrected proof stays"+right_,s.renumber("- Aa => src/i.ts"+right_,to)=="- Aa => src/i.ts"+right_ and not s.left(to["aa"],"src/i.ts"+right_))
w("src/i.ts",ten);kept_=s.quotes(P,"- Aa => src/i.ts:2, :3, :4");w("src/i.ts","new()\n"+ten);to=s.follow(P,kept_)
one=s.renumber("- Aa => src/i.ts:3, :4, :20",to);ok("a new citation doesn't pass for a corrected one",one=="- Aa => src/i.ts:4, :5, :20" and s.renumber(one,to)==one,one)
w("src/h.ts","h()\nh2()\n");c,o=pub("04",A+","+B,"- Aa => src/h.ts\n- Bb => src/h.ts:1");w("src/h.ts","h()\nh3()\n");c,o=run("project.py","right","04");ok("right looks at whole files too",c!=0 and "src/h.ts" in o,o)
w("src/h.ts","other()\nh2()\n");c,o=run("project.py","right","04","--read-again");ok("right shows what is there now",c==0 and "src/h.ts:1, which now reads: other()" in o,o)
# --- a pull request is read from a folder of its own, beside the user's
git("checkout","-qb","pr");w("src/new.ts","export const n=1\n");git("add","-A");git("commit","-qm","pr");git("checkout","-q","-");git("worktree","add","--detach",str(T/"pr"),"pr")
c,o=run("project.py",cwd=T/"pr");ok("a second worktree is the same project","TST (Big Shop)" in o,o)
def there(): p=script("TST-09",'d.head("lock","blue",f"TST-{n_}: Big Shop, change n","Sub");d.zrow(0,"blue","Z",[K("blue","code","New","x")])'.replace("{n_}",n_));m=T/"m.md";m.write_text("- New => src/new.ts:1","utf-8");return run("publish.py","TST",n_,"Change N","change",p,m,cwd=T/"pr")
n_=re.search(r"Next: +TST-(\d+)",o).group(1);c,o=there();ok("proof is read from there",c==0 and not (P/"src/new.ts").exists(),o)
git("worktree","remove",str(T/"pr"));c,o=run("project.py");ok("and the snapshot stays","a snapshot of one change" in o,o)
done()
