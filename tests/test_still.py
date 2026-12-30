"""Is a saved diagram still true? Stale saves, lines that moved, and 'still right': python -X utf8 tests/test_still.py"""
from saved import *
CODE="import a\n\nexport function pay(){\n  check()\n  charge()\n}\n"
w("src/pay.ts",CODE);git("add","-A");git("commit","-qm","2")
PROOF="- Aa => src/pay.ts:3-5\n- Bb => src/b/x.ts:1\n"
c,o=pub("03",A+","+B,PROOF);ok("saved",c==0,o)
note=lambda: json.loads(nf.read_text("utf-8"))["diagrams"]["03"]
kept=D/"_Cerebro"/"TST proof"/"TST-03.md";lines=kept.with_name("TST-03.lines.json")
ok("the notes hold no words of the code",lines.is_file() and "charge" not in lines.read_text("utf-8"),lines.read_text("utf-8") if lines.is_file() else "")
c,o=pub("03",A+","+B,PROOF);ok("nothing changed, saving again is fine",c==0,o)
# --- the lines only moved
w("src/pay.ts","let a\nlet b\n"+CODE)
c,o=pub("03",A+","+B,PROOF);ok("moved lines stop the save",c!=0 and "is at line 5 now" in o and "--move" in o,o)
c,o=run("proof.py",kept);ok("proof.py says where they went","MOVED since it was saved: src/pay.ts:3 is at line 5 now" in o,o)
c,o=run("proof.py",kept,"--move");ok("the saved proof is not changed by hand",c!=0 and "Copy it" in o and kept.read_text("utf-8")==PROOF,o)
mine=T/"copy";mine.mkdir();mine=mine/"TST-03.md";mine.write_text(PROOF,"utf-8")
c,o=run("proof.py",mine,"--move");ok("the copy gets the new numbers",c==0 and "src/pay.ts:5-7" in mine.read_text("utf-8") and "x.ts:1" in mine.read_text("utf-8"),o)
c,o=pub("03",A+","+B,mine.read_text("utf-8"));ok("then it saves",c==0,o)
# --- still right
w("src/pay.ts","let a\nlet b\nlet c\n"+CODE);c,o=run("project.py");ok("moved lines alone ask for nothing","TST-03" in o and "LOOK AGAIN" not in o and "changed elsewhere: src/pay.ts" in o,o)
c,o=run("project.py","right","03");ok("moved lines can be confirmed",c==0,o);ok("with the new numbers","src/pay.ts:6-8" in kept.read_text("utf-8"),kept.read_text("utf-8"))
c,o=run("project.py");ok("and the mark is gone","still right on" in o and "LOOK AGAIN" not in "".join(l for l in o.splitlines() if "TST-03" in l),o)
# --- a cited line says something else
w("src/pay.ts",("let a\nlet b\nlet c\n"+CODE).replace("  check()\n","  // no check\n"))
now=kept.read_text("utf-8");before=note()
c,o=run("project.py","right","03");ok("a changed line can't be waved through",c!=0 and "'aa' (src/pay.ts:6)" in o and note()==before,o)
c,o=pub("03",A+","+B,now);ok("nor saved again as new",c!=0 and "'aa' (src/pay.ts:6)" in o and "--read-again" in o and "'bb'" not in o,o)
c,o=pub("03",'K("blue","code","Aa","no check now"),'+B,now);ok("a corrected card is fine",c==0,o)
w("src/pay.ts","let a\nlet b\nlet c\n"+CODE);c,o=pub("03",'K("blue","code","Aa","no check now"),'+B,now,"lifecycle","--read-again");ok("read again and still right",c==0,o)
c,o=run("project.py","right","03","--read-again");ok("still right after reading",c==0,o)
(P/"src/pay.ts").unlink();c,o=run("project.py","right","03","--read-again");ok("a file that is gone is never right",c!=0 and "not right any more" in o,o)
for name,a in (("no number",()),("no such diagram",("09",)),("other project's words",("TST-03",))):
    c,o=run("project.py","right",*a);ok("right: "+name,c!=0 and "Traceback" not in o,o)
