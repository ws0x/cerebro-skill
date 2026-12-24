import json,random,math,os
W=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"w.json")))
C={"blue":("#4a9eed","#a5d8ff","#1d4ed8","#dbe4ff"),"purple":("#8b5cf6","#d0bfff","#6d28d9","#e5dbff"),
"orange":("#f59e0b","#ffd8a8","#b45309","#fff3bf"),"yellow":("#f59e0b","#fff3bf","#b45309","#fff9db"),
"green":("#22c55e","#c3fae8","#15803d","#d3f9d8"),"red":("#ef4444","#ffc9c9","#b91c1c","#ffe3e3"),
"grey":("#495057","#e9ecef","#495057","#f1f3f5")}
__all__=["C","tw","wrap","D","icon","K","mid","bot","right"]
def tw(s,f): return max(sum(W.get(c,60) for c in l) for l in s.split("\n"))*f/100
def wrap(s,f,w,lists=True):
    out=[]
    for para in s.split("\n"):
        cur=""
        for word in para.split(" "):
            t=(cur+" "+word) if cur else word
            if tw(t,f)>w and cur: out.append(cur); cur=("   " if lists and (para[:2]=="- " or para[1:3]==". ") else "")+word
            else: cur=t
        out.append(cur)
    return "\n".join(out)
