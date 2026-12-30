"""What is worth doing now, in all projects: python -X utf8 tests/test_next.py"""
import datetime,time
from common import *
env["CEREBRO_DIAGRAMS"]=str(D);N=D/"_Cerebro";N.mkdir();TODAY=datetime.date.today();day=lambda n: f"{TODAY+datetime.timedelta(n):%Y-%m-%d}"
def sh(at,*a,when=None):
    e=dict(os.environ)|({"GIT_AUTHOR_DATE":when,"GIT_COMMITTER_DATE":when} if when else {});return subprocess.run(["git","-c","user.name=t","-c","user.email=t@t.t",*a],cwd=at,check=True,capture_output=True,text=True,env=e).stdout.strip()
def project(code,name,git_=True,**more):
    at=T/code.lower();at.mkdir();(at/"a.ts").write_text("one()\ntwo()\nthree()\n","utf-8")
    if git_:
        sh(at,"init","-q");sh(at,"add","-A");sh(at,"commit","-qm","1");sh(at,"remote","add","origin",f"https://github.com/acme/{code.lower()}.git");sh(at,"update-ref","refs/remotes/origin/main","HEAD")
    note(code,name=name,folder=str(at),**more);return at
def note(code,**more):
    f=N/f"{code}.json";old=json.loads(f.read_text("utf-8")) if f.is_file() else {"repo":f"acme/{code.lower()}","diagrams":{}};f.write_text(json.dumps(old|more),"utf-8")
F=lambda title,level,kind="broken-now",parts=("Shop",),loses=False,status="open",ev="a.ts:2",since="2026-12-01": dict(kind=kind,parts=list(parts),title=title,evidence=ev,breaks="",main_path=True,objection="none that holds",fix=f"repair {title}",loses_data=loses,level=level,first=since,last=since,status=status,why="")
def finds(code,**f): (N/f"{code} findings.json").write_text(json.dumps(dict(findings=f,audits=[])),"utf-8")
run_=lambda *a: run("next.py",*a,cwd=T)
def order(o): return re.findall(r"^\d+\. \[([A-Z ]+)\] [^:]+: (.*)$",o,re.M)
ONE,TWO,THREE,FOUR="1 fix now","2 plan it","3 fix while you are there","4 just note it"

