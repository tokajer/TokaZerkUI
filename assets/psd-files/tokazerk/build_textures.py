"""Baut alle tokazerk_*-Texturen (TGA) und ihre Ebenen-Quellen (PSD) neu.

Aufruf: python3 assets/psd-files/tokazerk/build_textures.py   (braucht Pillow)
ACHTUNG: ueberschreibt von Hand geaenderte PSD- und TGA-Dateien gleichen Namens.
cells.json enthaelt danach Position und Groesse jeder Zelle fuer die XML-Koordinaten.
"""
import math,struct,json
from PIL import Image,ImageChops,ImageDraw,ImageFilter,ImageFont
def C(h,a=255):h=h.lstrip('#');return tuple(int(h[i:i+2],16) for i in(0,2,4))+(a,)
TEAL=C('38A59D');BLACK=C('0A0A0A')
class Atlas:
    def __init__(s,name,size):s.name=name;s.size=size;s.layers=[];s.map={};s.cells=[]
    def L(s,n):
        for k,i in s.layers:
            if k==n:return ImageDraw.Draw(i)
        i=Image.new('RGBA',s.size,(0,0,0,0));s.layers.append((n,i));return ImageDraw.Draw(i)
    def cell(s,n,x,y,w,h):
        assert x+w<=s.size[0] and y+h<=s.size[1],n
        for m,(a,b,c,d) in s.map.items():assert x>=a+c or a>=x+w or y>=b+d or b>=y+h,(n,m)
        s.map[n]=[x,y,w,h]
    def flat(s):
        o=Image.new('RGBA',s.size,(0,0,0,0))
        for _,i in s.layers:o=Image.alpha_composite(o,i)
        return o
def rect(d,x,y,w,h,c):d.rectangle((x,y,x+w-1,y+h-1),fill=c)
def border(d,x,y,w,h,c):d.rectangle((x,y,x+w-1,y+h-1),outline=c)
def tga(p,im):
    px=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes('raw','BGRA')
    open(p,'wb').write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,*im.size,32,8)+px+bytes(8)+b'TRUEVISION-XFILE.\0')
def packbits(row):
    o=bytearray();i=0;n=len(row)
    while i<n:
        j=i+1
        while j<n and j-i<128 and row[j]==row[i]:j+=1
        if j-i>1:o+=bytes((257-(j-i),row[i]));i=j;continue
        while j<n and j-i<128 and (j+1>=n or row[j]!=row[j+1]):j+=1
        o+=bytes((j-i-1,))+row[i:j];i=j
    return bytes(o)
def rle(ch):
    w,h=ch.size;b=ch.tobytes();return [packbits(b[y*w:y*w+w]) for y in range(h)]
def psd_rle(rows):return struct.pack(f'>{len(rows)}H',*map(len,rows))+b''.join(rows)
def psd(p,a,pack=False):
    # unterste Ebene zuerst; zusätzlich ausgeblendete Hilfsebene mit den Zellgrenzen
    guide=Image.new('RGBA',a.size,(0,0,0,0));g=ImageDraw.Draw(guide)
    for x,y,w,h in a.map.values():border(g,x,y,w,h,(255,0,255,255))
    rec=b'';dat=b''
    ls=[(n,i,False) for n,i in a.layers]+[('GUIDE cells (hidden, do not export)',guide,True)]
    for n,i,hid in ls:
        bb=i.getbbox();c=i.crop(bb);l,t,r,b=bb;ch=c.split()
        data=[b'\0\1'+psd_rle(rle(ch[k])) if pack else b'\0\0'+ch[k].tobytes() for k in(3,0,1,2)]
        rec+=struct.pack('>4iH',t,l,b,r,4)
        for cid,d in zip((-1,0,1,2),data):rec+=struct.pack('>hI',cid,len(d))
        nm=n.encode('ascii');ps=bytes([len(nm)])+nm;ps+=bytes(-len(ps)%4)
        ex=struct.pack('>II',0,0)+ps
        rec+=b'8BIMnorm'+bytes([255,0,2 if hid else 0,0])+struct.pack('>I',len(ex))+ex
        dat+=b''.join(data)
    li=struct.pack('>h',-len(ls))+rec+dat;li+=bytes(len(li)%2)
    lm=struct.pack('>I',len(li))+li+struct.pack('>I',0)
    f=a.flat();w,h=a.size
    open(p,'wb').write(b'8BPS'+struct.pack('>H6xHIIHH',1,4,h,w,8,3)+struct.pack('>II',0,0)+struct.pack('>I',len(lm))+lm+(b'\0\1'+psd_rle([q for c in f.split() for q in rle(c)]) if pack else b'\0\0'+b''.join(c.tobytes() for c in f.split())))


W=(255,255,255)
def rr(a,layer,x,y,w,h,r,c,width=0):
    # weich gerundetes Rechteck, 8-fach überabgetastet; width>0 = nur Umriss
    a.L(layer);k=8;m=Image.new('L',(w*k,h*k),0);d=ImageDraw.Draw(m)
    d.rounded_rectangle((0,0,w*k-1,h*k-1),r*k,fill=255)
    if width:d.rounded_rectangle((width*k,width*k,(w-width)*k-1,(h-width)*k-1),max(0,r-width)*k,fill=0)
    stamp(a,layer,m.resize((w,h),Image.Resampling.BOX),x,y,c)
def stamp(a,layer,m,x,y,c):
    al=c[3] if len(c)>3 else 255;i=Image.new('RGBA',m.size,tuple(c[:3])+(0,));i.putalpha(m.point(lambda v:round(v*al/255)))
    dict(a.layers)[layer].alpha_composite(i,(x,y))
def poly(a,layer,x,y,s,pts,c,wd):
    a.L(layer);k=8;m=Image.new('L',(s*k,s*k),0);d=ImageDraw.Draw(m);p=[(u*s*k,v*s*k) for u,v in pts]
    d.line(p,fill=255,width=round(wd*k),joint='curve')
    for u,v in p:q=wd*k/2;d.ellipse((u-q,v-q,u+q,v+q),fill=255)
    stamp(a,layer,m.resize((s,s),Image.Resampling.BOX),x,y,c)

def part(a,layer,x,y,w,h,r,c,ox,cw,ch,width=0):
    # Ausschnitt (ab ox, cw x ch) eines gerundeten Rechtecks w x h, fuer Felder aus mehreren Teilen
    t=Atlas('t',(w,h));rr(t,'m',0,0,w,h,r,W+(255,),width);a.L(layer)
    stamp(a,layer,dict(t.layers)['m'].getchannel('A').crop((ox,0,ox+cw,ch)),x,y,c)
F=Atlas('tokazerk_frames',(256,128))
for n in('Surface','Hairline','Accent'):F.L(n)
def frame(n,x,y,w,h,r,fill,line):
    F.cell(n,x,y,w,h)
    if fill:rr(F,'Surface',x,y,w,h,r,fill)
    if line:rr(F,'Hairline',x,y,w,h,r,line,1)
