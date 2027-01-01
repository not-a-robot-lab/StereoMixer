# Draws the ribbon with its five plugs, and writes module.json, the settings for ModuleViewer's make_model.py.
# mm: x to the right, y up, z forward; the back of the panel is z = 0. The sizes of the boards and the panel are in tools/panel and tools/pcb.
import json,math,os
HERE=os.path.dirname(os.path.abspath(__file__))
POTS=[10.04+17.78*i for i in range(4)]+[81.5]                                # the pots on the panel
FRONT=[round(p-6.5,3) for p in POTS]                                         # the front of each board: the shaft is 6.5 mm above it
PLUG=[round(f-.8,3) for f in FRONT]                                          # the plug is over the middle of the board
BUS,BACK=-80,-9.84                                                           # middle of the bus headers, and the back of their plastic
IN,OUT=6.2,7.1                                                               # the ribbon goes through the plug here, from the front of the plug
WIRE=25                                                                      # ribbon from plug to plug
black,grey,red=(.07,.07,.075,0),(.56,.57,.58,0),(.72,.07,.05,0)
def mesh():
    G={}
    def quad(c,a,b,d,e):G.setdefault(c,[]).extend(v for q in(a,b,d,a,d,e) for v in q)
    return G,quad
def save(n,G):json.dump({'by':None,'nut':None,'mesh':[{'color':list(c),'tri':[round(v,3) for v in t]} for c,t in G.items()]},open(f'{HERE}/{n}.json','w'),separators=(',',':'))
G,quad=mesh()
def box(c,x0,x1,y0,y1,z0,z1):
    v=[(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)]
    for q in([0,2,3,1],[4,5,7,6],[0,1,5,4],[2,6,7,3],[0,4,6,2],[1,3,7,5]):quad(c,*(v[i] for i in q))
box(black,-3,3,-6.35,6.35,-IN,0);box(black,-3,3,-6.35,6.35,-8.9,-OUT)        # the plug and its cap, with the ribbon in between
for s in(-1,1):box(black,-1.6,1.6,*sorted((s*6.35,s*5)),-OUT,-IN);box(black,-1.3,1.3,*sorted((s*6.35,s*6.75)),-7.9,-3.6)
save('plug',G)
def cable(n,a,b):
    "six wires from x = a to x = b with a loop to the back in between, if there is a gap between two plugs"
    gap=b-a-6;G,quad=mesh();M=40
    def path(h):return [(a,0)]+[(a+3+gap*i/M,-h*math.sin(math.pi*i/M)**2) for i in range(M+1)]+[(b,0)]
    size=lambda h:sum(math.dist(p,q) for p,q in zip(path(h),path(h)[1:]))
    lo,hi=0,20
    for _ in range(40):m=(lo+hi)/2;lo,hi=(m,hi) if size(m)<WIRE else (lo,m)
    P=path(lo);S=[]
    for i,(x,z) in enumerate(P):
        p,q=P[max(0,i-1)],P[min(len(P)-1,i+1)];d=math.dist(p,q);t=((q[0]-p[0])/d,(q[1]-p[1])/d);S.append((x,z,-t[1],t[0]))
    for w in range(6):
        y=3.175-1.27*w;r=[(y+.655*math.cos(k*math.pi/6),.44*math.sin(k*math.pi/6)) for k in range(12)];c=red if w==0 else grey       # wire 1 is at the top, like pin 1
        R=[[(x+u*nx,v,z+u*nz) for v,u in r] for x,z,nx,nz in S]
        for A,B in zip(R,R[1:]):
            for k in range(12):j=(k+1)%12;quad(c,A[k],A[j],B[j],B[k])
        for A in(R[0],R[-1]):
            for k in range(1,11,2):quad(c,A[0],A[k],A[k+1],A[min(k+2,11)])
    save(n,G);return lo
Z=BACK-(IN+OUT)/2;gap=[PLUG[i+1]-PLUG[i] for i in range(4)]
h=cable('cable',0,round(gap[0],3));h2=cable('cable_main',0,round(gap[3],3));print('loops reach',round(-Z+max(h,h2)+.44,1),'mm behind the panel, the plugs',round(-BACK+8.9,1))
C,M='../../hardware/kicad/mix-channel_pcb.kicad_pcb','../../hardware/kicad/mix-main_pcb.kicad_pcb';up=[[0,0,1],[0,1,0],[-1,0,0]]
j={'name':'Mix','about':'18HP stereo mixer','panel':'../../hardware/mix-panel-laser.svg','pixels_per_mm':18,'knobs':{'RV101':15},
 'boards':[{'name':f'Channel {i+1}' if i<4 else 'Main','board':C if i<4 else M,'place':{'turn':up,'shift':[FRONT[i],-16.5,-.3]}} for i in range(5)],
 'extra':[{'part':'plug.json','name':f'Ribbon plug, {"channel "+str(i+1) if i<4 else "main"}','at':[PLUG[i],BUS,BACK]} for i in range(5)]+[{'part':'cable.json' if i<3 else 'cable_main.json','name':'Ribbon, 6 wires','at':[PLUG[i],BUS,round(Z,3)]} for i in range(4)],
 'views':[{'name':'Front','from':[.55,.3,1],'zoom':1.14},{'name':'Back, jack side','from':[.6,.35,-1],'zoom':1.14},{'name':'Back, parts side','from':[-.6,.35,-1],'zoom':1.14},{'name':'Straight','from':[0,0,1]},{'name':'Above','from':[.001,1,.02],'zoom':.62,'at':[45.5,-10,-8]},{'name':'Ribbon','from':[-.45,.5,-1],'zoom':.5,'at':[45.5,-76,-12]}]}
out='{\n'+',\n'.join(f'  "{k}": '+('[\n    '+',\n    '.join(json.dumps(x) for x in v)+'\n  ]' if isinstance(v,list) else json.dumps(v)) for k,v in j.items())+'\n}\n'
open(HERE+'/module.json','w').write(out)
