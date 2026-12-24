import json,random,math,os,re,unicodedata
W=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"w.json")))
C={"blue":("#4a9eed","#a5d8ff","#1d4ed8","#dbe4ff"),"purple":("#8b5cf6","#d0bfff","#6d28d9","#e5dbff"),
"orange":("#f59e0b","#ffd8a8","#b45309","#fff3bf"),"yellow":("#f59e0b","#fff3bf","#b45309","#fff9db"),
"green":("#22c55e","#c3fae8","#15803d","#d3f9d8"),"red":("#ef4444","#ffc9c9","#b91c1c","#ffe3e3"),
"grey":("#495057","#e9ecef","#495057","#f1f3f5")}
__all__=["C","tw","wrap","rtl","D","icon","K","mid","bot","right"]
def _cw(c):
    """How wide a letter is that the table of the hand-drawn font does not hold. Estimates, on the wide side."""
    if unicodedata.combining(c) or unicodedata.category(c) in("Mn","Me","Cf"): return 0
    if unicodedata.east_asian_width(c) in "WF": return 128 if unicodedata.category(c)=="So" else 102
    if (b:=unicodedata.normalize("NFD",c)[0])!=c and b in W: return W[b]
    return 48 if unicodedata.bidirectional(c) in("R","AL","AN") else 66
def tw(s,f): return max(sum(W[c] if c in W else _cw(c) for c in l) for l in s.split("\n"))*f/100
def rtl(s):
    """Does this text start in a script that is read from the right, such as Arabic or Hebrew?"""
    return next((unicodedata.bidirectional(c)!="L" for c in s if unicodedata.bidirectional(c) in("L","R","AL")),False)
WIDE=re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff]")  # scripts written without spaces: a line may end after any letter
def _bits(word,f,w):
    """Where a line may end inside a word: never in a normal one, else at / . _ - and capitals, and at last anywhere."""
    if WIDE.search(word): return re.findall(r"[^\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff]+|.[\u3001\u3002\u30fc\uff01\uff0c\uff1f\u300d\uff09]*",word)
    if tw(word,f)<=w: return [word]
    out=[]
    for bit in re.findall(r".+?(?:[/._\-:]+(?=.)|(?<=[a-z0-9])(?=[A-Z])|$)",word): out+=[bit] if tw(bit,f)<=w else list(bit)
    return out
def wrap(s,f,w,lists=True):
    out=[]
    for para in s.split("\n"):
        cur="";ind="   " if lists and (para[:2]=="- " or para[1:3]==". ") else ""
        for word in para.split(" "):
            for n,bit in enumerate(_bits(word,f,w-tw(ind,f) if ind else w)):
                t=cur+bit if n else (cur+" "+bit if cur else bit)
                if tw(t,f)>w and cur.strip(): out.append(cur); cur=ind+bit
                else: cur=t
        out.append(cur)
    return "\n".join(out)
def _colour(c):
    if c not in C: raise ValueError(f"no colour {c!r}. There are: {' '.join(C)}")
    return C[c]
