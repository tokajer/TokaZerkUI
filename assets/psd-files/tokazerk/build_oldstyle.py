"""Zeichnet die Bilder der fest eingebauten Client-Fenster (oldstyle/*.bmp) im TokaZerk-Stil.

Aufruf: python3 assets/psd-files/tokazerk/build_oldstyle.py   (braucht Pillow)
Der Client laedt diese Dateien ohne XML und legt Texte, Icons und Klickflaechen an feste Stellen.
Darum bleiben Groesse, Farbtiefe und Position aller Teile gleich, nur die Bildpunkte aendern sich.
"""
import os,struct
from PIL import Image,ImageDraw,ImageFont
from build_textures import Atlas,rr,rect,stamp,C,W,FIELD,FLINE
GOLD=C('E2B862');SILVER=C('CCCDD2');PANEL=C('151515',212);LINE=W+(36,);KEY=(0,255,0)
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
class Bmp:
    def __init__(s,name):
        s.p=f'oldstyle/{name}.bmp';s.d=bytearray(open(s.p,'rb').read())
        s.o,=struct.unpack_from('<I',s.d,10);s.w,s.h=struct.unpack_from('<ii',s.d,18);s.n=struct.unpack_from('<H',s.d,28)[0]//8
        s.row=(s.w*s.n+3)//4*4;m=('RGBA','BGRA') if s.n==4 else ('RGB','BGR')
        s.m=m;s.im=Image.frombytes(m[0],(s.w,s.h),bytes(s.d[s.o:s.o+s.row*s.h]),'raw',m[1],s.row,-1)
    def save(s):
        px=s.im.tobytes('raw',s.m[1],s.row,-1);s.d[s.o:s.o+s.row*s.h]=px;open(s.p,'wb').write(s.d)
def text(im,box,t,col,z=11):
    x,y,w,h=box
    while (f:=ImageFont.truetype('assets/fonts/TokaFontRegular.ttf',z)).getlength(t)>w-(6 if w>40 else 0):z-=1
    l=Image.new('RGBA',im.size,col[:3]+(0,));ImageDraw.Draw(l).text((x+w/2,y+h/2),t,font=f,fill=col,anchor='mm');im.alpha_composite(l)
def shape(a,x,y,w,h,col,draw):
    # beliebige Form, 8-fach ueberabgetastet; draw(d,k) malt in Pixel*k
    a.L('i');k=8;m=Image.new('L',(w*k,h*k),0);draw(ImageDraw.Draw(m),k);stamp(a,'i',m.resize((w,h),Image.Resampling.BOX),x,y,col)

# Knoepfe: 58x16, links normal, rechts gedrueckt
def button(b,x,y,t,pressed):
    a=Atlas('b',(58,16));rr(a,'c',0,0,58,16,4,C('000000'));rr(a,'o',0,0,58,16,4,W+(48,),1)
    if pressed:rr(a,'s',0,0,58,16,4,W+(30,))
    col=GOLD if pressed else W+(255,)
    P={'^':((13,12),(29,4),(45,12)),'v':((13,4),(29,12),(45,4)),'<':((40,3),(14,8),(40,13)),'>':((18,3),(44,8),(18,13))}.get(t)
    if P:shape(a,0,0,58,16,col if pressed else SILVER,lambda d,k:d.polygon([(u*k,v*k) for u,v in P],fill=255))
    i=a.flat()
    if t and not P:text(i,(0,0,58,16),t.upper(),col)
    b.im.paste(i,(x,y))
def sheet(name,cols):
    b=Bmp(name)
    for c,names in enumerate(cols):
        for r,t in enumerate(names):button(b,c*116,r*16,t,False);button(b,c*116+58,r*16,t,True)
    b.save()

# Fenster: Flaeche, Titelleiste bis Zeile head (0 = keine), Griff links, Kreuz rechts
def window(b,head,cross):
    a=Atlas('w',b.im.size);w,h=b.im.size;rr(a,'s',0,0,w,h,5,PANEL)
    if head:
        t=Atlas('t',(w,h));rr(t,'m',0,0,w,h,5,W+(255,));m=dict(t.layers)['m'].getchannel('A').crop((0,0,w,head))
        a.L('t');stamp(a,'t',m,0,0,C('000000',150));rect(a.L('t'),1,head,w-2,1,FLINE)
    rr(a,'o',0,0,w,h,5,LINE,1)
    x,y,s=cross;g,o=7,4
    if s<8:
        # klein: genaue Bildpunkte statt weicher Linien
        d=a.L('i')
        for i in range(5):d.point([(x+i,y+i),(x+4-i,y+i)],fill=W+(170,))
        for q in(2,4,6):d.point([(3+i,3+q-i) for i in range(5) if 0<=q-i<5],fill=W+(150,))
        return a
    shape(a,o,o,g,g,W+(150,),lambda d,k:[d.line((0,q*g*k,q*g*k,0),fill=255,width=k) for q in(.55,1,1.45)])
    shape(a,x,y,s,s,W+(170,),lambda d,k:[d.line(l,fill=255,width=round(1.2*k)) for l in((k,k,(s-1)*k,(s-1)*k),(k,(s-1)*k,(s-1)*k,k))])
    return a
