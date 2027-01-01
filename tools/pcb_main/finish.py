# Step 3: takes the routed tracks, adds the silkscreen, fills the ground planes and checks everything
import os;TMP=os.environ.get('TMPD','/tmp')
import pcbnew,re,os,csv
from collections import Counter
from design import *
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
OX,OY=100.0,50.0;M=pcbnew.FromMM;mm=pcbnew.ToMM;OUT=os.environ.get('OUTB','../../hardware/kicad/mix-main_pcb.kicad_pcb')
def V(x,y):return pcbnew.VECTOR2I(M(OX+x),M(OY+y))
def L(x,y):return pcbnew.VECTOR2I(M(x),M(y))
b=pcbnew.LoadBoard(TMP+'/placed.kicad_pcb');sys.path.insert(0,'../router');import autoroute;autoroute.load(b,'route.txt',.3,.4,.4);b.GetDesignSettings().m_MinResolvedSpokes=1   # every ground pad has its own track as well
FP={f.GetReference():f for f in b.GetFootprints()};FS,BS=pcbnew.F_SilkS,pcbnew.B_SilkS;gnd=b.FindNet(G)
# a via to the ground plane of the other side for every ground pad of the small parts, where there is room for it
from math import hypot,cos,sin,pi
def seg(p,a,c):
    d=(c[0]-a[0])**2+(c[1]-a[1])**2;t=0 if d==0 else max(0,min(1,((p[0]-a[0])*(c[0]-a[0])+(p[1]-a[1])*(c[1]-a[1]))/d));return hypot(p[0]-a[0]-t*(c[0]-a[0]),p[1]-a[1]-t*(c[1]-a[1]))
W=lambda q:(mm(q.x)-OX,mm(q.y)-OY)
TR=[(W(t.GetStart()),W(t.GetEnd()),mm(t.GetWidth())/2,t.GetLayer() if t.GetClass()!='PCB_VIA' else None,t.GetNetname()) for t in b.GetTracks()]
PD=[]
for ff in b.GetFootprints():
    for p in ff.Pads():
        q=p.GetBoundingBox();PD.append((mm(q.GetLeft())-OX,mm(q.GetTop())-OY,mm(q.GetRight())-OX,mm(q.GetBottom())-OY,p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH,p.GetNetname(),p.IsOnLayer(pcbnew.B_Cu)))
def clear(p,r,ly,via):
    if p[0]<BX0+.7 or p[0]>BX1-.7 or p[1]<BY0+.7 or p[1]>BY1-.7:return False
    if min(p[0]-BX0,BX1-p[0])<1.5 and min(p[1]-BY0,BY1-p[1])<1.5:return False
    if any(p[0]>NX-.75 and abs(p[1]-c)<h+.75 for c,h in NT):return False
    for a,c,w,l,n in TR:
        if (via or l in(None,ly)) and n!=G and seg(p,a,c)<w+r+.21:return False
        if via and l is None and seg(p,a,c)<1:return False
    for x0,y0,x1,y1,th,n,bk in PD:
        d=hypot(max(x0-p[0],0,p[0]-x1),max(y0-p[1],0,p[1]-y1))
        if (th or via or bk==(ly==pcbnew.B_Cu)) and (n!=G or via) and d<r+.21:return False
    return True
# extra vias that tie the ground areas of both sides together, where there is room on both
SV=[]
for iy in range(69,464):
    for ix in range(4,58):
        e=(ix/4,iy/4)
        if clear(e,.4,None,True) and all(hypot(e[0]-q[0],e[1]-q[1])>5 for q in SV):
            v=pcbnew.PCB_VIA(b);v.SetPosition(V(*e));v.SetWidth(M(.8));v.SetDrill(M(.4));v.SetNet(gnd);b.Add(v);TR.append((e,e,.4,None,G));SV.append(e)
print('stitching vias',len(SV))
def T(s,x,y,h,layer=BS,rot=0,th=None):
    t=pcbnew.PCB_TEXT(b);t.SetText(s);t.SetPosition(V(x,y));t.SetTextSize(L(h,h));t.SetTextThickness(M(th or h*.16));t.SetLayer(layer);t.SetTextAngleDegrees(rot)
    if layer==BS:t.SetMirrored(True)
    b.Add(t)
