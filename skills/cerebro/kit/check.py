"""Layout check: python -X utf8 check.py file.excalidraw ... (goal: PROBLEMS: 0). Lines with ~ are hints."""
import json,math,sys
bad=0
def hits(x1,y1,x2,y2,l,t,r,b):
    """Does this piece of an arrow pass through the box? A slanted line can miss a box its corners surround."""
    a,z=0,1
    for p,q in((x1-x2,x1-l),(x2-x1,r-x1),(y1-y2,y1-t),(y2-y1,b-y1)):
        if p==0:
            if q<=0: return False
        elif p<0: a=max(a,q/p)
        else: z=min(z,q/p)
    return a<z and l<r and t<b
def cross(p,q,r,s):
    """Where two pieces cross, away from their ends, or None."""
    a,b,c,d=q[0]-p[0],q[1]-p[1],s[0]-r[0],s[1]-r[1];n=a*d-b*c;m,k=math.hypot(a,b),math.hypot(c,d)
    if abs(n)<1e-6*m*k or not n: return None
    t=((r[0]-p[0])*d-(r[1]-p[1])*c)/n;u=((r[0]-p[0])*b-(r[1]-p[1])*a)/n
    return (p[0]+t*a,p[1]+t*b) if 1/m<t<1-1/m and 1/k<u<1-1/k else None
