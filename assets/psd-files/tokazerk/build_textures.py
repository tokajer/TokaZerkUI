"""Zeichnet alle tokazerk_*-Texturen als SVG und rendert daraus TGA und PSD.

Aufruf: python3 assets/psd-files/tokazerk/build_textures.py   (braucht Pillow, resvg-py, freetype-py)
ACHTUNG: ueberschreibt svg/textures/*.svg und die PSD- und TGA-Dateien gleichen Namens.
Von Hand gezeichnet sind nur die Symbole in svg/*.svg, alles andere entsteht hier aus Formen (Werkzeug: svgkit.py).
cells.json enthaelt danach Position und Groesse jeder Zelle fuer die XML-Koordinaten.
"""
import gzip,math,json,re
from svgkit import *
from build_icons import picture
TEAL=C('38A59D');BLACK=C('0A0A0A')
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
    B.cell(n,x,218,w,21);rr(B,'Outline',x,218,w,21,4,FLINE,1)
    with B.L('Container').cut(rect_d(x,218,w,21)+rect_d(x+line[0],236,line[1],2)):rr(B,'Container',x,218,w,21,4,PANEL)
    with B.L('Icons').group(f'transform="translate({x} 218)"') as l:draw(l,C('CCCDD2'))
def _bubble(l,c):
    l.path(poly_d([(6,13),(6,17.5),(11,13)]),c);l.path(rr_d(3,4,14,10,3)+''.join(dot_d(i,9,1) for i in(7,10,13)),c,True)
def _smile(l,c):
    l.path(dot_d(10,10,7)+dot_d(10,10,5.6),c,True)
    for x in(7.6,12.4):l.path(dot_d(x,8.2,1),c)
    a,b=math.radians(20),math.radians(160);R,r=3.4,2;q=lambda r,t:f'{num(10+r*math.cos(t))} {num(10.4+r*math.sin(t))}'
    l.path(f'M{q(R,a)}A{R} {R} 0 0 1 {q(R,b)}L{q(r,b)}A{r} {r} 0 0 0 {q(r,a)}Z',c)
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
# derselbe Kampfrahmen fuer Options/floatTargetWindow/Wide und Compact
AS=Atlas('tokazerk_attackmode_sizes',(512,128))
for n,y,w,h in(('wide',0,506,27),('compact',64,126,19)):AS.cell(n+'_off',0,y,w,h);AS.cell(n+'_on',0,y+h,w,h);rr(AS,'Outline',0,y+h,w,h,7,C('C22F2F'),2)
# Summary als breiter Block (Options/Summary/Wide): glatte Farbflaechen ohne Rundung, dazu der Angriffsrahmen
WB=Atlas('tokazerk_wide',(64,128));WB.L('Track');WB.L('Fill')
WB.cell('empty',0,0,62,26);WB.cell('back',0,27,62,16);rr(WB,'Track',0,27,62,16,0,C('000000',213))
for n,y,h,k in(('target_blue',44,25,'1F4169'),('target_purple',70,25,'800080')):WB.cell(n,0,y,62,h);rr(WB,'Fill',0,y,62,h,0,C(k))
for n,y,x,w,h,k in(('health',96,0,62,14,'721010'),('endurance',111,0,30,10,'0B6132'),('power',111,32,30,10,'F1D032')):WB.cell(n,x,y,w,h);rr(WB,'Fill',x,y,w,h,0,C(k))
WA=Atlas('tokazerk_wide_attack',(1024,64));WA.cell('off',0,0,526,31);WA.cell('on',0,31,526,31);rr(WA,'Outline',0,31,526,31,0,C('C22F2F'),2)
def fill(name,col):
    a=Atlas(name,(64,128));a.L('Fill')
    for h,y,r in ys():a.cell(f'fill{h}',0,y,62,h);rr(a,'Fill',0,y,62,h,r,col)
    return a
# HUD-Boegen (Options/HUD): 21 Stufen je 40x256, Stufe 0-20 nebeneinander
def arc(level,right,x0):
    q=5.25;bot=251-q;top=min(bot,251-12.5*level+q)   # Kreisbogen, Radius 337
    X=lambda y:x0+(lambda x:41.5-x if right else x)(10.5+337-(337**2-(y-126)**2)**.5)
    return f'M{num(X(bot))} {num(bot)}'+(f'A337 337 0 0 {0 if right else 1} {num(X(top))} {num(top)}' if top<bot else 'h.001')
# Name: Farbe, rechte Seite, Spur auch bei Stufe 0 (Ziel und Mana sind bei 0 unsichtbar)
HUD={'health':('721010',False,True),'endurance':('1C7507',True,True),'power':('F1D032',True,False),'target':('1F4169',False,False)}
def hud(name):
    col,right,empty=HUD[name];a=Atlas('tokazerk_hud_'+name,(1024,256))
    for n in('Track','Fill'):a.L(n)
    for i in range(21):
        a.cell(f'level{i}',i*40,0,40,256)
        if i or empty:a.L('Track').line(arc(20,right,i*40),XP_TRACK,10.5)
        if i:a.L('Fill').line(arc(i,right,i*40),C(col),10.5)
    return a
