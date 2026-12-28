"""Draws the logo texture for Interface Elements from the transparent banner.

Usage: python3 assets/psd-files/tokazerk/build_logo.py

Source is docs/images/logo/tokazerk-banner-transparent.png. The client draws the picture 1:1, so it is
scaled here to its final height. If the printed size changes, update tokazerk_logo in TokaZerkStyles.xml.
"""
import os,struct
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
from PIL import Image

HEIGHT=72
SHEET=(256,128) # powers of two, otherwise the client shows cyan

def tga(p,im):
    px=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes('raw','BGRA')
    open(p,'wb').write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,*im.size,32,8)+px+bytes(8)+b'TRUEVISION-XFILE.\0')

if __name__=='__main__':
    im=Image.open('docs/images/logo/tokazerk-banner-transparent.png').convert('RGBA')
    im=im.crop(im.getbbox())
    im=im.convert('RGBa').resize((round(im.width*HEIGHT/im.height),HEIGHT),Image.LANCZOS).convert('RGBA')
    assert im.width<=SHEET[0]
    sheet=Image.new('RGBA',SHEET,(0,0,0,0));sheet.paste(im,(0,0))
    tga('assets/tokazerk/tokazerk_logo.tga',sheet)
    print('tokazerk_logo',*im.size)
