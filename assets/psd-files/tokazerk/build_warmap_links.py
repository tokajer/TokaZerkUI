"""Draws the keep links of the New Frontiers warmaps and their switch.

Usage: python3 assets/psd-files/tokazerk/build_warmap_links.py

Each image is 512 x 512 and holds the map area twice: switched off (only the round switch)
and switched on (switch and lines). All positions are window coordinates, the map area
starts at x 38. The keep positions are fixed in the client and were measured in the game.
"""
import os,struct
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
from PIL import Image,ImageDraw
S=8  # supersampling
GOLD,RED,TEAL,SILVER,DARK=(226,184,98),(194,47,47),(56,165,157),(204,205,210),(11,11,11)
# start: keep both routes begin at; gold, red: the keeps after it; the last keep of a route opens two milegates
MAPS={
 'alb':dict(size=(256,384),switch=(276,57),start=(76,21),
  gold=[(67,113),(88,216),(175,228)],goldgates=[(238,154),(230,204)],
  red=[(158,39),(137,165),(123,312)],redgates=[(71,313),(104,343)]),
 'hib':dict(size=(256,384),switch=(150,57),start=(258,19),
  gold=[(265,103),(269,206),(140,228)],goldgates=[(84,162),(84,209)],
  red=[(175,31),(198,167),(210,343)],redgates=[(260,312),(233,344)]),
 'mid':dict(size=(384,256),switch=(150,57),start=(56,222),
  gold=[(188,224),(272,228),(265,101)],goldgates=[(179,34),(218,34)],
  red=[(59,138),(205,159),(354,185)],redgates=[(392,195),(364,233)]),
}
def dot(d,x,y,r,c):d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=c)
def line(d,p,w,c):
    d.line([(x*S,y*S) for x,y in p],fill=c,width=round(w*S),joint='curve')
    for x,y in(p[0],p[-1]):dot(d,x,y,w/2,c)
def dashes(p,on=5,off=3):
    """splits a straight line into dashes"""
    (x0,y0),(x1,y1)=p;n=((x1-x0)**2+(y1-y0)**2)**.5;t=0
    at=lambda t:(x0+(x1-x0)*t/n,y0+(y1-y0)*t/n)
    while t<n:yield [at(t),at(min(t+on,n))];t+=on+off
def switch(d,x,y,c):
    dot(d,x,y,11,c);dot(d,x,y,10,DARK)
    p=[(x-5,y+4),(x-2,y-4),(x+5,y+1)]
    line(d,p,1.3,c)
    for q in p:dot(d,*q,2.3,c)
def layer(m,on):
    w,h=m['size'];im=Image.new('RGBA',(w*S,h*S),(0,0,0,0));d=ImageDraw.Draw(im)
    o=lambda p:(p[0]-38,p[1])
    if on:
        parts=[]
        for r,c in(('gold',GOLD),('red',RED)):
            keeps=[o(p) for p in [m['start']]+m[r]]
            parts+=[(q,1.6,SILVER) for g in m[r+'gates'] for q in dashes((keeps[-1],o(g)))]+[(keeps,2.2,c)]
        for p,w_,c in parts:line(d,p,w_+2,DARK)
        for p,w_,c in parts:line(d,p,w_,c)
    switch(d,*o(m['switch']),TEAL if on else SILVER)
    return im.convert('RGBa').resize((w,h),Image.BOX).convert('RGBA')
def tga(p,im):
    px=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes('raw','BGRA')
    open(p,'wb').write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,*im.size,32,8)+px+bytes(8)+b'TRUEVISION-XFILE.\0')
for r,m in MAPS.items():
    w,h=m['size'];im=Image.new('RGBA',(512,512),(0,0,0,0))
    im.paste(layer(m,0),(0,0));im.paste(layer(m,1),(256,0) if h>w else (0,256))
    tga(f'warmap/{r}/links_{r}.tga',im)
