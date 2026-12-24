"""A project with two saved diagrams, and pub() to try a third."""
from common import *
git("init","-q");w("src/a/one.ts","x\n");w("src/a/three.ts","x\n");w("srv/main.go","package main\n");git("add","-A");git("commit","-qm","1")
c,o=run("setup.py","folder",D);READY="NOT READY" not in o
env["CEREBRO_BROWSER"]="none"  # no picture at each save, which would take a second or two every time
c,o=run("project.py","new","TST","Big Shop");nf=D/"_Cerebro"/"TST.json"
for n_ in ("01","02"):
    p=script(f"TST-{n_}",f'd.head("lock","blue","TST-{n_}: Big Shop, login","Sub");d.zrow(0,"blue","Z",[K("blue","code","One","x")])')
    m=T/"m.md";m.write_text("- One => src/a/one.ts","utf-8");c,o=run("publish.py","TST",n_,"Login "+n_,"design",p,m);ok("ready",c==0,o)
def pub(num,cards,proof,mode="lifecycle",*more,arrow=None,seen="x",at=None):
    p=script(f"TST-{num}",f'd.head("lock","blue","TST-{num}: Big Shop, probe",{seen!r});r,_=d.zrow(0,"blue","Z",[{cards}],{arrow!r})',at)
    m=(at or T)/"m.md";m.write_text(proof,"utf-8");return run("publish.py","TST",num,"Probe",mode,p,m,*more,more={"CEREBRO_DIAGRAMS":str(at/"dia")} if at else {})
A='K("blue","code","Aa","x")';B='K("blue","code","Bb","x")'
w("src/app/(shop)/[id]/page.tsx","a\nb\n");w("src/b/x.ts","1\n");w("README.md","hi\n")