c,o=run_();ok("no project yet",c==0 and "Looked at 0 projects" in o and "Nothing open is saved" in o,o)
A=project("AAA","Alpha");B=project("BBB","Beta");C=project("CCC","Gamma");G=project("DDD","Delta",git_=False)
c,o=run_();ok("nothing saved is not all well","not proof that all is well" in o and "ever saved for: AAA, BBB, CCC, DDD" in o,o)
ok("it doesn't need states, and says so","No project is marked active or paused" in o,o)
ok("a project without Git is named","DDD Delta: it isn't in Git" in o,o)
finds("AAA",plan=F("Planned thing",TWO,"hub"),small=F("Small thing",FOUR,"hub"),mid=F("Middle thing",THREE,"hub"),old=F("Fixed thing",ONE,status="fixed"),fine=F("Accepted thing",ONE,status="accepted"),lose=F("Orders vanish",ONE,"silent-loss",loses=True))
finds("BBB",down=F("Page is down",ONE),other=F("Two writers",ONE,"two-writers"))
finds("CCC",copy=F("One copy",ONE,"one-copy"))
c,o=run_();got=order(o)
ok("lost first, then broken, then the rest",[t for _,t in got]==["Orders vanish","One copy","Page is down","Two writers","Planned thing"],str(got));ok("the reason stands in front",[r for r,_ in got]==["LOSING","LOSING","BROKEN","FIX NOW","PLANNED"],str(got))
ok("small ones are only counted","2 small ones" in o and "Small thing" not in o,o);ok("fixed and accepted are gone","Fixed thing" not in o and "Accepted thing" not in o,o)
ok("each has its proof, the act, the doubt and the folder",all(x in o for x in ("Proof: a.ts:2","Do: repair Orders vanish","Against it: none that holds",f"Folder: {A}")),o)
c,o=run_("BBB");ok("only the named project",[t for _,t in order(o)]==["Page is down","Two writers"],o);c,o=run_("XYZ");ok("a project that isn't there",c!=0 and "no project XYZ" in o,o)
# states
note("BBB",state="active");c,o=run_();ok("active first, among equals only",[t for _,t in order(o)][:3]==["Orders vanish","One copy","Page is down"],o);ok("a state is known","No project is marked" not in o and "state active" in o,o)
note("CCC",state="active");c,o=run_();ok("active goes first in its group",order(o)[0][1]=="One copy",o)
note("BBB",state="paused");note("CCC",state="paused");c,o=run_();t=[t for _,t in order(o)];ok("a pause hides work, not loss","One copy" in t and "Page is down" not in t and "2 in paused projects" in o,o)
c,o=run_("BBB");ok("asked by name, a paused one shows all","Page is down" in o,o)
note("CCC",state="done");c,o=run_();ok("a finished project is out","One copy" not in o and "1 finished ones left out" in o,o)
note("BBB",state="active");note("CCC",state="active")
# one cause
finds("BBB",down=F("Checks don't start",ONE,parts=["Checks","GitHub billing"]));finds("CCC",down=F("No backup runs",ONE,parts=["github  Billing","Backup"]),up=F("Site is down",ONE,parts=["Site"]))
c,o=run_();ok("one cause is one entry, and it goes first",[t for r,t in order(o) if r=="BROKEN"]==["Checks don't start","Site is down"] and "ONE CAUSE? Gamma: No backup runs" in o and "Both name: github billing" in o,o)
finds("CCC",down=F("No backup runs",ONE,"nobody-told",parts=["GitHub billing"]));c,o=run_();ok("another kind is another thing","ONE CAUSE" not in o,o)
finds("CCC",a=F("One",ONE,parts=["Mail"]),b=F("Two",ONE,parts=["Mail"]));c,o=run_("CCC");ok("inside one project nothing is joined",len(order(o))==2 and "ONE CAUSE" not in o,o)
# not too many
finds("BBB",**{f"f{n}":F(f"Beta {n}",ONE,parts=[f"P{n}"]) for n in range(9)});c,o=run_();ok("two from one project",sum(t.startswith("Beta") for _,t in order(o))==2 and "7 more like these" in o,o);c,o=run_("BBB");ok("eight at most",len(order(o))==8,o)
# decisions and tickets
finds("BBB");finds("CCC");finds("AAA",x=F("Orders vanish",ONE,"silent-loss",loses=True),p=F("Planned thing",TWO,"hub"))
(N/"BBB decisions.json").write_text(json.dumps({"02":dict(question="Which queue?",status="open",waiting=["How many mails a day?"]),"03":dict(question="Where do files live?",status="chosen",checks=["Files are kept for a year","A copy is made"],checked=dict(results=[dict(check=1,state="done",proof="a.ts:1")])),"04":dict(question="All built?",status="chosen",checks=["It is built"],checked=dict(results=[dict(check=1,state="done",proof="a.ts:1")]))}),"utf-8")
K=lambda i,title,p,frm,status="sent",by=(): dict(status=status,id=i,title=title,priority=p,goal="people see it",date="2026-12-02",blocked_by=list(by),**{"from":frm})
(N/"CCC tickets.json").write_text(json.dumps(dict(tickets=dict(T1=K("ENG-1","Urgent one","urgent",["card:01 x"]),T2=K("ENG-2","Blocked one","high",["card:01 y"],by=["ENG-1"]),T3=K("ENG-3","Low one","low",["card:01 z"]),T4=K("ENG-4","Never sent","high",["card:01 q"],"draft")))),"utf-8")
(N/"AAA tickets.json").write_text(json.dumps(dict(tickets=dict(T1=K("ENG-9","Keep each order","high",["finding:x"])))),"utf-8")
c,o=run_();t=[t for _,t in order(o)];ok("answers and tickets come before plans",t==["Orders vanish","Urgent one","Which queue?","Blocked one","Planned thing","Where do files live?"],str(t))
ok("the open question is asked","Do: Answer: How many mails a day?" in o,o);ok("the first check that isn't done","1 of 2 checks are not shown to be done. First: A copy is made" in o,o);ok("what it waits for","waits for ENG-1" in o,o)
ok("a ticket stands beside its finding","ticket ENG-9" in o and "Keep each order" not in o,o);ok("a draft is no ticket yet","Never sent" not in o,o)
# not now
I="AAA finding:x";c,o=run_("later",I,day(20),"after the holidays");ok("hidden",c==0 and "Hidden until" in o,o);c,o=run_();ok("off the list, and not forgotten","Orders vanish" not in [t for _,t in order(o)] and f"Not now, until {day(20)}: {I} | after the holidays" in o,o)
c,o=run_("now",I);c,o=run_();ok("back again",order(o)[0][1]=="Orders vanish",o);c,o=run_("now",I);ok("it wasn't hidden",c!=0 and "isn't hidden" in o,o)
BAD=[("a day in the past",(I,day(0),"why")),("no day",(I,"soon","why")),("another way to write a day",(I,f"{TODAY+datetime.timedelta(9):%Y%m%d}","why")),("no reason",(I,day(9)," ")),("a thing that isn't there",("AAA finding:nope",day(9),"why")),("a project that isn't there",("ZZZ finding:x",day(9),"why")),("a secret in the reason",(I,day(9),"the password=hunter2secret99 is old"))]
for (name,_),(c,o) in each(BAD,lambda n,r: run_("later",*r[1])): ok(name,c!=0 and ("STOP" in o or "NOT SAVED" in o) and "Traceback" not in o,o)
(N/"next.json").write_text(json.dumps({I:dict(until=day(0),why="x",said=day(-9))}),"utf-8");c,o=run_();ok("the day has come",order(o)[0][1]=="Orders vanish",o)
# the code changed
c,o=run("findings.py","add",(lambda f: (f.write_text(json.dumps(dict(checked=["running"],findings=[dict(kind="broken-now",parts=["Two"],title="Two fails",evidence="a.ts:2",breaks="it works",main_path=True,objection="none that holds",fix="fix it")])),"utf-8"),f)[1])(T/"f.json"),cwd=A);ok("a real finding",c==0,o)
c,o=run_();ok("no mark yet","LOOK AGAIN" not in o,o);(A/"a.ts").write_text("one()\nother()\nthree()\n","utf-8");c,o=run_();ok("the line changed","LOOK AGAIN: a.ts:2" in o,o);(A/"a.ts").write_text("one()\ntwo()\nthree()\n","utf-8")
# only on this computer
def old(at,*names,days=9):
    for n in names: f=at/n;f.write_text("x\n","utf-8");os.utime(f,(time.time()-days*86400,)*2)
