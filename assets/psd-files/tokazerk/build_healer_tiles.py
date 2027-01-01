"""Writes the windows in Options/HealersHelper/Large and Small, each also as Inverted and with status colours (Status).

Usage: python3 assets/psd-files/tokazerk/build_healer_tiles.py

The pictures come from HEALER_TILES in build_textures.py, keep both in step. The head of the window comes from custom10_window.xml.
Missing templates are added at the end of TokaZerkStyles.xml.
"""
import os,re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
rd=lambda p:open(p,'rb').read().decode('latin-1')
def wr(p,t):open(p,'wb').write(t.encode('latin-1'))
GAP=2
AREA={"Large":70,"Small":43}  # height of the health field, as in HEALER_TILES
# tile width, height; (font, y, height) of name and class; health: font, x, y, width, height; bars: x, y of power and endurance, width, height; number: x, width, font; status symbol x, y
SIZES={'Large':(126,108,('TokaLargeBold',4,14),('TokaSmallBold',19,12),('TokaXLargeBold',38,35,38,16),(3,73,90,120,14),(96,28,'TokaMediumBold'),(6,34)),
       'Small':(96,75,('TokaMediumBold',2,12),('TokaSmallBold',14,12),('TokaLargeBold',26,26,32,14),(3,45,60,90,12),(70,24,'TokaSmallBold'),(4,24))}
pos=lambda x,y:f"""            <Position>
                <X>{x}</X>
                <Y>{y}</Y>
            </Position>
            <Alignment>
                <TopLeft>true</TopLeft>
            </Alignment>
"""
def icon(x,y,t,a):return f"        <StatusIconDef>\n{pos(x,y)}            <TemplateName>{t}</TemplateName>\n            <AdapterName>{a}</AdapterName>\n        </StatusIconDef>\n\n\n"
col=lambda c:"            <Color>\n"+''.join(f"                <{k}>{v}</{k}>\n" for k,v in zip('RGBA',(*c,255)))+"            </Color>\n"
def label(x,y,w,h,f,a,ca):return ''.join(f"        <LabelDef>\n{pos(x+dx,y+dy)}{col((0,)*3 if dx or dy else (255,)*3)}            <FontName>{f}</FontName>\n            <Width>{w}</Width>\n            <Height>{h}</Height>\n            <MaxCharacters>31</MaxCharacters>\n{'' if dx or dy else f'            <ColorAdapter>{ca}</ColorAdapter>'+chr(10)}            <Adapter>{a}</Adapter>\n            <TextCentered>true</TextCentered>\n        </LabelDef>\n\n\n" for dx,dy in((-1,-1),(-1,1),(1,-1),(1,1),(0,0)))
def scalar(x,y,w,h,f,a,c,outline,al='TextCentered'):return ''.join(f"        <ScalarLabelDef>\n{pos(x+dx,y+dy)}            <FontName>{f}</FontName>\n            <Width>{w}</Width>\n            <Height>{h}</Height>\n            <MaxCharacters>4</MaxCharacters>\n{col((0,)*3 if dx or dy else c)}            <Adapter>{a}</Adapter>\n            <{al}>true</{al}>\n            <DontDrawWhenZero>true</DontDrawWhenZero>\n            <DontDrawWhenNegOne>true</DontDrawWhenNegOne>\n        </ScalarLabelDef>\n\n\n" for dx,dy in(((-1,-1),(-1,1),(1,-1),(1,1)) if outline else ())+((0,0),))
def template(name,w,h,levels,sideways):
    t=rd('TokaZerkStyles.xml');nl='\r\n' if '\r\n' in t else '\n'
    if f'<Name>{name}<' in t:return
    o=f"""    <Texture>
        <Name>{name}</Name>
        <File>custom/assets/tokazerk/{name}.tga</File>
    </Texture>


    <StatusIconTemplate>
        <Name>{name}</Name>
        <TextureName>{name}</TextureName>
        <TextureStart>
            <X>0</X>
            <Y>0</Y>
        </TextureStart>
        <Width>{w}</Width>
        <Height>{h}</Height>
        <MaxLevels>{levels}</MaxLevels>
        <Horizontal>{sideways}</Horizontal>
    </StatusIconTemplate>


"""
    k=t.rindex('</Root_Element>');wr('TokaZerkStyles.xml',t[:k]+o.replace('\n',nl)+t[k:])
