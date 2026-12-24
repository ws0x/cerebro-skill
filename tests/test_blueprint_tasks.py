"""The pictures of a plan, its changes and its task list: python -X utf8 tests/test_blueprint_tasks.py"""
from shop import *
# --- drawing it: solid is what the user said, dashed what Cerebro suggests
save(PLAN)
def draw(cards,proof,num="01",mode="blueprint",arrow=None):
    p=T/f"SHP-{num}.py";p.write_text(f'from kit import *\nd=D(1)\nd.head("lock","blue","SHP-{num}: Corner Shop, plan","Nothing is built yet")\nd.zrow(0,"blue","Z",[{cards}],{arrow!r})\nd.save("SHP-{num}.excalidraw")\n',"utf-8")
    m=T/"m.md";m.write_text(proof,"utf-8");return run("publish.py","SHP",num,"Plan",mode,p,m)
c,o=draw('K("blue","code","Order bread","x")',"- Order bread => planned: phones ring all morning");ok("a suggestion must be dashed",c!=0 and "draw it dashed" in o,o)
c,o=draw('K("blue","code","Order bread","Buyer, Baker, Order form, Order list. An order is never lost",k="F1"),K("red","warn","Buyers keep phoning","x"),K("blue","code","See the orders","Mail service, Pay online",gap=True)',"- Order bread => from you: 24 Dec, answer 2\n- Buyers keep phoning => planned: it would make this pointless\n- See the orders => planned: she bakes too much today");ok("said is solid, a risk may be red",c==0 and "LOOK" not in o,o)
c,o=run("blueprint.py");ok("names what no diagram shows, and nothing is old","LOOK: no blueprint diagram shows: Ordering, Baking list" in o and "changed after" not in o and "calls" not in o,o)
S="- Order bread => from you: 24 Dec{}\n- Weekly report => from you: 24 Dec, answer 1\n- Order bread -> Weekly report => from you: 24 Dec, answer 1";TWO='K("blue","code","Order bread","x"),K("blue","code","Weekly report","x"{},k="F1, F2, F3, F2")'
c,o=draw(TWO.format(""),S.format(""),"02",arrow="blue");ok("said, but in no answer",c!=0 and "'order bread' says it came from the user" in o and "answers 1 to 2" in o,o)
c,o=draw(TWO.format(""),S.format(", answer 7"),"02",arrow="blue");ok("an answer that isn't there",c!=0 and "says it came from the user" in o,o)
c,o=draw(TWO.format(""),S.format(", agreed"),"02",arrow="blue");ok("nothing is agreed yet",c!=0 and "nothing is agreed yet" in o,o)
c,o=draw(TWO.format(""),S.format(", answer 2").rsplit("\n",1)[0],"02",arrow="blue");ok("an arrow to a card with a long tag needs proof",c!=0 and "no proof for the arrow 'order bread -> weekly report'" in o,o)
c,o=draw(TWO.format(",gap=True"),S.format(", answer 2").replace("report => from you: 24 Dec, answer 1\n","report => planned: she asks each week\n"),"02",arrow="blue");ok("a dashed card with a long tag is dashed",c==0 and "1 arrows" in o,o)
m=T/"m.md";m.write_text("- Order bread => from you: 24 Dec, answer 2\n- Baker => from you: 24 Dec, answer 9","utf-8");c,o=run("proof.py",m);ok("the answer stands beside the card","answer 2: What first? Order bread and see the orders" in o and "there is no answer 9" in o,o)
c,o=run("blueprint.py");ok("a tagged card with another name","SHP-02 calls F1, F2, F3, F2 'Weekly report', and the plan says 'Order bread'" in o,o)
for f in D.glob("SHP-02*"): f.unlink()
(D/"_Cerebro/SHP proof/SHP-02.md").unlink()
# --- the plan changes, the picture doesn't
c,o=but(lambda p:p["promises"][0].update(check="pull the plug after pressing Order, and it is still there"));ok("saved before the plan changed","changed after these were saved: SHP-01" in o,o)
c,o=but(lambda p:p["features"][0].update(does="Order a cake"));ok("an old name","SHP-01 calls F1 'Order bread', and the plan says 'Order a cake'" in o,o)
c,o=but(lambda p:(p["features"][0].update(id="F8"),p["promises"][0].update({"for":["F8"]}),p["records"][0].update(made_by="F8"),[r["for"].__setitem__(r["for"].index("F1"),"F8") for k in ("screens","records","outside") for r in p[k] if "F1" in r["for"]],p["steps"][0].update(features=["F8"])));ok("a dropped feature","SHP-01 still shows 'Order bread' (F1), which is not in the plan" in o,o)
c,o=save(json.dumps(PLAN).replace("Baker","Shopkeeper").replace("baker","shopkeeper"));ok("an old word on a card without a tag","'baker' was in a name you dropped" in o and "stands in SHP-01" in o,o)
f=D/"_Cerebro/SHP blueprint.json";c,o=save(f.read_text("utf-8"));ok("a saved plan can be saved again, and still knows the old word",c==0 and "'baker' was in a name you dropped" in o,o)
q=json.loads(f.read_text("utf-8"));q["still_right"]=["Baker"];c,o=save(q);ok("a word they looked at and kept",c==0 and "'baker' was" not in o,o)
but(lambda p:p["people"].append(dict(name="School office",wants="bread for lunch")));c,o=but(lambda p:(p.update(waiting=["Does the office pay?"]),p["features"][1].update(does="See the orders of the office")));ok("someone who left, while the plan still has the word","'office' was in a name you dropped" in o and "the plan, waiting 1" in o and "the plan, features 2 does" in o,o)
V=json.dumps(PLAN).replace("See the orders","See the bread of each oven").replace("Order bread","Order bread by voice").replace("Order list","Voice")
save(V);c,o=save(V.replace("voice","voice group").replace("Voice","Voice group"));ok("a longer name is everywhere","is now 'voice" not in o,o)
save(V);c,o=save(V.replace("by voice","by voice group").replace('"Voice"','"Voice group"').replace("Fewer phone orders","Fewer calls by voice"));ok("a word that got longer still stands alone","'voice' is now 'voice group', and the old word still stands in the plan, goal" in o,o)
c,o=but(lambda p:p["screens"][0].update({"for":["F1","F2"]}));draw('K("blue","code","Order bread","x",k="F1"),K("blue","code","Order form","x",k="F1")',"- Order bread => from you: 24 Dec, answer 2\n- Order form => from you: 24 Dec, answer 2","02");c,o=run("blueprint.py");ok("a card that misses a feature","SHP-02 shows 'Order form' for F1, and the plan also has F2 there" in o,o)
for f in D.glob("SHP-02*"): f.unlink()
(D/"_Cerebro/SHP proof/SHP-02.md").unlink();(D/"_Cerebro/SHP blueprint.json").unlink();save(PLAN)
c,o=but(lambda p:p["people"][1].update(name="Bakers") or p["features"][1].update(who="Bakers"));ok("one or many is the same word","'baker' was" not in o,o)
c,o=save(json.dumps(PLAN).replace('"F1"','"1"'));ok("a bare number as id",c!=0 and "such as F1" in o and "Traceback" not in o,o)
c,o=save(PLAN);ok("the same plan again is not old","changed after" not in o,o)
def state(): return next(l for l in run("project.py")[1].splitlines() if l.strip().startswith("SHP-01"))
l=state();ok("no code yet",l.endswith("a plan, and no code was added since"),l);w("src/order.ts","1\n");git("init","-q");l=state();ok("the first code","LOOK AGAIN: a plan, and code was added since: src/order.ts" in l,l)
# --- the task list
to=P/"docs/plans/first.md";c,o=run("blueprint.py","tasks",to);ok("only an agreed plan becomes tasks",c!=0 and "hasn't agreed" in o and not to.exists(),o)
dec=T/"d.json";dec.write_text(json.dumps(dict(question="Where do orders live?",status="chosen",choice="One table",because="40 orders a day",checks=["the order is saved before the mail goes out"])),"utf-8");run("decisions.py","save","02",dec)
yes=0
def agree(p):
    p["answers"].update({f"All of it, {i}?":"Yes, agreed" for i in range(yes+1)});p.update(status="agreed",agreed_in=3+yes,decision="02",still_right=["phone"],risks=p["risks"]+[dict(risk="Nobody comes back.",test="ten orders, count who returns",step="Ordering",when="after")])
