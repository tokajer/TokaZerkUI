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
def mask(polys,n=16):
    m=Image.new('L',(n*S,n*S));d=ImageDraw.Draw(m)
    for p in polys:d.polygon([(x*S,y*S) for x,y in p],fill=255)
    return m
def comp(parts,n=16):
    """parts: (mask, colour or image), the outline is added here"""
    im=Image.new('RGB',(n*S,n*S),EDGE);u=Image.new('L',im.size)
    for m,c in parts:im.paste(c,(0,0,*im.size) if isinstance(c,tuple) else (0,0),m);u=IC.lighter(u,m)
    for _ in range(S//8):u=u.filter(ImageFilter.MaxFilter(17))
    im=im.convert('RGBA');im.putalpha(u)
    return im.convert('RGBa').resize((n,n),Image.BOX).convert('RGBA')
P=lambda *p:mask(p)
R=lambda x,y,w,h:[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]

def box(x,y,a,h,c,cren=1):
    """block seen from above: front corner x,y, half width a, height h"""
    b=a/2;t=y-h
    p=[(P([(x-a,t-b),(x,t),(x,y),(x-a,y-b)]),tone(c,.12)),(P([(x,t),(x+a,t-b),(x+a,y-b),(x,y)]),tone(c,-.45)),(P([(x-a,t-b),(x,t-2*b),(x+a,t-b),(x,t)]),tone(c,.55))]
    if cren:
        i=.55;p.append((P([(x-a*i,t-b),(x,t-b-b*i),(x+a*i,t-b),(x,t-b+b*i)]),tone(c,-.65)))
        for X,Y in((x-a+.7,t-b),(x+a-.7,t-b),(x,t-.3)):p+=[(P(R(X-.8,Y-1.5,.8,1.9)),tone(c,.6)),(P(R(X,Y-1.5,.8,1.9)),tone(c,-.15))]
    return p
DOOR=(P([(5,10.4),(6.4,11.1),(6.4,14),(5,13.3)]),DARK)
def tower(c):return comp(box(8,14.9,4.4,7.6,c)+[DOOR])
def ruined_tower(c):
    p=[(P([(3.6,8.6),(4.8,7),(5.8,9.2),(7,8.2),(8,10.6),(8,14.9),(3.6,12.7)]),tone(c,.05)),(P([(8,10.6),(9.2,8.4),(10.4,9.8),(11.4,6.2),(12.4,5.6),(12.4,12.7),(8,14.9)]),tone(c,-.45)),(P([(4.8,7),(8,5.6),(11.4,6.2),(10.4,9.8),(9.2,8.4),(8,10.6),(7,8.2),(5.8,9.2)]),tone(c,-.72)),(P([(4.8,7),(5.8,9.2),(5.2,9.3),(4.2,7.8)]),tone(c,.6)),(P([(11.4,6.2),(12.4,5.6),(11.6,8),(10.7,9.2)]),tone(c,.5))]
    return comp(p+[DOOR])
def walls(c):return [(P([(2.6,7.6),(8,10.2),(8,14.6),(2.6,12)]),tone(c,0)),(P([(8,10.2),(13.4,7.6),(13.4,12),(8,14.6)]),tone(c,-.5)),(P([(2.6,7.6),(8,5),(13.4,7.6),(8,10.2)]),tone(c,-.25))]
def keep(c):return comp(box(8,8.8,2,4,c)+walls(c)+box(3,12.4,2,6.4,c)+box(13,12.4,2,6.4,c)+box(8,15,2,6,c))
def ruined_keep(c):
    rub=[(P([(11,12.2),(12.6,10.4),(15,11.2),(15,13),(12.6,14.2)]),tone(c,-.4)),(P([(11,12.2),(12.6,10.4),(15,11.2),(13,12.2)]),tone(c,.35))]
    w=walls(c);w[1]=(P([(8,10.2),(9.6,9.4),(10.4,11),(12,11.2),(13.4,12),(8,14.6)]),tone(c,-.5));w[2]=(P([(2.6,7.6),(8,5),(10,6.4),(9.6,9.4),(8,10.2)]),tone(c,-.45))
    return comp(w+box(3,12.4,2,6.4,c)+rub+box(8,15,2,3.6,c,0))
def relic_keep():
    g=NEUTRAL
    return comp(box(8,9.4,2.4,5.6,GOLD)+walls(g)+box(3,12.4,2,6.4,g)+box(13,12.4,2,6.4,g)+box(8,15,2,6,g))
def gate(op):
    g=NEUTRAL;p=[(P([(4,5.5),(12,8.5),(12,10.5),(4,7.5)]),tone(g,-.1)),(P([(4,5.5),(5.4,4.8),(13.4,7.8),(12,8.5)]),tone(g,.5))]
    if not op:
        bars=[[(x,6+(x-4)*.375),(x+.7,6.26+(x-4)*.375),(x+.7,11.8+(x-4)*.375),(x,11.6+(x-4)*.375)] for x in(5.6,7.6,9.6)]
        p=[(P([(4,6),(12,9),(12,14.6),(4,11.6)]),tone(WOOD,-.2)),(P(*bars),tone(WOOD,-.6))]+p
    return comp(box(3.4,11.6,2.2,7.2,g)+p+box(12.6,15,2.2,7.2,g))
def bridge():
    g=NEUTRAL
    return comp([(P([(1,7.5),(10.5,12.5),(10.5,14.8),(8.4,13.7),(7.2,11.8),(5.4,10.9),(4.2,11.4),(1,9.8)]),tone(g,-.1)),(P([(1,7.5),(5.5,5),(15,10),(10.5,12.5)]),tone(g,.45)),(P([(10.5,12.5),(15,10),(15,12.3),(10.5,14.8)]),tone(g,-.5)),(P([(2.6,7.5),(5.5,5.9),(13.4,10),(10.5,11.6)]),tone(WOOD,.1))])
def dungeon():
    g=C('9C9DA6')
    lintel=[(P([(1,4.6),(13,8.6),(13,11),(1,7)]),tone(g,.12)),(P([(1,4.6),(3.4,3.4),(15.2,7.4),(13,8.6)]),tone(g,.6)),(P([(13,8.6),(15.2,7.4),(15.2,9.8),(13,11)]),tone(g,-.45))]
    return comp([(P([(4,7),(11,9.6),(11,14),(4,11.4)]),DARK)]+box(3.2,12.4,1.7,5.5,g,0)+box(12,15,1.7,5.5,g,0)+lintel)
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
def build(base,out,realms,ruins):
    im=Image.open(base).convert('RGBA')
    put=lambda x,y,i:im.paste(i,(x,y))
    for n,c in enumerate(realms):
        put(n*16,0,tower(c));put(n*16,16,keep(c))
        if ruins:put(n*16,128,ruined_tower(c));put(n*16,144,ruined_keep(c))
    for n,(a,b) in enumerate(((HIB,ALB),(MID,HIB),(ALB,MID),(NEUTRAL,NEUTRAL))):
        for r,k in enumerate((1,.8,.6)):put(n*16,32+r*16,swords(a,b,k))
    put(80,0,gate(0));put(96,0,gate(1));put(112,0,impasse())
    put(80,16,dungeon());put(96,16,relic_keep());put(112,16,fire());put(112,32,bridge())
    put(96,96,fire(32,3,1,1.6))
    tga(out,im)
A='assets/tokazerk/'
build('../isles/map_icons.tga',A+'tokazerk_map_icons_3d_nf.tga',(NEUTRAL,HIB,MID,ALB),True)
build(A+'map_icons.tga',A+'tokazerk_map_icons_3d_of.tga',(NEUTRAL,HIB,MID,ALB,GOLD),False)