c,o=run_();ok("a clean copy isn't named","AAA Alpha: " not in o,o)
old(B,"n1.ts","n2.ts");c,o=run_();ok("two files are no news","BBB Beta: " not in o,o);old(B,"n3.ts");c,o=run_();ok("three are",f"BBB Beta: 3 changed files, the newest from {day(-9)}" in o,o)
(B/"n4.ts").write_text("x","utf-8");c,o=run_();ok("somebody is working there now","BBB Beta: " not in o,o)
(C/"b.ts").write_text("x","utf-8");sh(C,"add","-A");sh(C,"commit","-qm","2",when=f"{day(-30)}T10:00:00");c,o=run_();ok("a commit no server has",f"CCC Gamma: 1 commits that no server branch holds, the newest from {day(-30)}" in o,o)
sh(C,"update-ref","refs/remotes/origin/main","HEAD");c,o=run_();ok("pushed","CCC Gamma: " not in o,o);sh(C,"remote","remove","origin");c,o=run_();ok("no server at all","CCC Gamma: Git is there, but no server has a copy" in o,o)
finds("CCC",h=F("Not pushed",ONE,"no-history"));c,o=run_();ok("said once","Not pushed" in o and "CCC Gamma: Git" not in o,o)
finds("CCC",h=F("Not pushed",ONE,"no-history",status="accepted"));c,o=run_();ok("the user accepted it","CCC Gamma: Git" not in o,o)
# it changes nothing, and one bad project doesn't stop the rest
before={f:f.read_bytes() for f in [*N.rglob("*.json"),*A.glob("*.ts")]};c,o=run_();ok("it writes nothing",before=={f:f.read_bytes() for f in [*N.rglob("*.json"),*A.glob("*.ts")]} and sh(A,"status","--porcelain")=="")
(N/"CCC findings.json").write_text("{ cut","utf-8");(N/"BBB tickets.json").write_text("[]","utf-8");shutil.rmtree(G,ignore_errors=True);c,o=run_()
ok("a damaged file is named, the others still count",c==0 and "CCC findings.json" in o and "damaged" in o and "notes of BBB can't be read" in o and "Orders vanish" in o and "Traceback" not in o,o);ok("a folder that is gone","DDD: its folder isn't on this computer" in o,o)
c,o=run("publish.py","AAA","01","Plan","next","x.py","x.md",cwd=A);ok("it draws nothing","next draws nothing. Use next.py" in o,o)
done()