def bar(x0,y0,x1,y1,layer):
    s=pcbnew.PCB_SHAPE(b);s.SetShape(pcbnew.SHAPE_T_RECT);s.SetLayer(layer);s.SetWidth(M(.1));s.SetStart(V(x0,y0));s.SetEnd(V(x1,y1));s.SetFilled(True);b.Add(s)
for r,f in FP.items():
    f.Value().SetVisible(False);f.Reference().SetVisible(False)
    for i in list(f.GraphicalItems()):
        if i.GetClass() in('FP_TEXT','MTEXT'):i.SetVisible(False)
        elif r[:2]=='RV' and i.GetLayer()==FS:f.Remove(i)
def line(x0,y0,x1,y1,layer,w=.12):
    s=pcbnew.PCB_SHAPE(b);s.SetShape(pcbnew.SHAPE_T_SEGMENT);s.SetLayer(layer);s.SetWidth(M(w));s.SetStart(V(x0,y0));s.SetEnd(V(x1,y1));b.Add(s)
y=VOL;line(.9,y-4.85,9.65,y-4.85,FS);line(9.65,y-4.85,9.65,y+4.85,FS);line(9.65,y+4.85,.9,y+4.85,FS)
for r,(x,y) in REF.items():T(r,x,y,.8,th=.13)
T('MAIN 100k LOG',12.2,VOL,1.0,FS,90,.16)
T('OUT L',10.6,JL-4.4,.95,FS,0,.16);T('OUT R',4.3,(JL+JR)/2,1.1,FS,0,.18)
for s,x in(('D103',3.9),('D104',10.6)):T(s,x,87.9 if x>9 else 92.9,.8,FS,0,.13)
for s,y,l in(('+12',-1,FS),('GND',0,FS),('R',1,FS),('-12',-1,BS),('GND',0,BS),('L',1,BS)):T(s,2.1,BUS+2.54*y,.8,l,0,.13)
T('1',5.55,BUS-4.5,.9,FS,0,.15);bar(4.1,BUS-3.75,7,BUS-3.5,FS)                   # the bar marks pin 1, the red wire of the ribbon
for l in(FS,BS):
    for s,y in(('+12',-2),('GND',0),('-12',2)):T(s,2.05,POW+2.54*y,.8,l,0,.13)
    bar(4.1,POW+6.2,7,POW+6.9,l)                                                 # the stripe at -12 V, for the red wire of the power cable
T('POWER',4.0,POW-7.4,.95,FS,0,.15)
T('J27ST',7.3,114.9,1.3,BS,0,.22)
class Flat(BasePen):
    def __init__(s,g):super().__init__(g);s.c=[]
    def _moveTo(s,p):s.c.append([p])
    def _lineTo(s,p):s.c[-1].append(p)
    def _curveToOne(s,a,q,c):
        p=s.c[-1][-1]
        for i in range(1,11):t=i/10;u=1-t;s.c[-1].append(tuple(u**3*p[k]+3*u*u*t*a[k]+3*u*t*t*q[k]+t**3*c[k] for k in(0,1)))
    def _closePath(s):pass
FT=TTFont(os.environ.get('FONT','font/fascinate-latin-400-normal.woff2'));GS=FT.getGlyphSet();CM=FT.getBestCmap()
def name(s,x,y,h,layer):
    "in the title font, Fascinate (SIL Open Font License), reads from top to bottom"
    cs=[];adv=0
    for ch in s:
        p=Flat(GS);GS[CM[ord(ch)]].draw(p);cs+=[[(u+adv,v) for u,v in c] for c in p.c];adv+=GS[CM[ord(ch)]].width
    X=[p[0] for c in cs for p in c];Yy=[p[1] for c in cs for p in c];k=h/(max(Yy)-min(Yy));mx,my=(max(X)+min(X))/2,(max(Yy)+min(Yy))/2;sg=1 if layer==FS else -1
    area=lambda c:sum(c[i-1][0]*c[i][1]-c[i][0]*c[i-1][1] for i in range(len(c)));big=area(max(cs,key=lambda c:abs(area(c))))>0;A,S=pcbnew.SHAPE_POLY_SET(),pcbnew.SHAPE_POLY_SET()
    for c in cs:
        l=pcbnew.SHAPE_LINE_CHAIN()
        for u,v in c:l.Append(V(x+(v-my)*k*sg,y+(u-mx)*k))
        l.SetClosed(True);(A if (area(c)>0)==big else S).AddOutline(l)
    PM=pcbnew.SHAPE_POLY_SET.PM_FAST;A.Simplify(PM);S.Simplify(PM);A.BooleanSubtract(S,PM);A.Fracture(PM)
    for i in range(A.OutlineCount()):
        s=pcbnew.PCB_SHAPE(b);s.SetShape(pcbnew.SHAPE_T_POLY);s.SetLayer(layer);s.SetWidth(0);s.SetFilled(True);o=pcbnew.SHAPE_POLY_SET();o.AddOutline(A.Outline(i));s.SetPolyShape(o);b.Add(s)
