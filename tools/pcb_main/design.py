# Netlist and places of the Mix main board, the same circuit as in the schematic.
# X = depth behind the panel, Y = height on the panel (from its top edge), in mm. Pot and jacks on the front, the SMD on the back (only D103 and D104 are on the front).
R8='Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder';C8='Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder';C12='Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder'
S23='Package_TO_SOT_SMD:SOT-23_Handsoldering';SO8='Package_SO:SOIC-8_3.9x4.9mm_P1.27mm';SOD='Diode_SMD:D_SOD-123';JACK='Mix:Jack_3.5mm_PJ-316M';HDR='Mix:PinHeader_2x03_P2.54mm_BoardEdge';PWR='Mix:PinHeader_2x05_P2.54mm_BoardEdge';POT='Potentiometer_THT:Potentiometer_Alps_RK097_Dual_Horizontal';G='GND'
VOL,JL,JR,BUS,POW=36,98.5,111.5,80,57
P={};POS={}                                                                  # POS: x, y, rotation, on the back
def add(r,fp,v,nets,x,y,a=0,back=True):P[r]=(fp,v,nets);POS[r]=(x,y,a,back)
# pot: 1/4 = anticlockwise end, 2/5 = wiper, 3/6 = clockwise end. Jacks: 1 sleeve, 2 tip, 3 switch
add('RV101',POT,'100k log dual',{'1':G,'2':'WIPL','3':'TOPL','4':G,'5':'WIPR','6':'TOPR'},5,VOL-2.5,0,False)
add('J102',JACK,'OUT L',{'1':G,'2':'JOUTL'},0,JL,0,False);add('J103',JACK,'OUT R',{'1':G,'2':'JOUTR'},0,JR,0,False)
add('J101',HDR,'BUS',{'1':'V+','2':'V-','3':G,'4':G,'5':'BUSR','6':'BUSL'},7.3,BUS,0,False)
add('J104',PWR,'POWER',{'1':'+12IN','2':'+12IN','9':'-12IN','10':'-12IN',**{str(i):G for i in range(3,9)}},7.3,POW,0,False)
XA,XB=2.55,12.0;Y1=[89.2,92.05,94.9];Y2=[19.6,24.0,28.4];Y3=[102.0,105.0,108.0]
# output stage, next to the volume pot
add('U102',SO8,'TL072',{'1':'OUTL','2':'INL','3':G,'4':'V-','5':G,'6':'INR','7':'OUTR','8':'V+'},7.25,23.5,270)
add('R105',R8,'100k',{'1':'OUTL','2':'INL'},XA,Y2[1],180);add('R103',R8,'100k',{'1':'WIPL','2':'INL'},XA,Y2[0],0);add('C107',C8,'100n',{'1':'V+','2':G},XA,Y2[2],180)
add('R106',R8,'100k',{'1':'INR','2':'OUTR'},XB,Y2[0],180);add('R104',R8,'100k',{'1':'WIPR','2':'INR'},XB,Y2[1],0);add('C108',C8,'100n',{'1':G,'2':'V-'},XB,Y2[2],0)
add('C103',C12,'1u',{'1':'SUML','2':'TOPL'},3.9,43.2,0);add('C104',C12,'1u',{'1':'SUMR','2':'TOPR'},10.6,43.2,0)
# supply: diodes 1 = cathode, 2 = anode
add('D101',SOD,'1N4007W',{'1':'V+','2':'+12IN'},3.7,69.75,180);add('D102',SOD,'1N4007W',{'1':'-12IN','2':'V-'},10.9,69.75,180)
# summing stage with soft clipper
add('U101',SO8,'TL072',{'1':'SUML','2':'BUSL','3':G,'4':'V-','5':G,'6':'BUSR','7':'SUMR','8':'V+'},7.25,92.05,270)
add('R101',R8,'100k',{'1':'SUML','2':'BUSL'},XA,Y1[1],0);add('C101',C8,'47p',{'1':'SUML','2':'BUSL'},XA,Y1[0],0);add('R109',R8,'10k',{'1':'SUML','2':'TAPL'},XA,Y1[2],180)
add('R102',R8,'100k',{'1':'BUSR','2':'SUMR'},XB,Y1[2],180);add('C102',C8,'47p',{'1':'BUSR','2':'SUMR'},XB,Y1[0],180);add('R110',R8,'10k',{'1':'TAPR','2':'SUMR'},XB,Y1[1],180)
add('D103',S23,'BAV99',{'1':'BUSL','2':'BUSL','3':'TAPL'},3.9,90.3,180,False);add('D104',S23,'BAV99',{'1':'BUSR','2':'BUSR','3':'TAPR'},10.7,90.3,180,False)
# between the jacks
add('R111',R8,'680',{'1':G,'2':'TAPL'},3.9,Y3[0],180);add('C105',C12,'10u',{'1':'V+','2':G},3.9,Y3[2],0);add('R107',R8,'1k',{'1':'JOUTL','2':'OUTL'},3.9,Y3[1],180)
add('R112',R8,'680',{'1':'TAPR','2':G},10.6,Y3[0],180);add('C106',C12,'10u',{'1':'V-','2':G},10.6,Y3[1],180);add('R108',R8,'1k',{'1':'OUTR','2':'JOUTR'},10.6,Y3[2],180)
BX0,BY0,BX1,BY1=.3,16.5,14.3,116.5                                           # the board
NX=7.3;NT=[(POW,9.5),(BUS,7.0)]                                              # notches: depth where they end; middle and half height
REF={'U101':(7.25,92.05),'U102':(7.25,23.5),'C103':(3.9,45.2),'C104':(10.6,45.2),'D101':(3.7,71.4),'D102':(10.9,71.4)}
