"""Draws the round floating bars and writes their windows.

Usage: python3 assets/psd-files/tokazerk/build_round_bars.py

The client always draws the end caps of a normal bar, even at 0 %. These bars are
finished pictures instead, one per level, so level 0 is really empty. Every picture is
drawn as SVG (svg/textures) and rendered from it, see svgkit.py.
The windows are made from the ones in Options/FloatingBars/square: change those and run
this again. It writes the main folder, both variants in Options/TargetWindow, the
purple Summary and Options/Summary/Compact, Options/PetWindow and
Options/floatTargetWindow/Buttons, whose sources are their own square folders.
"""
import os,re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
from svgkit import *
DARK,LIGHT=C('000000',213),C('000000',83)
H=1024
# template: (texture width, bar width, height, fill, track, track at level 0)
BLUE,GREEN,RED,YELLOW=C('1F4169'),C('0B6132'),C('721010'),C('F1D032')
BARS={
 'target':(256,200,21,BLUE,LIGHT,False),'target_purple':(256,200,21,C('800080'),LIGHT,False),
 'health':(512,300,21,RED,DARK,True),'endurance':(256,200,19,GREEN,DARK,True),'power':(256,200,19,YELLOW,DARK,True),
 'xp_level':(256,148,13,BLUE,LIGHT,True),'xp_realm':(256,148,13,C('9F5627',180),LIGHT,True),'xp_champion':(256,148,13,C('1C7507'),LIGHT,True),
 'health_23':(256,200,23,RED,DARK,True),'endurance_11':(256,200,11,GREEN,DARK,True),'power_11':(256,200,11,YELLOW,DARK,True),
 'health_9':(128,125,9,RED,DARK,True),'endurance_9':(128,125,9,C('1C7507'),DARK,True),'power_9':(128,125,9,YELLOW,DARK,True),
 'tile_health':(128,100,21,RED,DARK,True),'tile_endurance':(128,100,9,C('1C7507'),DARK,True),'tile_power':(128,100,9,YELLOW,DARK,True),
 'group_health':(256,235,17,RED,DARK,True),'pet_health':(256,200,21,RED,DARK,True),
 'health_13':(256,200,13,RED,DARK,True),'endurance_half':(128,99,9,GREEN,DARK,True),'power_half':(128,99,9,YELLOW,DARK,True),
 'tab_health':(128,98,13,RED,DARK,True),'tab_endurance':(32,30,13,C('1C7507'),DARK,True),'tab_power':(64,46,13,YELLOW,DARK,True)}
# window written: {template in the square window: round template}
T='tokazerk_target_blue_light_21'
WINDOWS={
 'custom2_window':{T:'target'},'Options/TargetWindow/blue(TokaZerk)/custom2_window':{T:'target'},'Options/TargetWindow/purple/custom2_window':{T:'target_purple'},
 'custom5_window':{'tokazerk_health_21':'health'},'custom16_window':{'tokazerk_target_19':'endurance'},'custom17_window':{'tokazerk_power_19':'power'},
 'float_level_exp_window':{'tokazerk_xp_level_13':'xp_level'},'float_realm_exp_window':{'tokazerk_xp_realm_13':'xp_realm'},'float_champ_exp_window':{'tokazerk_xp_champion_13':'xp_champion'},
 'summary':{T:'target','tokazerk_health_23':'health_23','tokazerk_target_11':'endurance_11','tokazerk_power_11':'power_11'},
 'Options/Summary/Compact/summary':{T:'target','tokazerk_health_13':'health_13','tokazerk_endurance_9':'endurance_half','tokazerk_power_9':'power_half'},
 'Options/Summary/purple/summary':{T:'target_purple','tokazerk_health_23':'health_23','tokazerk_target_11':'endurance_11','tokazerk_power_11':'power_11'},
 'Options/Summary/Compact/purple/summary':{T:'target_purple','tokazerk_health_13':'health_13','tokazerk_endurance_9':'endurance_half','tokazerk_power_9':'power_half'},
 'new_summary_window':{'tokazerk_health_9':'health_9','tokazerk_endurance_9':'endurance_9','tokazerk_power_9':'power_9'},
 'custom7_window':{'tokazerk_health_21':'tile_health','tokazerk_endurance_9':'tile_endurance','tokazerk_power_9':'tile_power'},
 'new_group_window':{'tokazerk_health_17':'group_health'},'minipet_window':{'tokazerk_health_21':'pet_health'},
 'Options/PetWindow/Small/minipet_window':{'tokazerk_health_21':'pet_health'},'Options/PetWindow/Wide/minipet_window':{'tokazerk_health_21':'pet_health'},
 'Options/floatTargetWindow/Buttons/float_target_window':{T:'target'},
 'stats_group_window':{'tokazerk_health_13':'tab_health','tokazerk_endurance_13':'tab_endurance','tokazerk_power_13':'tab_power'}}
def bar(l,y,w,h,c):
    if w>0:l.path(rr_d(0,y,w,h,min(4,h//3,w/2)),c)
def picture(item):
    name,(tw,W,h,fill,track,empty)=item;a=Atlas('tokazerk_round_'+name,(tw,H));n=min(H//h,101)
    for k in('Track','Fill'):a.L(k)
    for l in range(n):
        if l or empty:bar(a.L('Track'),l*h,W,h,track)
        bar(a.L('Fill'),l*h,W*l/(n-1),h,fill)
    print(export(a),n,'levels')
each(picture,BARS.items())
STY='TokaZerkStyles.xml';SRC='Options/FloatingBars/square/'
rd=lambda p:open(p,'rb').read().decode('latin-1')
def wr(p,t):open(p,'wb').write(t.encode('latin-1'))
for name,(tw,W,h,fill,track,empty) in BARS.items():
    new='tokazerk_round_'+name;n=min(H//h,101)
    c=rd(STY);nl='\r\n' if '\r\n' in c else '\n'
    if f'<Name>{new}<' in c:continue
    head=f"""    <Texture>
        <Name>{new}</Name>
        <File>custom/assets/tokazerk/{new}.tga</File>
    </Texture>


    <StatusIconTemplate>
        <Name>{new}</Name>
        <TextureName>{new}</TextureName>
        <TextureStart>
            <X>0</X>
            <Y>0</Y>
        </TextureStart>
        <Width>{W}</Width>
        <Height>{h}</Height>
        <MaxLevels>{n}</MaxLevels>
        <Horizontal>false</Horizontal>
    </StatusIconTemplate>


"""
    # new templates go to the end of the shared file
    k=c.rindex('</Root_Element>');wr(STY,c[:k]+head.replace('\n',nl)+c[k:])
for win,names in WINDOWS.items():
    def swap(m):
        b=m[1];old=re.search('<TemplateName>(.*?)<',b)[1]
        if old not in names:return m[0]
        return '<StatusIconDef>'+re.sub(r'[ \t]*<Width>\d+</Width>\r?\n','',b.replace(f'>{old}<',f'>tokazerk_round_{names[old]}<'))+'</StatusIconDef>'
    # a square folder beside the window is its own source, otherwise Options/FloatingBars/square
    # (Options/Summary/Compact/purple uses the one of Compact)
    d=os.path.dirname(win);own=[p for p in(f'{x}/square/{os.path.basename(win)}.xml' for x in(d,os.path.dirname(d)) if x) if os.path.exists(p)]
    src=own[0] if own else SRC+os.path.basename(win)+'.xml'
    wr(win+'.xml',re.sub(r'<StatusBarDef>(.*?)</StatusBarDef>',swap,rd(src),flags=re.S))