PANEL=C('151515',191)  # Fensterhintergrund, 75 %
frame('window',0,0,62,62,5,PANEL,W+(36,))
frame('panel',64,0,62,62,4,C('000000',150),None)
frame('panel_raised',128,0,62,62,4,C('1C1C1C',235),None)
frame('tooltip',192,0,62,62,4,C('0C0C0C',245),W+(44,))
frame('outline',0,64,62,62,4,None,W+(140,))
frame('selection',64,64,62,20,4,W+(20,),None)
F.cell('row_selected',128,64,62,20);rect(F.L('Surface'),128,64,62,20,W+(30,))  # markierte Listenzeile
F.cell('divider',64,86,62,1);rect(F.L('Hairline'),64,86,62,1,W+(36,))
F.cell('divider3',128,86,62,3);rect(F.L('Hairline'),128,87,62,1,W+(48,))
# Basar-Fenster: Eingabefeld und Titelleiste (nur oben gerundet, Linie unten)
FIELD=C('0A0A0A',64);FLINE=W+(48,)
NUMBER=C('0A0A0A',213)  # Feld hinter Zahlen auf Balken (Gruppenkacheln), bleibt dunkel
frame('field',192,64,62,62,4,FIELD,FLINE)
F.cell('titlebar',128,92,62,26);part(F,'Surface',128,92,62,36,5,C('000000',150),0,62,26);rect(F.L('Hairline'),128,117,62,1,W+(48,))
F.cell('tab_active',64,90,62,18);rect(F.L('Accent'),64,106,62,2,TEAL)

B=Atlas('tokazerk_buttons',(512,256))
for n in('Container','State layer','Outline','Accent','Icons'):B.L(n)
ST=('normal','hover','pressed','disabled')
OV={'hover':W+(30,),'pressed':W+(58,)}
def btn(n,x,y,w,h,st,r=4):
    B.cell(n+'_'+st,x,y,w,h);rr(B,'Container',x,y,w,h,r,C('000000') if st!='disabled' else C('101010'))
    rr(B,'Outline',x,y,w,h,r,W+(22 if st=='disabled' else 48,),1)
    if st in OV:rr(B,'State layer',x,y,w,h,r,OV[st])
for r,w in enumerate((62,82,117)):
    for c,st in enumerate(ST):btn(f'button{w}x18',c*(w+2),r*20,w,18,st)
for c,st in enumerate(ST):btn('button58x18',256+c*60,0,58,18,st)  # drei nebeneinander im Charakterfenster (192 breit)
for i,sz in enumerate((12,14,16)):
    y=62+i*18
    for c,(k,st) in enumerate((('off','normal'),('off','hover'),('on','normal'),('on','hover'))):
        x=c*20;B.cell(f'check{sz}_{k}_{st}',x,y,sz,sz)
        o=2 if sz==16 else 1
        if k=='off':rr(B,'Outline',x+o,y+o,sz-2*o,sz-2*o,2,W+((150,) if st=='normal' else (230,)),1)
        else:
            rr(B,'Accent',x+o,y+o,sz-2*o,sz-2*o,2,C('CCCDD2' if st=='normal' else 'DFDFE4'))
            poly(B,'Icons',x,y,sz,((.27,.52),(.43,.68),(.74,.33)),C('121212'),1.6)
IC={'close':(((.3,.3),(.7,.7)),((.7,.3),(.3,.7))),'minimize':(((.28,.5),(.72,.5)),),'up':(((.28,.6),(.5,.38),(.72,.6)),),'down':(((.28,.4),(.5,.62),(.72,.4)),),'left':(((.6,.28),(.38,.5),(.6,.72)),),'right':(((.4,.28),(.62,.5),(.4,.72)),)}
for r,(sz,ks) in enumerate(((16,list(IC)),(11,list(IC)),(14,['close']),(9,['left','right']))):
    for i,k in enumerate(ks):
        for c,st in enumerate(ST):
            x=100+(i*4+c)*17;y=62+r*18;B.cell(f'{k}{sz}_{st}',x,y,sz,sz)
            if st in OV and sz>9:rr(B,'State layer',x,y,sz,sz,sz/2,OV[st])
            for p in IC[k]:poly(B,'Icons',x,y,sz,p,W+({'normal':190,'hover':255,'pressed':255,'disabled':80}[st],),1.5 if sz>12 else 1.25)

# Auswahlfeld 170x24 aus zwei Buttons: Beschriftung (146) und Pfeil (24); dazu Menuezeile und Button 62x24
for c,st in enumerate(ST[:3]):
    for n,x,y,ox,cw in(('combo_label',c*148,140,0,146),('combo_arrow',c*26,166,146,24)):
        B.cell(f'{n}_{st}',x,y,cw,24);part(B,'Container',x,y,170,24,4,FIELD,ox,cw,24);part(B,'Outline',x,y,170,24,4,FLINE,ox,cw,24,1)
        if st in OV:part(B,'State layer',x,y,170,24,4,OV[st],ox,cw,24)
    for p in IC['down']:poly(B,'Icons',c*26+3,170,16,p,W+(190 if st=='normal' else 255,),1.5)
for c,st in enumerate(('normal','hover')):
    x=110+c*156;B.cell(f'menu_row_{st}',x,166,154,18);rect(B.L('Container'),x,166,154,18,C('0C0C0C',245))
    if c:rect(B.L('State layer'),x,166,154,18,W+(30,))
for c,st in enumerate(ST):btn('button62x24',c*64,192,62,24,st)
for c,st in enumerate(ST):btn('button76x24',c*78,218,76,24,st)

# Silberne aktive Checkbox (Farben des Ladebalkens) fuer das Basar-Fenster
for c,(st,col) in enumerate((('normal','CCCDD2'),('hover','DFDFE4'))):
    x=260+c*20;B.cell(f'check16_silver_{st}',x,192,16,16);rr(B,'Accent',x+2,194,12,12,2,C(col));poly(B,'Icons',x,192,16,((.27,.52),(.43,.68),(.74,.33)),C('121212'),1.6)

# Kontextmenues und Chat: Hover-Zeile, Pfeil, Haken (Silber), Symbole fuer Kanal und Emotes
B.cell('menu_hover',312,218,62,16);rr(B,'State layer',312,218,62,16,3,W+(34,))
B.cell('menu_normal',312,236,62,16)  # bewusst leer: durchsichtiges Normal-Bild der Menuezeile
B.cell('menu_arrow',424,218,8,16);poly(B,'Icons',420,218,16,IC['right'][0],W+(190,),1.5)
B.cell('menu_check',434,218,10,14);poly(B,'Icons',434,220,10,((.12,.5),(.4,.78),(.88,.22)),C('CCCDD2'),1.6)
def icon(n,x,w,line,draw):
    # Feld und Symbol in einem Bild (die Position verschiebt nur das Bild); in der Luecke (line = x, Breite) scheint die Hover-Linie des Knopfes durch
    B.cell(n,x,218,w,21);rr(B,'Container',x,218,w,21,4,PANEL);rr(B,'Outline',x,218,w,21,4,FLINE,1)
    dict(B.layers)['Container'].paste((0,0,0,0),(x+line[0],236,x+line[0]+line[1],238))
    k=8;m=Image.new('L',(20*k,20*k),0);draw(ImageDraw.Draw(m),k);stamp(B,'Icons',m.resize((20,20),Image.Resampling.BOX),x,218,C('CCCDD2'))