name('Mix',5.5,24,5.0,FS);T('MAIN',9.6,24,1.4,FS,90,.22)
b.GetTitleBlock().SetTitle('Mix main');b.GetTitleBlock().SetRevision('1')
os.makedirs('../../hardware/kicad',exist_ok=True);pcbnew.SaveBoard(OUT,b);b=pcbnew.LoadBoard(OUT)
pcbnew.ZONE_FILLER(b).Fill(b.Zones());b.BuildConnectivity();pcbnew.SaveBoard(OUT,b)
# ground pads that are still loose: find a way to the big ground area on the front, round the other tracks
import heapq
def report():
    pcbnew.WriteDRCReport(b,TMP+'/drc.txt',pcbnew.EDA_UNITS_MILLIMETRES,True);return open(TMP+'/drc.txt').read()
def refill():
    global b
    pcbnew.SaveBoard(OUT,b);b=pcbnew.LoadBoard(OUT);pcbnew.ZONE_FILLER(b).Fill(b.Zones());b.BuildConnectivity();pcbnew.SaveBoard(OUT,b)
def drop_dangling():
    for x,y in re.findall(r'\[via_dangling\].*?\n(?:.*Rule.*\n|.*Local.*\n)?\s*@\(([\d.]+) mm, ([\d.]+) mm\)',report()):
        for t in list(b.GetTracks()):
            if t.GetClass()=='PCB_VIA' and t.GetNetname()==G and abs(mm(t.GetPosition().x)-float(x))<.01 and abs(mm(t.GetPosition().y)-float(y))<.01:
                e=W(t.GetPosition());TR[:]=[q for q in TR if not(q[3] is None and hypot(q[0][0]-e[0],q[0][1]-e[1])<.02)];b.Delete(t)
def pieces():
    "the separate pieces of ground copper, largest first: (zone polygons with their layer, other items)"
    N=[];L2=(pcbnew.F_Cu,pcbnew.B_Cu)
    for z in b.Zones():
        o=z.GetFilledPolysList(z.GetLayer())
        for i in range(o.OutlineCount()):q=pcbnew.SHAPE_POLY_SET();q.AddOutline(o.Outline(i));N.append((q,z.GetLayer()))
    nz=len(N);N+=[(p,None) for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()==G]+[(t,None) for t in b.GetTracks() if t.GetNetname()==G];par=list(range(len(N)))
    def root(i):
        while par[i]!=i:i=par[i]
        return i
    for i in range(nz,len(N)):
        x=N[i][0]
        for j in range(i):
            y,l=N[j]
            if (x.IsOnLayer(l) and y.Collide(x.GetEffectiveShape(l),1000)) if j<nz else any(x.IsOnLayer(l) and y.IsOnLayer(l) and x.GetEffectiveShape(l).Collide(y.GetEffectiveShape(l),1000) for l in L2):par[root(i)]=root(j)
    g={}
    for i in range(len(N)):g.setdefault(root(i),[]).append(N[i])
    return sorted([([x for x in v if x[1] is not None],[x[0] for x in v if x[1] is None]) for v in g.values()],key=lambda v:-len(v[0])-len(v[1]))
