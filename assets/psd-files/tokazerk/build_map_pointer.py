"""Draws the player pointer of the map window and the warmaps.

Usage: python3 assets/psd-files/tokazerk/build_map_pointer.py

The client turns the picture around its centre, so the cell is square and the arrow points up.
Pink was measured against all zone maps: it is the colour that stays far from snow, lava,
grass, water and dark forest. The dark line keeps the
shape clear. A light rim around it does not work: the client turns without smoothing and
a thin rim falls apart into dots.

Options/MapPointer has the arrow in pink and red and the old red drop. All use the same file name and
cell, so an option is only one image to copy.
"""
import os,struct
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
from PIL import Image,ImageDraw
S=16  # supersampling
PINK,RED,DARK=(255,43,214),(255,0,0),(11,11,11)  # RED: colour of the old drop
N,LINE=19,1.8  # cell size, width of the dark line

def pointer(colour):
    c=N/2;r=c-LINE-.4
    p=[(x*S,y*S) for x,y in((c,c-r),(c+r*.8,c+r*.92),(c,c+r*.48),(c-r*.8,c+r*.92))]
    def grown(k):
        m=Image.new('L',(N*S,N*S));d=ImageDraw.Draw(m);k*=S
        d.polygon(p,fill=255);d.line(p+p[:2],fill=255,width=round(2*k),joint='curve')
        for x,y in p:d.ellipse([x-k,y-k,x+k,y+k],fill=255)
        return m
    im=Image.new('RGBA',(N*S,N*S),(0,0,0,0))
    for c,k in((DARK,LINE),(colour,0)):im.paste(c+(255,),(0,0),grown(k))
    return im.convert('RGBa').resize((N,N),Image.BOX).convert('RGBA')
def tga(p,im):
    px=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes('raw','BGRA')
    open(p,'wb').write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,*im.size,32,8)+px+bytes(8)+b'TRUEVISION-XFILE.\0')
def save(folder,im):
    p=folder+'assets/tokazerk/tokazerk_map_pointer.tga';os.makedirs(os.path.dirname(p),exist_ok=True)
    a=Image.new('RGBA',(32,32),(0,0,0,0));a.paste(im,((N-im.width)//2,(N-im.height)//2));tga(p,a)
pink=pointer(PINK)
drop=Image.open('assets/tokazerk/map_icons.tga').convert('RGBA').crop((98,81,111,94))
save('',pink);save('Options/MapPointer/pink/',pink);save('Options/MapPointer/red/',pointer(RED));save('Options/MapPointer/red_classic/',drop)
