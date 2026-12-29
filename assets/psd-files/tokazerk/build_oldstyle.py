"""Zeichnet die Bilder der fest eingebauten Client-Fenster (oldstyle/*.bmp) im TokaZerk-Stil.

Aufruf: python3 assets/psd-files/tokazerk/build_oldstyle.py   (braucht Pillow, resvg-py, freetype-py)
Jedes Bild entsteht als SVG (svg/oldstyle), daraus werden BMP und PSD (Ordner oldstyle daneben) gerendert.
Der Client laedt diese Dateien ohne XML und legt Texte, Icons und Klickflaechen an feste Stellen.
Darum bleiben Groesse, Farbtiefe und Position aller Teile gleich, nur die Bildpunkte aendern sich.
"""
import os,struct
from PIL import Image,ImageFont
from svgkit import *
from build_textures import FIELD,FLINE,PANEL
GOLD=C('E2B862');SILVER=C('CCCDD2');LINE=W+(36,);REG='assets/fonts/TokaFontRegular.ttf'
def size(name):return struct.unpack_from('<ii',open(f'oldstyle/{name}.bmp','rb').read(26),18)
def sheet_(name):return Atlas(name,size(name),'oldstyle')
def save(a,key=None):
    """BMP mit unveraendertem Kopf. key = Durchsichtigkeitsfarbe der 24-Bit-Bilder, dort gibt es keine halben Bildpunkte."""
    q=a.render();im=q.flat();p=f'oldstyle/{a.name}.bmp';d=bytearray(open(p,'rb').read());o,=struct.unpack_from('<I',d,10);n=struct.unpack_from('<H',d,28)[0]//8;w,h=a.size;row=(w*n+3)//4*4
    if n==4:
        # unter ganz durchsichtigen Bildpunkten bleibt die alte Farbe stehen, der Client kann sie lesen
        old=Image.frombytes('RGBA',a.size,bytes(d[o:o+row*h]),'raw','BGRA',row,-1);im.paste(old.convert('RGB').convert('RGBA'),(0,0),im.getchannel('A').point(lambda v:0 if v else 255))
        z=q.flat().getchannel('A');im.putalpha(z);px=im.tobytes('raw','BGRA',row,-1)
    else:
        g=Image.new('RGB',a.size,key or (0,0,0));g.paste(im.convert('RGB'),(0,0),im.getchannel('A').point(lambda v:255 if v>127 else 0));px=g.tobytes('raw','BGR',row,-1)
    d[o:o+row*h]=px;open(p,'wb').write(d);psd(f'{HERE}oldstyle/{a.name}.psd',q)
def text(l,box,t,col,z=11):
    x,y,w,h=box
    while ImageFont.truetype(REG,z).getlength(t)>w-(6 if w>40 else 0):z-=1
    l.text((x+w/2,y+h/2),t,z,col,font=REG)

# Knoepfe: 58x16, links normal, rechts gedrueckt
def button(a,x,y,t,pressed):
    rr(a,'Container',x,y,58,16,4,C('000000'));rr(a,'Outline',x,y,58,16,4,W+(48,),1)
    if pressed:rr(a,'State layer',x,y,58,16,4,W+(30,))
    col=GOLD if pressed else W+(255,);l=a.L('Text')
    P={'^':((13,12),(29,4),(45,12)),'v':((13,4),(29,12),(45,4)),'<':((40,3),(14,8),(40,13)),'>':((18,3),(44,8),(18,13))}.get(t)
    if P:l.path(poly_d([(x+u,y+v) for u,v in P]),col if pressed else SILVER)
    elif t:text(l,(x,y,58,16),t.upper(),col)
def sheet(name,cols):
    a=sheet_(name)
    for n in('Container','Outline','State layer','Text'):a.L(n)
    for c,names in enumerate(cols):
        for r,t in enumerate(names):button(a,c*116,r*16,t,False);button(a,c*116+58,r*16,t,True)
    save(a)

