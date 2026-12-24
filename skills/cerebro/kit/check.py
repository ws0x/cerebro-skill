"""Layout check: python -X utf8 check.py file.excalidraw ... (goal: PROBLEMS: 0). Lines with ~ are hints."""
import json,glob,sys
bad=0
for f in sys.argv[1:]:
    E=json.load(open(f,encoding="utf8"))["elements"];n=0
    ids={e["id"] for e in E};assert len(ids)==len(E)
    ix=[e["index"] for e in E];assert ix==sorted(ix) and len(set(ix))==len(ix)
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
                if max(x1,x2)>c["x"]+2 and min(x1,x2)<c["x"]+c["width"]-2 and max(y1,y2)>c["y"]+2 and min(y1,y2)<c["y"]+c["height"]-2: p("arrow",ends(a),"crosses card",name(c))
            for t in T:
                if max(x1,x2)>t["x"] and min(x1,x2)<t["x"]+t["width"] and max(y1,y2)>t["y"]+3 and min(y1,y2)<t["y"]+t["height"]-3: p("arrow",ends(a),"crosses text",where(t))
        for k in("startBinding","endBinding"):
            if a[k]: assert a[k]["elementId"] in ids
    for i,t in enumerate(T):
        for c in cards:
            if c["x"]<=t["x"]+t["width"]/2<=c["x"]+c["width"] and c["y"]<=t["y"]+t["height"]/2<=c["y"]+c["height"]:
                if t["x"]<c["x"] or t["x"]+t["width"]>c["x"]+c["width"]-4 or t["y"]+t["height"]>c["y"]+c["height"]: p("text leaves card",t["text"][:40])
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
    for t in T:
        for z in Z:
            if z["x"]<=t["x"]<z["x"]+z["width"]<t["x"]+t["width"] and z["y"]<t["y"]+t["height"]/2<z["y"]+z["height"]: p("text leaves its zone",repr(t["text"][:40]))
    G=[(i,q,r) for i,P in enumerate(A) for q,r in zip(P,P[1:])]
    for m,(i,q,r) in enumerate(G):
        for j,s,t in G[m+1:]:
            if i==j: continue
            if abs(q[1]-r[1])<1 and abs(s[1]-t[1])<1 and abs(q[1]-s[1])<4 and min(max(q[0],r[0]),max(s[0],t[0]))-max(min(q[0],r[0]),min(s[0],t[0]))>6: p("arrows share a line")
            for (u,v),(k,l) in (((q,r),(s,t)),((s,t),(q,r))):
                if abs(u[1]-v[1])<1 and abs(k[0]-l[0])<1 and min(u[0],v[0])+1<k[0]<max(u[0],v[0])-1 and min(k[1],l[1])+1<u[1]<max(k[1],l[1])-1: p("arrows cross at",round(k[0]),round(u[1]))
print("PROBLEMS:",bad)
