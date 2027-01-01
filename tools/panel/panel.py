# Draws the front panel: the 1:1 laser file and the picture with both boards from the side. Run it in this folder
import math,cairosvg
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
F=TTFont('../pcb/font/fascinate-latin-400-normal.woff2');I=TTFont('font/inter-latin-500-normal.woff2')
def text(f,s,cx,y,size):
    gs=f.getGlyphSet();cm=f.getBestCmap();k=size/f['head'].unitsPerEm
    w=sum(gs[cm[ord(c)]].width for c in s)*k;x=cx-w/2;p=SVGPathPen(gs,lambda v:f'{v:.3f}')
    for c in s:
        g=gs[cm[ord(c)]];g.draw(TransformPen(p,(k,0,0,-k,x,y)));x+=g.width*k
    return f'<path d="{p.getCommands()}"/>'
N=4;P=17.78;H=128.5;W=91.1;PH,JH,TH=6.5,4.8,1.6
AX=[10.04+i*P for i in range(N)]+[81.5];BC=[a-PH-TH/2 for a in AX];JX=[b+TH/2+JH for b in BC]
VOL,PAN,JL,JR=22,50,98.5,111.5;B0,B1,D=16.5,116.5,14.3
circ=lambda x,y,r:f'<circle cx="{x:.3f}" cy="{y}" r="{r}"/>'
def ticks(C,y,n,r=6):
    o=''
    for i in range(n):
        a=math.radians(-150+300*i/(n-1));s,c=math.sin(a),math.cos(a);o+=f'M{C+(r+.4)*s:.3f} {y-(r+.4)*c:.3f}L{C+(r+.9)*s:.3f} {y-(r+.9)*c:.3f}'
    return f'<path d="{o}" fill="none" stroke="#000" stroke-width="0.35" stroke-linecap="round"/>'
cut=f'<rect width="{W}" height="{H}"/>'+''.join(circ(x,y,1.6) for x in(7.5,83.7) for y in(3,125.5))
eng=text(F,'Mix',W/2,11.6,10)+f'<path d="M71.6 15V118" fill="none" stroke="#000" stroke-width="0.35" stroke-linecap="round"/>';kn=''
for i,(a,j) in enumerate(zip(AX,JX)):
    m=i==N;k=7.5 if m else 6;K=(36,) if m else (VOL,PAN)
    for y in K:
        cut+=circ(a,y,3.5);eng+=ticks(a,y,3 if y==PAN else 7,k)
        kn+=f'<circle cx="{a}" cy="{y}" r="{k}" fill="#b98a55" stroke="#6d4a24" stroke-width=".3"/><path d="M{a} {y-5.2}V{y-2}" stroke="#3a2410" stroke-width=".7"/>'
    cut+=circ(j,JL,3.1)+circ(j,JR,3.1)
    L=[('main',a,36+12.1,2.7),('out L',j,JL-5.3,2.5),('out R',j,JR-5.3,2.5)] if m else [('vol',a,VOL+10.8,2.7),('L',a-5.8,PAN+9.2,2.7),('R',a+5.8,PAN+9.2,2.7),('pan',a,PAN+10.4,2.7),('L / mono',j,JL-5.3,2.5),('R',j,JR-5.3,2.5)]
    for s,x,y,z in L:eng+=text(I,s,x,y,z)
    for y in(JL,JR):kn+=f'<circle cx="{j}" cy="{y}" r="4" fill="#bbb" stroke="#555" stroke-width=".3"/><circle cx="{j}" cy="{y}" r="1.8" fill="#222"/>'
open('../../hardware/mix-panel-laser.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W+2}mm" height="{H+2}mm" viewBox="-1 -1 {W+2} {H+2}"><title>Mix 4 channel panel 18HP, 1:1 mm</title><g id="engrave" fill="#000">{eng}</g><g id="cut" fill="none" stroke="#f00" stroke-width="0.1">{cut}</g></svg>')
S='stroke="#222" stroke-width=".25"'
T=lambda x,y,s,a='middle',z=3:f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{z}" text-anchor="{a}" fill="#222">{s}</text>'
R=lambda x,y,w,h,f:f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{f}" {S}/>'
pad=lambda x,y:f'<circle cx="{x}" cy="{y}" r=".9" fill="#dcb345" {S}/>'
front=f'<g transform="translate(4 10)"><g fill="#ead2a8" stroke="#6d4a24" stroke-width=".25">'+cut.replace("<circle","<circle style='fill:#fff'")+f'</g><g fill="#2a1a0c">{eng}</g>{kn}</g>'
def sidev(m):
    E=7.3;nt=([(57,9.5)] if m else [])+[(80,7)]
    p=f'M.3 {B0}H{D}'+''.join(f'V{y-h}H{E}V{y+h}H{D}' for y,h in nt)+f'V{B1}H.3Z'
    s=R(-2,0,2,H,'#ead2a8')+f'<path d="{p}" fill="#2b7d4d" {S}/>'
    for y in (36,) if m else (VOL,PAN):s+=R(0,y-4.75,9.55,9.5,'#1f9a6a')+R(-7,y-3.5,7,7,'#aaa')+R(-18,y-(7.5 if m else 6),15,15 if m else 12,'#b98a55')+''.join(pad(x,y+k) for x in(5,7.5) for k in(-2.5,0,2.5))
    for y in(JL,JR):s+=R(0,y-3.5,13,7,'#25272b')+R(-4,y-3,4,6,'#aaa')
    def hd(hy,n):
        Q=[2.54*(k-(n-1)/2) for k in range(n)]
        return R(E,hy-1.27*n,2.54,2.54*n,'#25272b')+''.join(R(E+2.54,hy+k-.32,6,.64,'#dcb345')+R(E-3.5,hy+k-.85,3.5,1.7,'#dcb345')+R(E-3,hy+k-.32,3,.64,'#f3d77a') for k in Q)+f'<rect x="{E+2.54}" y="{hy-1.27*n-2.3}" width="8.5" height="{2.54*n+4.6}" fill="none" stroke="#c22" stroke-width=".3" stroke-dasharray="1 .7"/>'
    s+=hd(80,3)+T(25,81,'2x3 channel bus','start',2.8)+T(23,(36 if m else VOL)+1,'RK097 dual','start',2.8)+T(23,JL+1,'PJ-316M','start',2.8)+T(23,JR+1,'PJ-316M','start',2.8)
    return s+(hd(57,5)+T(25,58,'2x5 power','start',2.8) if m else T(23,PAN+1,'RK097 dual','start',2.8))
side=f'<g transform="translate(122 10)">{sidev(0)}</g><g transform="translate(196 10)">{sidev(1)}</g>'
s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 250 144"><rect width="250" height="144" fill="#fff"/>{T(4+W/2,6,"Front, 18HP")}{T(130,6,"Channel board (4x), side")}{T(206,6,"Main board, side")}{front}{side}</svg>'
cairosvg.svg2png(bytestring=s.encode(),write_to='../../images/panel.png',output_width=2000)
