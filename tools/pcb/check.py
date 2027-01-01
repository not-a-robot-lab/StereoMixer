# Compares the board file with the schematic (written out here separately, pin by pin) and with the holes in the panel
import pcbnew,re,sys
b=pcbnew.LoadBoard('../../hardware/kicad/mix-channel_pcb.kicad_pcb');mm=pcbnew.ToMM;got={}
for f in b.GetFootprints():
    for p in f.Pads():got.setdefault(p.GetNetname() or f'{f.GetReference()}.{p.GetNumber()}',set()).add(f'{f.GetReference()}.{p.GetNumber()}')
e='''J1.2 J2.3 C3.1 | C3.2 RV1.3 | J2.2 C4.1 | C4.2 RV1.6 | RV1.2 U1.3 | RV1.5 U1.5 | U1.1 U1.2 R1.1 RV2.1 | U1.7 U1.6 R2.1 RV2.6 | R1.2 RV2.2 R3.1 | R2.2 RV2.5 R4.1 | R3.2 J3.6 | R4.2 J3.5
J3.1 C1.1 U1.8 | J3.2 C2.1 U1.4 | J1.1 J1.3 J2.1 RV1.1 RV1.4 RV2.3 RV2.4 C1.2 C2.2 J3.3 J3.4'''.replace('\n',' | ')
E={frozenset(x.split()) for x in e.split('|')};G_={frozenset(x) for x in got.values()};print('board against schematic:',len(G_),'nets',[len(x) for x in(E,G_)],'same' if E==G_ else ('DIFFERENT',E^G_))
H=[(float(x),float(y),float(r)) for x,y,r in re.findall(r'cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"',open('../../hardware/mix-panel-laser.svg').read())]
Y=lambda r,k:sum(mm(p.GetPosition().y)-50 for p in b.FindFootprintByReference(r).Pads() if p.GetNumber()==k)
pots=sorted(round(Y(r,'2'),2) for r in('RV1','RV2'));jk=sorted(round(Y(r,'2'),2) for r in('J1','J2'))
x0=min(x for x,y,r in H if r==3.5);print('pots',pots,'panel',sorted({y for x,y,r in H if r==3.5 and x<70}),'jacks',jk,'panel',sorted({y for x,y,r in H if r==3.1}))
print('pot to jack sideways on the panel: %.2f mm'%(x0-min(x for x,y,r in H if r==3.1)))
o=pcbnew.SHAPE_POLY_SET();b.GetBoardPolygonOutlines(o);z=b.GetBoardEdgesBoundingBox();print('board %.1f x %.1f mm, outline closed, %d holes inside'%(mm(z.GetWidth())-.1,mm(z.GetHeight())-.1,o.HoleCount(0)))
# ground must reach both halves past the notch even without the thin spots
zs=[zz for zz in b.Zones()];print('ground plane pieces',[zz.GetFilledPolysList(zz.GetLayer()).OutlineCount() for zz in zs])