# Symbolleisten (stats_index, custom8, custom9): Formen aus svg/, silber = Standard, tuerkis = ausgewaehlt oder Mauszeiger
I=Atlas('tokazerk_icons',(256,256))
IDX=('attributes','inventory','abilities','combat','spells','group')
BAR=('realmwar','map','bonuses','journal','mljournal','clock','friends','command','daoc','group_invite','group_buffs','group_conc')
SILVER,SILVER_HI,GOLD=C('CCCDD2'),C('DFDFE4'),C('E2B862')
def ring_tint(r,g,b):
    """Kreis hinter dem Symbol: dunkle Flaeche und silberner Rand statt des Gruenstichs der Vorlage."""
    return SILVER[:3] if max(r,g,b)>60 else (10,10,10)
def _slash(l,c):  # Commands: Chatfeld mit Schraegstrich
    l.path(rr_d(5,7,18,14,2.5)+poly_d(((14.6,9),(17,9),(13.4,19),(11,19))),c,True)
def _gear(l,c):   # Interface Elements: Zahnrad mit acht Zaehnen
    for i in range(8):
        t=math.pi/4*i;q=lambda r,a:(14+r*math.cos(t+a),14+r*math.sin(t+a));l.path(poly_d([q(6,-.34),q(9.3,-.2),q(9.3,.2),q(6,.34)]),c)
    l.path(dot_d(14,14,6.8)+dot_d(14,14,3.1),c,True)
def _map(l,c):    # Karte: Faltkarte mit Ortsnadel
    def pin(g):q=4+g;return dot_d(14,8,q),poly_d(((10.28-g,9.6),(17.72+g,9.6),(14,17.4+g*1.5)))
    i=f'mask{l.a.uid()}';l.a.defs.append(f'<mask id="{i}" maskUnits="userSpaceOnUse" x="0" y="0" width="28" height="28"><path fill="#fff" d="M0 0h28v28H0Z"/>'+''.join(f'<path fill="#000" d="{d}"/>' for d in pin(1.2))+'</mask>')
    with l.group(f'mask="url(#{i})"'):   # dunkler Rand um die Nadel, dann die Nadel
        for a in(((4.5,12),(10,10),(10,20.5),(4.5,22.5)),((11,10),(17,12),(17,22.5),(11,20.5)),((18,12),(23.5,10),(23.5,20.5),(18,22.5))):l.path(poly_d(a),c)
    l.path(pin(0)[0]+dot_d(14,8,1.6),c,True);l.path(pin(0)[1],c)
def _bonus(l,c):  # Bonuses: Schild mit Plus
    l.path(poly_d(((6.5,7),(14,5),(21.5,7),(21,14.5),(18.5,19),(14,22.8),(9.5,19),(7,14.5)))
        +poly_d(((12.7,9),(15.3,9),(15.3,12),(18.2,12),(18.2,14.6),(15.3,14.6),(15.3,17.6),(12.7,17.6),(12.7,14.6),(9.8,14.6),(9.8,12),(12.7,12))),c,True)
def _anvil(l,c):  # Crafting Journal: Amboss mit Hammer
    l.path(poly_d(((4.5,12.6),(9,12.6),(9,11.6),(22.5,11.6),(22.5,14),(18.5,15.6),(17,18),(19.6,20.4),(19.6,22.2),(9.4,22.2),(9.4,20.4),(12,18),(11,15.8),(7,15))),c)
    l.path(poly_d(((9.67,8.76),(17.67,5.56),(18.33,7.24),(10.33,10.44))),c);l.path(poly_d(((16.2,4.2),(19.4,3.2),(21.4,8.4),(18.2,9.6))),c)
def _social(l,c):  # Social: zwei Sprechblasen, damit es nicht wie die Gruppe in der Charakterleiste aussieht
    def front(g):return rr_d(4.5-g,6-g,14.5+2*g,9.5+2*g,2.6+g),poly_d(((6.8-g,15-g),(12+g,15-g),(6.8-g,19.6+g*1.6)))
    i=f'mask{l.a.uid()}';l.a.defs.append(f'<mask id="{i}" maskUnits="userSpaceOnUse" x="0" y="0" width="28" height="28"><path fill="#fff" d="M0 0h28v28H0Z"/>'+''.join(f'<path fill="#000" d="{d}"/>' for d in front(1.2))+'</mask>')
    with l.group(f'mask="url(#{i})"'):   # hintere Blase, mit Luft um die vordere
        l.path(rr_d(11.5,11,12,8.6,2.4),c);l.path(poly_d(((17.2,19),(21.6,19),(21.6,22.8))),c)
    l.path(front(0)[0]+''.join(dot_d(x,10.75,1.25) for x in(8.2,11.75,15.3)),c,True);l.path(front(0)[1],c)
