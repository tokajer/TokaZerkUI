"""Draws the round floating bars and writes their windows.

Usage: python3 assets/psd-files/tokazerk/build_round_bars.py

The client always draws the end caps of a normal bar, even at 0 %. These bars are
finished pictures instead, one per level, so level 0 is really empty. Every picture is
drawn as SVG (svg/textures) and rendered from it, see svgkit.py.
The windows are made from the ones in Options/FloatingBars/square: change those and run
this again. It writes the main folder, both variants in Options/TargetWindow, the
purple Summary and Options/Summary/Compact, Options/PetWindow, Options/FloatingBars/Medium
and Small, Options/Experience/Compact, Options/GroupWindow, Options/GroupHelper and Options/floatTargetWindow, whose sources are their own square folders.
Options/BarColors gets the pictures of the own bars in other colours (OWN_BARS in svgkit.py), so run
build_textures.py first when its bars change. The same goes for Options/Colorblind (colourblind in svgkit.py).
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
 'target_wide':(512,500,21,BLUE,LIGHT,False),'target_compact':(128,120,13,BLUE,LIGHT,False),'target_9':(128,125,9,RED,DARK,True),
 'health':(512,300,21,RED,DARK,True),'endurance':(256,200,19,GREEN,DARK,True),'power':(256,200,19,YELLOW,DARK,True),
 'xp_level':(256,148,13,BLUE,LIGHT,True),'xp_realm':(256,148,13,C('9F5627',180),LIGHT,True),'xp_champion':(256,148,13,C('1C7507'),LIGHT,True),
 'health_23':(256,200,23,RED,DARK,True),'endurance_11':(256,200,11,GREEN,DARK,True),'power_11':(256,200,11,YELLOW,DARK,True),
 'health_9':(128,125,9,RED,DARK,True),'endurance_9':(128,125,9,C('1C7507'),DARK,True),'power_9':(128,125,9,YELLOW,DARK,True),
 'tile_health':(128,100,21,RED,DARK,True),'tile_endurance':(128,100,9,C('1C7507'),DARK,True),'tile_power':(128,100,9,YELLOW,DARK,True),
 'group_health':(256,235,17,RED,DARK,True),'pet_health':(256,200,21,RED,DARK,True),
 'group_tile':(128,120,21,RED,DARK,True),'group_slim':(256,140,17,RED,DARK,True),'group_power':(128,120,9,YELLOW,DARK,True),'group_endurance':(128,120,9,C('1C7507'),DARK,True),
 'health_13':(256,200,13,RED,DARK,True),'endurance_13':(256,200,13,GREEN,DARK,True),'power_13':(256,200,13,YELLOW,DARK,True),
 'health_small':(128,125,11,RED,DARK,True),'endurance_small':(128,125,11,GREEN,DARK,True),'power_small':(128,125,11,YELLOW,DARK,True),
'endurance_half':(128,99,9,GREEN,DARK,True),'power_half':(128,99,9,YELLOW,DARK,True),
 'tab_health':(128,98,13,RED,DARK,True),'tab_endurance':(32,30,13,C('1C7507'),DARK,True),'tab_power':(64,46,13,YELLOW,DARK,True)}
# inverted health bars: only the missing health is drawn, 100 % is invisible, level 0 (dead) is dark. (texture width, bar width, height)
INVERTED={f'tokazerk_{s}_{n}_inverted':(s,*v) for s in('round','square') for n,v in(('group_tile',(128,120,21)),('group_slim',(256,140,17)),('group_health',(256,235,17)),('tile_health',(128,100,21)))}
# Status variants: the normal bar, over it a full bar per group_status level (STATUS_FILL in svgkit.py),
# over that an opaque field for the missing health, so the length stays right
STATUS_BARS={'tile':100,'gtile':120}   # Group Helper, tiles of the floating group: bar width
STATUS_FRAMES={'tokazerk_tile_frame_status':(106,45),'tokazerk_healer_frame_status':(64,64),
 'tokazerk_g128_frame_status':(128,43),'tokazerk_g158_frame_status':(158,43),'tokazerk_g128b_frame_status':(128,49)}
SHAPES=('round','square')
# window written: {template in the square window: round template}
T='tokazerk_own_target_21'
WINDOWS={
 'custom2_window':{T:'target'},'Options/TargetWindow/blue(TokaZerk)/custom2_window':{T:'target'},'Options/TargetWindow/purple/custom2_window':{T:'target_purple'},
 'custom5_window':{'tokazerk_own_health_21':'health'},'custom16_window':{'tokazerk_own_endurance_19':'endurance'},'custom17_window':{'tokazerk_own_power_19':'power'},
 'float_level_exp_window':{'tokazerk_xp_level_13':'xp_level'},'float_realm_exp_window':{'tokazerk_xp_realm_13':'xp_realm'},'float_champ_exp_window':{'tokazerk_xp_champion_13':'xp_champion'},
 'summary':{T:'target','tokazerk_own_health_23':'health_23','tokazerk_own_endurance_11':'endurance_11','tokazerk_own_power_11':'power_11'},
 'Options/Summary/Compact/summary':{T:'target','tokazerk_own_health_13':'health_13','tokazerk_own_endurance_9':'endurance_half','tokazerk_own_power_9':'power_half'},
 'Options/Summary/purple/summary':{T:'target_purple','tokazerk_own_health_23':'health_23','tokazerk_own_endurance_11':'endurance_11','tokazerk_own_power_11':'power_11'},
 'Options/Summary/Compact/purple/summary':{T:'target_purple','tokazerk_own_health_13':'health_13','tokazerk_own_endurance_9':'endurance_half','tokazerk_own_power_9':'power_half'},
 'new_summary_window':{'tokazerk_own_health_9':'health_9','tokazerk_own_target_9':'target_9','tokazerk_own_endurance_9':'endurance_9','tokazerk_own_power_9':'power_9'},
 'custom7_window':{'tokazerk_health_21':'tile_health','tokazerk_endurance_9':'tile_endurance','tokazerk_power_9':'tile_power'},
 'new_group_window':{'tokazerk_health_17':'group_health'},'minipet_window':{'tokazerk_health_21':'pet_health'},
 **{f'Options/GroupWindow/{d}/new_group_window':{'tokazerk_health_21':'group_tile','tokazerk_health_17':'group_slim','tokazerk_power_9':'group_power','tokazerk_endurance_9':'group_endurance'} for d in('Healer','Columns','Rows','Slim')},
 'Options/PetWindow/Small/minipet_window':{'tokazerk_health_21':'pet_health'},'Options/PetWindow/Wide/minipet_window':{'tokazerk_health_21':'pet_health'},
 'float_target_window':{T:'target'},'Options/floatTargetWindow/Wide/float_target_window':{T:'target_wide'},'Options/floatTargetWindow/Compact/float_target_window':{'tokazerk_own_target_13':'target_compact'},
 **{f'Options/FloatingBars/{d}/{w}_window':{a:b} for d,l in(('Medium',(('custom5','tokazerk_own_health_13','health_13'),('custom16','tokazerk_own_endurance_13','endurance_13'),('custom17','tokazerk_own_power_13','power_13'))),
  ('Small',(('custom5','tokazerk_own_health_11','health_small'),('custom16','tokazerk_own_endurance_11','endurance_small'),('custom17','tokazerk_own_power_11','power_small')))) for w,a,b in l},
 **{f'Options/Experience/Compact/float_{w}_exp_window':{f'tokazerk_xp_{n}_13':f'xp_{n}'} for w,n in(('level','level'),('realm','realm'),('champ','champion'))},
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
def inverted(item):
    name,(shape,tw,W,h)=item;a=Atlas(name,(tw,H));a.L('Fill');n=min(H//h,101)
    for l in range(n):
        x=W*l/(n-1)
        if x<W:
            with a.L('Fill').clip(x,l*h,W-x,h):
                c=C('2A0808') if l==0 else RED
                bar(a.L('Fill'),l*h,W,h,c) if shape=='round' else a.L('Fill').path(rect_d(0,l*h,W,h),c)
    print(export(a),n,'levels')
each(inverted,INVERTED.items())
def shaped(a,shape,y,w,h,c):
    bar(a.L('Fill'),y,w,h,c) if shape=='round' else a.L('Fill').path(rect_d(0,y,w,h),c)
def status(item):
    shape,(tile,width)=item
    a=Atlas(f'tokazerk_{shape}_{tile}_status',(128,2048))
    for l,c in STATUS_FILL.items():shaped(a,shape,l*21,width,21,C(c))
    print(export(a))
    a=Atlas(f'tokazerk_{shape}_{tile}_missing',(128,H));n=H//21
    for l in range(n):
        x=width*l/(n-1)
        if x<width:
            with a.L('Fill').clip(x,l*21,width-x,21):shaped(a,shape,l*21,width,21,C('2A0808' if l==0 else '000000'))
    print(export(a),n,'levels')
each(status,[(s,v) for s in SHAPES for v in STATUS_BARS.items()])
def frame(item):
    name,(w,h)=item;a=Atlas(name,(256 if w>128 else 128,2048))
    for l,c in STATUS_FRAME.items():rr(a,'Rahmen',0,l*h,w,h,6,C(c),3)
    print(export(a))
each(frame,STATUS_FRAMES.items())
print(own_colours('.'),'pictures in other colours')
print(colourblind('.'),'pictures for the colour-blind mode')
STY='TokaZerkStyles.xml';SRC='Options/FloatingBars/square/'
rd=lambda p:open(p,'rb').read().decode('latin-1')
def wr(p,t):open(p,'wb').write(t.encode('latin-1'))
for new,W,h in[*(('tokazerk_round_'+k,v[1],v[2]) for k,v in BARS.items()),*((k,v[2],v[3]) for k,v in INVERTED.items()),*((f'tokazerk_{s}_{b}_{k}',w,21) for s in SHAPES for b,w in STATUS_BARS.items() for k in('status','missing')),*((k,*v) for k,v in STATUS_FRAMES.items())]:
    n=STATUS_LEVELS if new.endswith('_status') else min(H//h,101)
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
def convert(text,names,prefix='tokazerk_round_'):
    def swap(m):
        b=m[1];old=re.search('<TemplateName>(.*?)<',b)[1]
        if old not in names:return m[0]
        return '<StatusIconDef>'+re.sub(r'[ \t]*<Width>\d+</Width>\r?\n','',b.replace(f'>{old}<',f'>{prefix}{names[old]}<'))+'</StatusIconDef>'
    # the colour-only layers (_top) are for the square bars, a round bar is one picture
    text=re.sub(r'\s*<StatusBarDef>(?:(?!</StatusBarDef>).)*?_top</TemplateName>.*?</StatusBarDef>','',text,flags=re.S)
    return re.sub(r'<StatusBarDef>(.*?)</StatusBarDef>',swap,text,flags=re.S)
for win,names in WINDOWS.items():
    # a square folder beside the window is its own source, otherwise Options/FloatingBars/square
    # (Options/Summary/Compact/purple uses the one of Compact)
    d=os.path.dirname(win);own=[p for p in(f'{x}/square/{os.path.basename(win)}.xml' for x in(d,os.path.dirname(d)) if x) if os.path.exists(p)]
    src=own[0] if own else SRC+os.path.basename(win)+'.xml'
    wr(win+'.xml',convert(rd(src),names))
# the inverted windows, round and square, from the square window of each variant
for v,health in(('GroupHelper',{'tokazerk_health_21':'tile_health'}),('List',{'tokazerk_health_17':'group_health'}),('Healer',{'tokazerk_health_21':'group_tile'}),('Columns',{'tokazerk_health_21':'group_tile'}),('Rows',{'tokazerk_health_21':'group_tile'}),('Slim',{'tokazerk_health_17':'group_slim'})):
    helper=v=='GroupHelper';win='custom7_window.xml' if helper else 'new_group_window.xml';base='Options/GroupHelper' if helper else f'Options/GroupWindow/{v}'
    src=rd(SRC+win if helper or v=='List' else f'{base}/square/{win}')
    for shape,folder in(('round',''),('square','square/')):
        t=convert(src,{k:n+'_inverted' for k,n in health.items()},f'tokazerk_{shape}_')
        if shape=='round':t=convert(t,{f'tokazerk_{k}_9':('tile_' if helper else 'group_')+k for k in('power','endurance')})
        d=f'{base}/Inverted/{folder}';os.makedirs(d,exist_ok=True);wr(d+win,t)
# the variants with status colours, round and square
def icon(x,y,template,adapter,name=''):
    return f'''


        <StatusIconDef>{name and f'''
            <ControlId>{name}</ControlId>'''}
            <Position>
                <X>{x}</X>
                <Y>{y}</Y>
            </Position>
            <Alignment>
                <TopLeft>true</TopLeft>
            </Alignment>
            <TemplateName>{template}</TemplateName>
            <AdapterName>{adapter}</AdapterName>
        </StatusIconDef>'''
xy=lambda b:(re.search(r'<X>(\d+)<',b)[1],re.search(r'<Y>(\d+)<',b)[1])
def after(text,tag,find,add):
    # add(x, y, member) behind each of the eight elements of this kind
    def put(m):
        i=re.search(r'group_health(\d)<',m[0]);return m[0]+add(*xy(m[0]),i and i[1]).replace('\n','\r\n' if '\r\n' in text else '\n')
    t,n=re.subn(rf'<{tag}>(?:(?!</{tag}>).)*?>{find}</TemplateName>\s*<AdapterName>group_health\d<.*?</{tag}>',put,text,flags=re.S);assert n==8,(find,n);return t
def bars(text,shape,tile,times=1):
    # times=2 for windows that start at alpha 68: one layer would let the red bar and the status colour shine through
    return after(text,'StatusBarDef','tokazerk_health_21',lambda x,y,i:''.join(icon(x,y,f'tokazerk_{shape}_{tile}_{k}',a+i,f'member_{i}_{k}' if times==1 else '') for k,a in(('status','group_status'),('missing','group_health')) for _ in range(times)))
def write_status(base,win,text,names,make):
    for shape,folder in(('round',''),('square','square/')):
        t=make(text,shape)
        if shape=='round':t=convert(t,names)
        d=f'{base}/Status/{folder}';os.makedirs(d,exist_ok=True);wr(d+win,t)
write_status('Options/GroupHelper','custom7_window.xml',rd(SRC+'custom7_window.xml'),WINDOWS['custom7_window'],
    lambda t,shape:bars(after(t,'StatusIconDef','tokazerk_group_warning',lambda x,y,i:icon(x,y,'tokazerk_tile_frame_status','group_status'+i,f'member_{i}_frame_status')),shape,'tile'))
def group_frames(text,template):
    # the frame belongs to the field below the click area of the member
    for m in re.findall(r'<InvisibleButtonDef>.*?</InvisibleButtonDef>',text,re.S):
        i=re.search(r'SelectGroupMember(\d)',m)
        if not i:continue
        x,y=xy(m);f=re.compile(rf'(<FullResizeImageDef>\s*<Position>\s*<X>{x}</X>\s*<Y>{y}</Y>(?:(?!</FullResizeImageDef>).)*?>tokazerk_field<.*?</FullResizeImageDef>)',re.S)
        text,n=f.subn(lambda k:k[1]+icon(x,y,template,'group_status'+i[1]).replace('\n','\r\n' if '\r\n' in text else '\n'),text);assert n==1,(x,y,n)
    return text
for v,template in(('Healer','tokazerk_g128_frame_status'),('Columns','tokazerk_g158_frame_status'),('Rows','tokazerk_g128b_frame_status')):
    base=f'Options/GroupWindow/{v}'
    write_status(base,'new_group_window.xml',rd(f'{base}/square/new_group_window.xml'),WINDOWS[base+'/new_group_window'],lambda t,shape:bars(group_frames(t,template),shape,'gtile',2))
# Healers Helper: only the frame, the colour of the tile already shows the health
os.makedirs('Options/HealersHelper/Status',exist_ok=True)
wr('Options/HealersHelper/Status/custom10_window.xml',after(rd('custom10_window.xml'),'StatusIconDef','tokazerk_healer_tile',lambda x,y,i:icon(x,y,'tokazerk_healer_frame_status','group_status'+i)))
