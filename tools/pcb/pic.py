import subprocess,re,sys
from PIL import Image,ImageChops
from design import *
def pic(K,out,layers=None,PX=26):
    W,H=BX1-BX0,BY1-BY0;res=[]
    def layer(l):
        subprocess.run(['kicad-cli','pcb','export','svg',K,'-o','/tmp/l.svg','--layers',l,'--black-and-white','--page-size-mode','0','--exclude-drawing-sheet'],capture_output=True)
        s=open('/tmp/l.svg').read();s=re.sub(r'<svg([^>]*?)width="[^"]*"([^>]*?)height="[^"]*"([^>]*?)viewBox="[^"]*"',lambda m:f'<svg{m[1]}width="{W*PX}"{m[2]}height="{H*PX}"{m[3]}viewBox="{100+BX0} {50+BY0} {W} {H}"',s,count=1,flags=re.S);open('/tmp/l.svg','w').write(s)
        subprocess.run(['rsvg-convert','-b','white','/tmp/l.svg','-o','/tmp/l.png'],check=True);return ImageChops.invert(Image.open('/tmp/l.png').convert('L'))
    for side,mir in(('F',False),('B',True)):
        cu,ma,si,ed,fa=(layer(l) for l in(f'{side}.Cu',f'{side}.Mask',f'{side}.SilkS','Edge.Cuts',f'{side}.Fab'));o=Image.new('RGB',cu.size,(18,78,52));o.paste((28,108,72),mask=cu);o.paste((214,178,92),mask=ImageChops.multiply(ma,cu));o.paste((245,245,240),mask=si);o.paste((255,60,60),mask=ed)
        if len(sys.argv)>3:o.paste((90,200,255),mask=fa)
        res.append(o.transpose(Image.FLIP_LEFT_RIGHT) if mir else o)
    w,h=res[0].size;o=Image.new('RGB',(2*w+40,h),(238,241,244));o.paste(res[0],(0,0));o.paste(res[1],(w+40,0));o.save(out)
pic(sys.argv[1],sys.argv[2])
