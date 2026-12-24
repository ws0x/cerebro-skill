"""The plan of a project before it has code, and what is refused: python -X utf8 tests/test_blueprint.py"""
import copy
from concurrent.futures import ThreadPoolExecutor
from shop import *
c,o=new;ok("a folder without Git or code is enough",c==0 and "SHP (Corner Shop)" in o,o)
c,o=run("blueprint.py");ok("nothing saved",c==0 and "No blueprint saved" in o,o)
c,o=save(PLAN);ok("a good plan",c==0 and "Step 1: Ordering" in o and "Later: F3 Buyer: Pay online, because" in o and "Diagrams: none yet" in o and "LOOK" not in o,o)
c,o=run("project.py");ok("project.py names it","Blueprint: open since" in o and "Fewer phone orders" in o,o)
REFUSED=[
  ("a feature nobody builds",lambda p:p["steps"].pop(),"F2 (See the orders): belongs to no step"),
  ("a feature built twice",lambda p:p["steps"][1]["features"].append("F1"),"belongs to 2 steps"),
  ("a later feature in a step",lambda p:p["steps"][1]["features"].append("F3"),"builds F3, which is not in the first version"),
  ("a check that says nothing",lambda p:p["features"][0].update(check="works"),"needs a check that can fail"),
  ("left out without a reason",lambda p:p["features"][2].pop("why"),"say why it is later"),
  ("an unknown person",lambda p:p["features"][0].update(who="Boss"),"'Boss' is not one of the people"),
  ("a screen for nothing",lambda p:p["screens"].append(dict(name="Pay",**{"for":["F3"]})),"serves nothing in the first version"),
  ("an id that is not there",lambda p:p["records"][0].update({"for":["F1","F9"]}),"names F9, which is not a feature"),
  ("a promise no step proves",lambda p:p["promises"][0].update(step="Someday"),"points to 'Someday', which is not a step"),
  ("one name for two screens",lambda p:p["screens"][1].update(name="order  Form"),"'order form' is there twice"),
  ("a decision nobody saved",lambda p:p.update(decision="09"),"no saved decision 09"),
  ("agreed with open questions",lambda p:p.update(status="agreed",waiting=["who delivers?"]),"can't be agreed while"),
  ("agreed without a way to do it",lambda p:(p.update(status="agreed"),p["screens"].pop()),"no screen or outside service lets anyone do it"),
  ("a private address",lambda p:p.update(goal="Ask a@b.com"),"email"),
  ("a misspelt key",lambda p:p.update(risk=[]),"unknown: risk"),
  ("a wrong type",lambda p:p.update(steps="Ordering"),"'steps' must be a list of objects"),
  ("ids that are not a list",lambda p:p["steps"][0].update(features="F1"),"must list feature ids"),
  ("words that can't fail",lambda p:p["features"][0].update(check="It works well"),"needs a check that can fail"),
  ("a promise nobody can test",lambda p:p["promises"][0].update(check="yes"),"needs a check that can fail"),
  ("a promise proved too early",lambda p:p["promises"][0].update({"for":["F2"]}),"but F2 is built later"),
  ("a promise about a later feature",lambda p:p["promises"][0].update({"for":["F3"]}),"not a feature of the first version"),
  ("a step that is a layer",lambda p:(p["steps"][1].update(name="Backend and database")),"is a layer"),
  ("a step that ends in nothing",lambda p:p["steps"][1].update(result="done"),"needs a result"),
  ("everyone as a user",lambda p:p["people"].append(dict(name="Everyone",wants="bread")),"not a user you can ask"),
  ("a risk of every project",lambda p:p["risks"][0].update(risk="Delays"),"true for every project"),
  ("a risk nobody tests",lambda p:p["risks"][0].update(test="wait"),"needs a test"),
  ("nine features at first",lambda p:[(p["features"].append(dict(id=f"F{i}",who="Buyer",does=f"Order cake {i}",when="first",check="the cake is in the list")),p["steps"][1]["features"].append(f"F{i}")) for i in range(10,17)],"8 is the most"),
  ("helps a stranger",lambda p:p["features"][0].update(helps=["Boss"]),"helps 'Boss'"),
  ("a trial without a check",lambda p:p["steps"].append(dict(name="Try with 5 buyers",features=[],result="we know if they use it")),"give it a 'check'"),
  ("a word instead of yes or no",lambda p:p["features"][0].update(by_hand="yes"),"true or false"),
  ("agreed without naming the yes",lambda p:p.update(status="agreed"),"its number in 'agreed_in'"),
  ("agreed with an answer that isn't there",lambda p:p.update(status="agreed",agreed_in=9),"its number in 'agreed_in'"),
  ("agreed with a no",lambda p:(p["answers"].update({"All of it?":"No, not like this"}),p.update(status="agreed",agreed_in=3)),"answer 3 is not a yes"),
  ("a page that loads",lambda p:p["features"][0].update(check="The page loads correctly"),"needs a check that can fail"),
  ("a table as a step",lambda p:p["steps"][1].update(name="Create the database tables"),"is a layer"),
  ("the public as a user",lambda p:p["people"].append(dict(name="The public",wants="bread")),"not a user you can ask"),
  ("running out of time",lambda p:p["risks"][0].update(risk="We may run out of time"),"true for every project"),
  ("the same person does it twice",lambda p:p["features"][1].update(who=p["features"][0]["who"],does=p["features"][0]["does"]),"is there twice"),
  ("agreed without a word from the user",lambda p:(p.update(status="agreed"),p.pop("answers")),"without the user's word"),
  ("a check that repeats the feature",lambda p:p["features"][0].update(check="The buyer can order bread"),"only says it again"),
  ("a promise that repeats itself",lambda p:p["promises"][0].update(check="An order is never lost"),"only says it again"),
  ("a check only the builder sees",lambda p:p["features"][0].update(check="the data is stored in the database"),"only the builder can see"),
  ("a success nobody can count",lambda p:p["success"].append("People like it"),"nobody can count 'People like it'"),
  ("used before it is made",lambda p:p["records"][0].update(made_by="F2"),"F1 needs 'Order' in 'Ordering', but F2 makes it only in 'Baking list'"),
  ("made by something later",lambda p:p["records"][0].update(made_by="F3"),"made_by F3, which is not a feature of the first version"),
  ("corrected by nothing",lambda p:p["records"][0].update(changed_by="F9"),"changed_by F9, which is not"),
  ("corrected somehow",lambda p:p["records"][0].update(changed_by="yes"),"needs a feature or a sentence in 'changed_by'"),
  ("used by people before the promise holds",lambda p:(p.update(live_from="Ordering"),p["promises"][0].update(step="Baking list")),"real people use it after 'Ordering', but"),
  ("live after no step",lambda p:p.update(live_from="Soon"),"'Soon' is not a step"),
  ("agreed without a way to correct it",lambda p:(p["records"][0].pop("changed_by"),p.update(status="agreed",agreed_in=2)),"can't be agreed yet: how is a mistake corrected"),
  ("agreed without asking what exists",lambda p:(p.pop("instead"),p.update(status="agreed",agreed_in=2)),"can't be agreed yet: what exists already"),
  ("answers without a place",lambda p:p.update(heard=[2]),"'heard' must say"),
  ("an answer that was never given",lambda p:p.update(heard={"99":"F1"}),"there is no answer 99"),
  ("heard in a feature that is gone",lambda p:p.update(heard={"2":"F9"}),"should be in 'F9', which is not in the plan"),
  ("left out without a word",lambda p:p.update(heard={"2":"left out"}),"say why answer 2 is left out"),
  ("made by nobody knows what",lambda p:p["records"][0].update(made_by="To be decided"),"needs a feature or a sentence in 'made_by'"),
  ("corrected n/a",lambda p:p["records"][0].update(changed_by="n/a n/a"),"needs a feature or a sentence in 'changed_by'"),
  ("a check that is an opinion",lambda p:p["features"][0].update(check="everything looks right"),"is an opinion"),
  ("no bugs as a check",lambda p:p["features"][0].update(check="she finds no bugs"),"is an opinion"),
  ("a happy buyer as a check",lambda p:p["features"][1].update(check="the buyer is satisfied"),"is an opinion"),
  ("agreed with a wish to see it again",lambda p:(p["answers"].update({"All of it?":"Show me again with the changes first"}),p.update(status="agreed",agreed_in=3)),"answer 3 is not a yes"),
  ("agreed with a stop",lambda p:(p["answers"].update({"All of it?":"Stop, that is not what I asked for"}),p.update(status="agreed",agreed_in=3)),"answer 3 is not a yes"),
  ("agreed with a no that has a yes word",lambda p:(p["answers"].update({"All of it?":"No, I don't agree"}),p.update(status="agreed",agreed_in=3)),"answer 3 is not a yes"),
  ("care that is not text",lambda p:p.update(care=["me"]),"'care' must be text"),
  ("a person without a wish",lambda p:p["people"][0].pop("wants"),"people 1: 'wants' is empty")]
