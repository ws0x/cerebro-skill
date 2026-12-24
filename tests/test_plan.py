"""A plan has no files to compare, so it is compared with the code that appears after it: python -X utf8 tests/test_plan.py"""
from saved import *
git("add","-A");git("commit","-qm","before the plan")
def state(): o=run("project.py")[1];return next((l for l in o.splitlines() if l.strip().startswith("TST-03")),o)
def note(**change):
    n=json.loads(nf.read_text("utf-8"));d=n["diagrams"]["03"];d.update(change);[d.pop(k) for k,v in change.items() if v is None];nf.write_text(json.dumps(n),"utf-8")
QUIET="a plan, and no code was added since";SEEN="LOOK AGAIN: a plan, and code was added since: "
w("src/draft.ts","1\n")  # being written while the plan is saved, so it is not news
c,o=pub("03",'K("blue","code","Aa","x",gap=True)',"- Aa => planned: orders must not get lost",mode="design");ok("plan saved",c==0,o)
w("docs/idea.md","1\n");w("src/b/plan.test.ts","1\n");w("data.json","1\n");git("add","-A");git("commit","-qm","notes");l=state();ok("notes, tests, data and earlier drafts are not news",l.endswith(QUIET),l)
w("src/a/one.ts","x\n// why\n");l=state();ok("a comment is not news",l.endswith(QUIET),l)
w("src/orders/save.ts","1\n");l=state();ok("new code is",l.endswith(SEEN+"src/orders/save.ts"),l)
git("add","-A");git("commit","-qm","built");l=state();ok("also once committed",l.endswith(SEEN+"src/orders/save.ts"),l)
note(plan=None,marks=None,sources=None,folders=None,beside=None,seen=None);l=state();ok("a plan saved by an older Cerebro",SEEN in l and "src/orders/save.ts" in l,l)
note(commit="");l=state();ok("a plan from before the first commit: all code is new",SEEN in l and l.endswith(" ..."),l)
note(commit="0"*40);l=state();ok("a commit that is gone",l.endswith("can't tell if it is current"),l)
(D/"_Cerebro"/"TST proof"/"TST-03.md").write_text("- Aa => from you: 24 Dec","utf-8");note(commit="");l=state();ok("what the user said is not a plan",l.endswith("can't tell if it is current"),l)
done()
