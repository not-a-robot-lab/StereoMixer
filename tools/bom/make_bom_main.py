# Reads the board file and writes the interactive BOM. Run it in this folder; needs KiCad 7's Python module
import json,sys,pcbnew
sys.path.insert(0,'../pcb_main')
from design import *
b=pcbnew.LoadBoard('../../hardware/kicad/mix-main_pcb.kicad_pcb');mm=pcbnew.ToMM;r2=lambda v:round(v,2);ox,oy=100+BX0,50+BY0;D={'w':r2(BX1-BX0),'h':BY1-BY0,'parts':{},'tb':[],'tf':[]}
for f in b.GetFootprints():
    r=f.GetReference();pads=[]
    for p in f.Pads():
        q=p.GetBoundingBox();pads.append([p.GetNumber(),r2(mm(q.GetLeft())-ox),r2(mm(q.GetTop())-oy),r2(mm(q.GetWidth())),r2(mm(q.GetHeight())),1 if p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH else 0,1 if p.IsOnLayer(pcbnew.B_Cu) else 0])
    x,y,*_=POS[r];x-=BX0;y-=BY0
    if r in('J101','J104'):h=3.81 if r=='J101' else 6.35;B=[x,y-h,x+6.5,y+h]
    elif r[0]=='J':B=[.1,y-3.5,13-BX0,y+3.5]
    elif r[:2]=='RV':B=[.1,y+2.5-4.75,9.55-BX0,y+2.5+4.75]
    else:
        g=[i.GetBoundingBox() for i in f.GraphicalItems() if i.GetLayer() in(pcbnew.F_Fab,pcbnew.B_Fab) and i.GetClass() in('FP_SHAPE','MGRAPHIC')];B=[min(mm(q.GetLeft()) for q in g)-ox,min(mm(q.GetTop()) for q in g)-oy,max(mm(q.GetRight()) for q in g)-ox,max(mm(q.GetBottom()) for q in g)-oy]
    D['parts'][r]={'v':P[r][1],'back':f.IsFlipped(),'pads':pads,'body':[r2(v) for v in B],'fp':P[r][0].split(':')[1]}
for t in b.GetTracks():
    if t.GetClass()!='PCB_VIA':a,c=t.GetStart(),t.GetEnd();D['tb' if t.GetLayer()==pcbnew.B_Cu else 'tf'].append([r2(mm(a.x)-ox),r2(mm(a.y)-oy),r2(mm(c.x)-ox),r2(mm(c.y)-oy),r2(mm(t.GetWidth()))])
s=open('page_main.html').read().replace('/*DATA*/0',json.dumps(D,separators=(',',':')));open('../../hardware/mix-main_interactive_bom.html','w').write(s);print(len(D['parts']),'parts',len(s))
