"""A shop with four findings and a decision, and draft() to make tickets of them."""
import datetime
from saved import *
DAY=f"{datetime.date.today():%Y-%m-%d}"
w("src/pay.ts","export function pay(){\n  charge()\n  save()\n}\n");w("src/mail.ts","send()\n");w("src/old.ts","x\n");w("src/log.ts","a\n");git("add","-A");git("commit","-qm","2");git("remote","add","origin","https://github.com/acme/shop.git")
sha=lambda r="HEAD": subprocess.run(["git","rev-parse",r],cwd=P,capture_output=True,text=True).stdout.strip()
def push(): git("update-ref","refs/remotes/origin/main","HEAD")
push()
F=lambda kind,part,title,ev,breaks="",main=True: dict(kind=kind,parts=[part],title=title,evidence=ev,breaks=breaks,main_path=main,objection="none that holds",fix="fix it")
def put(name,o): (T/name).write_text(json.dumps(o),"utf-8");return T/name
kinds=re.findall(r"^\| `([\w-]+)` \|",(SK/"reference"/"debt.md").read_text("utf-8"),re.M);GR=re.findall(r"^### (\w+)",(SK/"reference"/"debt.md").read_text("utf-8"),re.M)
c,o=run("findings.py","add",put("a.json",dict(checked=GR,findings=[F(kinds[0],"Pay","A payment is taken twice","src/pay.ts:2","one order, one payment"),F(kinds[1],"Mail","A mail that fails is lost","src/mail.ts:1","every buyer gets a receipt",main=False),F(kinds[2],"Old","Old code stays","src/old.ts:1",main=False),F(kinds[3],"Log","Logs repeat","src/log.ts:1",main=False)])));ok("findings saved",c==0,o)
ID={t:f"finding:{i}" for t,i in zip(("pay","mail","old","log"),(f"{kinds[k]}--{p}" for k,p in enumerate(("pay","mail","old","log"))))}
c,o=run("decisions.py","save","03",put("d.json",dict(question="How do mails survive?",status="chosen",choice="A queue",because="mails get lost",checks=["A failed mail is tried again","A mail is sent only once"])));ok("decision saved",c==0,o)
w("docs/plan.md","- [x] R1. Set up the shop \u2192 check: it opens\n- [ ] R2. Buyer: Order a cake (F1) \u2192 check: the cake is in the list\n")
BOARD=dict(tool="Linear",read=DAY,team="ws",project="Shop",repo="https://github.com/Acme/Shop",labels=["Bug","Feature"],milestones=["1. Stabilise"],urgent_most=5,issues=[dict(id="ENG-9",title="Show the delivery day in the basket",state="Backlog",type="backlog",priority="low")])
PAY=dict(title="Charge the card once per order",goal="A buyer never pays twice for one order",problem="Pressing Pay again charges the card a second time",evidence="src/pay.ts:2-3",done_when=["Pressing Pay twice gives one charge in the bank list"],how_to_test="Press Pay twice with a test card and open the bank list",priority="high",label="Bug",milestone="1. Stabilise")|{"from":[ID["pay"]]}
MAIL=dict(title="Send a failed mail again until it arrives",goal="A buyer gets the receipt after a mail outage",problem="A mail that fails is dropped",evidence="src/mail.ts:1",done_when=["With the mail server off for a minute, the receipt still arrives"],how_to_test="Stop the mail server, order a cake, start it again",priority="medium",label="Bug",milestone="1. Stabilise",blocked_by=[1])|{"from":[ID["mail"],"decision:03"]}
def draft(ts,board=BOARD,at=None,**more):
    f=(at or T)/"dr.json";f.write_text(json.dumps(dict(tickets=ts,**more)),"utf-8");b=(at or T)/"bo.json";b.write_text(json.dumps(board),"utf-8");return run("tickets.py","draft",f,b,more={"CEREBRO_DIAGRAMS":str(at/"dia")} if at else {})
c,o=run("tickets.py");ok("what has no ticket",c==0 and all(i in o for i in ID.values()) and "decision:03#2" in o,o)