class D:
    def __init__(s,seed): s.e=[];s.r=random.Random(seed);s.n=0;s.b={}
    def add(s,t,x,y,w,h,st,bg="transparent",sw=2,op=100,g=(),at=None,**k):
        s.n+=1;i=f"{t[:2]}{s.n}"
        o=dict(id=i,type=t,x=round(x,1),y=round(y,1),width=round(w,1),height=round(h,1),angle=0,strokeColor=st,backgroundColor=bg,fillStyle="solid",strokeWidth=sw,strokeStyle="solid",roughness=1,opacity=op,groupIds=list(g),frameId=None,roundness=None,seed=s.r.randrange(1,2**31),version=1,versionNonce=s.r.randrange(1,2**31),isDeleted=False,boundElements=[],updated=1798100000000,link=None,locked=False)
        o.update(k)
        if at is None: s.e.append(o)
        else: s.e.insert(at,o)
        s.b[i]=o; return i
    def text(s,x,y,t,f=16,c="#1e1e1e",al="left",g=(),box=None):
        w=tw(t,f)+2;h=len(t.split("\n"))*f*1.25
        if al=="center": x-=w/2
        if al=="right": x-=w
        i=s.add("text",x,y,w,h,c,g=g,text=t,originalText=t,fontSize=f,fontFamily=5,textAlign=al,verticalAlign="middle" if box else "top",containerId=box,autoResize=True,lineHeight=1.25)
        if box: s.b[box]["boundElements"].append(dict(type="text",id=i))
        return i
    def rect(s,x,y,w,h,st,bg="transparent",rd=True,**k): return s.add("rectangle",x,y,w,h,st,bg,roundness={"type":3} if rd else None,**k)
    def line(s,pts,st,bg="transparent",t="line",**k):
        x,y=pts[0];p=[[round(a-x,1),round(b-y,1)] for a,b in pts]
        w=max(a for a,_ in p)-min(a for a,_ in p);h=max(b for _,b in p)-min(b for _,b in p)
        return s.add(t,x,y,w,h,st,bg,points=p,lastCommittedPoint=None,startBinding=None,endBinding=None,startArrowhead=None,endArrowhead="arrow" if t=="arrow" else None,**k)
    def arrow(s,pts,col="grey",a=None,b=None,dash=False,label=None,lp=None):
        st,_,tx,_=C[col]
        i=s.line(pts,st,t="arrow",strokeStyle="dashed" if dash else "solid",elbowed=False)
        for key,q in(("startBinding",a),("endBinding",b)):
            if q: s.b[i][key]=dict(elementId=q,focus=0,gap=4); s.b[q]["boundElements"].append(dict(type="arrow",id=i))
        if label: s.text(*lp,label,14,tx,"center")
        return i
    def label(s,x,y,w,h,col,t,f=16,shape="rectangle",dash=False):
        st,bg,tx,_=C[col]
        i=s.add(shape,x,y,w,h,st,bg,roundness={"type":3 if shape=="rectangle" else 2},strokeStyle="dashed" if dash else "solid")
        t=wrap(t,f,(w-20) if shape=="rectangle" else w*.56);n=len(t.split("\n"))
        s.text(x+w/2,y+h/2-n*f*.625,t,f,tx,"center",box=i); return i
    def ch(s,c,w):
        ti=wrap(c["t"],18,w-(66 if c.get("i") else 28),False);b=wrap(c["b"],15,w-28) if c.get("b") else ""
        th=max(len(ti.split("\n"))*22.5,38 if c.get("i") else 0)
        return ti,b,th,(20 if c.get("k") else 12)+th+(8+len(b.split("\n"))*18.75 if b else 0)+14
    def card(s,x,y,w,c,h=None,tag=None):
        ti,b,th,H=s.ch(c,w);h=h or H;o=20 if c.get("k") else 12;st,bg,tx,_=C[c.get("c","blue")]
        g=[f"g{s.n}"];gap=c.get("gap")
        i=s.rect(x,y,w,h,st,"#ffffff" if gap else bg,g=g,strokeStyle="dashed" if gap else "solid")
        tx0=x+14
        if c.get("i"): icon(s,c["i"],x+12,y+o,36,c.get("c","blue"),g); tx0=x+56
        s.text(tx0,y+o+(th-len(ti.split("\n"))*22.5)/2,ti,18,tx,g=g)
        if b: s.text(x+14,y+o+th+8,b,15,tx if not gap else "#495057",g=g)
        if c.get("k"):
            q=tw(c["k"],14)+18; m=x+w/2 if tag is None else x+tag+q/2; s.rect(m-q/2,y-14,q,25,st,"#ffffff",g=g); s.text(m,y-10.5,c["k"],14,tx,"center",g=g)
        return dict(id=i,x=x,y=y,w=w,h=h)
    def row(s,cs,x,y,w,gap=36,col=None,h=0,dash=False):
        cw=(w-gap*(len(cs)-1))/len(cs);h=max([h]+[s.ch(c,cw)[3] for c in cs])
        r=[s.card(x+k*(cw+gap),y,cw,c,h) for k,c in enumerate(cs)]
        if col:
            for p,q in zip(r,r[1:]): s.arrow([(p["x"]+cw+4,y+h/2),(q["x"]-4,y+h/2)],col,p["id"],q["id"],dash)
        return r
    def zone(s,x,y,w,h,col,t,at,ic=None,note=None,off=0):
        st,_,tx,z=C[col]
        s.add("rectangle",x,y,w,h,st,z,sw=1,op=40,at=at,roundness={"type":3})
        if ic: icon(s,ic,x+16+off,y+11,30,col,[f"z{s.n}"])
        tx0=x+off+(56 if ic else 18); s.text(tx0,y+13,t,20,tx)
        if note: s.text(tx0+tw(t,20)+18,y+16,note,16,"#757575")
    def zrow(s,y,col,t,cs,arrow=None,ic=None,note=None,x=0,w=1560,gap=36,top=62,dash=False):
        at=len(s.e);r=s.row(cs,x+22,y+top,w-44,gap,arrow,dash=dash);h=top+r[0]["h"]+22
        s.zone(x,y,w,h,col,t,at,ic,note);return r,y+h
    def tree(s,y,col,t,q,br,ic="search",note=None,x=0,w=1560,after=None):
        """br: (label, card, card)"""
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
            w=max(tw(a,14),tw(b,16))+30;X-=w;st,bg,tx,_=C[c];g=[f"c{s.n}"]
            s.rect(X,-92,w,60,st,bg,g=g);s.text(X+w/2,-84,a,14,tx,"center",g=g);s.text(X+w/2,-62,b,16,tx,"center",g=g);X-=14
    def legend(s,y,extra=()):
        x=0
        for c,gap,t in [("blue",0,"Solid: the step to follow"),("red",1,"Dashed red: missing or not proven yet"),*extra]:
            s.rect(x,y,34,22,C[c][0],"#ffffff" if gap else C[c][1],strokeStyle="dashed" if gap else "solid");s.text(x+44,y+1,t,16,"#757575");x+=44+tw(t,16)+36
        s.text(1560,y+1,"____ = fill in together with your colleague",16,"#757575","right")
    def lanes(s,y,L,steps,cols,x=0,w=1560,lw=150,dash=False):
        """L: (name,color,icon); steps: dict(l,c,card,to=[(idx,label)]). dash=True: an arrow from or to a dashed card is dashed too"""
        at=len(s.e);cw0=(w-lw-10)/cols;cw=cw0-40;Y=y;tops=[]
        for li,(nm,col,ic) in enumerate(L):
            h=max([s.ch(k["card"],cw)[3] for k in steps if k["l"]==li]+[90])+44;tops.append((Y,h));Y+=h+10
        z=[]
        for (nm,col,ic),(ty,h) in zip(L,tops):
            st,_,tx,zz=C[col];s.add("rectangle",x,ty,w,h,st,zz,sw=1,op=40,roundness={"type":3})
            icon(s,ic,x+lw/2-23,ty+h/2-42,42,col,[f"l{s.n}"]);s.text(x+lw/2,ty+h/2+6,wrap(nm,18,lw-20),18,tx,"center")
        R=[]
        for k in steps:
            ty,h=tops[k["l"]];H=s.ch(k["card"],cw)[3];R.append(s.card(x+lw+10+k["c"]*cw0+14,ty+(h-H)/2+3,cw,k["card"],tag=14))
        for n,k in enumerate(steps):
            for t in k.get("to",[]):
                j,lab,dx,own=(t,None,0,False) if isinstance(t,int) else tuple(t)+(None,0,False)[len(t)-1:];a,b=R[n],R[j];col=k["card"].get("c","blue");da=own or dash and bool(k["card"].get("gap") or steps[j]["card"].get("gap"))
                ay=a["y"]+a["h"]/2;by=b["y"]+b["h"]/2;bx=b["x"]+b["w"]/2+dx;ax=a["x"]+a["w"]/2
                if k["l"]==steps[j]["l"]:
                    s.arrow([(a["x"]+a["w"]+4,ay),(b["x"]-4,ay)],col,a["id"],b["id"],da)
                    if lab: s.text((a["x"]+a["w"]+b["x"])/2,ay-22,lab,14,C[col][2],"center")
                elif k["c"]==steps[j]["c"]:
                    dn=by>ay;ax+=dx;s.arrow([(ax,a["y"]+a["h"]+4 if dn else a["y"]-4),(ax,b["y"]-4 if dn else b["y"]+b["h"]+4)],col,a["id"],b["id"],da)
                    if lab: s.text(ax+10,(a["y"]+a["h"]+b["y"])/2-9 if dn else (b["y"]+b["h"]+a["y"])/2-9,lab,14,C[col][2])
                else:
                    dn=by>ay;s.arrow([(a["x"]+a["w"]+4,ay),(bx,ay),(bx,b["y"]-4 if dn else b["y"]+b["h"]+4)],col,a["id"],b["id"],da)
                    if lab: s.text(a["x"]+a["w"]+12,ay-22,lab,14,C[col][2])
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
    elif n=="money":O(3,3,34,34,"#ffec99");d.text(x+20*u,y+9*u,"EGP",14*u if s>45 else 10,tx,"center",g=g) if False else (L((26,12),(16,12),(16,28),(26,28)),L((16,20),(24,20)))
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
def _table(d,x,y,cols,rows,title=None,rh=32):
    """Clean table, straight lines and a plain font. cols: [(name,width)]. Returns the bottom y."""
    n0=len(d.e)
    if title: d.text(x,y,title,20);y+=36
    cells=[[wrap(c,14,w-24) for c,(_,w) in zip(r,cols)] for r in rows]
    hs=[rh]+[max(len(c.split("\n")) for c in q)*17.5+15 for q in cells];W_=sum(w for _,w in cols);Y=y
    d.add("rectangle",x,y,W_,rh,"#ced4da","#e9ecef",sw=1,roughness=0)
    for r,h in zip([[c for c,_ in cols]]+cells,hs):
        X=x
        for j,(c,(_,w)) in enumerate(zip(r,cols)): d.text(X+12,Y+7.5,c,14,"#1e1e1e" if Y==y or j==0 else "#495057");X+=w
        Y+=h;d.line([(x,Y),(x+W_,Y)],"#ced4da",sw=1,roughness=0)
    X=x
    for w in [w for _,w in cols]+[0]: d.line([(X,y),(X,Y)],"#ced4da",sw=1,roughness=0);X+=w
    for o in d.e[n0:]:
        if o["type"]=="text" and o["fontSize"]==14: o["fontFamily"]=6
    return Y
