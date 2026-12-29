"""Draws the player pointer of the map window and the warmaps.

Usage: python3 assets/psd-files/tokazerk/build_map_pointer.py

The client turns the picture around its centre, so the cell is square and the arrow points up.
Pink was measured against all zone maps: it is the colour that stays far from snow, lava,
grass, water and dark forest. The dark line keeps the
shape clear. A light rim around it does not work: the client turns without smoothing and
a thin rim falls apart into dots.

Options/MapPointer has the arrow in pink and red and the old red drop. All use the same file name and
cell, so an option is only one image to copy. The sources are the pictures tokazerk_map_pointer_*.svg.
"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
from svgkit import *
PINK,RED,DARK=(255,43,214),(255,0,0),(11,11,11)  # RED: colour of the old drop
N,LINE=19,1.8  # cell size, width of the dark line

def pointer(a,colour):
    c=N/2;r=c-LINE-.4
    p=[(c,c-r),(c+r*.8,c+r*.92),(c,c+r*.48),(c-r*.8,c+r*.92)]
    a.L('Line').line(p,DARK,2*LINE,True);a.L('Arrow').path(poly_d(p),colour)
def drop(a,colour):
    a.L('Drop').path('M8.98 3.2C9.7 3.2 10 3.9 10.3 5C10.7 6.5 11.4 7.4 12.3 8.5C13.1 9.5 13.35 10.1 13.35 11.1C13.35 13.6 11.5 15.35 9 15.35C6.5 15.35 4.65 13.6 4.65 11.1C4.65 10.1 4.9 9.5 5.7 8.5C6.6 7.4 7.3 6.5 7.7 5C8 3.9 8.3 3.2 8.98 3.2Z'+dot_d(9,11,2.1),colour,True)
def save(folder,name,draw,colour):
    p=folder+'assets/tokazerk/tokazerk_map_pointer.tga';os.makedirs(os.path.dirname(p),exist_ok=True)
    a=Atlas('tokazerk_map_pointer_'+name,(32,32));a.cell('pointer',0,0,N,N);draw(a,colour);q=a.render();tga(p,q.flat());psd(f'{HERE}{a.name}.psd',q)
save('','pink',pointer,PINK);save('Options/MapPointer/pink/','pink',pointer,PINK);save('Options/MapPointer/red/','red',pointer,RED);save('Options/MapPointer/red_classic/','red_classic',drop,RED)
