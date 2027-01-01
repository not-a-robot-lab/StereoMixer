# Step 1: places the parts and draws the outline. Then route.sh, then finish.py. Needs KiCad 7
import os;TMP=os.environ.get('TMPD','/tmp')
import pcbnew
from design import *
OX,OY=100.0,50.0;M=pcbnew.FromMM;mm=pcbnew.ToMM
def V(x,y):return pcbnew.VECTOR2I(M(OX+x),M(OY+y))
def L(x,y):return pcbnew.VECTOR2I(M(x),M(y))
b=pcbnew.BOARD();b.GetDesignSettings().SetBoardThickness(M(1.6));nets={}
for v in P.values():
    for n in v[2].values():
        if n not in nets:nets[n]=pcbnew.NETINFO_ITEM(b,n);b.Add(nets[n])
def shp(o,kind,layer,w,p,fp=False):
    s=(pcbnew.FP_SHAPE if fp else pcbnew.PCB_SHAPE)(o);s.SetShape(kind);s.SetLayer(layer);s.SetWidth(M(w));f=L if fp else V;s.SetStart(f(*p[:2]));s.SetEnd(f(*p[2:]))
    if fp:s.SetLocalCoord()
    o.Add(s);return s
SEG,REC=pcbnew.SHAPE_T_SEGMENT,pcbnew.SHAPE_T_RECT
def jack():
    "PJ-316M from its drawing: body 7 x 13 mm, pins 1.5, 7.0 and 11.5 mm behind the panel, slots 2.5 x 1.0 mm"
    f=pcbnew.FOOTPRINT(b)
    for n,x in(('1',1.5),('2',7.0),('3',11.5)):
        p=pcbnew.PAD(f);p.SetNumber(n);p.SetAttribute(pcbnew.PAD_ATTRIB_PTH);p.SetShape(pcbnew.PAD_SHAPE_OVAL if n!='1' else pcbnew.PAD_SHAPE_RECT)
        p.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG);p.SetSize(L(1.6 if n=='1' else 1.8,3.3));p.SetDrillSize(L(1.0,2.5));p.SetLayerSet(p.PTHMask());p.SetPos0(L(x,0));p.SetPosition(L(x,0));f.Add(p)
    for a in((1.9,-3.5,13,-3.5),(13,-3.5,13,3.5),(13,3.5,1.9,3.5)):shp(f,SEG,pcbnew.F_SilkS,.12,a,True)
    shp(f,REC,pcbnew.F_Fab,.1,(0,-3.5,13,3.5),True);shp(f,REC,pcbnew.F_CrtYd,.05,(0,-3.7,13.2,3.7),True);return f