for f in sys.argv[1:]:
    E=json.load(open(f,encoding="utf8"))["elements"];n=0
    ids={e["id"] for e in E};ix=[e["index"] for e in E]
    if len(ids)!=len(E) or ix!=sorted(ix) or len(set(ix))!=len(ix): print("  ! two elements share an id or a place in the order. Draw it again with the kit");bad+=1;continue
    cards=[e for e in E if e["type"] in("rectangle","diamond") and e["opacity"]==100 and e["width"]>120 and e["height"]>40]
    T=[e for e in E if e["type"]=="text"]
    def p(*a):
        global bad;bad+=1;print("  !",*a)
    print(f,len(E),"elements")
    tops=sorted((c for c in cards if c["roughness"]),key=lambda c:c["y"])
    name=lambda c:next((t["text"].split("\n")[0][:30] for t in T if t["fontSize"]>=16 and c["x"]<t["x"]<c["x"]+c["width"] and c["y"]<t["y"]<c["y"]+c["height"]),c["id"])
    ends=lambda a:" -> ".join(next((name(c) for c in cards if a[k] and c["id"]==a[k]["elementId"]),"?") for k in("startBinding","endBinding"))
    def where(t):
        c=next((c for c in tops if c["x"]<=t["x"]+t["width"]/2<=c["x"]+c["width"] and c["y"]-16<=t["y"]+t["height"]/2<=c["y"]+c["height"]),None)
        return f"{t['text'][:40]!r}"+(f" on card {name(c)!r}" if c else "")
    for a in (e for e in E if e["type"]=="arrow"):
        P=[(a["x"]+x,a["y"]+y) for x,y in a["points"]]
        for (x1,y1),(x2,y2) in zip(P,P[1:]):
            for c in cards:
                if hits(x1,y1,x2,y2,c["x"]+2,c["y"]+2,c["x"]+c["width"]-2,c["y"]+c["height"]-2): p("arrow",ends(a),"crosses card",name(c))
            for t in T:
                if hits(x1,y1,x2,y2,t["x"],t["y"]+3,t["x"]+t["width"],t["y"]+t["height"]-3): p("arrow",ends(a),"crosses text",where(t))
        for k,(x,y) in(("startBinding",P[0]),("endBinding",P[-1])):
            c=next((c for c in cards if a[k] and c["id"]==a[k]["elementId"]),None)
            if a[k] and a[k]["elementId"] not in ids: p("arrow",ends(a),"is tied to a card that is not there")
            # an arrow that floats beside its card says something else than its proof
            if c and c["type"]=="rectangle" and max(c["x"]-x,x-c["x"]-c["width"],c["y"]-y,y-c["y"]-c["height"])>10: p("arrow",ends(a),"doesn't touch card",name(c),"| join them with d.link or d.route")
    for i,t in enumerate(T):
        for c in cards:
            if c["x"]<=t["x"]+t["width"]/2<=c["x"]+c["width"] and c["y"]<=t["y"]+t["height"]/2<=c["y"]+c["height"]:
                if t["x"]<c["x"] or t["x"]+t["width"]>c["x"]+c["width"]-4 or t["y"]+t["height"]>c["y"]+c["height"]: p("text leaves card",t["text"][:40])
            elif not set(t["groupIds"])&set(c["groupIds"]) and t.get("containerId")!=c["id"] and c["roughness"] and min(t["x"]+t["width"],c["x"]+c["width"])-max(t["x"],c["x"])>1 and min(t["y"]+t["height"],c["y"]+c["height"])-max(t["y"],c["y"])>4: p("text lies half over card",name(c),"|",t["text"][:40])
        for u in T[i+1:]:
            if t["x"]<u["x"]+u["width"] and u["x"]<t["x"]+t["width"] and t["y"]+2<u["y"]+u["height"] and u["y"]+2<t["y"]+t["height"]: p("texts overlap",t["text"][:30],"|",u["text"][:30])
    A=[[(a["x"]+x,a["y"]+y) for x,y in a["points"]] for a in E if a["type"]=="arrow"]
    S=[(i,q,r) for i,P in enumerate(A) for q,r in zip(P,P[1:]) if abs(q[0]-r[0])<1]
    for m,(i,q,r) in enumerate(S):
        for j,s,t in S[m+1:]:
            if i!=j and abs(q[0]-s[0])<4 and min(max(q[1],r[1]),max(s[1],t[1]))-max(min(q[1],r[1]),min(s[1],t[1]))>6: p("arrows share a line")
    # touching cards, tight text, cards leaving their zone, crossing arrows. Straight tables are skipped
    H=[e for e in cards if e["roughness"]];Z=[e for e in E if e["type"]=="rectangle" and e["opacity"]==40]
    near=lambda a,b,m:a["x"]<b["x"]+b["width"]+m and b["x"]<a["x"]+a["width"]+m and a["y"]<b["y"]+b["height"]+m and b["y"]<a["y"]+a["height"]+m
    nm=lambda c:next((t["text"].split("\n")[0][:30] for t in T if c["x"]<t["x"]<c["x"]+c["width"] and c["y"]<t["y"]<c["y"]+c["height"] and t["fontSize"]>=16),c["id"])
    for i,a in enumerate(H):
        for b in H[i+1:]:
            if near(a,b,8): p("cards touch",nm(a),"|",nm(b))
        for t in T:
            if a["x"]<t["x"]<a["x"]+a["width"] and a["y"]<t["y"]<a["y"]+a["height"]:
                if t["y"]+t["height"]>a["y"]+a["height"]-8: p("text too close to the card's edge",t["text"][:40])
                if t["fontSize"]==15 and t["text"].count("\n")>2: print("  ~ more than 3 lines in",nm(a))
        for z in Z:
            if near(a,z,0) and not(z["x"]<=a["x"]-15 and z["x"]+z["width"]>=a["x"]+a["width"]+15 and z["y"]+z["height"]>=a["y"]+a["height"]+15): p("card leaves its zone",nm(a))
        if a["x"]<-40 or a["x"]+a["width"]>1600: p("card lies outside the page, which is 1560 wide",nm(a))
    for i,a in enumerate(Z):
        for b in Z[i+1:]:
            x=min(a["x"]+a["width"],b["x"]+b["width"])-max(a["x"],b["x"]);y=min(a["y"]+a["height"],b["y"]+b["height"])-max(a["y"],b["y"])
            if x>1 and y>1 and not any(o["x"]<=i_["x"]+1 and o["y"]<=i_["y"]+1 and o["x"]+o["width"]>=i_["x"]+i_["width"]-1 and o["y"]+o["height"]>=i_["y"]+i_["height"]-1 for o,i_ in((a,b),(b,a))): p("zones overlap at",round(max(a["x"],b["x"])),round(max(a["y"],b["y"])))
    steps={}
    for c in H:
        for t in T:
            if t["fontSize"]==14 and t["text"].isdigit() and set(t["groupIds"])&set(c["groupIds"]): steps.setdefault(int(t["text"]),set()).add(c["id"])
    joined={frozenset((a["startBinding"]["elementId"],a["endBinding"]["elementId"])) for a in E if a["type"]=="arrow" and a["startBinding"] and a["endBinding"]}
    gaps=[f"{n} and {n+1}" for n in sorted(steps) if n+1 in steps and joined and not any(frozenset((x,y)) in joined for x in steps[n] for y in steps[n+1])]
    if gaps: print("  ~ no arrow between steps",", ".join(gaps[:6]))
    for t in T:
        for z in Z:
            if (z["x"]<=t["x"]<z["x"]+z["width"]<t["x"]+t["width"] or t["x"]<z["x"]<t["x"]+t["width"]<=z["x"]+z["width"]) and z["y"]<t["y"]+t["height"]/2<z["y"]+z["height"]: p("text leaves its zone",repr(t["text"][:40]))
    G=[(i,q,r) for i,P in enumerate(A) for q,r in zip(P,P[1:])]
    for m,(i,q,r) in enumerate(G):
        for j,s,t in G[m+1:]:
            if i==j: continue
            if abs(q[1]-r[1])<1 and abs(s[1]-t[1])<1 and abs(q[1]-s[1])<4 and min(max(q[0],r[0]),max(s[0],t[0]))-max(min(q[0],r[0]),min(s[0],t[0]))>6: p("arrows share a line")
            if at:=cross(q,r,s,t): p("arrows cross at",round(at[0]),round(at[1]))
print("PROBLEMS:",bad)
