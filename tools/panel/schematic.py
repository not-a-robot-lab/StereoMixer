# Draws the schematic of both boards. Run it in this folder
o=[]
def w(d,c='#1d2329',sw=1.5):o.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')
def t(x,y,s,a='start',z=12,b=0,c='#1d2329'):o.append(f'<text x="{x}" y="{y}" font-size="{z}" text-anchor="{a}" fill="{c}"{" font-weight=\"bold\"" if b else ""}>{s}</text>')
def dot(x,y):o.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#1d2329"/>')
def gnd(x,y,l=10):w(f'M{x} {y}V{y+l}M{x-9} {y+l}H{x+9}M{x-6} {y+l+4}H{x+6}M{x-3} {y+l+8}H{x+3}')
def box(x,y,ww,h):o.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{h}" rx="4" fill="#f5f3ec" stroke="#1d2329" stroke-width="1.5"/>')
def rh(x,y,n,up=1):w(f'M{x} {y-6}H{x+40}V{y+6}H{x}Z');t(x+20,y-11 if up else y+20,n,'middle')
def pot(x,y):w(f'M{x-7} {y}H{x+7}V{y+50}H{x-7}ZM{x+14} {y+21}L{x+8} {y+25}L{x+14} {y+29}')
def op(x,y,name,top,pins,out,tp=18):
    w(f'M{x} {y-30}V{y+30}L{x+55} {y}Z')
    for k,s in((-15,top),(15,'−' if top=='+' else '+')):t(x+5,y+k+4,s)
    t(x-5,y-19,pins[0],'end',10);t(x-5,y+11,pins[1],'end',10);t(x+58,y-5,out,z=10);t(x+22,y-28,name) if top=='+' else t(x+14,y+40,name)
def dio(x,y,right):
    w(f'M{x} {y-8}V{y+8}L{x+16} {y}ZM{x+16} {y-8}V{y+8}' if right else f'M{x+16} {y-8}V{y+8}L{x} {y}ZM{x} {y-8}V{y+8}')
def capv(x,y,n,side='start'):w(f'M{x} {y}V{y+20}M{x-10} {y+20}H{x+10}M{x-10} {y+26}H{x+10}M{x} {y+26}V{y+45}');t(x+14,y+27,n)
def jack(x,y,name,pins,right=True):
    "pins: list of (dy,label); wires leave on the right (input) or left (output)"
    box(x,y,62,76);t(x,y-8,name,b=1)
    for d,l in pins:t(x+56 if right else x+6,y+d+4,l,'end' if right else 'start',11)
# frames
for x,y,ww,h,n in((15,15,655,620,'CHANNEL BOARD (4 x the same)'),(815,15,745,790,'MAIN BOARD (1 x)')):
    o.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{h}" rx="8" fill="none" stroke="#999" stroke-dasharray="6 5"/>');t(x+12,y+22,n,z=14,b=1)
# ---- channel
jack(30,80,'J1 IN L',[(12,'2 tip'),(38,'3 switch'),(64,'1 sleeve')])
jack(30,300,'J2 IN R',[(12,'3 switch'),(38,'2 tip'),(64,'1 sleeve')])
w('M92 92H152M158 92H190V105M152 82V102M158 82V102M92 118H108V144M92 144H108');dot(108,144);gnd(108,144)
dot(130,92);w('M130 92V312H92M92 338H150V312H169M175 312H190V325M169 302V322M175 302V322M92 364H108');gnd(108,364)
for y,g,pn,U in((105,'RV1A','321','A'),(325,'RV1B','654','B')):
    pot(190,y);gnd(190,y+50);t(198,y+48,g)
    w(f'M198 {y+25}H232V{y+10}H262');op(262,y+25,f'U1{U} TL072','+',('3','2') if U=='A' else ('5','6'),'1' if U=='A' else '7')
    Y=y+25;L=U=='A';dot(334,Y);w(f'M317 {Y}H455V{Y+8}M334 {Y}V{Y+45}H245V{Y+15}H262M400 {Y}V{Y+20}M448 {Y+8}h14v26h-14ZM455 {Y+34}V{Y+45}M408 {Y+45}H480');dot(400,Y);dot(455,Y+45)
    pot(400,Y+20);gnd(400,Y+70);t(388,Y+32,'1' if L else '6','end',11);t(388,Y+68,'3' if L else '4','end',11);t(470,Y+25,'R1 6k8' if L else 'R2 6k8',z=11);rh(480,Y+45,'R3 39k' if L else 'R4 39k',0)