# Fenster: Flaeche, Titelleiste bis Zeile head (0 = keine), Griff links, Kreuz rechts
def window(name,head,cross):
    a=sheet_(name);w,h=a.size;rr(a,'Surface',0,0,w,h,5,PANEL)
    if head:
        with a.L('Titlebar').clip(0,0,w,head):rr(a,'Titlebar',0,0,w,h,5,C('000000',150))
        rect(a.L('Titlebar'),1,head,w-2,1,FLINE)
    rr(a,'Outline',0,0,w,h,5,LINE,1);l=a.L('Grip and cross')
    x,y,s=cross;stroke=lambda ls,c,wd:l.add(f'<path fill="none" {paint(c,"stroke")} stroke-width="{num(wd)}" d="{"".join(poly_d(p,False) for p in ls)}"/>')
    if s<8:
        with l.clip(3,3,5,5):stroke([((2.5,q+3.5),(q+3.5,2.5)) for q in(3,5,7)],W+(150,),1)
        stroke([((x,y),(x+5,y+5)),((x,y+5),(x+5,y))],W+(170,),1)
        return a
    with l.clip(4,4,7,7):stroke([((4,4+q*7),(4+q*7,4)) for q in(.55,1,1.45)],W+(150,),1)
    stroke([((x+1,y+1),(x+s-1,y+s-1)),((x+1,y+s-1),(x+s-1,y+1))],W+(170,),1.25)
    return a
# Geldarten: ein offener Ring, dann vier Muenzpaare. Farben von hell nach dunkel
COINS=(None,('ffffff','edf1f4','bed0de','8a99a3','5f727f','444d53'),('f3f2d6','ebeac8','d2c192','a88a58','79603a','4f4030'),('ffffff','edf1f4','d2d4d8','9da0a3','6e6f73','46464a'),('d0b072','c8a868','b0915a','93754a','6a5331','483a24'))
def coin(l,x,y,k):
    """Muenzen 11x7"""
    with l.group(f'transform="translate({x} {y})"'):
        if not k:
            G=lambda d,c,w:l.add(f'<path fill="none" stroke="#{c}" stroke-width="{w}" d="{d}"/>')
            G('M0 4.5H2.2','87878a',1);G('M1 5.5H3M8.5 5.4V3.6','6a6b6d',1);G('M1.2 6.5H5.2','b4b7ba',1);G('M4 5.5H5.4L6.4 5','a2a4a7',1)
            G('M1.2 3.5L2.6 2.5L5 2.3','77787b',1.2);G('M6 .5H9','6d6e70',1);G('M9.5 1V3','5b5c5e',1);G('M9.5 3V4','8e9093',1)
            G('M5.5 4V1','b9bbbf',1);G('M6.5 3V1','ffffff',1.1);G('M7.5 2.9V1','dcdee2',1);G('M8.5 2V1','bfc1c5',1)
            return
        a,b,c,d,e,f=map(C,COINS[k]);p=lambda q,z:l.path(poly_d(q),z)
        p(((0,4),(1,4.9),(1,7),(4.6,7),(8.6,5.4),(10,4),(11,3),(11,1.9),(10,1.9),(10,.9),(9,0),(5,0),(5,4)),e)      # Rand und Schatten
        p(((9,1),(9.9,1),(9.9,2),(11,2),(11,3),(10,4),(9,4)),d);p(((2,6),(4,5.6),(4,7),(2,7)),d)                    # Licht am rechten und unteren Rand
        p(((1,4),(1,3),(2,2),(3,2),(3,1.2),(5,.9),(6,0),(9,0),(9,1.9),(7,2.2),(5.9,3),(4,4)),b)                     # obere Muenze
        p(((1,3),(2,2),(3,2),(2.2,4),(1,4)),c);p(((5,0),(6,0),(6,1),(5,1)),e);p(((6,0),(8,0),(8,1),(6,1)),d);p(((8,0),(9,0),(9,1),(8,1)),e)
        p(((3.6,3.4),(4.4,1.5),(6.6,.9),(6.9,2),(5.4,3)),a)
        p(((3,4.9),(3,4.1),(5,4),(6,3),(7,2.1),(9,2),(9,3),(8,4),(5,5)),f)                                          # Spalt
        p(((4.8,6),(4.8,5),(6.2,4),(9,4),(8,5),(7,6)),b);p(((8,4),(9,3.2),(9,5),(8,5)),d)                           # Licht auf der unteren Muenze
        p(((3.6,4),(5,4),(5,5),(3.6,5)),C('151515'));p(((7,3),(8,3),(8,4),(7,4)),C('151515'))                       # Loch
def bag(l,x,y,col):
    l.path(oval_d(x+1,y+4,x+10,y+11.5),col);l.path(poly_d([(x+4,y+5),(x+7,y+5),(x+8.5,y+1),(x+2.5,y+1)]),col);l.path(rect_d(x+3,y+3.4,5,.95),C('151515'))