def window(size,inverted,status):
    W,H,name,cls,hp,bar,num,sym=SIZES[size];low=size.lower();tile=f'tokazerk_healer_{low}'+('_inverted' if inverted else '');hover=f'group_highlight_{low}'
    template(tile,W,H,28,'true');h=f'tokazerk_htile_{low}_';top=h+('topinv' if inverted else 'top')
    if status:
        for k in(h+'base',top):template(k,W,H,28,'true')
        template(h+'status',W,AREA[size],106,'false');template(h+'frame',W,H,106,'false')
    for k in('power','endurance'):template(f'tokazerk_healer_{low}_{k}',*bar[3:],73,'false')
    src=rd('custom10_window.xml').replace('\r\n','\n');i=src.index('        <!-- GROUP MEMBER 1 -->');j=src.index('    </WindowTemplate>')
    o=src[:i].replace('<Width>262<',f'<Width>{4*W+3*GAP}<').replace('<Height>130<',f'<Height>{2*H+GAP}<').replace('group_highlight1',hover)
    o=o.replace('<X>64</X>\n            <Y>64</Y>',f'<X>{W}</X>\n            <Y>{H}</Y>').replace('tokazerk_grouphelper',tile)
    for a,b in((172,3840),(100,3700)):o=re.sub(rf'<X>110</X>\n(\s*)<Y>{a}</Y>',rf'<X>{b}</X>\n\1<Y>0</Y>',o)
    for n in range(8):
        x=n%4*(W+GAP);y=n//4*(H+GAP)
        o+=f'        <!-- GROUP MEMBER {n+1} -->\n\n\n'+(icon(x,y,h+'base',f'group_health{n}')+icon(x,y,h+'status',f'group_status{n}')+icon(x,y,top,f'group_health{n}')+icon(x,y,h+'frame',f'group_status{n}') if status else icon(x,y,tile,f'group_health{n}'))
        o+=f"        <CheckBoxDef>\n{pos(x,y)}            <TemplateName>{hover}</TemplateName>\n            <AdapterName></AdapterName>\n            <TextAdapterName></TextAdapterName>\n            <Data></Data>\n            <LabelWidth>0</LabelWidth>\n            <OnClickEvent></OnClickEvent>\n        </CheckBoxDef>\n\n\n"
        for k,(f,ty,th) in(('name',name),('class',cls)):o+=label(x+2,y+ty,W-4,th,f,f'group_{k}{n}',f'group_color{n}')
        o+=scalar(x+hp[1],y+hp[2],*hp[3:],hp[0],f'group_health{n}',(255,)*3,True)
        for k,by,c in(('power',bar[1],(241,208,50)),('endurance',bar[2],(60,154,70))):
            o+=icon(x+bar[0],y+by,f'tokazerk_healer_{low}_{k}',f'group_{k}{n}')+scalar(x+num[0],y+by+(bar[4]-14)//2,num[1],14,num[2],f'group_{k}{n}',c,False)
        for s in('mez','diz','psn','ns','stun','root'):o+=icon(x+sym[0],y+sym[1],f'tokazerk_group_status_{s}',f'group_status{n}')
        o+=f"        <InvisibleButtonDef>\n{pos(x,y)}            <Label></Label>\n            <OnClickEvent>SelectGroupMember{n}</OnClickEvent>\n            <Width>{W}</Width>\n            <Height>{H}</Height>\n        </InvisibleButtonDef>\n\n\n"
    d=f'Options/HealersHelper/{size}'+('/Status' if status else '')+('/Inverted' if inverted else '');os.makedirs(d,exist_ok=True);wr(d+'/custom10_window.xml',o+src[j:])
for size in SIZES:
    for status in(False,True):
        for inverted in(False,True):window(size,inverted,status)