def header(n=3):
    "Straight 2xn pin header over the board edge: odd pins on the front, even pins on the back. x=0 is the edge, where the plastic rests"
    f=pcbnew.FOOTPRINT(b);f.SetAttributes(pcbnew.FP_SMD)
    for i in range(2*n):
        p=pcbnew.PAD(f);p.SetNumber(str(i+1));p.SetAttribute(pcbnew.PAD_ATTRIB_SMD);p.SetShape(pcbnew.PAD_SHAPE_RECT);p.SetSize(L(3.4,1.6));s=pcbnew.LSET()
        for l in((pcbnew.F_Cu,pcbnew.F_Mask) if i%2==0 else (pcbnew.B_Cu,pcbnew.B_Mask)):s.AddLayer(l)
        p.SetLayerSet(s);q=L(-2.0,2.54*(i//2-(n-1)/2));p.SetPos0(q);p.SetPosition(q);f.Add(p)
    h=1.27*n;shp(f,REC,pcbnew.F_Fab,.1,(0,-h,2.54,h),True)
    for i in range(n):y=2.54*(i-(n-1)/2);shp(f,REC,pcbnew.F_Fab,.1,(2.54,y-.32,8.54,y+.32),True)
    return f
for r,(fp,val,pn) in P.items():
    l,n=fp.split(':');f=(jack() if 'Jack' in n else header(5 if '2x05' in n else 3)) if l=='Mix' else pcbnew.FootprintLoad(f'/usr/share/kicad/footprints/{l}.pretty',n);b.Add(f)
    for i in list(f.GraphicalItems()):
        if i.GetLayer()==pcbnew.Edge_Cuts:f.Remove(i)                        # the pot of KiCad has its own line for the board edge
    x,y,a,back=POS[r];f.SetReference(r);f.SetValue(val);f.SetFPID(pcbnew.LIB_ID(l,n));f.SetPosition(V(0,0))
    if back:f.Flip(V(0,0),True)
    f.SetOrientationDegrees(a);f.SetPosition(V(x,y))
    for p in f.Pads():
        if p.GetNumber() in pn:p.SetNet(nets[pn[p.GetNumber()]])
q={p.GetNumber():(round(mm(p.GetPosition().x)-OX,2),round(mm(p.GetPosition().y)-OY,2)) for p in b.FindFootprintByReference('RV101').Pads()};assert q=={'1':(5,33.5),'2':(5,36),'3':(5,38.5),'4':(7.5,33.5),'5':(7.5,36),'6':(7.5,38.5)},q
# outline with round corners, and the notch for the ribbon plug
E=pcbnew.Edge_Cuts
pts=[(BX0,BY0,1.5),(BX1,BY0,1.5),*[p for c,h in NT for p in((BX1,c-h,1),(NX,c-h,1),(NX,c+h,1),(BX1,c+h,1))],(BX1,BY1,1.5),(BX0,BY1,1.5)]
sg=lambda v:(v>0)-(v<0);N=len(pts);ends=[]
for i,(x,y,r) in enumerate(pts):
    px,py,_=pts[i-1];nx,ny,_=pts[(i+1)%N];a=(x+r*sg(px-x),y+r*sg(py-y));c=(x+r*sg(nx-x),y+r*sg(ny-y));cx,cy=a[0]+c[0]-x,a[1]+c[1]-y;k=2**.5/2;m=(cx+(x-cx)*k,cy+(y-cy)*k)
    s=pcbnew.PCB_SHAPE(b);s.SetShape(pcbnew.SHAPE_T_ARC);s.SetLayer(E);s.SetWidth(M(.1));s.SetArcGeometry(V(*a),V(*m),V(*c));b.Add(s);ends.append((a,c))
for i in range(N):shp(b,SEG,E,.1,(*ends[i-1][1],*ends[i][0]))
ds=b.GetDesignSettings();ds.m_TrackMinWidth=M(.2);ds.m_MinClearance=M(.2);ds.m_CopperEdgeClearance=M(.3);ds.m_ViasMinSize=M(.6)
nc=ds.m_NetSettings.m_DefaultNetClass;nc.SetClearance(M(.2));nc.SetTrackWidth(M(.3));nc.SetViaDiameter(M(.8));nc.SetViaDrill(M(.4))
for ly in(pcbnew.F_Cu,pcbnew.B_Cu):
    z=pcbnew.ZONE(b);z.SetLayer(ly);z.SetNet(nets[G]);o=z.Outline();o.NewOutline();m=.5
    for x,y in((BX0+m,BY0+m),(BX1-m,BY0+m),*[p for c,h in NT for p in((BX1-m,c-h-m),(NX-m,c-h-m),(NX-m,c+h+m),(BX1-m,c+h+m))],(BX1-m,BY1-m),(BX0+m,BY1-m)):o.Append(V(x,y))
    z.SetLocalClearance(M(.3));z.SetMinThickness(M(.25));z.SetThermalReliefGap(M(.25));z.SetThermalReliefSpokeWidth(M(.5));z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL);z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS);b.Add(z)
o=pcbnew.SHAPE_POLY_SET();assert b.GetBoardPolygonOutlines(o)
pcbnew.SaveBoard(TMP+'/placed.kicad_pcb',b);
for r in('U101','U102','R101','D101','D103'):
    f=b.FindFootprintByReference(r);print(r,{p.GetNumber()+':'+p.GetNetname():(round(mm(p.GetPosition().x)-OX,1),round(mm(p.GetPosition().y)-OY,1)) for p in f.Pads()})