def handles(l,h):
    """Griff, Kreis (h hoch) und Richtungspfeile links in den Quickbar-Bildern."""
    p=lambda d,c,w:l.add(f'<path fill="none" {paint(c,"stroke")} stroke-width="{w}" d="{d}"/>')
    p('M1.3 4.7L4.7 1.3M1.4 7.6L7.6 1.4M4.55 7.75L7.75 4.55',W+(255,),1.05)
    l.path(rr_d(22,2,7,h,2.8)+rr_d(23.25,3.25,4.5,h-2.5,1.5),W+(179,),True)
    p(''.join(f'M3.1 {y+.1}L5.5 {y+2.5}L7.9 {y+.1}' for y in(15,19,23))+''.join(f'M22.1 {y+2.9}L24.5 {y+.5}L26.9 {y+2.9}' for y in(15,19,23)),W+(179,),1.05)
def hbar(name,vertical):
    a=sheet_(name);T=(31,64,98,132,166,200,234,268,302,336,370);handles(a.L('Handles'),7)
    R=lambda l,x,y,w,h,r,c,q=0:rr(a,l,*((y,x,h,w) if vertical else (x,y,w,h)),r,c,q)
    R('Surface',31,0,340,10,3,PANEL);R('Outline',31,0,340,10,3,FLINE,1)
    for t in T[1:-1]:rect(a.L('Lines'),*((1,t,8,1) if vertical else (t,1,1,8)),FLINE)
    for i,t in enumerate(T[:-1]):
        m=t+(T[i+1]-t)//2;text(a.L('Text'),(0,m-7,10,14) if vertical else (t,0,T[i+1]-t+1,10),str(i+1),W+(255,),9)
    save(a)

KEY=(0,255,0)
FIGURE=rect_d(68,55,57,7)+rect_d(44,62,106,148)+rect_d(106,210,44,13)   # hier zeichnet der Client die Figur
def paperdoll():
    # 24 Bit: reines Gruen ist durchsichtig und muss unveraendert bleiben
    a=sheet_('pperdoll');w,h=a.size;E=C('484848')
    for n in('Surface','Outline','Slots','Slot outline','Text','Bags'):a.L(n)
    a.L('Surface').path(rect_d(0,34,w,h-34)+FIGURE,C('151515'),True);a.L('Outline').path(rect_d(0,34,w,h-34)+rect_d(1,35,w-2,h-36),C('343434'),True)
    for y,k in((277,137),(416,30)):rr(a,'Surface',5,y,182,k,4,C('0F0F0F'));rr(a,'Outline',5,y,182,k,4,E,1)
    def slot(x,y,s):rr(a,'Slots',x-1,y-1,s+2,s+2,3,C('0A0A0A'));rr(a,'Slot outline',x-1,y-1,s+2,s+2,3,C('5A5A5A'),1)
    big=((8,38,'BODY'),(156,38,'HEAD'),(8,77,'ARMS'),(156,77,'HANDS'),(8,197,'LEGS'),(156,197,'FEET'),(16,237,'R HAND'),(60,237,'L HAND'),(104,237,'2 HANDED'),(148,237,'RANGED'))
    small=((42,38,'NECK'),(72,38,''),(138,38,'CLOAK'),(8,118,'JEWEL'),(172,118,'WAIST'),(8,145,'L RING'),(172,145,'R RING'),(8,171,'L WRIST'),(172,171,'R WRIST'))
    for x,y,_ in big:slot(x,y,28)
    for x,y,_ in small:slot(x,y,12)
    for i in range(8):slot(14,280+i*17,12)
    f=ImageFont.truetype(REG,8)
    for l,s,dy in((big,28,34),(small,12,18)):
        for x,y,n in l:
            v=f.getlength(n);c=min(max(x+s/2,4+v/2),w-4-v/2)+{'NECK':2,'CLOAK':-3}.get(n,0)
            if n:a.L('Text').text((round(c-v/2),y+dy),n,8,SILVER,font=REG,anchor='lm')
    a.L('Text').text((88,44),'MYTHICAL',8,SILVER,font=REG,anchor='lm')
    for y in(288,314,340,365,390):bag(a.L('Bags'),174,y,SILVER)
    return a