def coins(b,im,boxes):
    # Muenzen bleiben: nur ihre hellen Bildpunkte uebernehmen
    for x,y,w,h in boxes:
        for j in range(y,y+h):
            for i in range(x,x+w):
                c=b.im.getpixel((i,j))
                if c[3]>240 and max(c[:3])>70:im.putpixel((i,j),c)
def bag(im,x,y,col):
    a=Atlas('g',im.size)
    shape(a,x,y,11,12,col,lambda d,k:(d.ellipse((k,4*k,10*k,11.5*k),fill=255),d.polygon([(4*k,5*k),(7*k,5*k),(8.5*k,k),(2.5*k,k)],fill=255)))
    a.layers[-1]=('b',a.layers[-1][1])
    shape(a,x,y,11,12,C('151515'),lambda d,k:d.rectangle((3*k,3.4*k,8*k,4.3*k),fill=255))
    im.alpha_composite(a.flat())

def hbar(name,vertical):
    b=Bmp(name);px=b.im.load();a=Atlas('h',b.im.size);T=(31,64,98,132,166,200,234,268,302,336,370)
    for y in range(b.h):
        for x in range(b.w):
            if (y if vertical else x)>=31:px[x,y]=(255,255,255,0)
    R=lambda l,x,y,w,h,r,c,q=0:rr(a,l,*((y,x,h,w) if vertical else (x,y,w,h)),r,c,q)
    R('s',31,0,340,10,3,PANEL);R('o',31,0,340,10,3,FLINE,1)
    for t in T[1:-1]:rect(a.L('l'),*((1,t,8,1) if vertical else (t,1,1,8)),FLINE)
    b.im.alpha_composite(a.flat())
    for i,t in enumerate(T[:-1]):
        m=t+(T[i+1]-t)//2;text(b.im,(0,m-7,10,14) if vertical else (t,0,T[i+1]-t+1,10),str(i+1),W+(255,),9)
    b.save()

def paperdoll():
    # 24 Bit: reines Gruen ist durchsichtig und muss unveraendert bleiben
    b=Bmp('pperdoll');w,h=b.im.size;key=b.im.copy();a=Atlas('p',(w,h));E=C('484848')
    rect(a.L('s'),0,0,w,h,C('151515'));a.L('o').rectangle((0,34,w-1,h-1),outline=C('343434'))
    for y,k in((277,137),(418,25)):rr(a,'s',5,y,182,k,4,C('0F0F0F'));rr(a,'o',5,y,182,k,4,E,1)
    def slot(x,y,s):rr(a,'f',x-1,y-1,s+2,s+2,3,C('0A0A0A'));rr(a,'fo',x-1,y-1,s+2,s+2,3,C('5A5A5A'),1)
    big=((8,38,'BODY'),(156,38,'HEAD'),(8,77,'ARMS'),(156,77,'HANDS'),(8,197,'LEGS'),(156,197,'FEET'),(16,237,'R HAND'),(60,237,'L HAND'),(104,237,'2 HANDED'),(148,237,'RANGED'))
    small=((42,38,'NECK'),(72,38,''),(138,38,'CLOAK'),(8,118,'JEWEL'),(172,118,'WAIST'),(8,145,'L RING'),(172,145,'R RING'),(8,171,'L WRIST'),(172,171,'R WRIST'))
    for x,y,_ in big:slot(x,y,28)
    for x,y,_ in small:slot(x,y,12)
    for i in range(8):slot(14,280+i*17,12)
    i=a.flat();f=ImageFont.truetype('assets/fonts/TokaFontRegular.ttf',8);t=ImageDraw.Draw(i)
    for l,s,dy in((big,28,34),(small,12,18)):
        for x,y,n in l:
            v=f.getlength(n);c=min(max(x+s/2,4+v/2),w-4-v/2)+{'NECK':2,'CLOAK':-3}.get(n,0)
            t.text((round(c-v/2),y+dy),n,font=f,fill=SILVER,anchor='lm')
    t.text((88,44),'MYTHICAL',font=f,fill=SILVER,anchor='lm')
    for y in(288,314,340,365,390):bag(i,174,y,SILVER)
    i=i.convert('RGB')
    for y in range(h):
        for x in range(w):
            if y<34 or key.getpixel((x,y))==KEY:i.putpixel((x,y),KEY)
    b.im=i;b.save()

