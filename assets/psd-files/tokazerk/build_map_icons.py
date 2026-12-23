"""Draws the 3D warmap symbols (default for New Frontiers, option OF_3D for Old Frontiers).

Usage: python3 assets/psd-files/tokazerk/build_map_icons.py

Both atlases keep the layout of their base file. Only the cells drawn here change,
everything else (realm symbols, relics, numbers, docks, markers) is copied as it is.
"""
import os,struct
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
from PIL import Image,ImageDraw,ImageChops as IC,ImageFilter
S=16  # supersampling
C=lambda h:tuple(int(h[i:i+2],16) for i in(0,2,4))
NEUTRAL,HIB,MID,ALB,GOLD=map(C,('CCCDD2','3C9A46','3F6FD8','C22F2F','E2B862'))
DARK,WOOD,EDGE=C('17130F'),C('8A5A2B'),C('0B0B0B')

def tone(c,f):
    """f -1..1: darker / brighter, bright tones stay saturated"""
    if f<=0:return tuple(int(v*(1+f)) for v in c)
    w=min(max(f*1.5-.55,0),.75);k=min(f*1.7,1);g=255/max(c)
    return tuple(int(v+(min(v*g,255)*(1-w)+255*w-v)*k) for v in c)
N=16  # cell size, shapes are always given on a 16 x 16 grid
def mask(polys,n=0):
    k=S if n else N*S/16;n=n or N
    m=Image.new('L',(n*S,n*S));d=ImageDraw.Draw(m)
    for p in polys:d.polygon([(x*k,y*k) for x,y in p],fill=255)
    return m