def relief(l,x,y,draw,c):
    """Neues Symbol 28x28: Licht von links oben und Schatten wie bei den alten Formen, als SVG-Filter."""
    i='relief_%02x%02x%02x'%c[:3]
    if not any(f'id="{i}"' in d for d in l.a.defs):
        # Lichtkante erst in der Symbolfarbe, dann Richtung Weiss; Schattenkante und Schlagschatten schwarz
        flood=lambda col,src,k,off,n:f'<feColorMatrix in="{src}" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 {k} {off}" result="{n}a"/><feFlood flood-color="{col}"/><feComposite operator="in" in2="{n}a"/><feComposite operator="in" in2="SourceAlpha" result="{n}"/>'
        l.a.defs.append(f'<filter id="{i}" filterUnits="userSpaceOnUse" x="0" y="0" width="28" height="28" color-interpolation-filters="sRGB">'
            '<feGaussianBlur in="SourceAlpha" stdDeviation=".8" result="s"/><feOffset in="s" dx=".75" dy=".75" result="t"/>'
            '<feComposite operator="arithmetic" in="s" in2="t" k2="1" k3="-1" result="l"/><feComposite operator="arithmetic" in="t" in2="s" k2="1" k3="-1" result="d"/>'
            +flood('#%02x%02x%02x'%c[:3],'l',4.25,0,'A')+flood('#ffffff','l',.386,-.09,'B')+flood('#000000','d',.64,0,'D')+
            '<feOffset in="SourceAlpha" dx="1" dy="1"/><feGaussianBlur stdDeviation=".7"/><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .667 0" result="S"/>'
            '<feMerge><feMergeNode in="S"/><feMergeNode in="SourceGraphic"/><feMergeNode in="A"/><feMergeNode in="B"/><feMergeNode in="D"/></feMerge></filter>')
    with l.group(f'transform="translate({x} {y})"'),l.group(f'filter="url(#{i})"'):draw(l,tuple(round(v*200/220) for v in c[:3]))
def logo(l,x,y,w,h,c,bold):l.symbol('daoc_logo',x,y,w,h,lambda *_:c[:3],f' fill="#fff" preserveAspectRatio="none" stroke="#%02x%02x%02x" stroke-width="{bold}"'%c[:3] if bold else ' preserveAspectRatio="none"')
def icons():
    def put(n,x,y,w,im,c,ring):
        I.cell(n,x,y,w,w)
        if ring:I.L('Ring').symbol(ring,x,y,w,w,ring_tint)
        if callable(im):relief(I.L('Icon'),x,y,im,c)
        else:I.L('Icon').symbol(im,x,y,w,w,tinted(im,c))
    for n in('Ring','Icon'):I.L(n)
    for i,n in enumerate(IDX):
        for r,(st,c,ring) in enumerate((('normal',SILVER,None),('hover',SILVER_HI,'ring'),('selected',TEAL,'ring'),('selected_hover',TEAL,'ring'))):
            put(f'index_{n}_{st}',i*28,r*28,28,n,c,ring)
    # T = Menueleiste (ToggleMenuBar), G = Gruppenleiste
    for i,n in enumerate('tg'):
        put(f'index_{n}_normal',176+i*16,0,14,n.upper(),SILVER,None)
        put(f'index_{n}_hover',176+i*16,16,14,n.upper(),TEAL,'ring_small')
    new={'friends':_social,'map':_map,'bonuses':_bonus,'mljournal':_anvil}  # hier gezeichnet statt in svg/
    for i,n in enumerate(BAR):
        u,v=i%9*28,112+i//9*56;im=new.get(n,n)
        put(f'bar_{n}_normal',u,v,28,im,*((SILVER,None) if n.startswith('group_') else (SILVER_HI,'ring')))  # Menueleiste silber mit Kreis, beim Drueberfahren tuerkis; Gruppenleiste silber, dann gold
        put(f'bar_{n}_hover',u,v+28,28,im,GOLD if n.startswith('group_') else TEAL,'ring')
    # Commands und Interface Elements: eigene Symbole; der alte Schluessel (bar_command) bleibt als Reserve in der Textur
    for i,(n,f) in enumerate((('slash',_slash),('gear',_gear))):
        for j,(st,c) in enumerate((('normal',SILVER_HI),('hover',TEAL))):put(f'bar_{n}_{st}',i*56+j*28,224,28,f,c,'ring')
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
    for i,(n,c) in enumerate((('normal',SILVER),('hover',GOLD))):I.cell('bag_'+n,96+i*20,200,15,14);I.L('Icon').symbol('bag',96+i*20,200,15,14,tinted('bag',c))
    for n,x,w in(('large',140,34),('small',180,18)):
        I.cell('socket_'+n,x,200,w,w);rr(I,'Ring',x,200,w,w,3,FIELD);rr(I,'Icon',x,200,w,w,3,FLINE,1)
    # Puls-Symbol (custom18): Mitte durchsichtig, immer sichtbare silberne Eckwinkel, beim Drueberfahren goldener Rahmen
    I.cell('pulse_normal',222,222,34,34);I.cell('pulse_hover',216,188,34,34);rr(I,'Icon',216,188,34,34,3,GOLD,1)
    with I.L('Icon').cut(''.join(rect_d(x,y,9,9) for x in(222,247) for y in(222,247))):rr(I,'Icon',222,222,34,34,3,SILVER,1)
    # DAoC-Logo als Auf-/Zuklapp-Zeichen der Baumlisten; bold gleicht die feinen Linien aus
    for i,(st,c,b) in enumerate((('closed',SILVER,0),('open',SILVER,5),('hover',GOLD,5))):
        I.cell('logo16_'+st,176+i*20,36,16,16);logo(I.L('Icon'),176+i*20,37,16,14,c,b)
    return I