def _bubble(d,k):
    d.polygon([(6*k,13*k),(6*k,17.5*k),(11*k,13*k)],fill=255);d.rounded_rectangle((3*k,4*k,17*k,14*k),3*k,fill=255)
    for i in(7,10,13):d.ellipse(((i-1)*k,8*k,(i+1)*k,10*k),fill=0)
def _smile(d,k):
    d.ellipse((3*k,3*k,17*k,17*k),fill=255);d.ellipse((4.4*k,4.4*k,15.6*k,15.6*k),fill=0)
    for i in(7.6,12.4):d.ellipse(((i-1)*k,7.2*k,(i+1)*k,9.2*k),fill=255)
    d.arc((6.6*k,7*k,13.4*k,13.8*k),20,160,fill=255,width=round(1.4*k))
icon('chat_channel',380,21,(6,9),_bubble);icon('chat_emote',402,20,(5,10),_smile)
# Knopf dahinter: der Client setzt ihn 3 px unter die Oberkante der Eingabezeile, deshalb nur 18 px hoch und bis auf die Linie leer
for r,(st,c) in enumerate((('normal',PANEL),('hover',C('CCCDD2')),('pressed',C('E2B862')))):
    y=140+r*20;B.cell('chat_button_'+st,448,y,62,18);rect(B.L('Accent'),453,y+15,52,2,c)
# Reiter ueber dem Chat: Farbe und Rahmen wie der Chat-Hintergrund (Fenster), aktiv tuerkis
for r,st in enumerate(('normal','hover','active')):
    y=201+r*18;B.cell('chat_tab_'+st,448,y,62,17);rr(B,'Container',448,y,62,17,4,PANEL);rr(B,'Outline',448,y,62,17,4,W+(140 if st=='hover' else 36,),1)
    if st=='active':
        # deckend und tuerkis getoent, damit er sich auch vor grauem Boden abhebt
        rr(B,'Container',448,y,62,17,4,C('151515'));rr(B,'State layer',448,y,62,17,4,TEAL[:3]+(90,));rr(B,'Outline',448,y,62,17,4,TEAL,1)