def _key(d,y,dashed="Dashed: missing, switched off or not confirmed"):
    """The colour legend. One colour, one meaning, in every project diagram."""
    x=0
    for c,t in [("blue","People and clients"),("purple","Logic"),("green","Data and files"),("orange","Outside service"),("yellow","Decision or deployment"),("red","Error or risk"),("grey","Note")]:
        d.rect(x,y,30,20,C[c][0],C[c][1]);d.text(x+38,y,t,15,"#757575");x+=38+tw(t,15)+26
    d.rect(x,y,30,20,C["grey"][0],"#ffffff",strokeStyle="dashed");d.text(x+38,y,dashed,15,"#757575")
def _down(d,a,b,col,ygap,xl=-28):
    """Arrow from the last card of one row to the first card of the next, round the left side. ygap: a y between the two zones."""
    ax=mid(a)[0];by=mid(b)[1];d.arrow([(ax,bot(a)+4),(ax,ygap),(xl,ygap),(xl,by),(b["x"]-4,by)],col,a["id"],b["id"])
D.table,D.key,D.down=_table,_key,_down
def _link(d,a,b,col="grey",t=None,at=None,dash=False):
    """Straight arrow from card a to card b, whatever side b is on. at = its x (or y, when side by side). t = short label."""
    if bot(a)<b["y"] or bot(b)<a["y"]:
        up=a["y"]>b["y"];x=at if at is not None else (max(a["x"],b["x"])+min(right(a),right(b)))/2
        d.arrow([(x,a["y"]-4 if up else bot(a)+4),(x,bot(b)+4 if up else b["y"]-4)],col,a["id"],b["id"],dash)
        if t: d.text(x+12,(min(bot(a),bot(b))+max(a["y"],b["y"]))/2-20,t,14,C[col][2])
    else:
        l=a["x"]>b["x"];y=at if at is not None else (max(a["y"],b["y"])+min(bot(a),bot(b)))/2
        d.arrow([(a["x"]-4 if l else right(a)+4,y),(right(b)+4 if l else b["x"]-4,y)],col,a["id"],b["id"],dash)
        if t: d.text((min(right(a),right(b))+max(a["x"],b["x"]))/2,y-24,t,14,C[col][2],"center")
