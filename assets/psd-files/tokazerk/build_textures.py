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

# Chat: fill and border of the text area apart, see chat_window.xml
CH=Atlas('tokazerk_chat',(128,64))
CH.cell('chat_fill',0,0,62,62);rr(CH,'Surface',0,0,62,62,5,PANEL)
CH.cell('chat_outline',64,0,62,62);rr(CH,'Hairline',64,0,62,62,5,W+(36,),1)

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
WB.cell('target_purple',0,70,62,25);rr(WB,'Fill',0,70,62,25,0,C('800080'))
WA=Atlas('tokazerk_wide_attack',(1024,64));WA.cell('off',0,0,526,31);WA.cell('on',0,31,526,31);rr(WA,'Outline',0,31,526,31,0,C('C22F2F'),2)
def fill(name,col):
    a=Atlas(name,(64,128));a.L('Fill')
    for h,y,r in ys():a.cell(f'fill{h}',0,y,62,h);rr(a,'Fill',0,y,62,h,r,col)
    return a
# Fuellungen der eigenen Balken (eckig, dazu die breite Summary), je Balken eine Datei: Options/BarColors tauscht sie aus.
# Gruppenfenster nehmen tokazerk_health usw. Name: Farbe, Farbe der 9 px hohen Balken, Hoehe in der breiten Summary
OWN={'health':('721010','721010',14),'endurance':('0B6132','1C7507',10),'power':('F1D032','F1D032',10),'target':('1F4169','721010',25)}
def own(name):
    col,low,wide=OWN[name];a=Atlas('tokazerk_own_'+name,(128,128));a.L('Fill')
    for h,y,r in ys():a.cell(f'fill{h}',0,y,62,h);rr(a,'Fill',0,y,62,h,r,C(low if h==9 else col))
    a.cell('wide',64,0,62,wide);rr(a,'Fill',64,0,62,wide,0,C(col));return a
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
# Balken-Kompass (Options/Compass/Bar): der Client schiebt den Streifen selbst (CompassControl). Er zeigt immer 90 Grad, also ein Viertel
# des Bildes, und die Blickrichtung 0 liegt bei 1/16 der Breite. Darunter das Feld (Stufe 0 ruhig, 1 Kampf), darueber Rand und Marke
def compass_bar(name,W,H,h,big,small,clear=False):  # W x H = Feld des Streifens, h = Hoehe des Balkens, clear = ohne dunkle Flaeche, Schrift mit schwarzem Rand
    a=Atlas(f'tokazerk_compass_{name}',(4*W,H));a.cell('strip',0,0,4*W,H);y0=(H-h)/2;X=lambda g:((g+22.5)%360)*4*W/360
    for g in range(0,360,15):
        main=g%45==0;c=GOLD if g%90==0 else SILVER if main else SILVER[:3]+(130,);n=h*(.24 if main else .14)
        if clear:
            a.L('Kante').path(rect_d(X(g)-(1.75 if main else 1.5),y0+h-2.5-n,3.5 if main else 3,n+1),C('000000',190))
            if main:a.L('Kante').add(f'<path fill="none" stroke="#000000" stroke-opacity=".8" stroke-width="{num(max(2,h/14))}" stroke-linejoin="round" d="{text_d(X(g),y0+h*.4,"N NE E SE S SW W NW".split()[g//45],"assets/fonts/TokaFontBold.ttf",big if g%90==0 else small,8)}"/>')
            if not main:c=SILVER[:3]+(230,)
        a.L('Striche').path(rect_d(X(g)-(.75 if main else .5),y0+h-1.5-n,1.5 if main else 1,n),c)
        if main:a.L('Buchstaben').text((X(g),y0+h*.4),'N NE E SE S SW W NW'.split()[g//45],big if g%90==0 else small,c,8)
    if clear:
        b=Atlas(f'tokazerk_compass_{name}_frame',(W,2*H))
        for i,c in enumerate((SILVER[:3]+(150,),C('C22F2F'))):
            z=i*H+y0;m=h*.17;b.cell(('normal','combat')[i],0,i*H,W,H);rr(b,'Rand',0,z,W,h,5,c,1)
            b.L('Marke').path(poly_d(((W/2-m,z),(W/2+m,z),(W/2,z+m*1.1))),GOLD if i==0 else c)
        return a,b
    b=Atlas(f'tokazerk_compass_{name}_frame',(W,4*H))
    for n in('Flaeche','Rand','Marke'):b.L(n)
    for i,c in enumerate((SILVER[:3]+(150,),C('C22F2F'))):
        y=i*H;b.cell(('normal','combat')[i],0,y,W,H);rr(b,'Flaeche',0,y+y0,W,h,5,C('0A0A0A',190))
        b.cell(('top_normal','top_combat')[i],0,y+2*H,W,H);z=y+2*H+y0;e=max(6,W//16)
        # die Schrift laeuft an beiden Enden ins Dunkle
        with b.L('Rand').cut(rr_d(0,z,W,h,5)):
            for k in range(e):
                q=C('0A0A0A',round(235*(1-k/e)));b.L('Rand').path(rect_d(k,z,1,h)+rect_d(W-1-k,z,1,h),q)
        rr(b,'Rand',0,z,W,h,5,c,1);m=h*.17
        b.L('Marke').path(poly_d(((W/2-m,z),(W/2+m,z),(W/2,z+m*1.1))),GOLD if i==0 else c)
    return a,b
# liegender Ring (Options/Compass/Ring): Bild i zeigt die Mitte seiner Stufe. Die Buchstaben bleiben aufrecht, hinten kleiner als vorne
def compass_ring(name,w,h,n,size,clear=False):  # clear = ohne dunkle Flaeche, Schrift mit schwarzem Rand, Rahmen vom normalen Ring
    from math import sin,cos,pi
    T=2
    while T<n*h:T*=2
    a=Atlas(f'tokazerk_compass_{name}',(next(v for v in(128,256,512) if v>=w),T))
    for k in('Flaeche','Striche','Buchstaben'):a.L(k)
    R=w*.43;D=4.2;tilt=.38;cx,cy=w/2,h*.065+w*.43*.327
    def at(u,v):s=D/(D+v);return cx+u*R*s,cy-v*R*s*tilt,s                    # u rechts, v nach vorne (oben im Bild)
    circle=lambda r,y:poly_d([(p[0],p[1]+y) for p in(at(r*sin(q*pi/60),r*cos(q*pi/60)) for q in range(120))])
    for i in range(n):
        y=i*h;a.cell(f'dir_{i}',0,y,w,h);head=(i+.5)*360/n
        if not clear:a.L('Flaeche').path(circle(1.08,y)+circle(.56,y),C('0A0A0A',165),True)
        for g in range(0,360,15):
            if g%45==0:continue
            q=(g-head)*pi/180;p1,p2=at(.98*sin(q),.98*cos(q)),at(1.05*sin(q),1.05*cos(q));a.L('Striche').line([(p1[0],p1[1]+y),(p2[0],p2[1]+y)],SILVER[:3]+(230 if clear else 150,),1)
        for g,l in sorted(zip(range(0,360,45),'N NE E SE S SW W NW'.split()),key=lambda k:-cos((k[0]-head)*pi/180)):
            q=(g-head)*pi/180;x,z,s=at(.82*sin(q),.82*cos(q));k=size*(1 if g%90==0 else .62)*s/16
            d=text_d(0,0,l,'assets/fonts/TokaFontBold.ttf',16,8)
            d=re.sub(r'(-?[\d.]+) (-?[\d.]+)',lambda m:f'{num(x+float(m[1])*k)} {num(y+z+float(m[2])*k*.8)}',d)
            if clear:a.L('Flaeche').add(f'<path fill="none" stroke="#000000" stroke-opacity=".8" stroke-width="{num(max(1.8,w/60))}" stroke-linejoin="round" d="{d}"/>')
            a.L('Buchstaben').path(d,GOLD if g==0 else SILVER)
    if clear:return(a,)
    b=Atlas(f'tokazerk_compass_{name}_frame',(next(v for v in(128,256,512) if v>=w),next(v for v in(128,256,512) if v>=2*h)))
    for i,c in enumerate((SILVER[:3]+(170,),C('C22F2F'))):
        y=i*h;b.cell(('normal','combat')[i],0,y,w,h);l=b.L('Rand');l.path(circle(1.08,y)+circle(1.055,y),c,True).path(circle(.56,y)+circle(.535,y),c,True)
        x,z,_=at(0,1.08);l.path(poly_d(((x-4,y+z-4),(x+4,y+z-4),(x,y+z+.5))),GOLD if i==0 else c)
    return a,b
def compasses():
    return[q for v in(('bar_small',128,32,22,11,8),('bar',256,32,28,14,10),('bar_large',512,64,36,18,13),('clear_small',128,32,22,11,8,True),('clear',256,32,28,14,10,True),('clear_large',512,64,36,18,13,True)) for q in compass_bar(*v)]+[q for v in(('ring_small',96,42,90,11),('ring',128,56,72,15),('ring_large',192,84,48,22),('ring_clear_small',96,42,90,11,True),('ring_clear',128,56,72,15,True),('ring_clear_large',192,84,48,22,True)) for q in compass_ring(*v)]
def minigroup_mirrored():  # wie health_levels in tokazerk_minigroup, die fehlenden Punkte wachsen aber von links (Options/MiniGroup/Mirrored)
    a=Atlas('tokazerk_minigroup_mirrored',(128,1024));a.L('Health')
    for i in range(34):
        y=i*26
        with a.L('Health').clip(0,y,100-i*3,26):rr(a,'Health',0,y,100,26,4,C('721010' if i else '2A0808'))
    a.cell('health_levels',0,0,100,34*26);return a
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
# Kacheln mit Balken (Options/HealersHelper/Large und Small): Breite, Hoehe, Hoehe des Lebensfelds ueber den Balken, Prozentzeichen x/y/Groesse, Balken Breite/Hoehe, Zahlenfeld.
# Die Fenster dazu schreibt build_healer_tiles.py
HEALER_TILES={'large':(126,108,70,(79,44,14),(92,14),26),'small':(96,75,43,(60,34,12),(66,12),22)}
def healer_tiles(size,inverted=False):  # eine Farbe; das Prozentzeichen ist im Bild, weil der Client es nur vor die Zahl schreibt. inverted: nur das fehlende Leben, von oben
    w,h,area,(px,py,ps),_,_=HEALER_TILES[size];a=Atlas(f'tokazerk_healer_{size}'+('_inverted' if inverted else ''),(4096,128))
    for n in('Track','Fill','Outline','Text','Hover'):a.L(n)
    for i in range(28):
        x=i*w;a.cell(f'level{i}',x,0,w,h)
        rr(a,'Track',x,0,w,h,5,C('2A0808') if i==0 else C('000000',105 if i==27 else 191));rr(a,'Outline',x,0,w,h,5,W+(36,),1)
        if 0<i<27:
            q=round(i*area/27)
            with a.L('Fill').clip(x,0 if inverted else area-q,w,area-q if inverted else q):rr(a,'Fill',x,0,w,h,5,C('721010'))
        if i:
            d=text_d(x+px,py,'%','assets/fonts/TokaFontBold.ttf',ps)
            a.L('Text').line(d,C('000000'),2).path(d,W+(255,))
    a.cell('hover',3700,0,w,h);rr(a,'Hover',3700,0,w,h,5,C('FFFFFF',28));rr(a,'Hover',3700,0,w,h,5,SILVER,1);a.cell('normal',3840,0,w,h)
    return a
# dieselben Kacheln mit Statusfarben (Ordner Status): unten base (Leben rot), darueber status (volles Feld je Zustand), darueber top (deckt ab, was nicht gefuellt ist, mit Rand und Prozentzeichen), zuletzt frame
def healer_status_tiles(size):
    w,h,area,(px,py,ps),_,_=HEALER_TILES[size];SOLID=C('0A0A0A');n=f'tokazerk_htile_{size}_'
    base=Atlas(n+'base',(4096,128));base.L('Track');base.L('Fill')
    for i in range(28):
        x=i*w;rr(base,'Track',x,0,w,h,5,SOLID)
        if 0<i<27:
            with base.L('Fill').clip(x,0,w,area):rr(base,'Fill',x,0,w,h,5,C('721010'))
    tops=[]
    for inverted in(False,True):
        a=Atlas(n+('topinv' if inverted else 'top'),(4096,128));tops.append(a)
        for k in('Cover','Outline','Text'):a.L(k)
        for i in range(28):
            x=i*w;q=round(i*area/27);y,c=(area-q,q) if inverted else (0,area-q)   # abgedeckt: das vorhandene oder das fehlende Leben
            if i==0:rr(a,'Cover',x,0,w,h,5,C('2A0808'))
            elif c:
                with a.L('Cover').clip(x,y,w,c):rr(a,'Cover',x,0,w,h,5,SOLID)
            rr(a,'Outline',x,0,w,h,5,W+(36,),1)
            if i:
                d=text_d(x+px,py,'%','assets/fonts/TokaFontBold.ttf',ps);a.L('Text').line(d,C('000000'),2).path(d,W+(255,))
    status=Atlas(n+'status',(128,2048));frame=Atlas(n+'frame',(128,2048))
    for l,c in STATUS_FILL.items():
        with status.L('Fill').clip(0,l*area,w,area):rr(status,'Fill',0,l*area,w,area+10,5,C(c))
    for l,c in STATUS_FRAME.items():rr(frame,'Rahmen',0,l*h,w,h,6,C(c),3)
    return[base,*tops,status,frame]
def healer_tile_bar(size,kind,c):  # Mana und Ausdauer dazu: 73 Stufen, rechts das Feld fuer die Zahl
    (w,h),f=HEALER_TILES[size][4:];a=Atlas(f'tokazerk_healer_{size}_{kind}',(128,1024))
    for n in('Track','Fill','Field'):a.L(n)
    for i in range(73):
        y=i*h;rr(a,'Track',0,y,w,h,3,C('000000',213));rr(a,'Field',w+2,y,f,h,3,NUMBER)
        if i:
            with a.L('Fill').clip(0,y,w*i/72,h):rr(a,'Fill',0,y,w,h,3,C(c))
    a.cell('levels',0,0,w+2+f,73*h);return a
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
# dieselben Kacheln fuer den Farbenblind-Modus (Options/Colorblind): Farben und Muster wie oben, tot = helles Feld, damit der dunkelrote Name lesbar ist
def colourblind_tiles(name,size,w,h,n,low,mid,fields,skull,sideways=False):
    a=Atlas(name,size,'colorblind')
    for k in('Track','Fill','Pattern','Outline','Field','Skull'):a.L(k)
    for i in range(n):
        x=i*w;full=i==n-1;a.cell(f'level{i}',x,0,w,h)
        rr(a,'Track',x,0,w,h,5,C('000000',105 if full else 191) if i else C(CB['dead']));rr(a,'Outline',x,0,w,h,5,W+(36,),1)
        for fx,fy,fw,fh in fields if i else():rr(a,'Field',x+fx,fy,fw,fh,4,NUMBER)
        if 0<i<n-1:
            q=round(i*(w if sideways else h)/(n-1));part_=(x,0,q,h) if sideways else (x,h-q,w,q)
            with a.L('Fill').clip(*part_):rr(a,'Fill',x,0,w,h,5,C(CB['health'] if i<low else 'F1D032' if i<mid else '808080'))
            if i<mid:
                with a.L('Pattern').clip(*part_),a.L('Pattern').cut(rr_d(x,0,w,h,5)):
                    for k in range(0,w,12) if i<low else range(-h,w,16):
                        a.L('Pattern').path(rect_d(x+k+6,0,6,h) if i<low else poly_d(((x+k,h),(x+k+7,h),(x+k+h+7,0),(x+k+h,0))),C('000000',90))
    sx,sy=skull
    a.L('Skull').path(dot_d(sx,sy,7)+rr_d(sx-4,sy+4,8,7,1.5),C('0A0A0A')).path(dot_d(sx-2.8,sy+1,1.9)+dot_d(sx+2.8,sy+1,1.9)+poly_d(((sx,sy+3),(sx-1.1,sy+5.4),(sx+1.1,sy+5.4)))+rect_d(sx-1.8,sy+8,.8,3)+rect_d(sx+1,sy+8,.8,3),C(CB['dead']))
    return a
def colourblind_grouptile():
    a=colourblind_tiles('tokazerk_grouptile',(4096,64),93,46,31,11,21,[(63,y,27,12) for y in(3,17,31)],(76,18),True)
    for n,x,c in(('hover',3000,SILVER),('pressed',3100,GOLD)):rr(a,'Fill',x,0,93,46,5,W+(28,));rr(a,'Outline',x,0,93,46,5,c,1)
    return a
def grouphelper(name='tokazerk_grouphelper',folder='textures',blind=False):
    """Gruppenhelfer (custom7): Warnrahmen um alle drei Balken, Stufe 0-2 rot, 3-5 gelb, 6-8 blau, 9 grau, 10 leer; rechts Hover-Flaechen.
    blind: die Dicke zeigt die Stufe, 4 weiss, 3 gelb, 2 blau, 1 grau."""
    a=Atlas(name,(256,512),folder)
    for n in('Rahmen','Hover'):a.L(n)
    look=((('FFFFFF',255),4),(('F1D032',255),3),(('3F6FD8',255),2),(('808080',128),1)) if blind else ((('C22F2F',255),2),(('F1D032',255),2),(('3F6FD8',255),2),(('808080',128),2))
    for i in range(11):
        a.cell(f'warn_{i}',0,i*45,106,45)
        if i<10:c,d=look[i//3];rr(a,'Rahmen',0,i*45,106,45,6,C(*c),d)
    # Hover-Rahmen und leeres Feld: custom7, Heilerhilfe, Heilerhilfe mit Buffs, kleines Pulse-Symbol
    a.cell('hover',110,0,106,45);rr(a,'Hover',110,0,106,45,6,C('FFFFFF',28));rr(a,'Hover',110,0,106,45,6,SILVER,1);a.cell('normal',110,50,106,45)
    a.cell('healer_hover',110,100,64,64);rr(a,'Hover',110,100,64,64,5,C('FFFFFF',28));rr(a,'Hover',110,100,64,64,5,SILVER,1);a.cell('healer_normal',110,172,64,64)
    a.cell('buffs_hover',110,240,134,88);rr(a,'Hover',110,240,134,88,5,C('FFFFFF',28));rr(a,'Hover',110,240,134,88,5,SILVER,1);a.cell('buffs_normal',110,332,134,88)
    a.cell('pulse_hover',110,430,18,18);rr(a,'Hover',110,430,18,18,3,SILVER,1);a.cell('pulse_normal',134,430,18,18)
    return a
def colourblind_atlases():
    f=[(4,33,27,15),(33,33,27,15)]
    return[*(colourblind_tiles(n,(2048,64),64,64,28,12,22,f,(32,29)) for n in('tokazerk_healer','tokazerk_healer_colorblind')),
     colourblind_tiles('tokazerk_healer_buffs',(4096,128),134,88,28,12,22,[(73,69,27,15),(102,69,27,15)],(67,44)),colourblind_grouptile(),grouphelper(folder='colorblind',blind=True)]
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
# Seit Patch 1.129b: Stufe 7 = Stun (Name blau), Stufe 8 = Root (Name >Name< gelb). Der Client 1.127 kennt beide nicht
LATE=((7,('stun','SPL_200',4,'STN','3F6FD8')),(8,('root','SPL_100',29,'RT','F1D032')))
LEVELS=(*enumerate(STATUS,1),*LATE)  # (Stufe, Zustand), die Zeile im Bild ist die Reihenfolge hier
def status_symbol(l,f,i,x,y,z,grey=None,edge=0):
    """Zauberbild aus svg/icons als Pfade in ein Feld z x z, Schwarz wird durchsichtig. grey = einfarbig in dieser Farbe.
    edge = Breite eines schwarzen Randes um die Form, damit sie ohne Feld auf jedem Balken lesbar ist."""
    t=gzip.decompress(open(f'{HERE}svg/icons/{f}.svgz','rb').read()).decode();r,c=divmod(i,10)
    t=re.search(rf'<g id="r{r}c{c}">.*?(<svg .*?</svg>)</g>',t,re.S)[1]
    im=picture(f'<svg xmlns="{SVGNS}" viewBox="{c*32+3} {r*32+3} 26 26">{t}</svg>',26,26);m=[0,0,0]
    for q in zip(*[iter(im.tobytes())]*3):m=[a+b for a,b in zip(m,q)]
    k=m.index(max(m))                                    # staerkster Farbkanal = Helligkeit des Symbols
    a,b,w,h=im.getchannel(k).point(lambda v:255 if v>28 else 0).getbbox();w-=a;h-=b;e=max(w,h)
    row=lambda *v:' '.join(num(q) for q in v);one=[0,0,0];one[k]=1
    M=([row(*[q*g/255 for q in one],0,0) for g in grey[:3]] if grey else ['1 0 0 0 0','0 1 0 0 0','0 0 1 0 0'])+[row(*[q*5 for q in one],0,-28*5/255)]
    n=f'key{l.a.uid()}';X,Y=c*32+3,r*32+3;e+=2*edge
    black=f'<feMorphology in="k" operator="dilate" radius="{num(edge)}"/><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .9 0"/><feMerge><feMergeNode/><feMergeNode in="k"/></feMerge>' if edge else ''
    l.a.defs.append(f'<filter id="{n}" color-interpolation-filters="sRGB" filterUnits="userSpaceOnUse" x="{X}" y="{Y}" width="26" height="26"><feColorMatrix result="k" values="{" ".join(M)}"/>{black}</filter>')
    l.add(f'<svg x="{num(x)}" y="{num(y)}" width="{z}" height="{z}" viewBox="{num(X+a-(e-w)//2)} {num(Y+b-(e-h)//2)} {num(e)} {num(e)}"><g{f' opacity="{num(80/255)}"' if grey else ''} filter="url(#{n})">{t}</g></svg>')
def groupstatus():  # Symbole ohne Feld fuer alle Gruppenfenster und die Healers Helper
    a=Atlas('tokazerk_group_status',(512,128));a.L('Symbol')
    for r,(v,(n,f,i,_,_)) in enumerate(LEVELS):a.cell(n,v*18,r*18,18,18);status_symbol(a.L('Symbol'),f,i,v*18,r*18,18,edge=1.6)
    return a
# Statusfenster (custom4): Kacheln 54x28 mit Symbol und Kuerzel, Rahmen und Schrift in der Spielfarbe des Zustands; ab y 128 dieselben im Ruhezustand.
# Rechts der vier Zustaende muss alles leer bleiben: im RvR meldet der Client auch hoehere Stufen und liest dann weiter rechts
def statustile():
    a=Atlas('tokazerk_status',(1024,256))
    for n in('Field','Outline','Symbol','Text'):a.L(n)
    # Stun und Root haben ihre Zeilen unter den Ruhekacheln, die sonst als Stufe 0 bis 4 mitgelesen wuerden
    for r,(v,(n,f,i,s,c)) in enumerate(LEVELS):
        for on,x,y in((True,v*54,160+(r-4)*30),) if r>3 else ((True,(r+1)*54,r*30),(False,r*60,128)):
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
    A_=[*compasses(),F,CH,B,R,A,AS,WB,WA,icons(),parts(),SEL,MG,PF,realms(),compass(),grouphelper(),healer(),healer_buffs(),*(healer_tiles(s,v) for s in HEALER_TILES for v in(False,True)),*(a for s in HEALER_TILES for a in healer_status_tiles(s)),*(healer_tile_bar(s,k,BARS[k]) for s in HEALER_TILES for k in('power','endurance')),healer_target(),healer_colorblind(),compass('tokazerk_compass_small',(2048,128),.75,True),compass('tokazerk_compass_large',(4096,256),1.5,True),minigroup_mirrored(),groupparts(),grouptile(),groupstatus(),statustile(),*map(hud,HUD),*map(own,OWN),*(fill('tokazerk_'+k,C(h)) for k,h in BARS.items())]
    each(export,A_);os.makedirs(HERE+'svg/colorblind',exist_ok=True);each(lambda a:a.render() and None,colourblind_atlases())  # die Bilder daraus schreibt build_round_bars.py
    json.dump({a.name:a.map for a in A_},open(HERE+'cells.json','w'),indent=1)