# Auswahlrahmen um 32x32-Symbole (Unterklassenfenster). Den Namen selected_icon verlangt game.dll, er steht in keiner Fenster-XML
SEL=Atlas('tokazerk_selected',(64,64));SEL.cell('frame',14,14,36,36);rr(SEL,'Frame',14,14,36,36,3,GOLD,2)
# Mini-Gruppe: 34 Stufen fehlende Lebenspunkte (Stufe 0 = tot, 33 = voll und unsichtbar), waechst von rechts
MG=Atlas('tokazerk_minigroup',(128,1024))
for n in('Health','Bars'):MG.L(n)
for i in range(34):
    y=i*26
    with MG.L('Health').clip(i*3,y,100-i*3,26):rr(MG,'Health',0,y,100,26,4,C('721010' if i else '2A0808'))
MG.cell('health_levels',0,0,100,34*26)
for i,(n,c) in enumerate((('endurance','1C7507'),('power','F1D032'))):MG.cell(n,104+i*10,0,7,26);rr(MG,'Bars',104+i*10,0,7,26,3,C(c))
MG.cell('blank',104,40,7,26)
# Leistungsanzeige, je 3 Stufen (schlecht, mittel, gut): x 0 = Quadrat, Dreieck, Kreis; x 16 = Signalbalken (Options/Performance)
PF=Atlas('tokazerk_performance',(32,64));PF.cell('shape',0,0,16,48);PF.cell('signal',16,0,16,48)
for n in('Schatten','Status'):PF.L(n)
def triangle(layer,x,y,w,h,c):PF.L(layer).path(poly_d(((x+w/2,y),(x+w,y+h),(x,y+h))),c)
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
def realm(l,x,y,n,c):
    P=lambda *p:l.path(poly_d(p),c);E=lambda *b:l.path(oval_d(*b),c)
    with l.group(f'transform="translate({x} {y})"'):
        if n=='alb':   # Kelch
            l.path('M19 11A13 17 0 0 0 45 11Z',c);P((30.5,27),(33.5,27),(34,35),(38.5,38),(38.5,40),(25.5,40),(25.5,38),(30,35))
        elif n=='mid': # Hammer
            l.path(rr_d(18,11,28,12,2),c);l.path(rr_d(29.5,20,5,21,1.5),c)
        else:          # Baum
            for q in((17,16,31,28),(33,16,47,28),(21,10,36,24),(29,10,43,24),(24,15,40,29)):E(*q)
            P((30,26),(34,26),(34.5,35),(39,41),(25,41),(29.5,35))
def realms():
    for r,(n,c) in enumerate((('alb','C22F2F'),('mid','3F6FD8'),('hib','3C9A46'))):
        for i,(st,l) in enumerate((('normal',SILVER),('hover',TEAL),('pressed',TEAL))):
            x,y=i*64,r*64;RW.cell(f'{n}_{st}',x,y,64,64)
            rr(RW,'Flaeche',x+2,y+2,60,60,30,C('0A0A0A',235 if st!='pressed' else 255));rr(RW,'Ring',x+2,y+2,60,60,30,l,1.5)
            realm(RW.L('Symbol'),x,y,n,C(c))
            RW.L('Text').text((x+32,y+48),'Update',11,l)
    # kleine Reichssymbole fuer Warmap und Karte 38x38 aus svg/realm_*.svg (nach den alten Zeichnungen, so gewuenscht); Auswahlkreis und EV
    for i,n in enumerate(('alb','mid','hib')):RW.cell(f'{n}_small',i*40,194,38,38);RW.L('Symbol').symbol('realm_'+n,i*40,194,38,38)
    RW.cell('small_bg_normal',120,194,38,38)
    for x,st,l in((160,'hover',TEAL),(200,'selected',SILVER)):RW.cell('small_bg_'+st,x,194,38,38);rr(RW,'Flaeche',x+1,195,36,36,18,C('0A0A0A',235));rr(RW,'Ring',x+1,195,36,36,18,l,1.5)
    RW.cell('ev',200,0,29,28);RW.L('Text').text((214,14),'EV',18,SILVER)
    return RW