def comp(parts,n=0,ground=0):
    """parts: (mask, colour or image), the outline is added here; ground: half width of the shadow"""
    n=n or N
    im=Image.new('RGB',(n*S,n*S),EDGE);u=Image.new('L',im.size)
    for m,c in parts:im.paste(c,(0,0,*im.size) if isinstance(c,tuple) else (0,0),m);u=IC.lighter(u,m)
    for _ in range(S//8):u=u.filter(ImageFilter.MaxFilter(17))
    im=im.convert('RGBA');im.putalpha(u)
    if ground:
        k=N*S/16;g=Image.new('L',im.size);ImageDraw.Draw(g).ellipse([(8-ground)*k,12.4*k,(8+ground)*k,16*k],fill=130)
        b=Image.new('RGBA',im.size,(0,0,0,0));b.putalpha(g);im=Image.alpha_composite(b,im)
    return im.convert('RGBa').resize((n,n),Image.BOX).convert('RGBA')
P=lambda *p:mask(p)
R=lambda x,y,w,h:[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]

Q=.24  # slope of the ground plane; kept flat so that the symbols stand on the map and inside the ring
def box(x,y,a,h,c,cren=1):
    """block seen from above: front corner x,y, half width a, height h"""
    b=a*Q;t=y-h
    p=[(P([(x-a,t-b),(x,t),(x,y),(x-a,y-b)]),tone(c,.12)),(P([(x,t),(x+a,t-b),(x+a,y-b),(x,y)]),tone(c,-.45)),(P([(x-a,t-b),(x,t-2*b),(x+a,t-b),(x,t)]),tone(c,-.55 if cren else .55))]
    if cren:
        for X,Y in((x-a+.7,t-b),(x+a-.7,t-b),(x,t)):p+=[(P(R(X-.8,Y-1.4,.8,2)),tone(c,.6)),(P(R(X,Y-1.4,.8,2)),tone(c,-.1))]
    return p
def wall(x0,y0,x1,y1,h,c,f):return P([(x0,y0-h),(x1,y1-h),(x1,y1),(x0,y0)]),tone(c,f)
DOOR=lambda:(P([(5.9,11.2),(7.2,11.5),(7.2,14.7),(5.9,14.4)]),DARK)
def tower(c):return comp(box(8,15,3.1,9.6,c)+[DOOR()],ground=6.4)
def ruined_tower(c):
    return comp([(P([(4.9,8.6),(6,7.4),(6.8,9.4),(8,10.2),(8,15),(4.9,14.3)]),tone(c,.1)),(P([(8,10.2),(9,8),(9.8,8.8),(10.4,5.6),(11.1,5.2),(11.1,14.3),(8,15)]),tone(c,-.45)),(P([(6,7.4),(8,6.8),(10.4,5.6),(9.8,8.8),(9,8),(8,10.2),(6.8,9.4)]),tone(c,-.75)),(P([(4.9,8.6),(6,7.4),(6.4,8.4),(5.3,9.4)]),tone(c,.6)),DOOR()],ground=6.4)
FACE=lambda c:[(P([(3,9.6),(8,8.4),(13,9.6),(8,10.8)]),tone(c,-.6)),wall(3,13.8,8,15,4.4,c,0),wall(8,15,13,13.8,4.4,c,-.5)]
GATEWAY=lambda:(P([(5.2,11.8),(6.4,12.1),(6.4,14.6),(5.2,14.3)]),DARK)
def keep(c):return comp(box(8,10,1.9,4.6,c)+FACE(c)+[GATEWAY()]+box(3,14.4,2,8.2,c)+box(13,14.4,2,8.2,c)+box(8,15.2,1.7,6,c))
def ruined_keep(c):
    w=FACE(c);w[2]=(P([(8,10.6),(9.4,10.4),(10.2,12.4),(12,12.8),(13,13.8),(8,15)]),tone(c,-.5))
    rub=[(P([(10.8,13.2),(12.6,11.4),(15,12.4),(15,14),(12.6,14.8),(10.8,14.4)]),tone(c,-.4)),(P([(10.8,13.2),(12.6,11.4),(15,12.4),(12.8,13.2)]),tone(c,.35))]
    return comp(w+[GATEWAY()]+box(3,14.4,2,8.2,c)+rub+box(8,15.2,1.7,4,c,0))
def relic_keep():
    g=NEUTRAL
    return comp(box(8,10,2.4,6.6,GOLD)+FACE(g)+[GATEWAY()]+box(3,14.4,2,8.2,g)+box(13,14.4,2,8.2,g)+box(8,15.2,1.7,6,g))
def gate(op):
    g=NEUTRAL;p=[wall(4,8.2,12,9.4,2.2,g,-.1),(P([(4,6),(5,5.6),(13,6.8),(12,7.2)]),tone(g,.5))]
    if not op:p=[wall(4,13.6,12,14.6,6.4,WOOD,-.2)]+[wall(x,13.6+(x-4)/8,x+.7,13.7+(x-4)/8,6.4,WOOD,-.6) for x in(5.8,7.7,9.6)]+p
    return comp(box(3.2,14.4,2.1,9.4,g)+p+box(12.8,15.2,2.1,9.4,g))
def bridge():
    g=NEUTRAL
    return comp([(P([(1,8.6),(12.6,10.4),(12.6,13),(10.6,12.7),(9,11.6),(5.4,11),(4,11.7),(1,11.2)]),tone(g,-.1)),(P([(1,8.6),(3.4,6.6),(15,8.4),(12.6,10.4)]),tone(g,.45)),(P([(12.6,10.4),(15,8.4),(15,11),(12.6,13)]),tone(g,-.5)),(P([(2.4,8.3),(3.7,7.2),(13.6,8.7),(12.3,9.8)]),tone(WOOD,.1))])
def dungeon():
    g=C('9C9DA6')
    lintel=[wall(1,7.6,13,9,2.2,g,.12),(P([(1,5.4),(3,4.6),(15,6),(13,6.8)]),tone(g,.6)),wall(13,9,15,8.2,2.2,g,-.45)]
    return comp([wall(4,13.2,11.4,14.2,5.6,DARK,0)]+box(3.2,13.8,1.7,5.6,g,0)+box(12,15,1.7,5.6,g,0)+lintel)
def impasse():
    r=C('E02020')
    return comp([(P([(2,7),(3,6),(14,6),(13,7)]),tone(r,.6)),(P(R(2,7,11,3)),tone(r,0)),(P([(13,7),(14,6),(14,9),(13,10)]),tone(r,-.5))])
def swords(a,b,k):
    out=None
    for fl,c in((0,a),(1,b)):
        q=lambda x,y:(((16-x if fl else x)-8)*k+8,(y-8)*k+8)
        g=lambda *p:mask([[q(*z) for z in p]]);s=NEUTRAL
        i=comp([(g((1.5,1.5),(4,2),(11.2,9),(9.4,10.6),(2,4)),tone(c,.1)),(g((1.5,1.5),(4,2),(11.2,9),(10.3,9.8)),tone(c,.6)),(g((7.8,11.6),(11.6,7.8),(12.9,9.1),(9.1,12.9)),tone(s,.1)),(g((7.8,11.6),(11.6,7.8),(12.2,8.4),(8.4,12.2)),tone(s,.7)),(g((10.8,11.9),(11.9,10.8),(14.5,13.2),(13.2,14.5)),tone(WOOD,.1))])
        if out:out.alpha_composite(i)
        else:out=i
    return out
def fire(n=16,ox=0,oy=0,k=1):
    f=[(8,1),(10,4),(10.5,6),(12,4.5),(13.5,8),(13.3,11),(11,14.5),(5,14.5),(2.7,11),(2.7,8),(4.5,5),(5.5,7.5),(7,5)];i=[(8,7),(10,10),(10,12.5),(9,14),(7,14),(6,12.5),(6,10)]
    t=lambda p,z=1,dy=0:mask([[(ox+((x-8)*z+8)*k,oy+((y-8)*z+8+dy)*k) for x,y in p]],n)
    g=Image.new('RGB',(1,n*S))
    for y in range(n*S):
        v=min(max((y/S-oy)/k/14,0),1);g.putpixel((0,y),tuple(int(p+(q-p)*v) for p,q in zip(C('C2380F'),C('F0701E'))))
    return comp([(t(f),g.resize((n*S,n*S))),(t(f,.72,1.6),C('F59A22')),(t(i,.95,.6),C('FFE36B'))],n)

def tga(p,im):
    px=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes('raw','BGRA')
    open(p,'wb').write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,*im.size,32,8)+px+bytes(8)+b'TRUEVISION-XFILE.\0')