if __name__=='__main__':
    sheet('buttons',(('Buy','Train','Join','Disband','v','<','Accept','Conc.','Attack','Decline','Looking','Bonuses','Find','Load','Fire','Friends'),
        ('Sell','Appraise','Invite','^','Mini','>','Cancel','Pet','Release','Ok','Journal','Contact','Arm','Aim','Trade','Help')))
    sheet('buttons2',(('Imbue','Transmute','Repair','Spellcraft','Alchemy','Messages','Craft','Salvage','Repair','Sprint','Sit','Follow','Stick','Face','Pray','Release'),
        ('Keeps','Relics','Task','AFK','Anon.','Quit','Keyboard','Command','Options','Bind','Compass','Info','Garden','Store','Attach','Lock')))
    sheet('buttons3',(('Hookpoints','Remove','Access','Withdraw','Deposit','View','Set Price','Next','Previous')+('Empty',)*7,('',)*16))
    # einfache Fenster: Name, Hoehe der Titelleiste, Kreuz (x, y, Groesse)
    for n,head,cross in(('dialog_sm',0,(249,2,5)),('leftbot',0,(121,2,5)),('minipet',20,(116,2,10)),('options',20,(372,2,10)),('interact',20,(288,2,10))):
        b=Bmp(n);b.im=window(b,head,cross).flat();b.save()
    b=Bmp('garden');a=window(b,20,(363,2,10));g=a.L('g');rect(g,7,24,360,359,C('1C1C1C'))
    for i in range(19):rect(g,min(7+i*20,366),24,1,359,C('303030'));rect(g,7,min(24+i*20,382),360,1,C('303030'))
    b.im=a.flat();b.save()
    b=Bmp('consignment');a=window(b,16,(338,2,10));rr(a,'f',3,19,344,367,4,FIELD);rr(a,'fo',3,19,344,367,4,FLINE,1)
    for i in range(20):rr(a,'f',8,24+18*i,16,16,3,C('0A0A0A'));rr(a,'fo',8,24+18*i,16,16,3,W+(60,),1)
    i=a.flat();coins(b,i,[(x,411,11,7) for x in(78,120,164,211,256)]);b.im=i;b.save()
    b=Bmp('trade');a=window(b,15,(377,2,5));X=[4+32*i for i in range(5)]+[223+32*i for i in range(5)]
    for x,y,w,h in[(3,18,178,192),(202,18,178,192)]+[(x-1,223,31,30) for x in X]:rr(a,'f',x,y,w,h,4,FIELD);rr(a,'fo',x,y,w,h,4,FLINE,1)
    i=a.flat();coins(b,i,[(x+8,243,12,7) for x in X]);b.im=i;b.save()
    hbar('hbar_horz',False);hbar('hbar_vert',True);paperdoll()
    # Rahmen um die gefuehrten Waffen: der Client kopiert jedes 40x38-Feld ganz ueber das Inventar,
    # darum liegt unter dem Rahmen der passende Ausschnitt aus pperdoll (sonst fehlen Teile der Beschriftung)
    b=Bmp('hldbrite');a=Atlas('l',b.im.size);p=Bmp('pperdoll').im
    for n,x in enumerate((10,54,98,142)):
        b.im.paste(p.crop((x,231,x+40,269)).convert('RGBA'),(n*40,0));rr(a,'o',n*40+3,3,34,34,5,GOLD,2)
    b.im.alpha_composite(a.flat());b.save()
    # gewaehlter Beutel, liegt genau ueber dem im Inventar
    b=Bmp('sacks');b.im=Image.new('RGBA',b.im.size,C('0F0F0F'))
    for i in range(5):bag(b.im,2,1+14*i,GOLD)
    b.save()
    # Scrollpfeile: links normal, rechts gedrueckt, Grundfarbe bleibt
    b=Bmp('scrlbtns');px=b.im.load()
    for y in range(b.h):
        for x in range(b.w):
            px[x,y]=(GOLD if x>7 else SILVER)[:3] if max(px[x,y])>100 else (0,44,43)
    b.save()
    b=Bmp('rename');a=Atlas('r',b.im.size)
    rr(a,'s',15,0,226,96,5,PANEL);rect(a.L('t'),16,1,224,20,C('000000',150));rect(a.L('t'),16,21,224,1,FLINE);rr(a,'o',15,0,226,96,5,LINE,1)
    b.im=a.flat();b.save()
