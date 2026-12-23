"""Draws the round floating bars and writes their windows.

Usage: python3 assets/psd-files/tokazerk/build_round_bars.py

The client always draws the end caps of a normal bar, even at 0 %. These bars are
finished pictures instead, one per level, so level 0 is really empty.
The windows are made from the ones in Options/FloatingBars/square: change those and run
this again. It writes the main folder and both variants in Options/TargetWindow.
"""
import os,re,struct
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
from PIL import Image,ImageDraw
K=8  # supersampling
C=lambda h,a=255:tuple(int(h[i:i+2],16) for i in(0,2,4))+(a,)
DARK,LIGHT=C('000000',213),C('000000',83)
H=1024
# window written: (old template, new template, texture, x, texture width, bar width, height, fill, track, track at level 0)
BARS={
 'custom2_window':('tokazerk_target_blue_light_21','tokazerk_round_target',0,256,200,21,C('1F4169'),LIGHT,False),
 'Options/TargetWindow/purple/custom2_window':('tokazerk_target_blue_light_21','tokazerk_round_target_purple',0,256,200,21,C('800080'),LIGHT,False),
 'custom5_window':('tokazerk_health_21','tokazerk_round_health',0,512,300,21,C('721010'),DARK,True),
 'custom16_window':('tokazerk_target_19','tokazerk_round_endurance',0,256,200,19,C('0B6132'),DARK,True),
 'custom17_window':('tokazerk_power_19','tokazerk_round_power',0,256,200,19,C('F1D032'),DARK,True),
 'float_level_exp_window':('tokazerk_xp_level_13','tokazerk_round_xp_level',0,256,148,13,C('1F4169'),LIGHT,True),
 'float_realm_exp_window':('tokazerk_xp_realm_13','tokazerk_round_xp_realm',0,256,148,13,C('9F5627',180),LIGHT,True),
 'float_champ_exp_window':('tokazerk_xp_champion_13','tokazerk_round_xp_champion',0,256,148,13,C('1C7507'),LIGHT,True)}
def bar(w,W,h,c):
    m=Image.new('L',(W*K,h*K))
    if w>0:ImageDraw.Draw(m).rounded_rectangle((0,0,w*K-1,h*K-1),min(4,w/2)*K,fill=255)
    m=m.resize((W,h),Image.BOX);i=Image.new('RGBA',(W,h),c[:3]+(0,));i.putalpha(m.point(lambda v:v*c[3]//255));return i
def tga(p,im):
    px=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes('raw','BGRA')
    open(p,'wb').write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,*im.size,32,8)+px+bytes(8)+b'TRUEVISION-XFILE.\0')
STY='TokaZerkStyles.xml';SRC='Options/FloatingBars/square/'
for win,(old,new,x,tw,W,h,fill,track,empty) in BARS.items():
    n=min(H//h,101);im=Image.new('RGBA',(tw,H),(0,0,0,0))
    for l in range(n):
        i=bar(W,W,h,track) if l or empty else Image.new('RGBA',(W,h),(0,0,0,0))
        im.paste(Image.alpha_composite(i,bar(W*l/(n-1),W,h,fill)),(x,l*h))
    tga(f'assets/tokazerk/{new}.tga',im)
    s=open(SRC+os.path.basename(win)+'.xml','rb').read().decode('latin-1')
    def swap(m):
        b=m[1]
        if f'>{old}<' not in b:return m[0]
        b=re.sub(r'[ \t]*<Width>\d+</Width>\r?\n','',b.replace(f'>{old}<',f'>{new}<'))
        return '<StatusIconDef>'+b+'</StatusIconDef>'
    t,k=re.subn(r'<StatusBarDef>(.*?)</StatusBarDef>',swap,s,flags=re.S);assert new in t,win
    head=f"""    <Texture>
        <Name>{new}</Name>
        <File>custom/assets/tokazerk/{new}.tga</File>
    </Texture>


    <StatusIconTemplate>
        <Name>{new}</Name>
        <TextureName>{new}</TextureName>
        <TextureStart>
            <X>{x}</X>
            <Y>0</Y>
        </TextureStart>
        <Width>{W}</Width>
        <Height>{h}</Height>
        <MaxLevels>{n}</MaxLevels>
        <Horizontal>false</Horizontal>
    </StatusIconTemplate>


"""
    c=open(STY,'rb').read().decode('latin-1');nl='\r\n' if '\r\n' in c else '\n'
    if f'<Name>{new}<' not in c:  # new templates go to the end of the shared file
        k=c.rindex('</Root_Element>');open(STY,'wb').write((c[:k]+head.replace('\n',nl)+c[k:]).encode('latin-1'))
    for o in [win]+(['Options/TargetWindow/blue(TokaZerk)/custom2_window'] if win=='custom2_window' else []):open(o+'.xml','wb').write(t.encode('latin-1'))
    print(win,n,'levels')