def refused(x):  # nothing is saved, so these can run side by side
    i,(name,change,says)=x;p=copy.deepcopy(PLAN);change(p);f=T/f"plan-{i}.json";f.write_text(json.dumps(p),"utf-8");return name,says,*run("blueprint.py","save",f)
with ThreadPoolExecutor(4) as pool: results=list(pool.map(refused,enumerate(REFUSED)))
for name,says,c,o in results: ok(name,c!=0 and "NOT SAVED" in o and says in o and "Traceback" not in o,o)
for name,p in [("a list",[1]),("not JSON","{"),("empty",{}),("numbers",dict(PLAN,goal=3,people=[3],success=[3]))]:
    c,o=save(p);ok("refused calmly: "+name,c!=0 and "NOT SAVED" in o and "Traceback" not in o,o)
c,o=but(lambda p:(p["promises"][0].pop("for"),p["features"].extend(dict(id=f"F{i}",who="Buyer",does=f"Pay {i} in cash",when="first",check="the money is in the drawer",by_hand=True) for i in range(10,18)),p["steps"][1]["features"].extend(f"F{i}" for i in range(10,18))));ok("hand work doesn't count as building, and a loose promise is named",c==0 and "don't name their features in 'for'" in o and "An order is never lost" in o,o)
c,o=but(lambda p:(p["features"][0].update(check="二人が同時に注文すると一人は断られる"),p["steps"][0].update(result="店主は注文を見る"),p["features"][1].update(does=p["features"][0]["does"],check="Bell rings"),p["steps"][1].update(name="Set up the server"),p.update(live_from="Set up the server"),p["risks"][0].update(risk="It takes too long.")));ok("odd but fair wording",c==0,o)
c,o=but(lambda p:p.update(fixed=["mails come from info@bakery.example"]));ok("an address is refused",c!=0 and "email" in o,o)
pj=T/"mail.json";q=json.loads(json.dumps(PLAN));q["fixed"]=["mails come from info@bakery.example"];pj.write_text(json.dumps(q),"utf-8");c,o=run("blueprint.py","save",pj,"--allow","info@bakery.example");ok("an address they agreed to",c==0,o)
c,o=but(lambda p:[p.pop(k) for k in ("instead","care","live_from")]+[p["records"][0].pop("made_by"),p["screens"][0].pop("says")]);ok("asks for what is still open",c==0 and all(x in o for x in ("LOOK: what exists already","LOOK: who fixes it","LOOK: after which step","LOOK: where does it come from","Add 'says' to: Order form")),o)
c,o=but(lambda p:(p["records"][0].update(made_by="the baker writes the first ones by hand, later F2"),p["features"][0].update(check="the buyer sees the order and its number")));ok("a sentence says where it comes from until then",c==0 and "LOOK" not in o,o)
for words_,look in (("No changes, go ahead.",0),("No objections. Yes, build it.",0),("Not bad, go ahead",0),("OK, all of it",0),("Ja, genau so",0),("Yes, but without the cakes",1),("Ship it",1)):
    f=D/"_Cerebro/SHP blueprint.json";f.unlink(missing_ok=True);c,o=but(lambda p:(p["answers"].update({"All of it?":words_}),p.update(status="agreed",agreed_in=3)));ok("a yes in their words: "+words_,c==0 and ("a yes to the whole plan?" in o)==bool(look),o)