D.link=_link
def _gates(d,y,col,t,steps,fails,words=None,ic=None,note=None):
    """A zone with a row of steps and, under a step, the card for when it fails (None = nothing). words: the labels between them.
    Returns the steps, the failures and the bottom y. Join the steps with d.link, and go to the next zone with d.turn."""
    at=len(d.e);top=d.row(steps,22,y+66,1516,44);fy=bot(top[0])+48;h=max([d.ch(c,top[0]["w"])[3] for c in fails if c]+[0])
    low=[d.card(p["x"],fy,p["w"],c,h) if c else None for p,c in zip(top,fails)]
    for k,(p,q) in enumerate(zip(top,low)):
        if q: d.link(p,q,"red",(words or ["no"]*len(low))[k])
    end=(fy+h if h else bot(top[0]))+22;d.zone(0,y,1560,end-y,col,t,at,ic,note);return top,low,end
def _turn(d,a,b,col,ygap,t=None):
    """Arrow from the right side of a step in d.gates to the first step of the next zone. ygap: a y between the two zones."""
    ya,yb,x=mid(a)[1],mid(b)[1],min(right(a)+22,1549)
    d.arrow([(right(a)+4,ya),(x,ya),(x,ygap),(-28,ygap),(-28,yb),(b["x"]-4,yb)],col,a["id"],b["id"])
    if t: d.text(x,ya-24,t,14,C[col][2],"center") if right(a)<1500 else d.text(x-8,ygap-21,t,14,C[col][2],"right")
D.gates,D.turn=_gates,_turn