def build(base,out,realms):
    global N
    src=Image.open(base).convert('RGBA');im=Image.new('RGBA',(256,256),(0,0,0,0));im.paste(src,(0,0))
    put=lambda x,y,i:im.paste(i,(x,y))
    for n,c in enumerate(realms):put(n*16,0,tower(c));put(n*16,16,keep(c))
    for n,c in enumerate(realms[:4]):put(n*16,128,ruined_tower(c));put(n*16,144,ruined_keep(c))
    for n,(a,b) in enumerate(((HIB,ALB),(MID,HIB),(ALB,MID),(NEUTRAL,NEUTRAL))):
        for r,k in enumerate((.94,.74,.5)):put(n*16,32+r*16,swords(a,b,k))
    put(80,0,gate(0));put(96,0,gate(1));put(112,0,impasse())
    put(80,16,dungeon());put(96,16,relic_keep());put(112,16,fire(16,.8,.4,.9));put(112,32,bridge())
    put(96,96,fire(32,5.3,-.8,1.4))
    # larger cells for the symbols on the map itself, from y 160
    N=18
    for n,c in enumerate(realms):put(n*18,160,tower(c));put(n*18,178,keep(c))
    for n,c in enumerate(realms[:4]):put(n*18,196,ruined_tower(c));put(n*18,214,ruined_keep(c))
    put(0,232,gate(0));put(18,232,gate(1));put(36,232,relic_keep())
    N=16
    # the symbols are 2 px wider now: keep the ring centred below them
    ring=im.crop((48,80,95,128));im.paste((0,0,0,0),(48,80,96,128));im.paste(ring,(49,80))
    tga(out,im)
A='assets/tokazerk/'
build('../isles/map_icons.tga',A+'tokazerk_map_icons_3d_nf.tga',(NEUTRAL,HIB,MID,ALB))
build(A+'map_icons.tga',A+'tokazerk_map_icons_3d_of.tga',(NEUTRAL,HIB,MID,ALB,GOLD))