f.unlink();save(PLAN)
c,o=but(lambda p:p["records"][0].update(changed_by="the baker crosses it out. Later the buyer pays again, F3"));ok("a sentence may name a later feature",c==0,o)
for x in ("the customer is not found any more","she sees the error text and the order is still there","no bread is left on the list"):
    c,o=but(lambda p:p["features"][0].update(check=x));ok("a fair check: "+x,c==0,o)
c,o=but(lambda p:(p.update(live_from="Baking list"),p["promises"][0].update(step="Baking list")));ok("proved in the step people start with",c==0,o)
c,o=but(lambda p:p["features"][0].update(does="Payments"));ok("a feature without a verb","Start with a verb: Payments" in o,o)
c,o=but(lambda p:p.pop("promises"));ok("no promises","LOOK: no promises" in o,o)
c,o=but(lambda p:(p.update(risks=[],success=[]),p["features"].pop()));ok("advice, not a refusal",c==0 and "LOOK: no risks" in o and "LOOK: nothing is left for later" in o and "LOOK: nothing says how" in o,o)
c,o=but(lambda p:(p.update(status="agreed",agreed_in=2),p["features"].append(dict(id="F4",who="Buyer",does="Pay in cash",when="first",check="the money is in the drawer",by_hand=True)),p["steps"][0]["features"].append("F4"),p["steps"].append(dict(name="Try with 5 buyers",features=[],result="we know if they use it",check="five buyers order twice without help"))));ok("work by hand, a trial and fixed facts are fine",c==0 and "Fixed: open before Easter" in o and "Step 3: Try with 5 buyers" in o,o)
c,o=but(lambda p:(p["people"].append(dict(name="Buyer without a phone",wants="bread too")),p["features"][0].pop("check") and p["features"][0].update(check="Mr Smith sees the order"),p["screens"].pop(),p["records"][0].pop("holds")));ok("says who and what is forgotten",c==0 and all(x in o for x in ("nothing for: Buyer without a phone","no screen or outside service lets anyone do F2","may see them: Order","Mr Smith")),o)
c,o=but(lambda p:(p["people"].append(dict(name="Buyer without a phone",wants="bread too")),p["features"][1].update(helps=["Buyer without a phone"])));ok("helped by someone else counts",c==0 and "nothing for" not in o,o)
done()