o_=json.loads(dec.read_text("utf-8"));dec.write_text(json.dumps(o_|{"status":"open"}),"utf-8");run("decisions.py","save","02",dec);c,o=but(agree);ok("agreed, but the way to build it is open",c!=0 and "while decision 02 is open" in o,o)
dec.write_text(json.dumps(o_|{"choice":"One table for the customer"}),"utf-8");run("decisions.py","save","02",dec);c,o=but(lambda p:(agree(p),p["people"][0].update(name="Customer"),[f.update(who="Customer") for f in p["features"] if f["who"]=="Buyer"]));c,o=but(agree);ok("an old yes doesn't cover a new plan",c!=0 and "changed after their yes in answer 3: people, features" in o,o);yes=1;c,o=but(agree);ok("an old name in the decision","'customer' was in a name you dropped" in o and "decision 02, choice" in o,o)
dec.write_text(json.dumps(o_),"utf-8");run("decisions.py","save","02",dec)
c,o=but(agree);ok("an old yes doesn't cover another way to build it",c!=0 and "answer 4: the decision" in o,o);yes=2
but(lambda p:(agree(p),p.update(status="open")));c,o=run("blueprint.py");ok("an earlier yes needs no place in the plan",'3 "Yes, agreed"' not in o and '4 "Yes, agreed"' not in o and '1 "My customers' in o,o)
c,o=but(agree);ok("agreed",c==0 and "decision SHP-02" in o,o)
hide=[(f,f.read_bytes()) for f in D.glob("SHP-*.excalidraw")];[f.unlink() for f,_ in hide];c,o=run("blueprint.py","tasks",to);ok("no tasks without a picture",c!=0 and "has no picture yet" in o and not to.exists(),o);[f.write_bytes(b) for f,b in hide]
c,o=run("blueprint.py","tasks",to);ok("no tasks from old pictures",c!=0 and "NOT WRITTEN" in o and "SHP-01" in o and not to.exists(),o)
c,o=draw('K("blue","code","One table","x")',"- One table => from you: 24 Dec, answer 8","02","design");ok("the architecture picture names its answer too",c!=0 and "'one table' says it came from the user" in o,o)
c,o=draw('K("blue","code","Order bread","x",k="F1")',"- Order bread => from you: 24 Dec, agreed");ok("agreed is enough now",c==0,o)
c,o=run("blueprint.py","tasks",to);ok("no tasks while a feature is in no picture",c!=0 and "no diagram shows 'See the orders'" in o,o)
nf=D/"_Cerebro/SHP.json";draw('K("blue","code","Order bread","x",k="F1"),K("blue","code","See the orders","x",k="F2")',"- Order bread => from you: 24 Dec, agreed\n- See the orders => from you: 24 Dec, agreed")
new=nf.read_text("utf-8");note=json.loads(new);note["diagrams"]["01"].pop("blueprint");nf.write_text(json.dumps(note),"utf-8");c,o=run("blueprint.py","tasks",to);ok("a picture without a mark counts as old",c!=0 and "changed after these were saved: SHP-01" in o,o);nf.write_text(new,"utf-8")
c,o=run("blueprint.py","tasks",to);ok("no tasks while an answer went nowhere",c!=0 and 'no card names these answers of the user: 1 "My customers, and me"' in o and not to.exists(),o)
heard=lambda p:(agree(p),p.update(heard={"1":"Buyer, Baker","2":"features"},still_right=["phone","buyer","customer"]));c,o=but(heard);ok("answers the plan follows",c==0 and "no card names" not in o and "changed after" not in o,o)
c,o=run("blueprint.py","tasks",to);t=to.read_text("utf-8") if to.exists() else ""
ok("tasks in order, each with a check",c==0 and "12 tasks in 2 steps" in o and [l[6:].split()[0] for l in t.splitlines() if l.startswith("- [ ]")]==[f"R{i}." for i in range(1,13)] and t.count("→ check: ")==12,o+t)
at=[t.rfind(x) for x in ("Buyers keep phoning","Buyer: Order bread (F1)","Always true: An order is never lost","Nobody comes back","## Step 2")];ok("risk first, then the feature, its promise, and the risk that needs them",at==sorted(at) and at[0]>0,t)
ok("holds what an outsider needs",all(x in t for x in ("**Goal:** Fewer phone orders","**Approach:** One table, because 40 orders a day","**Assumed:** about 40","**Not in this version:** Pay online","SHP-01 Plan","**Fixed:** open before Easter","Nothing is kept too long: Order (1 year)","**Person:** Buyer, wants bread kept aside","**Screen:** Order form (F1): the bread, and one button","**Record:** Order (F1, F2): name and bread. Belongs to the shop. Kept 1 year. Seen by the shop","**Outside service:** Mail service (F1)","**Must be built so that:** the order is saved before the mail","**Why not The phone:** it rings","**Looked after by:** the baker's sister","When empty or failing it says: No orders yet","Made by: F1. Wrong or called off: the buyer phones","a lost Order can be brought back","R5. A wrong Order, or one that is called off: the buyer phones, and the baker crosses it out → check: put a mistake in","Who can open it: whoever has the link","What is assumed is true","Write down how it is today","**Next:** R1.","Did it work?")),t)
again=P/"docs/plans/again.md"
def old_list(change,tick=("R4.",)):
    """The list with some tasks done and something changed in it, as if the plan had been different then."""
    x=t
    for r in tick: x=x.replace(f"- [ ] {r}",f"- [x] {r}")
    to.write_text(change(x),"utf-8");again.unlink(missing_ok=True);c,o=run("blueprint.py","tasks",again,to);return c,o,again.read_text("utf-8") if again.exists() else ""