w('M190 180V322',sw=1);o[-1]=o[-1].replace('/>',' stroke-dasharray="5 5"/>');t(155,76,'C3 1µ','middle');t(184,297,'C4 1µ','end');t(200,232,'VOLUME',b=1);t(200,248,'RV1 dual 100k log')
w('M400 222V368',sw=1);o[-1]=o[-1].replace('/>',' stroke-dasharray="5 5"/>');t(410,272,'PAN',b=1);t(410,288,'RV2 dual 10k lin',z=11)
def hdr(x,name,left):
    box(x,165,70,160);t(x+35,157,name,'middle',b=1)
    for i,n in enumerate(['+12V','−12V','GND','GND','R bus','L bus']):t(x+35,189+i*24,f'{i+1}  {n}','middle',11)
hdr(585,'J3 BUS',1)
w('M520 175H535V305H585M520 395H550V281H585M585 233H568V257H585M585 185H575M585 209H575');dot(568,257);gnd(568,257,2);t(571,189,'+12V','end',10);t(571,213,'−12V','end',10)
# channel power
t(30,455,'SUPPLY',b=1)
def supply(x,y,d1,d2,c1,c2,ics,dt,pos='+12V',neg='−12V'):
    t(x,y+4,pos,z=12);t(x,y+94,neg,z=12)
    w(f'M{x+38} {y}H{x+60}M{x+76} {y}H{x+ics[-1][0]}M{x+38} {y+90}H{x+60}M{x+76} {y+90}H{x+ics[-1][0]}');dio(x+60,y,True);dio(x+60,y+90,False);t(x+68,y-13,d1,'middle');t(x+68,y+112,d2,'middle')
    for cx,a,b in c1:
        dot(x+cx,y);dot(x+cx,y+45);dot(x+cx,y+90);capv(x+cx,y,a);capv(x+cx,y+45,b);w(f'M{x+cx} {y+45}H{x+cx+20}');w(f'M{x+cx+20} {y+45}v2M{x+cx+12} {y+47}h16M{x+cx+15} {y+50}h10M{x+cx+18} {y+53}h4',sw=1.2)
    for ix,n in ics:
        box(x+ix,y-12,70,114);t(x+ix+8,y+4,'8 V+',z=11);t(x+ix+8,y+94,'4 V−',z=11);t(x+ix+35,y+49,n,'middle',b=1)