class D:
    def __init__(s,seed): s.e=[];s.r=random.Random(seed);s.n=0;s.b={}
    def add(s,t,x,y,w,h,st,bg="transparent",sw=2,op=100,g=(),at=None,**k):
        s.n+=1;i=f"{t[:2]}{s.n}"
        o=dict(id=i,type=t,x=round(x,1),y=round(y,1),width=round(w,1),height=round(h,1),angle=0,strokeColor=st,backgroundColor=bg,fillStyle="solid",strokeWidth=sw,strokeStyle="solid",roughness=1,opacity=op,groupIds=list(g),frameId=None,roundness=None,seed=s.r.randrange(1,2**31),version=1,versionNonce=s.r.randrange(1,2**31),isDeleted=False,boundElements=[],updated=1798100000000,link=None,locked=False)
        o.update(k)
        if at is None: s.e.append(o)
        else: s.e.insert(at,o)
        s.b[i]=o; return i
    def text(s,x,y,t,f=16,c="#1e1e1e",al="left",g=(),box=None,**k):
        t=str(t);w=tw(t,f)+2;h=len(t.split("\n"))*f*1.25
        if al=="center": x-=w/2
        if al=="right": x-=w
        i=s.add("text",x,y,w,h,c,g=g,text=t,originalText=t,fontSize=f,fontFamily=5,textAlign=al,verticalAlign="middle" if box else "top",containerId=box,autoResize=True,lineHeight=1.25,**k)
        if box: s.b[box]["boundElements"].append(dict(type="text",id=i))
        return i
    def rect(s,x,y,w,h,st,bg="transparent",rd=True,**k): return s.add("rectangle",x,y,w,h,st,bg,roundness={"type":3} if rd else None,**k)
    def line(s,pts,st,bg="transparent",t="line",**k):
        x,y=pts[0];p=[[round(a-x,1),round(b-y,1)] for a,b in pts]
        w=max(a for a,_ in p)-min(a for a,_ in p);h=max(b for _,b in p)-min(b for _,b in p)
        return s.add(t,x,y,w,h,st,bg,points=p,lastCommittedPoint=None,startBinding=None,endBinding=None,startArrowhead=None,endArrowhead="arrow" if t=="arrow" else None,**k)
    def arrow(s,pts,col="grey",a=None,b=None,dash=False,label=None,lp=None):
        st,_,tx,_=_colour(col)
        i=s.line(pts,st,t="arrow",strokeStyle="dashed" if dash else "solid",elbowed=False)
        for key,q in(("startBinding",a),("endBinding",b)):
            if q and q not in s.b: raise ValueError(f"no card with the id {q!r}. Give the id of a placed card, such as row[0]['id']")
            if q: s.b[i][key]=dict(elementId=q,focus=0,gap=4); s.b[q]["boundElements"].append(dict(type="arrow",id=i))
        if label: s.text(*lp,label,14,tx,"center")
        return i
    def label(s,x,y,w,h,col,t,f=16,shape="rectangle",dash=False):
        st,bg,tx,_=_colour(col)
        i=s.add(shape,x,y,w,h,st,bg,roundness={"type":3 if shape=="rectangle" else 2},strokeStyle="dashed" if dash else "solid")
        t=wrap(str(t),f,(w-20) if shape=="rectangle" else w*.56);n=len(t.split("\n"))
        s.text(x+w/2,y+h/2-n*f*.625,t,f,tx,"center",box=i); return i
    def ch(s,c,w):
        ti=wrap(str(c["t"]),18,w-(66 if c.get("i") else 28),False);b=wrap(str(c["b"]),15,w-28) if c.get("b") else ""
        th=max(len(ti.split("\n"))*22.5,38 if c.get("i") else 0)
        return ti,b,th,(20 if c.get("k") else 12)+th+(8+len(b.split("\n"))*18.75 if b else 0)+14
    def card(s,x,y,w,c,h=None,tag=14):
        """tag: how far from the left the tag sits. Arrows from above land in the middle, so it stays out of their way."""
        ti,b,th,H=s.ch(c,w);h=h or H;o=20 if c.get("k") else 12;st,bg,tx,_=_colour(c.get("c","blue"))
        g=[f"g{s.n}"];gap=c.get("gap")
        i=s.rect(x,y,w,h,st,"#ffffff" if gap else bg,g=g,strokeStyle="dashed" if gap else "solid")
        far=rtl(ti);tx0=x+w-14 if far else x+14
        if c.get("i"): icon(s,c["i"],x+w-48 if far else x+12,y+o,36,c.get("c","blue"),g); tx0=x+w-56 if far else x+56
        whole={} if ti.replace("\n"," ")==str(c["t"]).replace("\n"," ") else {"customData":{"title":str(c["t"])}}  # a name broken inside a word
        s.text(tx0,y+o+(th-len(ti.split("\n"))*22.5)/2,ti,18,tx,"right" if far else "left",g=g,**whole)
        if b: s.text(x+w-14 if rtl(b) else x+14,y+o+th+8,b,15,tx if not gap else "#495057","right" if rtl(b) else "left",g=g)
        if c.get("k"):
            q=tw(str(c["k"]),14)+18; m=x+w/2 if tag is None else x+w-tag-q/2 if far else x+tag+q/2; s.rect(m-q/2,y-14,q,25,st,"#ffffff",g=g); s.text(m,y-10.5,c["k"],14,tx,"center",g=g)
        return dict(id=i,x=x,y=y,w=w,h=h)
    def row(s,cs,x,y,w,gap=36,col=None,h=0,dash=False):
        if not cs: raise ValueError("a row needs at least one card")
        cw=(w-gap*(len(cs)-1))/len(cs);h=max([h]+[s.ch(c,cw)[3] for c in cs])
        r=[s.card(x+k*(cw+gap),y,cw,c,h) for k,c in enumerate(cs)]
        if col:
            for p,q in zip(r,r[1:]): s.arrow([(p["x"]+cw+4,y+h/2),(q["x"]-4,y+h/2)],col,p["id"],q["id"],dash)
        return r
    def zone(s,x,y,w,h,col,t,at,ic=None,note=None,off=0):
        st,_,tx,z=_colour(col)
        s.add("rectangle",x,y,w,h,st,z,sw=1,op=40,at=at,roundness={"type":3})
        if ic: icon(s,ic,x+16+off,y+11,30,col,[f"z{s.n}"])
        tx0=x+off+(56 if ic else 18); s.text(tx0,y+13,t,20,tx)
        if note: s.text(tx0+tw(t,20)+18,y+16,note,16,"#757575")
    def zrow(s,y,col,t,cs,arrow=None,ic=None,note=None,x=0,w=1560,gap=36,top=62,dash=False):
        at=len(s.e);r=s.row(cs,x+22,y+top,w-44,gap,arrow,dash=dash);h=top+r[0]["h"]+22
        s.zone(x,y,w,h,col,t,at,ic,note);return r,y+h
    def tree(s,y,col,t,q,br,ic="search",note=None,x=0,w=1560):
        """One question and what follows from each answer. br: (answer, card, card)"""
        at=len(s.e);dw,dh=300,130;cx=x+w/2
        d=s.label(cx-dw/2,y+42,dw,dh,"yellow",q,16,"diamond")
        n=len(br);gap=30;cw=(w-44-gap*(n-1))/n;yb=y+42+dh+24;y1=yb+58
        ms=[x+22+k*(cw+gap)+cw/2 for k in range(n)]
        s.line([(cx,y+42+dh+3),(cx,yb)],C["grey"][0]);s.line([(ms[0],yb),(ms[-1],yb)],C["grey"][0])
        h1=max(s.ch(b[1],cw)[3] for b in br);h2=max(s.ch(b[2],cw)[3] for b in br)
        for k,b in enumerate(br):
            X=x+22+k*(cw+gap);m=X+cw/2;cc=b[1].get("c","blue")
            p=s.card(X,y1,cw,b[1],h1);u=s.card(X,y1+h1+42,cw,b[2],h2)
            s.arrow([(m,yb),(m,y1-4)],cc,None,p["id"])
            s.text(m+16,yb+14,b[0],15,C[cc][2])
            s.arrow([(m,y1+h1+4),(m,y1+h1+38)],cc,p["id"],u["id"])
        h=y1+h1+42+h2+22-y;s.zone(x,y,w,h,col,t,at,ic,note);return y+h
    def head(s,ic,col,t,sub,chips=()):
        icon(s,ic,0,-92,62,col,["hd"]);s.text(80,-94,t,32);s.text(80,-48,sub,16,"#757575")
        X=1560
        for c,a,b in reversed(chips):
            a,b=str(a),str(b);w=max(tw(a,14),tw(b,16))+30;X-=w;st,bg,tx,_=_colour(c);g=[f"c{s.n}"]
            s.rect(X,-92,w,60,st,bg,g=g);s.text(X+w/2,-84,a,14,tx,"center",g=g);s.text(X+w/2,-62,b,16,tx,"center",g=g);X-=14
    def legend(s,y,extra=()):  # older drawing scripts use it. New ones take key()
        x=0
        for c,gap,t in [("blue",0,"Solid: the step to follow"),("red",1,"Dashed red: missing or not proven yet"),*extra]:
            s.rect(x,y,34,22,C[c][0],"#ffffff" if gap else C[c][1],strokeStyle="dashed" if gap else "solid");s.text(x+44,y+1,t,16,"#757575");x+=44+tw(t,16)+36
        s.text(1560,y+1,"____ = fill in together with your colleague",16,"#757575","right")
    def lanes(s,y,L,steps,cols,x=0,w=1560,lw=150,dash=False):
        """L: (name,color,icon); steps: dict(l,c,card,to=[(idx,label)]). dash=True: an arrow from or to a dashed card is dashed too. d.placed holds the cards"""
        def goal(n,t):
            row=(t,) if isinstance(t,int) else tuple(t) if isinstance(t,(tuple,list)) else ()
            if not row or not isinstance(row[0],int) or not 0<=row[0]<len(steps) or row[0]==n: raise ValueError(f"step {n}: 'to' holds other steps by their place in the list, 0 to {len(steps)-1}, such as [2] or [(2, 'yes')]. Got {t!r}")
            return row+(None,None,0,False)[len(row):]
        for n,k in enumerate(steps):
            if not isinstance(k.get("to",[]),list): raise ValueError(f"step {n}: 'to' is a list, such as [(2, 'yes')]")
            if not 0<=k["l"]<len(L) or not 0<=k["c"]<cols: raise ValueError(f"step {n}: there are lanes 0 to {len(L)-1} and columns 0 to {cols-1}")
        ways=[(n,*goal(n,t)) for n,k in enumerate(steps) for t in k.get("to",[])]
        round_=lambda a,b: a["l"]==b["l"] and (b["c"]<a["c"] or any(k["l"]==a["l"] and a["c"]<k["c"]<b["c"] for k in steps))  # back, or past a card: under the row
        under={steps[n]["l"]:[w for w in ways if round_(steps[w[0]],steps[w[1]]) and steps[w[0]]["l"]==steps[n]["l"]] for n,j,*_ in ways if round_(steps[n],steps[j])}
        at=len(s.e);cw0=(w-lw-10)/cols;cw=cw0-40;Y=y;tops=[]
        for li,(nm,col,ic) in enumerate(L):
            h=max([s.ch(k["card"],cw)[3] for k in steps if k["l"]==li]+[90])+44;tops.append((Y,h));Y+=h+26*len(under.get(li,[]))+10
        for li,((nm,col,ic),(ty,h)) in enumerate(zip(L,tops)):
            st,_,tx,zz=_colour(col);h+=26*len(under.get(li,[]));s.add("rectangle",x,ty,w,h,st,zz,sw=1,op=40,roundness={"type":3})
            icon(s,ic,x+lw/2-23,ty+h/2-42,42,col,[f"l{s.n}"]);s.text(x+lw/2,ty+h/2+6,wrap(nm,18,lw-20),18,tx,"center")
        R=[]
        for k in steps:
            ty,h=tops[k["l"]];H=s.ch(k["card"],cw)[3];R.append(s.card(x+lw+10+k["c"]*cw0+14,ty+(h-H)/2+3,cw,k["card"]))
        def sides(n,j):
            a,b=steps[n],steps[j];dn=b["l"]>a["l"]
            if round_(a,b): return "bottom","bottom"
            if a["l"]==b["l"]: return "right","left"
            if a["c"]!=b["c"] and any(k["l"]==a["l"] and min(a["c"],b["c"])<=k["c"]<=max(a["c"],b["c"]) and k is not a for k in steps): return ("bottom","top") if dn else ("top","bottom")  # the way beside it is taken
            return ("bottom" if dn else "top") if a["c"]==b["c"] else "right" if b["c"]>a["c"] else "left","top" if dn else "bottom"
        ends={}  # arrows on one side of a card stand apart, in the order of where they go
        for m,(n,j,_,dx,_) in enumerate(ways):
            one,two=sides(n,j);ends.setdefault((n,one),[]).append((mid(R[j]),m,0,dx));ends.setdefault((j,two),[]).append((mid(R[n]),m,1,dx))
        off={}
        for (n,side),row in ends.items():
            x=mid(R[n])[0];arc=lambda e: side=="bottom" and sides(*ways[e[1]][:2])[0]=="bottom" and steps[ways[e[1]][0]]["c"]!=steps[ways[e[1]][1]]["c"]
            row.sort(key=lambda e:e[0][1] if side in("left","right") else (e[0][0]>x,-e[0][0] if arc(e) else e[0][0]));step=min(40,(R[n]["w"]-60)/len(row)) if side in("top","bottom") else min(30,(R[n]["h"]-24)/len(row))
            for q,(_,m,end,dx) in enumerate(row): off[m,end]=dx or (0 if any(e[3] for e in row) else (q-(len(row)-1)/2)*step)
        deep={}  # short arcs under a row lie inside long ones
        for m,(n,j,lab,dx,own) in sorted(enumerate(ways),key=lambda w:abs(steps[w[1][0]]["c"]-steps[w[1][1]]["c"]) if sides(*w[1][:2])==("bottom","bottom") else 0):
            k,a,b=steps[n],R[n],R[j];one,two=sides(n,j);col=k["card"].get("c","blue");tx=C[col][2];da=own or dash and bool(k["card"].get("gap") or steps[j]["card"].get("gap"))
            p,q=_port(a,one,off[m,0]),_port(b,two,off[m,1])
            if one==two=="bottom":
                ty,h=tops[k["l"]];deep[k["l"]]=v=deep.get(k["l"],ty+h-19)+26;pts=[p,(p[0],v),(q[0],v),q]
                if lab: s.text((p[0]+q[0])/2,v-21,lab,14,tx,"center")
            elif one in("top","bottom") and k["c"]!=steps[j]["c"]:
                ty,h=tops[k["l"]];v=ty+h+26*len(under.get(k["l"],[]))+5 if one=="bottom" else ty-5;pts=[p,(p[0],v),(q[0],v),q]
                if lab: s.text(p[0]+8,v-21 if one=="bottom" else v+3,lab,14,tx)
            elif one in("top","bottom"):
                x_=p[0] if abs(off[m,0])>=abs(off[m,1]) else q[0];pts=[(x_,p[1]),(x_,q[1])]
                if lab: s.text(x_+10,(p[1]+q[1])/2-9,lab,14,tx)
            elif two=="left":
                v=p[1] if abs(p[1]-q[1])<1 or a["y"]<p[1]<bot(a) and b["y"]+8<p[1]<bot(b)-8 else q[1];pts=[(p[0],v),(q[0],v)]
                if lab: s.text((p[0]+q[0])/2,v-22,lab,14,tx,"center")
            else:
                pts=[p,(q[0],p[1]),q]
                if lab: s.text(p[0]+8,p[1]-22,lab,14,tx) if one=="right" else s.text(p[0]-8,p[1]-22,lab,14,tx,"right")
            s.arrow(pts,col,a["id"],b["id"],da)
        s.placed=R
        return Y-10
    def save(s,path):
        for i,o in enumerate(s.e): o["index"]="a"+"".join("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"[d] for d in(i//3844,i//62%62,i%62))+"V"
        json.dump(dict(type="excalidraw",version=2,source="https://excalidraw.com",elements=s.e,appState=dict(gridSize=20,gridStep=5,gridModeEnabled=False,viewBackgroundColor="#ffffff"),files={}),open(path,"w",encoding="utf8"),ensure_ascii=False,indent=1)
def icon(d,n,x,y,s,col,g):
    st,bg,tx,z=C[col];u=s/40;w="#ffffff";sw=2 if s>45 else 1
    P=lambda *p:[(x+a*u,y+b*u) for a,b in p]
    R=lambda a,b,c,e,f=w,rd=False:d.rect(x+a*u,y+b*u,c*u,e*u,tx,f,rd,g=g,sw=sw)
    O=lambda a,b,c,e,f=w:d.add("ellipse",x+a*u,y+b*u,c*u,e*u,tx,f,sw=sw,g=g)
    L=lambda *p,f="transparent":d.line(P(*p),tx,f,g=g,sw=sw)
    if n=="firewall":
        R(2,6,36,28,"#ffc9c9")
        for b in(15,25):L((2,b),(38,b))
        for a,b in((14,6),(26,6),(20,15),(8,15),(32,15),(14,25),(26,25)):L((a,b),(a,b+9))
    elif n=="server":
        for b in(3,15,27):R(4,b,32,10,w,True);O(8,b+3,4,4,"#22c55e");L((18,b+5),(32,b+5))
    elif n=="db":
        L((5,8),(5,32),(12,37),(20,38),(28,37),(35,32),(35,8),(5,8),f=w);O(5,3,30,11);L((5,20),(13,25),(27,25),(35,20))
    elif n=="cloud":
        O(3,16,16,16);O(11,6,20,22);O(23,15,15,17)
    elif n=="globe":
        O(3,3,34,34);O(13,3,14,34,"transparent");L((3,20),(37,20))
    elif n in("person","people"):
        def man(a,k=1):
            O(a+6*k,3,11*k,11*k,"#ffe8cc");L((a+11.5*k,14),(a+11.5*k,27));L((a+3,20),(a+20*k,20));L((a+11.5*k,27),(a+5*k,38));L((a+11.5*k,27),(a+18*k,38))
        man(8) if n=="person" else (man(0,.9),man(19,.9))
    elif n=="phone":R(11,2,18,36,w,True);L((16,6),(24,6));O(18,31,4,4)
    elif n=="chat":R(3,5,34,22,w,True);L((10,27),(9,36),(18,27),f=w);O(10,14,4,4,tx);O(18,14,4,4,tx);O(26,14,4,4,tx)
    elif n=="mail":R(3,8,34,25);L((3,8),(20,22),(37,8))
    elif n=="lock":L((11,18),(11,10),(15,4),(25,4),(29,10),(29,18));R(7,18,26,19,"#fff3bf",True);O(17,23,6,6,tx)
    elif n=="key":O(2,11,17,17,"#fff3bf");O(7,16,6,6);L((19,20),(38,20),(38,27));L((31,20),(31,26))
    elif n=="shield":L((20,2),(35,8),(33,24),(20,38),(7,24),(5,8),(20,2),f=w);L((13,19),(18,25),(28,13))
    elif n=="bolt":L((23,2),(8,23),(19,23),(15,38),(33,15),(22,15),(23,2),f="#ffec99")
    elif n=="battery":R(3,11,30,19,w,True);R(33,16,4,9,tx);R(7,15,7,11,"#22c55e");R(16,15,7,11,"#22c55e")
    elif n=="clock":O(3,3,34,34);L((20,10),(20,21),(28,25))
    elif n=="laptop":R(7,6,26,19,w,True);L((2,32),(7,25),(33,25),(38,32),(2,32),f=w)
    elif n=="doc":L((8,3),(25,3),(33,11),(33,37),(8,37),(8,3),f=w);L((13,17),(28,17));L((13,24),(28,24));L((13,31),(22,31))
    elif n=="check":O(3,3,34,34,"#b2f2bb");L((11,21),(18,28),(30,13))
    elif n=="cross":O(3,3,34,34,"#ffc9c9");L((13,13),(27,27));L((27,13),(13,27))
    elif n=="warn":L((20,3),(38,36),(2,36),(20,3),f="#ffec99");L((20,14),(20,25));O(18.5,29,3,3,tx)
    elif n=="bug":
        for b in(15,22,29):L((3,b-2),(37,b-2))
        O(11,10,18,27,"#ffc9c9");O(14,3,12,10);L((20,12),(20,37))
    elif n=="usb":R(5,12,22,16,w,True);R(27,15,9,10);L((30,18),(33,18));L((30,22),(33,22))
    elif n=="money":O(3,3,34,34,"#ffec99");O(9,9,22,22,"transparent");L((20,14),(20,26))
    elif n=="cart":L((2,6),(8,6),(13,26),(32,26),(36,11),(10,11));O(13,30,6,6);O(26,30,6,6)
    elif n=="box":R(5,13,30,23,"#ffd8a8");L((5,13),(11,5),(29,5),(35,13),f="#ffe8cc");L((20,5),(20,22))
    elif n=="tag":L((3,18),(18,4),(36,4),(36,22),(21,37),(3,18),f=w);O(28,8,5,5)
    elif n=="wrench":L((7,37),(3,33),(20,16),(20,8),(27,3),(26,11),(30,14),(37,12),(33,20),(25,21),(7,37),f=w)
    elif n=="wifi":O(17,30,6,6,tx);L((12,25),(16,21),(24,21),(28,25));L((7,19),(14,13),(26,13),(33,19));L((2,12),(12,5),(28,5),(38,12))
    elif n=="undo":L((13,5),(4,14),(13,23));L((4,14),(25,14),(34,20),(34,28),(26,35),(12,35))
    elif n=="calendar":R(4,7,32,29,w,True);L((4,16),(36,16));L((12,3),(12,10));L((28,3),(28,10));R(10,21,6,5,tx);R(22,21,6,5)
    elif n=="search":O(4,4,23,23);L((24,24),(37,37))
    elif n=="plug":L((10,4),(10,13));L((22,4),(22,13));L((5,13),(27,13),(27,21),(16,29),(5,21),(5,13),f=w);L((16,29),(17,37),(35,37))
    elif n=="gear":
        for a in range(0,180,45):
            c,q=math.cos(math.radians(a))*18,math.sin(math.radians(a))*18;L((20-c,20-q),(20+c,20+q))
        O(8,8,24,24);O(15,15,10,10,bg)
    elif n=="router":R(3,20,34,14,w,True);L((10,20),(6,6));L((30,20),(34,6));O(9,25,4,4,"#22c55e");O(17,25,4,4,"#22c55e");O(25,25,4,4,"#ffec99")
    elif n=="fire":L((20,2),(30,14),(34,26),(28,36),(12,36),(6,26),(10,16),(15,21),(20,2),f="#ffa94d");L((20,20),(26,29),(20,36),(14,29),(20,20),f="#ffec99")
    elif n=="branch":L((11,11),(11,30));L((29,15),(29,20),(11,26));O(6,2,10,10,"#ffec99");O(6,29,10,10);O(24,5,10,10,"#22c55e")
    elif n=="chart":L((4,3),(4,36),(38,36));R(9,22,6,14,"#a5d8ff");R(19,13,6,23,"#ffec99");R(29,6,6,30,"#b2f2bb")
    elif n=="play":R(2,7,36,26,w,True);L((16,13),(27,20),(16,27),(16,13),f="#ffc9c9")
    elif n=="code":R(2,5,36,30,w,True);L((14,14),(8,20),(14,26));L((26,14),(32,20),(26,26));L((22,12),(18,28))
    elif n=="rocket":L((20,2),(28,13),(28,27),(12,27),(12,13),(20,2),f=w);O(16,12,8,8,"#a5d8ff");L((12,19),(5,30),(12,27));L((28,19),(35,30),(28,27));L((16,28),(20,38),(24,28),f="#ffa94d")
    else: raise KeyError(f"no icon {n}. There are: firewall server db cloud globe person people phone chat mail lock key shield bolt battery clock laptop doc check cross warn bug usb money cart box tag wrench wifi undo calendar search plug gear router fire branch chart play code rocket")
# ---- shorthand used by most project diagrams
def K(c,i,t,b="",gap=False,k=None): return dict(c=c,i=i,t=t,b=b,gap=gap,k=k)
def mid(c): return c["x"]+c["w"]/2,c["y"]+c["h"]/2
def bot(c): return c["y"]+c["h"]
def right(c): return c["x"]+c["w"]
def _port(c,side,off=0,gap=4):
    """The point just outside a side of a card, off = how far from its middle."""
    x,y=mid(c)
    if side in("top","bottom"): return x+off,c["y"]-gap if side=="top" else bot(c)+gap
    if side in("left","right"): return c["x"]-gap if side=="left" else right(c)+gap,y+off
    raise ValueError(f"no side {side!r}. There are: top bottom left right")
def _table(d,x,y,cols,rows,title=None,rh=32):
    """Clean table, straight lines and a plain font. cols: [(name,width)]. Returns the bottom y."""
    n0=len(d.e)
    for n,q in enumerate(rows,1):
        if len(q)!=len(cols): raise ValueError(f"table row {n} ({str(q[0])[:30] if q else 'empty'}) has {len(q)} cells, the table has {len(cols)} columns")
    if title: d.text(x,y,title,20);y+=36
    cells=[[wrap(str(c),14,w-24) for c,(_,w) in zip(r,cols)] for r in rows]
    hs=[rh]+[max(len(c.split("\n")) for c in q)*17.5+15 for q in cells];W_=sum(w for _,w in cols);Y=y
    d.add("rectangle",x,y,W_,rh,"#ced4da","#e9ecef",sw=1,roughness=0)
    for r,h in zip([[c for c,_ in cols]]+cells,hs):
        X=x
        for j,(c,(_,w)) in enumerate(zip(r,cols)): d.text(X+w-12 if rtl(c) else X+12,Y+7.5,c,14,"#1e1e1e" if Y==y or j==0 else "#495057","right" if rtl(c) else "left");X+=w
        Y+=h;d.line([(x,Y),(x+W_,Y)],"#ced4da",sw=1,roughness=0)
    X=x
    for w in [w for _,w in cols]+[0]: d.line([(X,y),(X,Y)],"#ced4da",sw=1,roughness=0);X+=w
    for o in d.e[n0:]:
        if o["type"]=="text" and o["fontSize"]==14: o["fontFamily"]=6
    return Y
JUDGE=[("red","Fix now"),("orange","Plan it"),("grey","Small, or just a part"),("green","Solid")]
def _key(d,y,dashed="Dashed: missing, switched off or not confirmed",judge=False,means=None):
    """The colour legend. One colour, one meaning, in every project diagram. judge=True: the meaning in audit and security. means={"green":"..."}: only these colours, in your words."""
    if wrong:=[c for c in means or {} if c not in C]: raise ValueError(f"there is no colour {wrong[0]}. Take one of: {', '.join(C)}")
    x=0
    for c,t in means.items() if means else JUDGE if judge else [("blue","People and clients"),("purple","Logic"),("green","Data and files"),("orange","Outside service"),("yellow","Decision or deployment"),("red","Error or risk"),("grey","Note")]:
        d.rect(x,y,30,20,C[c][0],C[c][1]);d.text(x+38,y,t,15,"#757575");x+=38+tw(t,15)+26
    d.rect(x,y,30,20,C["grey"][0],"#ffffff",strokeStyle="dashed");d.text(x+38,y,dashed,15,"#757575")
def _down(d,a,b,col,ygap,xl=-28,dash=False):
    """Arrow from the last card of one row to the first card of the next, round the left side. ygap: a y between the two zones."""
    ax=mid(a)[0];by=mid(b)[1];d.arrow([(ax,bot(a)+4),(ax,ygap),(xl,ygap),(xl,by),(b["x"]-4,by)],col,a["id"],b["id"],dash)
D.table,D.key,D.down=_table,_key,_down
def _link(d,a,b,col="grey",t=None,at=None,dash=False):
    """Arrow from card a to card b, whatever side b is on. Straight when they share a side, else with one bend.
    at = its x (or y, when side by side). t = short label."""
    if a["id"]==b["id"]: return d.loop(a,col,t,dash=dash)
    lo,hi=max(a["x"],b["x"]),min(right(a),right(b))
    if bot(a)<b["y"] or bot(b)<a["y"]:
        if hi-lo<16 or at is not None and not lo<=at<=hi: return d.route(a,b,col,t,dash=dash)
        up=a["y"]>b["y"];x=at if at is not None else (lo+hi)/2
        d.arrow([(x,a["y"]-4 if up else bot(a)+4),(x,bot(b)+4 if up else b["y"]-4)],col,a["id"],b["id"],dash)
        if t: d.text(x+12,(min(bot(a),bot(b))+max(a["y"],b["y"]))/2-20,t,14,C[col][2])
    else:
        l=a["x"]>b["x"];up,dn=max(a["y"],b["y"]),min(bot(a),bot(b));y=min(max(at,up+6),dn-6) if at is not None else (up+dn)/2
        d.arrow([(a["x"]-4 if l else right(a)+4,y),(right(b)+4 if l else b["x"]-4,y)],col,a["id"],b["id"],dash)
        if t: d.text((min(right(a),right(b))+max(a["x"],b["x"]))/2,y-24,t,14,C[col][2],"center")
def _route(d,a,b,col="grey",t=None,side=None,via=None,at=(0,0),dash=False):
    """Arrow with bends. side = (where it leaves a, where it enters b), each top bottom left right. via = the x or y of the
    long piece between them. at = how far from the middle of each side it starts and ends. t = label on the longest piece."""
    if side is None:
        apart=bot(a)<b["y"] or bot(b)<a["y"];dn,rt=mid(b)[1]>mid(a)[1],mid(b)[0]>mid(a)[0]
        side=("bottom" if dn else "top","top" if dn else "bottom") if apart else ("right" if rt else "left","left" if rt else "right")
    p,q=_port(a,side[0],at[0]),_port(b,side[1],at[1]);up,vp=(s in("top","bottom") for s in side)
    if up and vp:
        v=via if via is not None else (p[1]+q[1])/2 if side[0]!=side[1] else min(p[1],q[1])-26 if side[0]=="top" else max(p[1],q[1])+26
        pts=[p,(p[0],v),(q[0],v),q]
    elif not up and not vp:
        v=via if via is not None else (p[0]+q[0])/2 if side[0]!=side[1] else min(p[0],q[0])-26 if side[0]=="left" else max(p[0],q[0])+26
        pts=[p,(v,p[1]),(v,q[1]),q]
    else: pts=[p,(p[0],q[1]) if up else (q[0],p[1]),q]
    pts=[z for n,z in enumerate(pts) if not n or math.dist(z,pts[n-1])>.5]
    d.arrow(pts,col,a["id"],b["id"],dash)
    if t:
        (x1,y1),(x2,y2)=max(zip(pts,pts[1:]),key=lambda s:math.dist(*s))
        if abs(y1-y2)<1: d.text((x1+x2)/2,y1-22,t,14,C[col][2],"center")
        else: d.text(x1+10,(y1+y2)/2-9,t,14,C[col][2])
def _loop(d,a,col="grey",t=None,side="top",dash=False):
    """Arrow from a card back to itself, such as a state that repeats."""
    if side not in("top","bottom"): raise ValueError("a loop sits at the top or the bottom")
    x,y=_port(a,side);v=y-24 if side=="top" else y+24
    d.arrow([(x-30,y),(x-30,v),(x+30,v),(x+30,y)],col,a["id"],a["id"],dash)
    if t: d.text(x+40,min(y,v)+2,t,14,C[col][2])
D.route,D.loop=_route,_loop
def _bars(d,y,col,t,rows,unit="ms",ic="clock",note=None,x0=300):
    """A timeline to scale. rows: (name, start, length, colour) or (..., "wait") for time spent waiting, drawn white and dashed. Returns the bottom y.
    Each bar needs its proof line: - Bar: Name => ..."""
    if not rows or any(len(r)<4 or not all(isinstance(n,(int,float)) and n>=0 for n in r[1:3]) for r in rows): raise ValueError("each bar is (name, start, length, colour), with start and length as numbers")
    x0=max([x0]+[tw(str(r[0]),16)+46 for r in rows])  # room for the longest name
    if x0>640: raise ValueError(f"the bar name {max((str(r[0]) for r in rows),key=len)!r} is too long. Use up to 60 letters")
    at=len(d.e);end=max(r[1]+r[2] for r in rows) or 1;px=(1560-x0-150)/end
    raw=end/6;mag=10**math.floor(math.log10(raw));step=next(m*mag for m in(1,2,5,10) if m*mag>=raw);top=y+62;low=top+30+len(rows)*38
    for n in range(int(end/step)+1):
        X=x0+n*step*px;d.line([(X,top+22),(X,low)],"#ced4da",sw=1,roughness=0);d.text(X,top,f"{n*step:g} {unit}",14,"#757575","center")
    for n,r in enumerate(rows):
        name,start,length,c=r[:4];Y=top+32+n*38;st,bg,tx,_=_colour(c);wait="wait" in r[4:]
        d.text(x0-16,Y+3,name,16,tx,"right");d.rect(x0+start*px,Y,max(length*px,3),26,st,"#ffffff" if wait else bg,rd=False,strokeStyle="dashed" if wait else "solid",customData={"bar":str(name)})
        d.text(x0+(start+length)*px+10,Y+4,f"{length:g} {unit}"+(", waiting" if wait else ""),14,tx)
    d.zone(0,y,1560,low+18-y,col,t,at,ic,note);return low+18
D.bars=_bars
D.link=_link
def _gates(d,y,col,t,steps,fails,words=None,ic=None,note=None,join=None):
    """A zone with a row of steps and, under a step, the card for when it fails (None = nothing). words: the labels between them.
    join="blue" draws an arrow from each step to the next, or join=[...] with a label or None for each arrow. Without it, use d.link.
    Returns the steps, the failures and the bottom y. Go to the next zone with d.turn."""
    if len(fails)!=len(steps) or words is not None and len(words)!=len(steps): raise ValueError(f"{len(steps)} steps need {len(steps)} entries in fails, and in words. Use None where nothing fails")
    says=join if isinstance(join,(list,tuple)) else [None]*(len(steps)-1)
    at=len(d.e);top=d.row(steps,22,y+66,1516,max([44]+[tw(str(q),14)+24 for q in says if q]));fy=bot(top[0])+48;h=max([d.ch(c,top[0]["w"])[3] for c in fails if c]+[0])
    low=[d.card(p["x"],fy,p["w"],c,h) if c else None for p,c in zip(top,fails)]
    for k,(p,q) in enumerate(zip(top,low)):
        if q: d.link(p,q,"red",(words or ["no"]*len(low))[k])
    for p,q,c,say in zip(top,top[1:],steps,says) if join else (): d.link(p,q,join if isinstance(join,str) else c.get("c","blue"),say,bot(p)-30 if say else None)
    end=(fy+h if h else bot(top[0]))+22;d.zone(0,y,1560,end-y,col,t,at,ic,note);return top,low,end
def _turn(d,a,b,col,ygap,t=None,dash=False):
    """Arrow from the right side of a step in d.gates to the first step of the next zone. ygap: a y between the two zones."""
    ya,yb,x=mid(a)[1],mid(b)[1],min(right(a)+22,1549)
    d.arrow([(right(a)+4,ya),(x,ya),(x,ygap),(-28,ygap),(-28,yb),(b["x"]-4,yb)],col,a["id"],b["id"],dash)
    if t: d.text(x,ya-24,t,14,C[col][2],"center") if right(a)<1500 else d.text(x-8,ygap-21,t,14,C[col][2],"right")
D.gates,D.turn=_gates,_turn