ALL=[f"R{i}." for i in range(1,13)]
c,o,u=old_list(lambda x:x,ALL);ok("nothing changed, everything stays done",c==0 and u.count("- [x]")==12 and "every task is done" in u and "done before" not in u.split("## Step 1")[1],o+u)
c,o,u=old_list(lambda x:x,());ok("nothing was done yet",c==0 and "- [x]" not in u and "nothing is built yet" in u and "LOOK" not in o,o)
c,o,u=old_list(lambda x:x.replace("the right total","the right total (done 6 April)"),["R4.","R9."]);ok("a builder's own note keeps its tick","2 stay ticked" in o and "right total (done 6 April)" in u,o+u)
c,o,u=old_list(lambda x:x.replace("**Approach:** One table","**Approach:** A spreadsheet"),ALL);ok("another way to build it: what was built is checked again",u.count("- [x]")==3 and "R4. Buyer: Order bread (F1) → check: an order appears in the list ← done before as R4. Check it again: the approach" in u,o+u)
c,o,u=old_list(lambda x:x.replace("(F1): the bread, and one button","(F1): a photo"),ALL);ok("a finished screen shows other things","- [ ] R4." in u and "Screen 'Order form'" in u and "- [x] R9. Baker: See the orders (F2)" in u and "- [ ] R7. Always true" in u,o+u)
c,o,u=old_list(lambda x:x.replace("name and bread.","name."),ALL);ok("a finished record holds other things",all(f"- [ ] R{i}." in u for i in (4,5,7,9)) and "- [x] R6." in u,o+u)
c,o,u=old_list(lambda x:"\n".join(l for l in x.splitlines() if "Screen:** Order list" not in l),ALL);ok("a new screen puts a promise to the test again","- [ ] R7. Always true" in u and "- [x] R4." in u and "Screen 'Order list'" in u,o+u)
c,o,u=old_list(lambda x:x.replace("**Assumed:** about 40","**Assumed:** about 10"),ALL);ok("a new assumption has to be asked","- [ ] R2." in u and "what is assumed" in u and u.count("- [x]")==11,o+u)
c,o,u=old_list(lambda x:x.replace("Always true: An order is never lost","Always true: An order is not lost").replace("Order bread (F1)","Order buns (F1)"),ALL);ok("a new name: the list still says it was done","R4. Buyer: Order bread (F1) → check: an order appears in the list ← done before as R4. Check it again: its own words" in u and "- [ ] R7. Always true" in u and "done before as R7" in u and "'done before'" in u.split("## What")[0],o+u)
c,o,u=old_list(lambda x:x.replace("- [ ] R12.","- [x] R12. Buyer: Pay online (F3) → check: the money arrives\n- [ ] R13."),["R4."]);ok("finished work that is gone from the plan becomes a task","LOOK: Buyer: Pay online (F3): done before as R12, and not in the plan any more" in o and "## First: taken out of the plan\n\n- [ ] R1. Take out what is not in the plan any more: Buyer: Pay online (F3) → check" in u and "- [x] R5. Buyer: Order bread" in u and "**Next:** R1." in u,o+u)
third=P/"docs/plans/third.md";to.write_text(u.replace("- [x] R5. Buyer: Order bread (F1) → check: an order appears in the list","- [ ] R5. Buyer: Order bread (F1) → check: an order appears in the list ← done before as R4. Check it again: the approach"),"utf-8");c,o=run("blueprint.py","tasks",third,to);v=third.read_text("utf-8");ok("a third list still knows it","done before as R4. Check it again: the approach" in v and "- [ ] R1. Take out" in v and v.count("Take out what is not")==1,o+v)
to.write_text(v.replace("- [ ] R1.","- [x] R1.").replace("- [ ] R5.","- [x] R5."),"utf-8");third.unlink();c,o=run("blueprint.py","tasks",third,to);v=third.read_text("utf-8");ok("checked again is done","- [x] R4. Buyer: Order bread (F1) → check: an order appears in the list\n" in v and "Take out" not in v,o+v);third.unlink();again.unlink(missing_ok=True)
c,o,u=old_list(lambda x:x);ok("a picture that says nothing is built","SHP-01 still says 'Nothing is built yet'" in o,o);again.unlink()
c,o=run("blueprint.py","tasks",P/"docs/plans/more.md",P/"nothing.md");ok("an earlier list that isn't there",c!=0 and "can't read" in o and "Traceback" not in o,o)
k=T/"SHP-03.py";k.write_text('from kit import *\nd=D(1)\nd.head("lock","blue","SHP-03: Corner Shop, roadmap","Nothing is built yet")\nr,y=d.zrow(0,"blue","Z",[K("blue","code","Order bread","Ordering, Baking list",k="F1")])\nd.key(y+30)\nd.save("SHP-03.excalidraw")\n',"utf-8")
m=T/"SHP-03.md";m.write_text("- Order bread => from you: 24 Dec, agreed\n","utf-8");c,o=run("publish.py","SHP","03","Roadmap","blueprint",k,m);ok("the key must say what dashed means here",c!=0 and "Dashed: suggested, not agreed yet" in o,o)
k.write_text(k.read_text("utf-8").replace("d.key(y+30)",'d.key(y+30,"Dashed: suggested, not agreed yet")'),"utf-8");c,o=run("publish.py","SHP","03","Roadmap","blueprint",k,m);ok("the right key",c==0,o)
t2=P/"docs/plans/second.md";c,o=run("blueprint.py","tasks",t2);ok("Scope and Roadmap each have to be complete",c!=0 and "SHP-03 (Roadmap) doesn't show: See the orders" in o and "no picture has Scope in its purpose" in o and not t2.exists(),o)
to.write_text("- [x] R1. done\n","utf-8");c,o=run("blueprint.py","tasks",to);ok("never over finished tasks",c!=0 and "is there already" in o and to.read_text("utf-8")=="- [x] R1. done\n",o)
c,o=run("project.py","rename","Corner Bakery");ok("rename says which pictures still show the old name",c==0 and "still says 'Corner Shop': SHP-01" in o,o)
for more,want,own in (("",0,"[2]"),(",dash=True",2,"[2]"),("",1,"[(2,None,0,True)]")):
    f=T/"L.py";f.write_text('from kit import *\nd=D(1)\nd.lanes(0,[("A","blue","person"),("B","blue","person")],[dict(l=0,c=0,card=K("blue","code","One","x"),to=[1]),dict(l=0,c=1,card=K("blue","code","Two","x",True),to='+own+'),dict(l=1,c=1,card=K("blue","code","Three","x"),to=[3]),dict(l=1,c=2,card=K("blue","code","Four","x"))],4'+more+')\nd.save("L.excalidraw")\n',"utf-8");run("draw.py",f)
    e=[x for x in json.loads((T/"L.excalidraw").read_text("utf-8"))["elements"] if x["type"]=="arrow"];ok("lanes draw dashed arrows only when asked",len(e)==3 and sum(x["strokeStyle"]=="dashed" for x in e)==want,str(e)[:300])
c,o=run("blueprint.py","nonsense");ok("wrong use",c!=0 and "Use:" in o and "Traceback" not in o,o)
done()