# Kompass: 32 Blickrichtungen je 64x64 (0=N, 8=E, 16=S, 24=W), darunter Ring mit DAoC-Logo (Stufe 0 ruhig, 1 Kampf)
def compass(name='tokazerk_compass',size=(2048,256),q=1,aside=False):  # q = Groesse zum normalen Kompass, aside = Ring rechts statt unter den Richtungen
    from math import sin,cos,pi
    K=Atlas(name,size);d=round(64*q)
    for n in('Flaeche','Kreis','Punkte','Buchstaben','Ring','Logo'):K.L(n)
    for i in range(32):
        x=i*d;K.cell(f'dir_{i}',x,0,d,d);at=lambda j,r:(x+q*(32+r*sin((j*4-i)*pi/16)),q*(32-r*cos((j*4-i)*pi/16)))
        col=GOLD if i%8==0 else SILVER
        K.L('Flaeche').path(dot_d(x+32*q,32*q,30.5*q),C('0A0A0A',150))
        K.L('Kreis').path(dot_d(x+32*q,12.5*q,10*q),C('0A0A0A',235))
        K.L('Kreis').path(dot_d(x+32*q,12.5*q,10*q)+dot_d(x+32*q,12.5*q,10*q-1.2),col,True)
        for j in(1,3,5,7):K.L('Punkte').path(dot_d(*at(j,21),1.4*q),C('CCCDD2',170))
        for j,t in((0,'N'),(2,'E'),(4,'S'),(6,'W')):K.L('Buchstaben').text(at(j,19.5),t,round(12*q),GOLD if i%8==0 and j*4==i else SILVER,8)
    X,Y=(32*d,0) if aside else (0,d)
    for i,c in enumerate((SILVER,C('C22F2F'))):
        y=Y+i*(d+2);K.cell(('idle','combat')[i],X,y,d+2,d+2)
        rr(K,'Ring',X+1,y+1,d,d,d/2,SILVER,1.5)
        # DAoC-Logo in der Mitte: ruhig silber, im Kampf rot
        logo(K.L('Logo'),X+24*q,y+26*q,18*q,16*q,c,5)
    return K
def minigroup_mirrored():  # wie health_levels in tokazerk_minigroup, die fehlenden Punkte wachsen aber von links (Options/MiniGroup/Mirrored)
    a=Atlas('tokazerk_minigroup_mirrored',(128,1024));a.L('Health')
    for i in range(34):
        y=i*26
        with a.L('Health').clip(0,y,100-i*3,26):rr(a,'Health',0,y,100,26,4,C('721010' if i else '2A0808'))
    a.cell('health_levels',0,0,100,34*26);return a