t(30,494,'+12V');t(30,584,'−12V');w('M68 490H265M68 580H265')
for a,y in(('C1 100n',490),('C2 100n',535)):capv(165,y,a)
for y in(490,535,580):dot(165,y)
w('M165 535H185');gnd(185,535,2);box(265,478,70,114);t(273,494,'8 V+',z=11);t(273,584,'4 V−',z=11);t(300,539,'U1','middle',b=1)
t(380,494,'RV1 and RV2: turning right moves the',z=11);t(380,510,'wipers (2, 5) towards pins 3 and 6.',z=11);t(380,534,'So pan to the right gives less L',z=11);t(380,550,'and more R.',z=11)
# ---- ribbon
for i,c in enumerate(['#D85A30','#D85A30','#888','#888','#1D9E75','#1D9E75']):w(f'M655 {185+24*i}H830',c,2)
t(742,140,'ONE RIBBON','middle',b=1);t(742,156,'6 wires, 5 connectors','middle',11);t(742,345,'channels 2, 3, 4','middle',11);t(742,360,'on the same wires','middle',11);t(742,390,'a reversed plug','middle',11);t(742,405,'does no damage','middle',11)
# ---- main
hdr(830,'J101 BUS',0)
w('M900 305H943V190H985M900 281H925V440H985M900 185H908M900 209H908M900 233H917V257H900');dot(917,257);gnd(917,257,2);t(911,181,'+V',z=10);t(911,205,'−V',z=10)
def side(Y,u,p1,o1,p2,o2,r,c,pg,jn):
    # Y = summer's − input
    op(985,Y+15,f'U101{u} TL072','−',p1,o1);dot(958,Y);w(f'M985 {Y+30}H972V{Y+38}');gnd(972,Y+36,4)
    w(f'M958 {Y}V{Y-95}H970M1004 {Y-95}H1016M1056 {Y-95}H1062V{Y-62}M1008 {Y-95}V{Y-128}H1022M1062 {Y-128}H1085M970 {Y-103}V{Y-87}M1004 {Y-103}V{Y-87}M970 {Y-103}H1004M970 {Y-87}H1004M981 {Y-108}V{Y-98}L990 {Y-103}ZM990 {Y-108}V{Y-98}M990 {Y-92}V{Y-82}L981 {Y-87}ZM981 {Y-92}V{Y-82}');gnd(1085,Y-128,6);dot(1008,Y-95);dot(958,Y-62);dot(1062,Y-62);rh(1016,Y-95,c[2],0);rh(1022,Y-128,c[3]);t(985,Y-113,c[4],'middle',11)
    w(f'M958 {Y}V{Y-62}H985M1025 {Y-62}H1062V{Y+15}M958 {Y-32}H1000M1006 {Y-32}H1062M1000 {Y-41}V{Y-23}M1006 {Y-41}V{Y-23}M1040 {Y+15}H1085');dot(958,Y-32);dot(1062,Y-32);dot(1062,Y+15)
    w(f'M985 {Y-68}h40v12h-40Z');t(1068,Y-58,r[0],z=10);t(1068,Y-28,c[0],z=10)
    w(f'M1085 {Y+6}V{Y+24}M1091 {Y+6}V{Y+24}M1091 {Y+15}H1130V{Y+28}');t(1088,Y+38,c[1],'middle')
    pot(1130,Y+28);gnd(1130,Y+78);t(1138,Y+76,pg);w(f'M1138 {Y+53}H1165M1205 {Y+53}H1245');rh(1165,Y+53,r[1]);dot(1222,Y+53)
    op(1245,Y+68,f'U102{u} TL072','−',p2,o2);w(f'M1245 {Y+83}H1232V{Y+90}');gnd(1232,Y+88,4)
    w(f'M1222 {Y+53}V{Y+10}H1240M1280 {Y+10}H1322V{Y+68}M1300 {Y+68}H1345M1385 {Y+68}H1440');rh(1240,Y+10,r[2]);dot(1322,Y+68);rh(1345,Y+68,r[3])
    jack(1440,Y+56,jn,[(12,'2 tip'),(38,'3 switch'),(64,'1 sleeve')],False);w(f'M1440 {Y+120}H1425');gnd(1425,Y+120,5)
side(190,'A',('2','3'),'1',('2','3'),'1',('R101 100k','R103 100k','R105 100k','R107 1k'),('C101 47p','C103 1µ','R109 10k','R111 680','D103'),'RV101A','J102 OUT L')
side(440,'B',('6','5'),'7',('6','5'),'7',('R102 100k','R104 100k','R106 100k','R108 1k'),('C102 47p','C104 1µ','R110 10k','R112 680','D104'),'RV101B','J103 OUT R')
t(1145,365,'MAIN VOLUME',b=1);t(1145,381,'RV101 dual 100k log')
w('M1130 300V464',sw=1);o[-1]=o[-1].replace('/>',' stroke-dasharray="5 5"/>')
# main power
t(1200,62,'SOFT CLIPPER',b=1);t(1200,78,'D103, D104: BAV99, pins 1 and 2 joined,',z=11);t(1200,93,'against each other. Clean up to about ±4.5 V,',z=11);t(1200,108,'then rounded off.',z=11)
t(1195,674,'+V',z=11,b=1);t(1195,786,'−V',z=11,b=1)
Y=640
box(830,655,95,120);t(830,645,'J104 POWER 2x5',b=1);t(950,645,'(+V and −V, after the diodes, also feed the ribbon)',z=11)
for y,s in((680,'1, 2  +12V'),(725,'3 - 8  GND'),(770-10,'9, 10  −12V')):t(877,y+4,s,'middle',11)
w('M925 680H945M925 725H940M925 760H945');gnd(940,725,4)
t(950,667,'+12V',z=11);t(950,785,'−12V',z=11)
w('M945 680H1025M945 760H985V770H1025')
supply(985,680,'D101 1N4007W','D102 1N4007W',[(160,'C105 10µ','C106 10µ'),(255,'C107 100n','C108 100n')],None,[(360,'U101'),(460,'U102')],0,'','')
svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1575 810" font-family="DejaVu Sans, Arial, sans-serif"><title>Mix: channel board and main board</title><rect width="1575" height="810" fill="#fff"/>{"".join(o)}</svg>'
open('../../hardware/mix-schematic.svg','w').write(svg)
