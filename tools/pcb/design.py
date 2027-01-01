# Netlist and places of the Mix channel board, the same circuit as in the schematic.
# The order of the ribbon is chosen so that a plug the wrong way round does no harm: +12V meets L, -12V meets R, GND meets GND. The diodes are on the main board.
# X = depth behind the panel, Y = height on the panel (from its top edge), in mm. Pots and jacks on the front, everything SMD on the back.
R8='Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder';C12='Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder';C8='Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'
S23='Package_TO_SOT_SMD:SOT-23_Handsoldering';JACK='Mix:Jack_3.5mm_PJ-316M';HDR='Mix:PinHeader_2x03_P2.54mm_BoardEdge';POT='Potentiometer_THT:Potentiometer_Alps_RK097_Dual_Horizontal';G='GND'
VOL,PAN,JL,JR,BUS=22,50,98.5,111.5,80
P={};POS={}                                                                  # POS: x, y, rotation, on the back
def add(r,fp,v,nets,x,y,a=0,back=True):P[r]=(fp,v,nets);POS[r]=(x,y,a,back)
# pots: 1/4 = anticlockwise end, 2/5 = wiper, 3/6 = clockwise end
add('RV1',POT,'100k log dual',{'1':G,'2':'WIPL','3':'VOLL','4':G,'5':'WIPR','6':'VOLR'},5,VOL-2.5,0,False)
# pan: both gangs are used, in opposite directions. To the right the L gang goes to ground and the R gang to its signal
add('RV2',POT,'10k lin dual',{'1':'OUTL','2':'PANL','3':G,'4':G,'5':'PANR','6':'OUTR'},5,PAN-2.5,0,False)
# jacks: 1 sleeve, 2 tip, 3 switch
add('J1',JACK,'IN L',{'1':G,'2':'INL','3':G},0,JL,0,False);add('J2',JACK,'IN R',{'1':G,'2':'INR','3':'INL'},0,JR,0,False)
add('J3',HDR,'BUS',{'1':'+12V','2':'-12V','3':G,'4':G,'5':'BUSR','6':'BUSL'},7.3,BUS,0,False)
add('C1',C8,'100n',{'1':'+12V','2':G},7.3,39.8,180);add('U1','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm','TL072',{'1':'OUTL','2':'OUTL','3':'WIPL','4':'-12V','5':'WIPR','6':'OUTR','7':'OUTR','8':'+12V'},7.3,34.2)
add('C2',C8,'100n',{'1':'-12V','2':G},7.3,28.6,0)
add('R1',R8,'6k8',{'1':'OUTL','2':'PANL'},3.9,43.6,180);add('R2',R8,'6k8',{'1':'OUTR','2':'PANR'},10.6,43.6,0)
add('R3',R8,'39k',{'1':'PANL','2':'BUSL'},3.9,57.6,0);add('R4',R8,'39k',{'1':'PANR','2':'BUSR'},10.6,57.6,180)
# AC coupling, after the mono normal of the jacks
add('C3',C12,'1u',{'1':'INL','2':'VOLL'},4.2,103.4,180);add('C4',C12,'1u',{'1':'INR','2':'VOLR'},4.2,106.8,180)
BX0,BY0,BX1,BY1=.3,16.5,14.3,116.5                                           # the board
NX,NH=7.3,7.0                                                                # notch for the ribbon plug: depth where it ends, half height
# places of the references on the back
REF={'C3':(8.4,103.4),'C4':(8.4,106.8),'C1':(11.3,39.8),'C2':(11.3,28.6),'U1':(7.3,34.2),'R1':(3.9,41.9),'R2':(10.6,41.9),'R3':(3.9,55.9),'R4':(10.6,55.9)}