HS=(9,11,13,17,19,21,23)
def ys():
    y=0
    for h in HS:yield h,y,min(4,h//3);y+=h+1
R=Atlas('tokazerk_bars',(256,256))
for n in('Track','Fill'):R.L(n)
for h,y,r in ys():
    R.cell(f'back{h}',0,y,62,h);rr(R,'Track',0,y,62,h,r,C('000000',213))
    for c,(n,k) in enumerate((('pet','93541C'),('experience','38A59D'),('target_blue','1F4169'))):
        R.cell(f'{n}{h}',64+c*64,y,62,h);rr(R,'Fill',64+c*64,y,62,h,r,C(k))
# XP-Balken: 13 px hoch durchgehend, darunter 7 px hohe Segmente (13 px breit + 2 px Luecke)
XP=(('level',C('1F4169'),C('1F4169')),('realm',C('9F5627',180),C('9F5627',180)),('champion',C('1C7507'),C('297F08',180)))
XP_TRACK=C('000000',83)  # Deckkraft des Hintergrunds, 0-255
R.cell('xp_back13',192,128,62,13);rr(R,'Track',192,128,62,13,4,XP_TRACK)
R.cell('segment_back7',0,142,15,7);rr(R,'Track',0,142,13,7,2,XP_TRACK)
for c,(n,fine,coarse) in enumerate(XP):
    R.cell(f'xp_{n}13',c*64,128,62,13);rr(R,'Fill',c*64,128,62,13,4,fine)
    R.cell(f'xp_{n}_segment7',16+c*16,142,15,7);rr(R,'Fill',16+c*16,142,13,7,2,coarse)
R.cell('silver9',0,172,62,9);rr(R,'Fill',0,172,62,9,3,C('CCCDD2'))  # Konzentration
# Senkrechte Balken (Meisterstufen)
for i,(n,l,c) in enumerate((('back','Track',C('000000',213)),('red','Fill',C('721010')),('blue','Fill',C('1F4169')))):
    R.cell('vertical_'+n,i*16,184,10,62);rr(R,l,i*16+1,184,8,62,3,c)
R.cell('target_purple21',64,150,62,21);rr(R,'Fill',64,150,62,21,4,C('800080'))  # Zielbalken-Variante (Options/TargetWindow/purple)
R.cell('light_back21',0,150,62,21);rr(R,'Track',0,150,62,21,4,XP_TRACK)
# Zehntelstriche auf dem 200 px breiten Lebensbalken (summary), Mitte laenger
R.cell('notches',0,248,200,6);R.L('Notches')
for i in range(1,10):h=5 if i==5 else 3;rr(R,'Notches',i*20-1,254-h,1,h,0,C('FFFFFF',150))
# Roter Rahmen im Angriffsmodus (custom2): Stufe 0 leer, Stufe 1 Umriss 3 px um den 200x21-Balken
A=Atlas('tokazerk_attackmode',(256,64));A.cell('off',0,0,206,27);A.cell('on',0,27,206,27);rr(A,'Outline',0,27,206,27,7,C('C22F2F'),2)
def fill(name,col):
    a=Atlas(name,(64,128));a.L('Fill')
    for h,y,r in ys():a.cell(f'fill{h}',0,y,62,h);rr(a,'Fill',0,y,62,h,r,col)
    return a
# HUD-Boegen (float_target_window): 21 Stufen je 40x256, Stufe 0-20 nebeneinander
def arc_mask(level,right):
    k=8;m=Image.new('L',(40*k,256*k),0);d=ImageDraw.Draw(m);q=5.25;bot=251-q;top=min(bot,251-12.5*level+q)
    n=max(1,round((bot-top)*4))
    for i in range(n+1):
        y=bot-(bot-top)*i/n;x=10.5+337-(337**2-(y-126)**2)**.5   # Kreisbogen, Radius 337
        if right:x=41.5-x
        d.ellipse(((x-q)*k,(y-q)*k,(x+q)*k-1,(y+q)*k-1),fill=255)
    return m.resize((40,256),Image.Resampling.BOX)
# Name: Farbe, rechte Seite, Spur auch bei Stufe 0 (Ziel und Mana sind bei 0 unsichtbar)
HUD={'health':('721010',False,True),'endurance':('1C7507',True,True),'power':('F1D032',True,False),'target':('1F4169',False,False)}
def hud(name):
    col,right,empty=HUD[name];a=Atlas('tokazerk_hud_'+name,(1024,256));full=arc_mask(20,right)
    for n in('Track','Fill'):a.L(n)
    for i in range(21):
        a.cell(f'level{i}',i*40,0,40,256)
        if i or empty:stamp(a,'Track',full,i*40,0,XP_TRACK)
        if i:stamp(a,'Fill',arc_mask(i,right),i*40,0,C(col))
    return a
# Symbolleisten (stats_index, custom8, custom9): Formen aus symbol_shapes.png, silber = Standard, tuerkis = ausgewaehlt oder Mauszeiger
I=Atlas('tokazerk_icons',(256,256))
IDX=('attributes','inventory','abilities','combat','spells','group')
BAR=(('realmwar',1,29),('map',30,29),('bonuses',59,29),('journal',88,29),('mljournal',117,29),('clock',146,29),('friends',175,29),('command',204,29),('daoc',117,58),('group_invite',1,58),('group_buffs',30,58),('group_conc',59,58))
SILVER,SILVER_HI,GOLD=C('CCCDD2'),C('DFDFE4'),C('E2B862')
def tint(im,c):
    """Helligkeit und Deckkraft bleiben, der Farbton wird c; nur Glanzlichter gehen Richtung Weiss."""
    px=[(max(q[:3]),q[3]) for q in zip(*[iter(im.tobytes())]*4)];v=sorted(m for m,al in px if al>200 and m>60);ref=v[len(v)*3//4]
    def t(m):
        k=m/ref
        return tuple(round(q*k) if k<=1 else round(q+(255-q)*min(1,k-1)) for q in c[:3])
    o=Image.new('RGBA',im.size);o.putdata([t(m)+(al,) for m,al in px]);return o
def ring_colour(im):
    """Kreis hinter dem Symbol: dunkle Flaeche und silberner Rand statt des Gruenstichs der Vorlage, Deckkraft bleibt."""
    def t(r,g,b,al):
        k=1 if al<150 else min(1,max(0,(max(r,g,b)-13)/154))
        return tuple(round(10+(q-10)*k) for q in SILVER[:3])+(al,)
    o=Image.new('RGBA',im.size);o.putdata([t(*q) for q in zip(*[iter(im.tobytes())]*4)]);return o
def _slash(d,k):  # Commands: Chatfeld mit Schraegstrich
    d.rounded_rectangle((5*k,7*k,23*k,21*k),2.5*k,fill=255);d.polygon([(x*k,y*k) for x,y in((14.6,9),(17,9),(13.4,19),(11,19))],fill=0)
def _gear(d,k):   # Interface Elements: Zahnrad mit acht Zaehnen
    for i in range(8):
        t=math.pi/4*i;q=lambda r,a:((14+r*math.cos(t+a))*k,(14+r*math.sin(t+a))*k);d.polygon([q(6,-.34),q(9.3,-.2),q(9.3,.2),q(6,.34)],fill=255)
    d.ellipse((7.2*k,7.2*k,20.8*k,20.8*k),fill=255);d.ellipse((10.9*k,10.9*k,17.1*k,17.1*k),fill=0)
def _map(d,k):    # Karte: Faltkarte mit Ortsnadel
    P=lambda *a:[(x*k,y*k) for x,y in a]
    for a in(((4.5,12),(10,10),(10,20.5),(4.5,22.5)),((11,10),(17,12),(17,22.5),(11,20.5)),((18,12),(23.5,10),(23.5,20.5),(18,22.5))):d.polygon(P(*a),fill=255)
    for g,c in((1.2,0),(0,255)):   # dunkler Rand um die Nadel, dann die Nadel
        q=4+g;d.ellipse(((14-q)*k,(8-q)*k,(14+q)*k,(8+q)*k),fill=c);d.polygon(P((10.28-g,9.6),(17.72+g,9.6),(14,17.4+g*1.5)),fill=c)
    d.ellipse((12.4*k,6.4*k,15.6*k,9.6*k),fill=0)
def _bonus(d,k):  # Bonuses: Schild mit Plus
    d.polygon([(x*k,y*k) for x,y in((6.5,7),(14,5),(21.5,7),(21,14.5),(18.5,19),(14,22.8),(9.5,19),(7,14.5))],fill=255)
    d.rectangle((12.7*k,9*k,15.3*k,17.6*k),fill=0);d.rectangle((9.8*k,12*k,18.2*k,14.6*k),fill=0)
def _anvil(d,k):  # Crafting Journal: Amboss mit Hammer
    P=lambda *a:[(x*k,y*k) for x,y in a]
    d.polygon(P((4.5,12.6),(9,12.6),(9,11.6),(22.5,11.6),(22.5,14),(18.5,15.6),(17,18),(19.6,20.4),(19.6,22.2),(9.4,22.2),(9.4,20.4),(12,18),(11,15.8),(7,15)),fill=255)
    d.line(P((10,9.6),(18,6.4)),fill=255,width=int(1.8*k));d.polygon(P((16.2,4.2),(19.4,3.2),(21.4,8.4),(18.2,9.6)),fill=255)
def relief(draw):
    """Neues Symbol 28x28: Licht von links oben und Schatten wie bei den alten Formen."""
    k=8;m=Image.new('L',(28*k,28*k),0);d=ImageDraw.Draw(m);move=lambda im,q:ImageChops.offset(im,q,q)
    draw(d,k)
    soft=m.filter(ImageFilter.GaussianBlur(k*.8));light=ImageChops.subtract(soft,move(soft,k//2+2));dark=ImageChops.subtract(move(soft,k//2+2),soft)
    v=ImageChops.subtract(ImageChops.add(Image.new('L',m.size,200),light.point(lambda q:q//3)),dark.point(lambda q:q//2))
    o=Image.new('RGBA',m.size);o.putalpha(move(m,k).filter(ImageFilter.GaussianBlur(k*.7)).point(lambda q:q*170//255))
    o.alpha_composite(Image.merge('RGBA',(v,v,v,m)));return o.resize((28,28),Image.Resampling.LANCZOS)
def icons():
    src=Image.open('assets/psd-files/tokazerk/symbol_shapes.png')
    cut=lambda x,y,w:src.crop((x,y,x+w,y+w))
    def put(n,x,y,w,im,c,ring):
        I.cell(n,x,y,w,w)
        if ring:I.L('Ring')._image.paste(ring_colour(cut(*ring,w)),(x,y))
        I.L('Icon')._image.paste(tint(im,c),(x,y))
    for n in('Ring','Icon'):I.L(n)
    for i,n in enumerate(IDX):
        for r,(st,c,ring) in enumerate((('normal',SILVER,None),('hover',SILVER_HI,(196,0)),('selected',TEAL,(168,0)),('selected_hover',TEAL,(196,0)))):
            put(f'index_{n}_{st}',i*28,r*28,28,cut(i*28,0,28),c,ring)
    # T = Menueleiste (ToggleMenuBar), G = Gruppenleiste
    for i,(n,x) in enumerate((('t',78),('g',93))):
        put(f'index_{n}_normal',176+i*16,0,14,cut(x,95,14),SILVER,None)
        put(f'index_{n}_hover',176+i*16,16,14,cut(x,95,14),TEAL,(108,95))
    new={'map':_map,'bonuses':_bonus,'mljournal':_anvil}  # neu gezeichnet statt der alten Formen aus symbol_shapes.png
    for i,(n,x,y) in enumerate(BAR):
        u,v=i%9*28,112+i//9*56;im=relief(new[n]) if n in new else cut(x,y,28)
        put(f'bar_{n}_normal',u,v,28,im,*((SILVER,None) if n.startswith('group_') else (SILVER_HI,(168,0))))  # Menueleiste silber mit Kreis, beim Drueberfahren tuerkis; Gruppenleiste silber, dann gold
        put(f'bar_{n}_hover',u,v+28,28,im,GOLD if n.startswith('group_') else TEAL,(168,0))
    # Commands und Interface Elements: eigene Symbole; der alte Schluessel (bar_command) bleibt als Reserve in der Textur
    for i,(n,f) in enumerate((('slash',_slash),('gear',_gear))):
        for j,(st,c) in enumerate((('normal',SILVER_HI),('hover',TEAL))):put(f'bar_{n}_{st}',i*56+j*28,224,28,relief(f),c,(168,0))
    # Senkrechter Schieberegler: Pfeil oben, Spur, Pfeil unten, Griff
    line=W+(70,)
    for n,x,h in(('top',176,10),('track',196,7),('bottom',216,10)):I.cell('slider_'+n,x,60,16,h)
    I.cell('slider_knob',236,60,16,13)
    poly(I,'Icon',180,57,8,((.12,.75),(.5,.4),(.88,.75)),SILVER,1.4);rect(I.L('Icon'),182,67,4,3,line)
    rect(I.L('Icon'),202,60,4,7,line)
    rect(I.L('Icon'),222,60,4,3,line);poly(I,'Icon',220,64,8,((.12,.25),(.5,.6),(.88,.25)),SILVER,1.4)
    rr(I,'Icon',238,62,12,9,3,SILVER)
    # Waagerechter Schieberegler: Pfeil links, Spur, Pfeil rechts, Griff
    for n,x,w in(('left',168,15),('track',186,8),('right',196,15),('knob',214,18)):I.cell('hslider_'+n,x,70,w,15)
    poly(I,'Icon',171,73,8,((.75,.12),(.4,.5),(.75,.88)),SILVER,1.4);rect(I.L('Icon'),180,75,3,4,line)
    rect(I.L('Icon'),186,75,8,4,line)
    rect(I.L('Icon'),196,75,3,4,line);poly(I,'Icon',200,73,8,((.25,.12),(.6,.5),(.25,.88)),SILVER,1.4)
    rr(I,'Icon',217,73,12,9,3,SILVER)
    # Bank: leeres Fach, 18 px je Zeile
    I.cell('vault_socket',168,90,16,18);rr(I,'Ring',168,91,16,16,3,FIELD);rr(I,'Icon',168,91,16,16,3,FLINE,1)
    # Scrollleisten: Pfeile, leere Zelle, Griff (5 px breit wie frueher); Hover der Emoticon-Knoepfe
    for i,(n,c) in enumerate((('normal',SILVER),('hover',GOLD))):
        for j,(d,pts) in enumerate((('up',((.12,.7),(.5,.32),(.88,.7))),('down',((.12,.3),(.5,.68),(.88,.3))))):
            x=96+i*20+j*40;I.cell(f'scroll_{d}_{n}',x,168,16,16);poly(I,'Icon',x+2,170,11,pts,c,1.6)
    I.cell('scroll_blank',176,168,16,16)
    I.cell('scroll_thumb',196,168,16,26);rr(I,'Icon',201,168,5,26,2,SILVER[:3]+(200,))
    # Griff fuer den Chat: ChatControl kennt keine Abstandswerte, darum leerer Rand oben/unten und 3 px weiter links
    I.cell('scroll_thumb_inset',236,0,16,34);rr(I,'Icon',238,4,5,26,2,SILVER[:3]+(200,))
    I.cell('emote_hover',216,168,22,20);rr(I,'Icon',216,168,22,20,4,W+(58,))
    # Taschenknopf und Symbolfaecher (Reittier, Quest-Belohnungen)
    bag=Image.open('assets/psd-files/tokazerk/bag_shape.png')
    for i,(n,c) in enumerate((('normal',SILVER),('hover',GOLD))):
        I.cell('bag_'+n,96+i*20,200,15,14);I.L('Icon')._image.paste(tint(bag,c),(96+i*20,200))
    for n,x,w in(('large',140,34),('small',180,18)):
        I.cell('socket_'+n,x,200,w,w);rr(I,'Ring',x,200,w,w,3,FIELD);rr(I,'Icon',x,200,w,w,3,FLINE,1)
    # Puls-Symbol (custom18): Mitte durchsichtig, immer sichtbare silberne Eckwinkel, beim Drueberfahren goldener Rahmen
    I.cell('pulse_normal',222,222,34,34);I.cell('pulse_hover',216,188,34,34);rr(I,'Icon',216,188,34,34,3,GOLD,1)
    rr(I,'Icon',222,222,34,34,3,SILVER,1);im=I.L('Icon')._image;im.paste((0,0,0,0),(231,222,247,256));im.paste((0,0,0,0),(222,231,256,247))
    # DAoC-Logo als Auf-/Zuklapp-Zeichen der Baumlisten (daoc_logo.png = Ebene aus Daoc_logo.xcf)
    L,al=Image.open('assets/psd-files/tokazerk/daoc_logo.png').split();L=Image.composite(L,Image.new('L',L.size),al)
    h=round(16*L.height/L.width);L=L.resize((16,h),Image.Resampling.LANCZOS)
    for i,(st,c,k) in enumerate((('closed',SILVER,1),('open',SILVER,1.5),('hover',GOLD,1.5))):
        I.cell('logo16_'+st,176+i*20,36,16,16);I.L('Icon')._image.paste(c[:3]+(255,),(176+i*20,36+(16-h)//2),L.point(lambda v:min(255,int(v*k))))
    return I
# Auswahlrahmen um 32x32-Symbole (Unterklassenfenster). Den Namen selected_icon verlangt game.dll, er steht in keiner Fenster-XML
SEL=Atlas('tokazerk_selected',(64,64));SEL.cell('frame',14,14,36,36);rr(SEL,'Frame',14,14,36,36,3,GOLD,2)
# Mini-Gruppe: 34 Stufen fehlende Lebenspunkte (Stufe 0 = tot, 33 = voll und unsichtbar), waechst von rechts
MG=Atlas('tokazerk_minigroup',(128,1024))
for n in('Health','Bars'):MG.L(n)
rr(MG,'Health',0,0,100,26,4,C('2A0808'))
for i in range(1,34):
    y=i*26;rr(MG,'Health',0,y,100,26,4,C('721010'));MG.L('Health')._image.paste((0,0,0,0),(0,y,i*3,y+26))
MG.cell('health_levels',0,0,100,34*26)
for i,(n,c) in enumerate((('endurance','1C7507'),('power','F1D032'))):MG.cell(n,104+i*10,0,7,26);rr(MG,'Bars',104+i*10,0,7,26,3,C(c))
MG.cell('blank',104,40,7,26)
# Leistungsanzeige, je 3 Stufen (schlecht, mittel, gut): x 0 = Quadrat, Dreieck, Kreis; x 16 = Signalbalken (Options/Performance)
PF=Atlas('tokazerk_performance',(32,64));PF.cell('shape',0,0,16,48);PF.cell('signal',16,0,16,48)
for n in('Schatten','Status'):PF.L(n)
def triangle(layer,x,y,w,h,c):
    m=Image.new('L',(w*8,h*8),0);ImageDraw.Draw(m).polygon(((w*4,0),(w*8-1,h*8-1),(0,h*8-1)),fill=255);stamp(PF,layer,m.resize((w,h),Image.Resampling.BOX),x,y,c)
PFC=C('C22F2F'),C('F1D032'),C('3C9A46');PFS=C('000000',150)
rr(PF,'Schatten',3,3,10,10,2,PFS);rr(PF,'Status',4,4,8,8,1,PFC[0])
triangle('Schatten',1,17,14,13,PFS);triangle('Status',3,19,10,9,PFC[1])
rr(PF,'Schatten',3,35,10,10,5,PFS);rr(PF,'Status',4,36,8,8,4,PFC[2])
for i,c in enumerate(PFC):
    for j,h in enumerate((4,7,10)):
        x,y=18+j*4,i*16+13-h
        rr(PF,'Schatten',x-1,y-1,5,h+2,1,PFS);rr(PF,'Status',x,y,3,h,1,c if j<=i else W+(70,))
# Reichssymbole der Warmaps (Knopf "Update"): Zeilen Albion, Midgard, Hibernia; Spalten normal, hover, gedrueckt
RW=Atlas('tokazerk_realms',(256,256))
for n in('Flaeche','Ring','Symbol','Text'):RW.L(n)
def realm(n):
    k=8;m=Image.new('L',(64*k,64*k),0);d=ImageDraw.Draw(m)
    P=lambda *p:d.polygon([(x*k,y*k) for x,y in p],fill=255);E=lambda x,y,a,b:d.ellipse((x*k,y*k,a*k,b*k),fill=255)
    if n=='alb':   # Kelch
        d.pieslice((19*k,-6*k,45*k,28*k),0,180,fill=255);P((30.5,27),(33.5,27),(34,35),(38.5,38),(38.5,40),(25.5,40),(25.5,38),(30,35))
    elif n=='mid': # Hammer
        d.rounded_rectangle((18*k,11*k,46*k,23*k),2*k,fill=255);d.rounded_rectangle((29.5*k,20*k,34.5*k,41*k),1.5*k,fill=255)
    else:          # Baum
        for q in((17,16,31,28),(33,16,47,28),(21,10,36,24),(29,10,43,24),(24,15,40,29)):E(*q)
        P((30,26),(34,26),(34.5,35),(39,41),(25,41),(29.5,35))
    return m.resize((64,64),Image.Resampling.BOX)
def realms():
    for r,(n,c) in enumerate((('alb','C22F2F'),('mid','3F6FD8'),('hib','3C9A46'))):
        for i,(st,l) in enumerate((('normal',SILVER),('hover',TEAL),('pressed',TEAL))):
            x,y=i*64,r*64;RW.cell(f'{n}_{st}',x,y,64,64)
            rr(RW,'Flaeche',x+2,y+2,60,60,30,C('0A0A0A',235 if st!='pressed' else 255));rr(RW,'Ring',x+2,y+2,60,60,30,l,1.5)
            stamp(RW,'Symbol',realm(n),x,y,C(c))
            RW.L('Text').text((x+32,y+48),'Update',font=ImageFont.truetype('assets/fonts/TokaFontBold.ttf',11),fill=l,anchor='mm')
    # kleine Reichssymbole fuer Warmap und Karte 38x38 aus realm_symbols.png (alte Zeichnungen, so gewuenscht); Auswahlkreis und EV
    src=Image.open('assets/psd-files/tokazerk/realm_symbols.png')
    for i,n in enumerate(('alb','mid','hib')):RW.cell(f'{n}_small',i*40,194,38,38);RW.L('Symbol')._image.paste(src.crop((i*38,0,i*38+38,38)),(i*40,194))
    RW.cell('small_bg_normal',120,194,38,38)
    for x,st,l in((160,'hover',TEAL),(200,'selected',SILVER)):RW.cell('small_bg_'+st,x,194,38,38);rr(RW,'Flaeche',x+1,195,36,36,18,C('0A0A0A',235));rr(RW,'Ring',x+1,195,36,36,18,l,1.5)
    RW.cell('ev',200,0,29,28);RW.L('Text').text((214,14),'EV',font=ImageFont.truetype('assets/fonts/TokaFontBold.ttf',18),fill=SILVER,anchor='mm')
    return RW
# Kompass: 32 Blickrichtungen je 64x64 (0=N, 8=E, 16=S, 24=W), darunter Ring mit DAoC-Logo (Stufe 0 ruhig, 1 Kampf)
def compass():
    from math import sin,cos,pi
    K=Atlas('tokazerk_compass',(2048,256));k=8;ft=ImageFont.truetype('assets/fonts/TokaFontBold.ttf',12*k)
    for n in('Flaeche','Kreis','Punkte','Buchstaben','Ring','Logo'):K.L(n)
    L,al=Image.open('assets/psd-files/tokazerk/daoc_logo.png').split();L=Image.composite(L,Image.new('L',L.size),al)
    L=L.crop(L.getbbox());logo=L.resize((18,round(18*L.height/L.width)),Image.Resampling.LANCZOS).point(lambda v:min(255,int(v*1.6)))
    def mask(s,fn):
        m=Image.new('L',(s*k,s*k),0);fn(ImageDraw.Draw(m));return m.resize((s,s),Image.Resampling.BOX)
    def dot(d,x,y,r,v=255):d.ellipse(((x-r)*k,(y-r)*k,(x+r)*k,(y+r)*k),fill=v)
    for i in range(32):
        x=i*64;K.cell(f'dir_{i}',x,0,64,64);at=lambda j,r:(32+r*sin((j*4-i)*pi/16),32-r*cos((j*4-i)*pi/16))
        col=GOLD if i%8==0 else SILVER
        stamp(K,'Flaeche',mask(64,lambda d:dot(d,32,32,30.5)),x,0,C('0A0A0A',150))
        stamp(K,'Kreis',mask(64,lambda d:dot(d,32,12.5,10)),x,0,C('0A0A0A',235))
        def ring(d):dot(d,32,12.5,10);dot(d,32,12.5,8.8,0)
        stamp(K,'Kreis',mask(64,ring),x,0,col)
        stamp(K,'Punkte',mask(64,lambda d:[dot(d,*at(j,21),1.4) for j in(1,3,5,7)]),x,0,C('CCCDD2',170))
        for j,t in((0,'N'),(2,'E'),(4,'S'),(6,'W')):
            u,v=at(j,19.5);top=i%8==0 and j*4==i
            stamp(K,'Buchstaben',mask(64,lambda d:d.text((u*k,v*k),t,font=ft,fill=255,anchor='mm')),x,0,GOLD if top else SILVER)
    for i,c in enumerate((SILVER,C('C22F2F'))):
        y=64+i*66;K.cell(('idle','combat')[i],0,y,66,66)
        rr(K,'Ring',1,y+1,64,64,32,SILVER,1.5)
        # DAoC-Logo in der Mitte: ruhig silber, im Kampf rot
        stamp(K,'Logo',logo,33-logo.width//2,y+34-logo.height//2,c)
    return K
# Gruppenhelfer (custom7): Warnrahmen um alle drei Balken, Stufe 0-2 rot, 3-5 gelb, 6-8 blau, 9 grau, 10 leer; rechts Hover-Flaeche
GH=Atlas('tokazerk_grouphelper',(256,512))
for n in('Rahmen','Hover'):GH.L(n)
for i in range(11):
    GH.cell(f'warn_{i}',0,i*45,106,45)
    if i<10:rr(GH,'Rahmen',0,i*45,106,45,6,(C('C22F2F'),C('F1D032'),C('3F6FD8'),C('808080',128))[i//3],2)
GH.cell('hover',110,0,106,45);rr(GH,'Hover',110,0,106,45,6,C('FFFFFF',28));rr(GH,'Hover',110,0,106,45,6,SILVER,1);GH.cell('normal',110,50,106,45)
# Heilerhilfe (custom10): Hover-Rahmen, darunter das leere Feld
GH.cell('healer_hover',110,100,64,64);rr(GH,'Hover',110,100,64,64,5,C('FFFFFF',28));rr(GH,'Hover',110,100,64,64,5,SILVER,1);GH.cell('healer_normal',110,172,64,64)
# Heilerhilfe: 28 Stufen Lebenspunkte 64x64. 0 = leerer Rahmen, 27 = voll; Farben wie die Balken (Leben, Mana, Ziel)
def healer():
    a=Atlas('tokazerk_healer',(2048,64))
    for n in('Track','Fill','Outline','Field'):a.L(n)
    for i in range(28):
        x=i*64;a.cell(f'level{i}',x,0,64,64)
        if i:rr(a,'Track',x,0,64,64,5,C('000000',105 if i==27 else 191))
        rr(a,'Outline',x,0,64,64,5,SILVER[:3]+(140,) if i==0 else W+(36,),1)
        for f in(4,33) if i else():rr(a,'Field',x+f,33,27,15,4,NUMBER)  # je ein dunkles Feld hinter Ausdauer und Mana
        if 0<i<27:
            c=C('721010' if i<12 else 'F1D032' if i<22 else '0B6132');h=round(i*64/27);m=Image.new('L',(64,64),0)
            t=Atlas('t',(64,64));rr(t,'m',0,0,64,64,5,W+(255,));m.paste(dict(t.layers)['m'].getchannel('A').crop((0,64-h,64,64)),(0,64-h))
            stamp(a,'Fill',m,x,0,c)
    return a
# Gruppenhilfe V2 (custom1): 31 Stufen Lebenspunkte 93x46, waagrecht. 0 = tot, 30 = voll; dahinter leeres Feld, Hover- und Klickrahmen
def grouptile():
    a=Atlas('tokazerk_grouptile',(4096,64))
    for n in('Track','Fill','Outline','Field'):a.L(n)
    t=Atlas('t',(93,46));rr(t,'m',0,0,93,46,5,W+(255,));full=dict(t.layers)['m'].getchannel('A')
    for i in range(31):
        x=i*93;a.cell(f'level{i}',x,0,93,46)
        rr(a,'Track',x,0,93,46,5,C('721010',105) if i==0 else C('000000',105 if i==30 else 191))
        rr(a,'Outline',x,0,93,46,5,W+(36,),1)
        for y in(3,17,31) if i else():rr(a,'Field',x+63,y,27,12,4,NUMBER)  # je ein Feld fuer Leben, Ausdauer, Mana
        if 0<i<30:m=full.copy();m.paste(0,(round(i*93/30),0,93,46));stamp(a,'Fill',m,x,0,C('721010' if i<11 else 'F1D032' if i<21 else '0B6132'))
    a.cell('normal',2900,0,93,46)
    for n,x,c in(('hover',3000,SILVER),('pressed',3100,GOLD)):a.cell(n,x,0,93,46);rr(a,'Fill',x,0,93,46,5,W+(28,));rr(a,'Outline',x,0,93,46,5,c,1)
    return a
# Statussymbole aus den Zauberboegen SPL_0/SPL_400 (dieselben Bilder wie die Zauber im Spiel). Je Zeile ein Zustand,
# die Spalte ist die Stufe, die der Client meldet (1 bis 4): mez 1, diz (Krankheit) 2, psn 3, ns 4
STATUS=(('mez','SPL_0',49,'MEZ','00FFFF'),('diz','SPL_0',94,'DIS','FD8F4D'),('psn','SPL_0',86,'PSN','9BFF85'),('ns','SPL_400',20,'NS','D19DFB'))
def status_symbol(f,i,z):
    im=Image.open(f+'.bmp').convert('RGB').crop((i%10*32+3,i//10*32+3,i%10*32+29,i//10*32+29)).convert('RGBA')
    im.putdata([q[:3]+(min(255,max(0,max(q[:3])-28)*5),) for q in zip(*[iter(im.tobytes())]*4)])
    im=im.crop(im.getbbox());w,h=im.size;e=max(w,h);sq=Image.new('RGBA',(e,e),(0,0,0,0));sq.paste(im,((e-w)//2,(e-h)//2))
    return sq.resize((z,z),Image.Resampling.LANCZOS)
def groupstatus():
    a=Atlas('tokazerk_group_status',(512,128))
    for n in('Field','Symbol'):a.L(n)
    for r,(n,f,i,_,_) in enumerate(STATUS):
        x=(r+1)*18;y=r*18;a.cell(n,x,y,18,18);rr(a,'Field',x,y,18,18,4,C('0A0A0A',235));a.L('Symbol')._image.alpha_composite(status_symbol(f,i,16),(x+1,y+1))
    return a
# Statusfenster (custom4): Kacheln 54x28 mit Symbol und Kuerzel, Rahmen und Schrift in der Spielfarbe des Zustands; ab y 128 dieselben im Ruhezustand.
# Rechts der vier Zustaende muss alles leer bleiben: im RvR meldet der Client auch hoehere Stufen und liest dann weiter rechts
def statustile():
    a=Atlas('tokazerk_status',(1024,256));ft=ImageFont.truetype('assets/fonts/TokaFontBold.ttf',10*8)
    for n in('Field','Outline','Symbol','Text'):a.L(n)
    for r,(n,f,i,s,c) in enumerate(STATUS):
        for on,x,y in((True,(r+1)*54,r*30),(False,r*60,128)):
            a.cell(n+('_on' if on else '_off'),x,y,54,28);rr(a,'Field',x,y,54,28,5,C('0A0A0A',235 if on else 150));rr(a,'Outline',x,y,54,28,5,C(c) if on else W+(36,),1)
            im=status_symbol(f,i,22)
            if not on:c3=im.split();g=ImageChops.lighter(ImageChops.lighter(c3[0],c3[1]),c3[2]);k=im.getchannel('A');im=Image.merge('RGBA',[g.point(lambda v,q=q:v*q//255) for q in SILVER[:3]]+[k.point(lambda v:v*80//255)])
            a.L('Symbol')._image.alpha_composite(im,(x+3,y+3))
            m=Image.new('L',(26*8,28*8),0);ImageDraw.Draw(m).text((13*8,14*8),s,font=ft,fill=255,anchor='mm')
            stamp(a,'Text',m.resize((26,28),Image.Resampling.BOX),x+26,y,C(c) if on else SILVER[:3]+(110,))
    return a
# Kleinteile, die frueher aus den ghost-Texturen kamen: Muenzen, Gruppenpunkte der Karte, Verschiebegriff, Eckwinkel, leeres Feld
def parts():
    T=Atlas('tokazerk_parts',(128,256))
    for n in('Grund','Form','Glanz'):T.L(n)
    def oval(layer,x,y,w,h,c):
        m=Image.new('L',(w*8,h*8),0);ImageDraw.Draw(m).ellipse((0,0,w*8-1,h*8-1),fill=255);stamp(T,layer,m.resize((w,h),Image.Resampling.BOX),x,y,c)
    for i,(n,c) in enumerate((('copper','C07A45'),('silver','CCCDD2'),('gold','E2B862'),('platinum','9CC4DC'),('mithril','8A8F98'))):
        y=i*11;T.cell('coin_'+n,0,y,13,9);k=C(c)
        oval('Grund',0,y+2,13,7,tuple(v*45//100 for v in k[:3]));oval('Form',0,y,13,7,k)
        oval('Glanz',2,y+1,9,5,tuple(v*78//100 for v in k[:3]));oval('Glanz',3,y+2,7,3,k)
    ft=ImageFont.truetype('assets/fonts/TokaFontBold.ttf',11*8)
    for i in range(8):
        x,y=16+i%4*18,i//4*18;T.cell(f'group_{i+1}',x,y,16,16);oval('Grund',x,y,16,16,W+(110,));oval('Form',x+1,y+1,14,14,BLACK)
        m=Image.new('L',(128,128),0);ImageDraw.Draw(m).text((64,60),str(i+1),font=ft,fill=255,anchor='mm');stamp(T,'Glanz',m.resize((16,16),Image.Resampling.BOX),x,y,GOLD)
    for i,(n,c) in enumerate((('normal',SILVER[:3]+(150,)),('hover',GOLD))):
        T.cell('grip_'+n,92+i*12,0,10,10);g=T.L('Form')
        for a in(9,12,15):
            for u in range(3,10):
                if 3<=a-u<=9:g.point((92+i*12+u,a-u),fill=c)
    # dezenter Punkt in der Mitte des Statusfensters (custom4), damit man es findet, wenn niemand einen Zustand hat
    T.cell('status_marker',118,0,7,7);oval('Form',119,1,5,5,SILVER[:3]+(150,))
    T.cell('corners',0,60,62,62);rr(T,'Form',0,60,62,62,3,SILVER,1);im=T.L('Form')._image;im.paste((0,0,0,0),(9,60,53,122));im.paste((0,0,0,0),(0,69,62,113))
    T.cell('blank',0,130,97,11)
    # Feld ohne Inhalt, Groessen-Pfeile der Fenster, Farbfelder (Chat-Einstellungen), Ablageflaeche im Tresor
    T.cell('clear',0,146,18,18)
    for r,(st,c) in enumerate((('normal',SILVER[:3]+(170,)),('hover',GOLD),('disabled',SILVER[:3]+(60,)))):
        for i,(n,pts) in enumerate((('bottom_left',((.2,.2),(.2,.8),(.8,.8))),('bottom_right',((.8,.2),(.8,.8),(.2,.8))),('top_right',((.2,.2),(.8,.2),(.8,.8))))):
            x=20+i*13;y=146+r*13;T.cell(f'resize_{n}_{st}',x,y,11,11);poly(T,'Form',x,y,11,pts,c,1.6)
    T.cell('swatch',62,146,16,16);rr(T,'Form',62,146,16,16,3,W+(255,))
    T.cell('swatch_ring',80,146,18,18);T.cell('swatch_ring_hover',100,146,18,18);rr(T,'Form',100,146,18,18,4,SILVER,1)
    T.cell('vault_drop',120,146,4,36);rect(T.L('Grund'),120,146,4,36,C('0A0A0A',70))
    return T
# aktive Balken und ihre Farben
BARS={'health':'721010','endurance':'1C7507','power':'F1D032','target':'0B6132'}
if __name__=='__main__':
    import os;os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
    m={}
    for a in(F,B,R,A,icons(),parts(),SEL,MG,PF,realms(),compass(),GH,healer(),grouptile(),groupstatus(),statustile(),*map(hud,HUD)):
        tga(f'assets/tokazerk/{a.name}.tga',a.flat());psd(f'assets/psd-files/tokazerk/{a.name}.psd',a,a.name.startswith(('tokazerk_hud','tokazerk_compass')));m[a.name]=a.map
    json.dump(m,open('assets/psd-files/tokazerk/cells.json','w'),indent=1)

    for k,h in BARS.items():
        a=fill('tokazerk_'+k,C(h));tga(f'assets/tokazerk/tokazerk_{k}.tga',a.flat())
        psd(f'assets/psd-files/tokazerk/tokazerk_{k}.psd',a);m['tokazerk_'+k]=a.map
    json.dump(m,open('assets/psd-files/tokazerk/cells.json','w'),indent=1)