# --- a diagram from an older Cerebro has no fingerprints: the commit it was drawn at tells
w("src/pay.ts",CODE+"let z\n");git("add","-A");git("commit","-qm","3");c,o=pub("04",A,"- Aa => src/pay.ts:4");ok("fourth",c==0,o)
(kept.with_name("TST-04.lines.json")).unlink();w("src/pay.ts",CODE.replace("check()","skip()"))
c,o=pub("04",A,"- Aa => src/pay.ts:4");ok("an older note is checked too",c!=0 and "'aa' (src/pay.ts:4)" in o,o)
# --- two places with the same words
sys.path.insert(0,str(SK/"scripts"));import shared as s
def went(old,new,a,b):
    f=P/"src/same.ts";f.write_text(old,"utf-8");saved=s.quotes(P,f"- Aa => src/same.ts:{a}-{b}");f.write_text(new,"utf-8");return s.follow(P,saved)["aa"][0][2]
two="a{\n  go()\n}\nb{\n  go()\n}\n"
guard="function a(){\n  if(!u) return no()\n  return x\n}\nfunction b(){\n  if(!u) return no()\n  return x\n}\n"
ok("a removed guard isn't its twin further down",went(guard,guard.replace("  if(!u) return no()\n","",1),2,2) is None);ok("a block moved elsewhere",went("one\ntwo\nthree\nfour\n","three\nfour\none\ntwo\n",1,2)==(3,4));ok("a line put in between",went("a\nb\n","a\nnew\nb\n",1,2) is None)
def again(proof,old,new):
    f=P/"src/same.ts";f.write_text(old,"utf-8");saved=s.quotes(P,proof);f.write_text(new,"utf-8");to=s.follow(P,saved);one=s.renumber(proof,to);return one,s.renumber(one,to),s.left(to["aa"],one.partition("=>")[2])
ten="".join(f"line{n}()\n" for n in range(1,11))
for form,want in ((":3, :5",":5, :7"),(":3,5",":5,7"),(" lines 3, 5 to 6"," lines 5, 7-8"),(":3-5",":5-7"),("#L3-L5",":5-7"),(":3 and src/same.ts:5",":5 and src/same.ts:7")):
    one,two_,rest=again("- Aa => src/same.ts"+form,ten,"x()\ny()\n"+ten);ok("new numbers in"+form,one=="- Aa => src/same.ts"+want and two_==one and not rest,one)
ok("the right one of two equal lines",went(two,"// x\n// y\n// z\n"+two,5,5)==(8,8));ok("spaces don't count",went("a\nb\n","a\n    b\n",2,2)==(2,2));ok("gone is gone",went("a\nb\n","a\nc\n",2,2) is None)
c,o=pub("05",A,"- Aa => README.md:1");ok("only a document says so",c==0 and "LOOK: only a document says this, no code: aa" in o,o)
w("src/m.ts","m()\n");w("src/n.ts","n()\n");w("src/credentials.ts","check()\n");two_places="- Aa => src/m.ts:1, src/n.ts:1\n- Bb => src/credentials.ts:1"
c,o=pub("06",A+","+B,two_places);ok("sixth",c==0,o);w("src/m.ts","new()\nm()\n");w("src/n.ts","other()\n");w("src/credentials.ts","skip()\n")
six=T/"copy"/"TST-06.md";six.write_text(two_places,"utf-8");run("proof.py",six,"--move");c,o=pub("06",A+","+B,six.read_text("utf-8"))
ok("new numbers don't hide a changed line","src/m.ts:2" in six.read_text("utf-8") and c!=0 and "'aa' (src/n.ts:1)" in o,o);ok("code called credentials is code","'bb' (src/credentials.ts:1)" in o,o)
c,o=pub("07",A,"- Aa => src/m.ts");w("src/m.ts","m2()\n");c,o=pub("07",A,"- Aa => src/m.ts");ok("a file without a line is named when it changed",c==0 and "their cards name no line" in o and "src/m.ts" in o,o)
c,o=run("proof.py",T/"m.md","--move");ok("a copy with another name",c!=0 and "after the number" in o,o)
done()
