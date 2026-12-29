"""Draws the logo texture for Interface Elements from the transparent banner.

Usage: python3 assets/psd-files/tokazerk/build_logo.py

Source is docs/images/logo/tokazerk-banner-transparent.svg. The client draws the picture 1:1, so it is
placed here in its final height. If the printed size changes, update tokazerk_logo in TokaZerkStyles.xml.
"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
from svgkit import *

HEIGHT=72
SHEET=(256,128) # powers of two, otherwise the client shows cyan

if __name__=='__main__':
    t=open('docs/images/logo/tokazerk-banner-transparent.svg',encoding='utf-8').read()
    vb,t=re.search(r'<svg[^>]*?viewBox="([^"]*)"[^>]*>(.*)</svg>',t,re.S).groups();t=re.sub(r'<title>.*?</title>','',t)
    w,h=map(int,vb.split()[2:]);box=raster(f'<svg xmlns="{SVGNS}" xmlns:xlink="{XL}" viewBox="{vb}">{t}</svg>',w*2,h*2,1).getbbox()
    x0,y0,x1,y1=(v/2 for v in box);width=round((x1-x0)*HEIGHT/(y1-y0));assert width<=SHEET[0]
    a=Atlas('tokazerk_logo',SHEET);a.cell('logo',0,0,width,HEIGHT)
    a.L('Logo').add(f'<svg x="0" y="0" width="{width}" height="{HEIGHT}" viewBox="{num(x0)} {num(y0)} {num(x1-x0)} {num(y1-y0)}" preserveAspectRatio="none">{t}</svg>')
    print(export(a),width,HEIGHT)