if __name__=='__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
    sheet('buttons',(('Buy','Train','Join','Disband','v','<','Accept','Conc.','Attack','Decline','Looking','Bonuses','Find','Load','Fire','Friends'),
        ('Sell','Appraise','Invite','^','Mini','>','Cancel','Pet','Release','Ok','Journal','Contact','Arm','Aim','Trade','Help')))
    sheet('buttons2',(('Imbue','Transmute','Repair','Spellcraft','Alchemy','Messages','Craft','Salvage','Repair','Sprint','Sit','Follow','Stick','Face','Pray','Release'),
        ('Keeps','Relics','Task','AFK','Anon.','Quit','Keyboard','Command','Options','Bind','Compass','Info','Garden','Store','Attach','Lock')))
    sheet('buttons3',(('Hookpoints','Remove','Access','Withdraw','Deposit','View','Set Price','Next','Previous')+('Empty',)*7,('',)*16))
    # einfache Fenster: Name, Hoehe der Titelleiste, Kreuz (x, y, Groesse)
    for n,head,cross in(('dialog_sm',0,(249,2,5)),('leftbot',0,(121,2,5)),('minipet',20,(116,2,10)),('options',20,(372,2,10)),('interact',20,(288,2,10))):save(window(n,head,cross))
    a=window('garden',20,(363,2,10));g=a.L('Grid');rect(g,7,24,360,359,C('1C1C1C'))
    for i in range(19):rect(g,min(7+i*20,366),24,1,359,C('303030'));rect(g,7,min(24+i*20,382),360,1,C('303030'))
    save(a)
    a=window('consignment',16,(338,2,10));rr(a,'Fields',3,19,344,367,4,FIELD);rr(a,'Field outline',3,19,344,367,4,FLINE,1)
    for i in range(20):rr(a,'Fields',8,24+18*i,16,16,3,C('0A0A0A'));rr(a,'Field outline',8,24+18*i,16,16,3,W+(60,),1)
    for k,x in enumerate((78,120,164,211,256)):coin(a.L('Coins'),x,411,k)
    save(a)
    a=window('trade',15,(377,2,5));X=[4+32*i for i in range(5)]+[223+32*i for i in range(5)]
    for x,y,w,h in[(3,18,178,192),(202,18,178,192)]+[(x-1,223,31,30) for x in X]:rr(a,'Fields',x,y,w,h,4,FIELD);rr(a,'Field outline',x,y,w,h,4,FLINE,1)
    for i,x in enumerate(X):coin(a.L('Coins'),x+8,243,i%5)
    save(a)
    hbar('hbar_horz',False);hbar('hbar_vert',True);a=sheet_('hbar_min');handles(a.L('Handles'),5);save(a)
    doll=paperdoll();save(doll,KEY)
    # Rahmen um die gefuehrten Waffen: der Client kopiert jedes 40x38-Feld ganz ueber das Inventar,
    # darum liegt unter dem Rahmen der passende Ausschnitt aus pperdoll (sonst fehlen Teile der Beschriftung)
    a=sheet_('hldbrite');a.defs+=['<g id="doll">',*(e for _,l in doll.layers for e in l.e),'</g>']
    for n,x in enumerate((10,54,98,142)):
        with a.L('Inventory').clip(n*40,0,40,38):a.L('Inventory').add(f'<use xlink:href="#doll" x="{n*40-x}" y="-231"/>')
        rr(a,'Frame',n*40+3,3,34,34,5,GOLD,2)
    save(a)
    # gewaehlter Beutel, liegt genau ueber dem im Inventar
    a=sheet_('sacks');rect(a.L('Surface'),0,0,*a.size,C('0F0F0F'))
    for i in range(5):bag(a.L('Bags'),2,1+14*i,GOLD)
    save(a)
    # Scrollpfeile: links normal, rechts gedrueckt; die Grundfarbe ist durchsichtig
    a=sheet_('scrlbtns')
    for x,c in((0,SILVER),(8,GOLD)):a.L('Arrows').path(poly_d([(x,14),(x+3.6,3),(x+7,14)])+poly_d([(x,28),(x+3.6,39),(x+7,28)]),c)
    save(a,(0,44,43))
    a=sheet_('rename');rr(a,'Surface',15,0,226,96,5,PANEL);rect(a.L('Titlebar'),16,1,224,20,C('000000',150));rect(a.L('Titlebar'),16,21,224,1,FLINE);rr(a,'Outline',15,0,226,96,5,LINE,1)
    save(a)
    a=sheet_('edit_box');rect(a.L('Surface'),0,0,*a.size,C('080808'));a.L('Outline').path(rr_d(.85,.85,159.3,16.3,3)+rr_d(2,2,157,14,1.8),C('3D3D3D'),True);save(a)