# Gruppenhelfer (custom7): Warnrahmen um alle drei Balken, Stufe 0-2 rot, 3-5 gelb, 6-8 blau, 9 grau, 10 leer; rechts Hover-Flaeche
GH=Atlas('tokazerk_grouphelper',(256,512))
for n in('Rahmen','Hover'):GH.L(n)
for i in range(11):
    GH.cell(f'warn_{i}',0,i*45,106,45)
    if i<10:rr(GH,'Rahmen',0,i*45,106,45,6,(C('C22F2F'),C('F1D032'),C('3F6FD8'),C('808080',128))[i//3],2)
GH.cell('hover',110,0,106,45);rr(GH,'Hover',110,0,106,45,6,C('FFFFFF',28));rr(GH,'Hover',110,0,106,45,6,SILVER,1);GH.cell('normal',110,50,106,45)
# Heilerhilfe (custom10): Hover-Rahmen, darunter das leere Feld
GH.cell('healer_hover',110,100,64,64);rr(GH,'Hover',110,100,64,64,5,C('FFFFFF',28));rr(GH,'Hover',110,100,64,64,5,SILVER,1);GH.cell('healer_normal',110,172,64,64)
# dasselbe fuer die Heilerhilfe mit Buffs (Options/HealersHelper/Buffs)
GH.cell('buffs_hover',110,240,134,88);rr(GH,'Hover',110,240,134,88,5,C('FFFFFF',28));rr(GH,'Hover',110,240,134,88,5,SILVER,1);GH.cell('buffs_normal',110,332,134,88)
# dasselbe fuer das kleine Pulse-Symbol (Options/Pulse/Small)
GH.cell('pulse_hover',110,430,18,18);rr(GH,'Hover',110,430,18,18,3,SILVER,1);GH.cell('pulse_normal',134,430,18,18)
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
            c=C('721010' if i<12 else 'F1D032' if i<22 else '0B6132');h=round(i*64/27)
            with a.L('Fill').clip(x,64-h,64,h):rr(a,'Fill',x,0,64,64,5,c)
    return a
# Varianten der Heilerhilfe in Options/HealersHelper, Stufen wie oben
def healer_buffs():  # Kacheln 134x88, Platz fuer 3 Reihen Buffs; Felder fuer Ausdauer und Mana unten rechts
    a=Atlas('tokazerk_healer_buffs',(4096,128))
    for n in('Track','Fill','Outline','Field'):a.L(n)
    for i in range(28):
        x=i*134;a.cell(f'level{i}',x,0,134,88)
        if i:rr(a,'Track',x,0,134,88,5,C('000000',105 if i==27 else 191))
        rr(a,'Outline',x,0,134,88,5,SILVER[:3]+(140,) if i==0 else W+(36,),1)
        for f in(73,102) if i else():rr(a,'Field',x+f,69,27,15,4,NUMBER)
        if 0<i<27:
            h=round(i*88/27)
            with a.L('Fill').clip(x,88-h,134,h):rr(a,'Fill',x,0,134,88,5,C('721010' if i<12 else 'F1D032' if i<22 else '0B6132'))
    return a
def healer_target():  # mittlere Kachel mit dem Ziel, blau wie das Ziel in der Summary, ohne Zahlenfelder
    a=Atlas('tokazerk_healer_target',(2048,64))
    for n in('Track','Fill','Outline'):a.L(n)
    for i in range(28):
        x=i*64;a.cell(f'level{i}',x,0,64,64)
        rr(a,'Track',x,0,64,64,5,C('000000',191 if i else 83));rr(a,'Outline',x,0,64,64,5,W+(36,),1)
        if i:
            h=round(i*64/27)
            with a.L('Fill').clip(x,64-h,64,h):rr(a,'Fill',x,0,64,64,5,C('1F4169'))
    return a
def healer_colorblind():  # ohne Rot und Gruen, jede Stufe auch am Muster erkennbar: grau glatt, gelb schraeg, blau senkrecht, tot mit Totenkopf (leere Plaetze zeichnet der Client nicht)
    a=Atlas('tokazerk_healer_colorblind',(2048,64))
    for n in('Track','Fill','Pattern','Outline','Field','Skull'):a.L(n)
    for i in range(28):
        x=i*64;a.cell(f'level{i}',x,0,64,64)
        rr(a,'Track',x,0,64,64,5,C('000000',105 if i==27 else 191))
        rr(a,'Outline',x,0,64,64,5,SILVER[:3]+(140,) if i==0 else W+(36,),1)
        for f in(4,33) if i else():rr(a,'Field',x+f,33,27,15,4,NUMBER)
        if 0<i<27:
            h=round(i*64/27);low,mid=i<12,i<22
            with a.L('Fill').clip(x,64-h,64,h):rr(a,'Fill',x,0,64,64,5,C('3F6FD8' if low else 'F1D032' if mid else '808080'))
            if mid:
                with a.L('Pattern').clip(x,64-h,64,h),a.L('Pattern').cut(rr_d(x,0,64,64,5)):
                    for k in range(0,64,12) if low else range(-64,64,16):
                        a.L('Pattern').path(rect_d(x+k+6,0,6,64) if low else poly_d(((x+k,64),(x+k+7,64),(x+k+71,0),(x+k+64,0))),C('000000',90))
    a.L('Skull').path(dot_d(32,22,7)+rr_d(28,26,8,7,1.5),SILVER).path(dot_d(29.2,23,1.9)+dot_d(34.8,23,1.9)+poly_d(((32,25),(30.9,27.4),(33.1,27.4)))+rect_d(30.2,30,.8,3)+rect_d(33,30,.8,3),C('0A0A0A'))
    return a
def groupparts():  # Gruppenfenster (Options/GroupWindow): Kaestchen fuer Mana und Ausdauer in 16 Stufen, Totenkopf nur auf Stufe 0 von 64
    a=Atlas('tokazerk_group_parts',(64,1024))
    for n in('Track','Fill','Skull'):a.L(n)
    for x,n,c in((0,'power','F1D032'),(16,'endurance','1C7507')):
        for i in range(16):
            y=i*14;rr(a,'Track',x,y,10,14,2,C('000000',213))
            if i:
                with a.L('Fill').clip(x,y+14-14*i/15,10,14*i/15):rr(a,'Fill',x,y,10,14,2,C(c))
        a.cell(n,x,0,10,224)
    a.L('Skull').path(dot_d(40,6.6,6)+rr_d(36.6,10,6.8,5.4,1.3),SILVER).path(dot_d(37.6,7.4,1.6)+dot_d(42.4,7.4,1.6)+rect_d(38.5,12.6,.8,2.6)+rect_d(40.8,12.6,.8,2.6),C('0A0A0A'))
    a.cell('dead',32,0,16,1024);return a
# Heilerhilfe mit breiten Kacheln (Options/HealersHelper/Wide): 31 Stufen Lebenspunkte 93x46, waagrecht. 0 = tot, 30 = voll; dahinter leeres Feld, Hover- und Klickrahmen
def grouptile():
    a=Atlas('tokazerk_grouptile',(4096,64))
    for n in('Track','Fill','Outline','Field'):a.L(n)
    for i in range(31):
        x=i*93;a.cell(f'level{i}',x,0,93,46)
        rr(a,'Track',x,0,93,46,5,C('721010',105) if i==0 else C('000000',105 if i==30 else 191))
        rr(a,'Outline',x,0,93,46,5,W+(36,),1)
        for y in(3,17,31) if i else():rr(a,'Field',x+63,y,27,12,4,NUMBER)  # je ein Feld fuer Leben, Ausdauer, Mana
        if 0<i<30:
            with a.L('Fill').clip(x,0,round(i*93/30),46):rr(a,'Fill',x,0,93,46,5,C('721010' if i<11 else 'F1D032' if i<21 else '0B6132'))
    a.cell('normal',2900,0,93,46)
    for n,x,c in(('hover',3000,SILVER),('pressed',3100,GOLD)):a.cell(n,x,0,93,46);rr(a,'Fill',x,0,93,46,5,W+(28,));rr(a,'Outline',x,0,93,46,5,c,1)
    return a
# Statussymbole aus den Zauberboegen SPL_0/SPL_400 (dieselben Bilder wie die Zauber im Spiel). Je Zeile ein Zustand,
# die Spalte ist die Stufe, die der Client meldet (1 bis 4): mez 1, diz (Krankheit) 2, psn 3, ns 4
STATUS=(('mez','SPL_0',49,'MEZ','00FFFF'),('diz','SPL_0',94,'DIS','FD8F4D'),('psn','SPL_0',86,'PSN','9BFF85'),('ns','SPL_400',20,'NS','D19DFB'))
# Stun meldet nur der Eden-Client, als Stufe 8 (Name dann >Name< in Gelb)
STUN=('stun','SPL_200',4,'STN','FFFF00')
def status_symbol(l,f,i,x,y,z,grey=None):
    """Zauberbild aus svg/icons als Pfade in ein Feld z x z, Schwarz wird durchsichtig. grey = einfarbig in dieser Farbe."""
    t=gzip.decompress(open(f'{HERE}svg/icons/{f}.svgz','rb').read()).decode();r,c=divmod(i,10)
    t=re.search(rf'<g id="r{r}c{c}">.*?(<svg .*?</svg>)</g>',t,re.S)[1]
    im=picture(f'<svg xmlns="{SVGNS}" viewBox="{c*32+3} {r*32+3} 26 26">{t}</svg>',26,26);m=[0,0,0]
    for q in zip(*[iter(im.tobytes())]*3):m=[a+b for a,b in zip(m,q)]
    k=m.index(max(m))                                    # staerkster Farbkanal = Helligkeit des Symbols
    a,b,w,h=im.getchannel(k).point(lambda v:255 if v>28 else 0).getbbox();w-=a;h-=b;e=max(w,h)
    row=lambda *v:' '.join(num(q) for q in v);one=[0,0,0];one[k]=1
    M=([row(*[q*g/255 for q in one],0,0) for g in grey[:3]] if grey else ['1 0 0 0 0','0 1 0 0 0','0 0 1 0 0'])+[row(*[q*5 for q in one],0,-28*5/255)]
    n=f'key{l.a.uid()}';l.a.defs.append(f'<filter id="{n}" color-interpolation-filters="sRGB" filterUnits="userSpaceOnUse" x="{c*32}" y="{r*32}" width="32" height="32"><feColorMatrix values="{" ".join(M)}"/></filter>')
    l.add(f'<svg x="{x}" y="{y}" width="{z}" height="{z}" viewBox="{num(c*32+3+a-(e-w)//2)} {num(r*32+3+b-(e-h)//2)} {e} {e}"><g{f' opacity="{num(80/255)}"' if grey else ''} filter="url(#{n})">{t}</g></svg>')
def groupstatus():
    a=Atlas('tokazerk_group_status',(512,128))
    for n in('Field','Symbol'):a.L(n)
    for r,(n,f,i,_,_) in enumerate(STATUS+(STUN,)):
        x=(8 if n=='stun' else r+1)*18;y=r*18;a.cell(n,x,y,18,18);rr(a,'Field',x,y,18,18,4,C('0A0A0A',235));status_symbol(a.L('Symbol'),f,i,x+1,y+1,16)
    return a
def groupframes():  # Rahmen um die Kacheln der Gruppenfenster (Options/GroupWindow), Zeile = Stufe 1 bis 4 wie oben und 8 = Stun, alle anderen bleiben leer
    a=Atlas('tokazerk_group_frames',(512,2048));b=Atlas('tokazerk_group_frames_slim',(256,1024))
    for t,x,w,h,r in((a,0,128,43,6),(a,128,158,43,6),(a,288,128,49,6),(b,0,140,17,4)):
        for i,(n,_,_,_,c) in (*enumerate(STATUS,1),(8,STUN)):
            y=i*h;t.cell(f'{n}_{w}x{h}',x,y,w,h);t.L('Glow');rr(t,'Glow',x,y,w,h,r,C(c,40));t.L('Frame');rr(t,'Frame',x,y,w,h,r,C(c),2)
    return a,b
# Statusfenster (custom4): Kacheln 54x28 mit Symbol und Kuerzel, Rahmen und Schrift in der Spielfarbe des Zustands; ab y 128 dieselben im Ruhezustand.
# Rechts der vier Zustaende muss alles leer bleiben: im RvR meldet der Client auch hoehere Stufen und liest dann weiter rechts
def statustile():
    a=Atlas('tokazerk_status',(1024,256))
    for n in('Field','Outline','Symbol','Text'):a.L(n)
    for r,(n,f,i,s,c) in enumerate(STATUS):
        for on,x,y in((True,(r+1)*54,r*30),(False,r*60,128)):
            a.cell(n+('_on' if on else '_off'),x,y,54,28);rr(a,'Field',x,y,54,28,5,C('0A0A0A',235 if on else 150));rr(a,'Outline',x,y,54,28,5,C(c) if on else W+(36,),1)
            status_symbol(a.L('Symbol'),f,i,x+3,y+3,22,None if on else SILVER)
            a.L('Text').text((x+39,y+14),s,10,C(c) if on else SILVER[:3]+(110,),8)
    return a
# Kleinteile, die frueher aus den ghost-Texturen kamen: Muenzen, Gruppenpunkte der Karte, Verschiebegriff, Eckwinkel, leeres Feld
def parts():
    T=Atlas('tokazerk_parts',(128,256))
    for n in('Grund','Form','Glanz'):T.L(n)
    def oval(layer,x,y,w,h,c):T.L(layer).path(oval_d(x,y,x+w,y+h),c)
    for i,(n,c) in enumerate((('copper','C07A45'),('silver','CCCDD2'),('gold','E2B862'),('platinum','9CC4DC'),('mithril','8A8F98'))):
        y=i*11;T.cell('coin_'+n,0,y,13,9);k=C(c)
        oval('Grund',0,y+2,13,7,tuple(v*45//100 for v in k[:3]));oval('Form',0,y,13,7,k)
        oval('Glanz',2,y+1,9,5,tuple(v*78//100 for v in k[:3]));oval('Glanz',3,y+2,7,3,k)
    for i in range(8):
        x,y=16+i%4*18,i//4*18;T.cell(f'group_{i+1}',x,y,16,16);oval('Grund',x,y,16,16,W+(110,));oval('Form',x+1,y+1,14,14,BLACK)
        T.L('Glanz').text((x+8,y+7.5),str(i+1),11,GOLD,8)
    for i,(n,c) in enumerate((('normal',SILVER[:3]+(150,)),('hover',GOLD))):
        T.cell('grip_'+n,92+i*12,0,10,10)
        for q in(9,12,15):  # drei Striche, je Bildpunkt eine Stufe
            u=[u for u in range(3,10) if 3<=q-u<=9];T.L('Form').path(''.join(rect_d(92+i*12+v,q-v,1,1) for v in u),c)
    # dezenter Punkt in der Mitte des Statusfensters (custom4), damit man es findet, wenn niemand einen Zustand hat
    T.cell('status_marker',118,0,7,7);oval('Form',119,1,5,5,SILVER[:3]+(150,))
    T.cell('corners',0,60,62,62);
    with T.L('Form').cut(''.join(rect_d(x,y,9,9) for x in(0,53) for y in(60,113))):rr(T,'Form',0,60,62,62,3,SILVER,1)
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
    A_=[F,B,R,A,AS,WB,WA,icons(),parts(),SEL,MG,PF,realms(),compass(),GH,healer(),healer_buffs(),healer_target(),healer_colorblind(),compass('tokazerk_compass_small',(2048,128),.75,True),compass('tokazerk_compass_large',(4096,256),1.5,True),minigroup_mirrored(),groupparts(),*groupframes(),grouptile(),groupstatus(),statustile(),*map(hud,HUD),*(fill('tokazerk_'+k,C(h)) for k,h in BARS.items())]
    each(export,A_);json.dump({a.name:a.map for a in A_},open(HERE+'cells.json','w'),indent=1)
