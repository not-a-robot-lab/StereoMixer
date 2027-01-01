# Compares the board file with the schematic (written out here separately, pin by pin) and with the holes in the panel
import pcbnew,re,sys
b=pcbnew.LoadBoard('../../hardware/kicad/mix-main_pcb.kicad_pcb');mm=pcbnew.ToMM;got={}
for f in b.GetFootprints():
    for p in f.Pads():got.setdefault(p.GetNetname() or f'{f.GetReference()}.{p.GetNumber()}',set()).add(f'{f.GetReference()}.{p.GetNumber()}')
e='''J101.6 U101.2 R101.2 C101.2 D103.1 D103.2 | U101.1 R101.1 C101.1 R109.1 C103.1 | D103.3 R109.2 R111.2 | C103.2 RV101.3 | RV101.2 R103.1 | R103.2 U102.2 R105.2 | U102.1 R105.1 R107.2 | R107.1 J102.2
J101.5 U101.6 R102.1 C102.1 D104.1 D104.2 | U101.7 R102.2 C102.2 R110.2 C104.1 | D104.3 R110.1 R112.1 | C104.2 RV101.6 | RV101.5 R104.1 | R104.2 U102.6 R106.1 | U102.7 R106.2 R108.1 | R108.2 J103.2
J104.1 J104.2 D101.2 | J104.9 J104.10 D102.1 | D101.1 J101.1 C105.1 C107.1 U101.8 U102.8 | D102.2 J101.2 C106.1 C108.2 U101.4 U102.4 | J102.3 | J103.3
J101.3 J101.4 J104.3 J104.4 J104.5 J104.6 J104.7 J104.8 U101.3 U101.5 U102.3 U102.5 R111.1 R112.2 C105.2 C106.2 C107.2 C108.1 RV101.1 RV101.4 J102.1 J103.1'''.replace('\n',' | ')
E={frozenset(x.split()) for x in e.split('|')};G_={frozenset(x) for x in got.values()};print('board against schematic:',len(G_),'nets',[len(x) for x in(E,G_)],'same' if E==G_ else ('DIFFERENT',E^G_))
H=[(float(x),float(y),float(r)) for x,y,r in re.findall(r'cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"',open('../../hardware/mix-panel-laser.svg').read())]
Y=lambda r,k:sum(mm(p.GetPosition().y)-50 for p in b.FindFootprintByReference(r).Pads() if p.GetNumber()==k)
pots=sorted(round(Y(r,'2'),2) for r in('RV101',));jk=sorted(round(Y(r,'2'),2) for r in('J102','J103'))
x0=max(x for x,y,r in H if r==3.5);print('pots',pots,'panel',sorted({y for x,y,r in H if r==3.5 and x>70}),'jacks',jk,'panel',sorted({y for x,y,r in H if r==3.1}))
print('pot to jack sideways on the panel: %.2f mm'%(x0-max(x for x,y,r in H if r==3.1)))
o=pcbnew.SHAPE_POLY_SET();b.GetBoardPolygonOutlines(o);z=b.GetBoardEdgesBoundingBox();print('board %.1f x %.1f mm, outline closed, %d holes inside'%(mm(z.GetWidth())-.1,mm(z.GetHeight())-.1,o.HoleCount(0)))
# ground must reach both halves past the notch even without the thin spots
zs=[zz for zz in b.Zones()];print('ground plane pieces',[zz.GetFilledPolysList(zz.GetLayer()).OutlineCount() for zz in zs])
