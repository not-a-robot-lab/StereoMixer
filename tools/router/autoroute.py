# Routes a placed KiCad board with route.cpp. usage: autoroute.py placed.kicad_pcb out.txt track clearance via_radius edge seed
import pcbnew,subprocess,sys,os
mm=pcbnew.ToMM
def prepare(fn,w,c,vr,ec,seed,S=.1,viac=40):
    b=pcbnew.LoadBoard(fn);o=pcbnew.SHAPE_POLY_SET();assert b.GetBoardPolygonOutlines(o);l=o.Outline(0);pts=[(mm(l.CPoint(i).x)-100,mm(l.CPoint(i).y)-50) for i in range(l.PointCount())]
    nets={};L=[]
    for f in b.GetFootprints():
        for p in f.Pads():
            n=p.GetNetname() or f'NC_{f.GetReference()}_{p.GetNumber()}';k=nets.setdefault(n,len(nets));q=p.GetBoundingBox();m=(1 if p.IsOnLayer(pcbnew.F_Cu) else 0)+(2 if p.IsOnLayer(pcbnew.B_Cu) else 0)
            L.append((k,mm(q.GetLeft())-100,mm(q.GetTop())-50,mm(q.GetRight())-100,mm(q.GetBottom())-50,m,int(p.GetAttribute()==pcbnew.PAD_ATTRIB_SMD),{pcbnew.PAD_SHAPE_CIRCLE:.5,pcbnew.PAD_SHAPE_OVAL:.5,pcbnew.PAD_SHAPE_ROUNDRECT:.25}.get(p.GetShape(),0)*min(mm(q.GetWidth()),mm(q.GetHeight()))))
    return f'{S} {w} {c} {vr} {ec} {viac} {seed}\n{len(pts)}\n'+'\n'.join('%.4f %.4f'%p for p in pts)+f'\n{len(L)} {len(nets)}\n'+'\n'.join('%d %.4f %.4f %.4f %.4f %d %d %.4f'%t for t in L),list(nets)
def run(fn,out,w,c,vr,ec,seed):
    t,n=prepare(fn,w,c,vr,ec,seed);r=subprocess.run([os.path.join(os.path.dirname(os.path.abspath(__file__)),'route')],input=t,capture_output=True,text=True);open(out,'w').write('NETS '+' '.join(n)+'\n'+r.stdout);return r.stdout.strip().split('\n')[-1],r.stderr
def load(b,fn,w,vr,drill):
    "puts the routed tracks on the board"
    P=lambda x,y:pcbnew.VECTOR2I(pcbnew.FromMM(float(x)+100),pcbnew.FromMM(float(y)+50));L=[l.split() for l in open(fn)];nets=L[0][1:];c=[0,0]
    for l in L[1:]:
        if l[0]=='T':
            t=pcbnew.PCB_TRACK(b);t.SetLayer(pcbnew.F_Cu if l[2]=='0' else pcbnew.B_Cu);t.SetStart(P(l[3],l[4]));t.SetEnd(P(l[5],l[6]));t.SetWidth(pcbnew.FromMM(w));c[0]+=1
        elif l[0]=='V':
            t=pcbnew.PCB_VIA(b);t.SetPosition(P(l[2],l[3]));t.SetWidth(pcbnew.FromMM(2*vr));t.SetDrill(pcbnew.FromMM(drill));c[1]+=1
        else:continue
        t.SetNet(b.FindNet(nets[int(l[1])]));b.Add(t)
    print('tracks, vias:',c)
if __name__=='__main__':a=sys.argv;print(*run(a[1],a[2],*map(float,a[3:7]),int(a[7])))