def maze(small,big):
    S=.1;H=[];seen={};ok={};k0=0
    for z,l in small[0]:
        bb=z.BBox()
        for ix in range(int((mm(bb.GetLeft())-OX)/S),int((mm(bb.GetRight())-OX)/S)+1,3):
            for iy in range(int((mm(bb.GetTop())-OY)/S),int((mm(bb.GetBottom())-OY)/S)+1,3):
                if z.Contains(V(ix*S,iy*S)):k0+=1;H.append((0,k0,(ix,iy,l),None))
    for x in small[1]:
        for l in(pcbnew.F_Cu,pcbnew.B_Cu):
            if x.IsOnLayer(l):c=W(x.GetPosition());k0+=1;H.append((0,k0,(round(c[0]/S),round(c[1]/S),l),None))
    heapq.heapify(H)
    def free(n,via=False):
        k=(n,via)
        if k not in ok:p=(n[0]*S,n[1]*S);ok[k]=clear(p,.35,None,True) if via else clear(p,.13,n[2],False)
        return ok[k]
    def goal(n):
        v=V(n[0]*S,n[1]*S);return any(l==n[2] and z.Contains(v) and z.Contains(V(n[0]*S+.12,n[1]*S)) and z.Contains(V(n[0]*S-.12,n[1]*S)) for z,l in big[0])
    while H:
        d,_,n,pr=heapq.heappop(H)
        if n in seen:continue
        seen[n]=pr
        if goal(n):
            path=[n]
            while seen[path[-1]]:path.append(seen[path[-1]])
            return path[::-1]
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            m=(n[0]+dx,n[1]+dy,n[2])
            if m not in seen and free(m):k0+=1;heapq.heappush(H,(d+(1 if dx*dy==0 else 1.414),k0,m,n))
        m=(n[0],n[1],pcbnew.F_Cu if n[2]==pcbnew.B_Cu else pcbnew.B_Cu)
        if m not in seen and free(n,True):k0+=1;heapq.heappush(H,(d+15,k0,m,n))
def lay(path,S=.1):
    g=b.FindNet(G);i=0
    while i<len(path)-1:
        a,c=path[i],path[i+1]
        if a[2]!=c[2]:
            v=pcbnew.PCB_VIA(b);v.SetPosition(V(a[0]*S,a[1]*S));v.SetWidth(M(.8));v.SetDrill(M(.4));v.SetNet(g);b.Add(v);TR.append(((a[0]*S,a[1]*S),)*2+(.35,None,G));i+=1;continue
        k=i+1;dr=(c[0]-a[0],c[1]-a[1])
        while k+1<len(path) and (path[k+1][0]-path[k][0],path[k+1][1]-path[k][1])==dr and path[k+1][2]==a[2]:k+=1
        e=path[k];t=pcbnew.PCB_TRACK(b);t.SetStart(V(a[0]*S,a[1]*S));t.SetEnd(V(e[0]*S,e[1]*S));t.SetWidth(M(.25));t.SetLayer(a[2]);t.SetNet(g);b.Add(t);TR.append(((a[0]*S,a[1]*S),(e[0]*S,e[1]*S),.125,a[2],G));i=k
drop_dangling();refill()
for turn in range(6):
    g=pieces();print('pieces of ground:',[len(v[0])+len(v[1]) for v in g])
    if len(g)==1:break
    w=maze(g[1],g[0]);print('joined with a track of',len(w)/10 if w else None,'mm')
    if not w:break
    lay(w);refill()
drop_dangling();refill()
pcbnew.WriteDRCReport(b,'/tmp/drc.txt',pcbnew.EDA_UNITS_MILLIMETRES,True);s=open('/tmp/drc.txt').read();print('KiCad DRC:',dict(Counter(re.findall(r'^\[(\w+)\]',s,re.M))) or 'nothing found',re.findall(r'\*\* Found.*',s))
for k in re.findall(r'(\[(?!lib_foot|silk_ov)\w+\].*?)(?=\n\[|\n\*\*|\Z)',s,re.S)[:16]:print(re.sub(r'\s*Local override; Severity: \w+','',k)[:260])
print('unconnected',b.GetConnectivity().GetUnconnectedCount(False),'tracks',len(b.GetTracks()),'widths',Counter(round(mm(t.GetWidth()),2) for t in b.GetTracks()))
if 'OUTB' in os.environ:raise SystemExit
with open('../../hardware/mix-main_parts.csv','w',newline='') as o:
    w=csv.writer(o);w.writerow(['Reference','Value','Footprint','Side'])
    for r in sorted(P,key=lambda r:(re.match(r'[A-Z]+',r)[0],int(re.search(r'\d+',r)[0]))):w.writerow([r,P[r][1],P[r][0].split(':')[1],'parts side' if POS[r][3] else 'jack side'])
