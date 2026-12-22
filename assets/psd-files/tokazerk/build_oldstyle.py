"""Zeichnet die Bilder der fest eingebauten Client-Dialoge (oldstyle/*.bmp) im TokaZerk-Stil.

Aufruf: python3 assets/psd-files/tokazerk/build_oldstyle.py   (braucht Pillow)
Der Client laedt diese Dateien ohne XML, z.B. fuer "Rename Window" und den Money Selector.
Groesse, Farbtiefe und Position der Teile bleiben gleich, nur die Bildpunkte aendern sich.
"""
import os,struct
from PIL import Image,ImageDraw,ImageFont
from build_textures import Atlas,rr,rect,C,W
GOLD=C('E2B862')
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
class Bmp:
    def __init__(s,name):
        s.p=f'oldstyle/{name}.bmp';s.d=bytearray(open(s.p,'rb').read())
        s.o,=struct.unpack_from('<I',s.d,10);s.w,s.h=struct.unpack_from('<ii',s.d,18);s.n=struct.unpack_from('<H',s.d,28)[0]//8
        s.row=(s.w*s.n+3)//4*4;m=('RGBA','BGRA') if s.n==4 else ('RGB','BGR')
        s.m=m;s.im=Image.frombytes(m[0],(s.w,s.h),bytes(s.d[s.o:s.o+s.row*s.h]),'raw',m[1],s.row,-1)
    def save(s):
        px=s.im.tobytes('raw',s.m[1],s.row,-1);s.d[s.o:s.o+s.row*s.h]=px;open(s.p,'wb').write(s.d)
def text(im,box,t,col):
    x,y,w,h=box;z=11
    while (f:=ImageFont.truetype('assets/fonts/TokaFontRegular.ttf',z)).getlength(t)>w-6:z-=1
    l=Image.new('RGBA',im.size,col[:3]+(0,));ImageDraw.Draw(l).text((x+w/2,y+h/2),t,font=f,fill=col,anchor='mm');im.alpha_composite(l)
def button(b,x,y,t,pressed):
    a=Atlas('b',(58,16));rr(a,'c',0,0,58,16,4,C('000000'));rr(a,'o',0,0,58,16,4,W+(48,),1)
    if pressed:rr(a,'s',0,0,58,16,4,W+(30,))
    i=a.flat()
    if t:text(i,(0,0,58,16),t.upper(),GOLD if pressed else W+(255,))
    b.im.paste(i,(x,y))
def pair(b,col,row,t):button(b,col*116,row*16,t,False);button(b,col*116+58,row*16,t,True)
def recolor(b,box):
    # Pfeile: Form bleibt, Gelb wird Gold, der blaugruene Grund wird schwarz
    c=b.im.crop(box);px=c.load()
    for y in range(c.height):
        for x in range(c.width):
            r,g,bl,al=px[x,y]
            if r>bl+40:px[x,y]=tuple(v*max(r,g)//255 for v in GOLD[:3])+(al,)
            elif max(r,g,bl)<60:px[x,y]=(0,0,0,al)
    b.im.paste(c,box[:2])
if __name__=='__main__':
    b=Bmp('buttons')
    for c,r,t in((0,0,'Buy'),(1,0,'Sell'),(0,6,'Accept'),(1,6,'Cancel'),(0,9,'Decline'),(1,9,'Ok'),(0,15,'Friends')):pair(b,c,r,t)
    for box in((116,48,232,64),(0,64,116,80),(0,80,232,96)):recolor(b,box)
    b.save()
    b=Bmp('buttons2')
    for r,t in((11,'Info'),(12,'Garden'),(13,'Store')):pair(b,1,r,t)
    b.save()
    b=Bmp('buttons3')
    for r,t in enumerate(('Hookpoints','Remove','Access','Withdraw','Deposit','View','Set Price','Next','Previous')):pair(b,0,r,t);pair(b,1,r,'')
    b.save()
    b=Bmp('rename');a=Atlas('r',b.im.size)
    rr(a,'s',15,0,226,96,5,C('151515',212));rect(a.L('t'),16,1,224,20,C('000000',150));rect(a.L('t'),16,21,224,1,W+(48,));rr(a,'o',15,0,226,96,5,W+(36,),1)
    b.im=a.flat();b.save()
    b=Bmp('edit_box');px=b.im.load()
    for y in range(b.h):
        for x in range(b.w):
            r,g,bl=px[x,y]
            if bl>r+2:px[x,y]=(round(max(r,g,bl)*.75),)*3
    b.save()
