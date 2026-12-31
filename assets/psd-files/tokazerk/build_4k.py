"""Builds the 4K version of the UI: everything twice as large, textures rendered from the SVG sources, not stretched.

Usage: python3 assets/psd-files/tokazerk/build_4k.py OUT [--maps FOLDER] [--label-dy N]   (needs Pillow and resvg-py)

OUT gets a complete `custom` folder without the zone maps. The repo itself is not changed.
--maps adds the zone maps from FOLDER. The game draws maps in the size of their picture, so take the ones with 1024 px.
--label-dy moves every label by N px, in case the client centres large text differently.

Windows whose content the client or Eden places at fixed pixels stay at the old size (KEEP):
they use copies of their templates, textures and fonts with the suffix _1x.
The variants in Options are built the same way. RealmWar and RealmWarSymbols stay at the old size.
"""
import argparse,glob,os,re,shutil,sys
from PIL import Image
import svgkit
from svgkit import tga
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.join(HERE,'../../..')
ap=argparse.ArgumentParser();ap.add_argument('out');ap.add_argument('--maps');ap.add_argument('--label-dy',type=int,default=0);opt=ap.parse_args()
OUT=os.path.join(os.path.abspath(opt.out),'custom');opt.maps=opt.maps and os.path.abspath(opt.maps);os.chdir(ROOT)
if opt.maps and not glob.glob(glob.escape(opt.maps)+'/z001.dds'):sys.exit(f'no maps in {opt.maps}')
if os.path.exists(OUT):sys.exit(f'{OUT} exists already, delete it first')
Z=2
KEEP={'options_window.xml','realmwar_alb.xml','realmwar_hib.xml','realmwar_mid.xml','realmwar_agramon.xml','realmwar_key.xml'}
KEEP_OPTIONS=('Options/RealmWar/','Options/RealmWarSymbols/')
# fonts for places with a fixed width in the client: as large as fits there
FONTS=(('Toka4kList','Regular',12),('Toka4kHeader','Bold',12),('Toka4kTab','Regular',12))
# lists with one wide column have room for the normal font
WIDE={'merchant_window.xml','hookpoint_merchant_window.xml','vault_window.xml'}
FONT='''    <TTFFont>
        <Name>%s</Name>
        <File>custom/assets/fonts/TokaFont%s.ttf</File>
        <Height>%d</Height>
        <Antialiased>true</Antialiased>
        <Hint>0</Hint>
    </TTFFont>
'''
KEEP_NAMES={'generic_check'}  # Eden looks for this name in the options window, so the 1x version keeps it

# ---------------------------------------------------------------- textures
SVG=svgkit.HERE+'svg/textures/'
def up(im):return im.convert('RGBa').resize((im.width*Z,im.height*Z),Image.LANCZOS).convert('RGBA')
def redrawn(name):return svgkit.Picture(f'{SVG}{name}.svg',z=Z).flat()

# ---------------------------------------------------------------- XML
PIXEL=set('''AlternateRowOffset BottomHeight CellPadding Column1Offset Column1Width Column2Offset Column2Width HeaderHeight HeaderLeftOffset
HeaderRightOffset HeaderTopOffset Height LabelIndent LabelLength LabelWidth LeftWidth LineOffset LinePadding MiddleHeight MiddleWidth MinHeight
MinWidth OffsetX OffsetY RepeatHeight RepeatWidth ResizeButtonOffsetX ResizeButtonOffsetY ResizeableHeight ResizeableTwoWayHeight
ResizeableTwoWayWidth ResizeableWidth RightWidth ScrollbarBottomOffset ScrollbarRightOffset ScrollbarTopOffset SelectedRowOffset TabXOffset
TabYOffset TextBottomOffset TextLeftOffset TextOffset TextRightOffset TextTopOffset TitleHeight TitleWidth TopHeight Width X Y'''.split())
KNOWN=PIXEL|set('A R G B Column Columns ControlId Data HideLabel Hint IconId IconSize Id Label MaxCharacters MaxLevels MaxVisibleItems Numticks Rows TabId ToolTipID'.split())
TOK=re.compile(r'<!--.*?-->|<\?.*?\?>|<(/?)([A-Za-z_][\w.]*)[^<>]*?(/?)>',re.S)
def leaves(t):
    """(start, end, path) of every text without child elements."""
    st=[];last=None
    for m in TOK.finditer(t):
        if m.group(2) is None:continue
        if m.group(3):last=None;continue
        if not m.group(1):st.append(m.group(2));last=m.end();continue
        if last is not None:yield last,m.start(),tuple(st)
        st.pop();last=None
def edit(t,f,skip=()):
    o=[];p=0
    for a,b,path in leaves(t):
        if any(x<=a<y for x,y in skip):continue
        v=t[a:b].strip()
        if not v:continue
        n=f(v,path)
        if n is not None and n!=v:o+=[t[p:a],n];p=b
    return ''.join(o)+t[p:]
rd=lambda p:open(p,'rb').read().decode('latin-1')
def wr(p,t):os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(t.encode('latin-1'))
def isref(path):
    tag=path[-1]
    return len(path)>2 and (tag.endswith('Template') or tag.endswith('TemplateName') and tag!='ContextTemplateName' or tag in('TextureName','FontName') or tag=='Name')
BLOCK=re.compile(r'<(\w+Template|Texture|TTFFont)>\s*<Name>([^<]*)</Name>.*?</\1>',re.S)
num=lambda v:re.fullmatch(r'-?\d+',v)
def grow(t,dy,external):
    """Doubles all pixel values. Templates with a picture of the game itself keep their size."""
    def f(v,path):
        tag=path[-1]
        if not num(v) or tag not in PIXEL and tag in KNOWN:return
        if tag not in PIXEL:sys.exit(f'unknown number <{tag}>, add it to PIXEL or KNOWN')
        n=int(v)*Z
        if dy and tag=='Y' and path[-2]=='Position' and path[-3]=='LabelDef':n+=dy
        return str(n)
    skip=[m.span() for m in BLOCK.finditer(t) if m.group(1)!='WindowTemplate' and any(f'>{x}<' in m.group(0).lower() for x in external)]
    return edit(t,f,skip)

def main():
    xml={p:rd(p) for p in sorted(glob.glob('*.xml'))}
    options={p:rd(p) for p in sorted(glob.glob('Options/**/*.xml',recursive=True))}
    textag=lambda b,t:re.search(rf'<{t}>\s*([^<]*?)\s*</{t}>',b).group(1)
    blocks={}
    for p,t in xml.items():
        for m in BLOCK.finditer(re.sub(r'<!--.*?-->','',t,flags=re.S)):
            if m.group(1)!='WindowTemplate':blocks.setdefault(m.group(2).strip().lower(),[]).append((p,m.group(1),m.group(0)))
    external=[n for n,l in blocks.items() for _,k,b in l if k=='Texture' and not textag(b,'File').lower().startswith('custom/')]
    # everything the KEEP windows use, directly or through other templates
    need=set();todo=[]
    def refs(t):
        for a,b,path in leaves(t):
            v=t[a:b].strip().lower()
            if v in blocks and isref(path):yield v
    for p in KEEP:
        for v in refs(xml[p]):todo.append(v)
        todo+=[m.group(2).strip().lower() for m in BLOCK.finditer(xml[p]) if m.group(1)!='WindowTemplate']
    names=lambda t:{m.group(2).strip().lower() for m in BLOCK.finditer(t) if m.group(1)!='WindowTemplate'}
    for p,t in options.items():
        if p.startswith(KEEP_OPTIONS):todo+=[v for v in refs(t) if v not in names(t)]
    while todo:
        v=todo.pop()
        if v in need or v in external:continue
        need.add(v)
        for p,k,b in blocks[v]:todo+=list(refs('<r>'+b+'</r>'))
    def suffix(t,names,s):
        def f(v,path):
            if v.lower() in names and (isref(path) or path[-1]=='Name' and len(path)==3 and path[1]!='WindowTemplate'):return v+s
        return edit(t,f)
    # names from the KEEP files stay, other windows may use them too
    own={m.group(2).strip().lower() for p in KEEP for m in BLOCK.finditer(xml[p])}
    external+=[n for n in own if any(k=='Texture' for _,k,_ in blocks.get(n,()))]
    one={n for n in need if n not in KEEP_NAMES and n not in own}
    clones=[]
    for n in sorted(need):
        for p,k,b in blocks[n][-1:]:
            if n in own:continue
            c=suffix('<r>'+b+'</r>',one,'_1x')[3:-4]
            if k=='Texture':
                f=textag(c,'File');new='custom/assets/1x/'+os.path.basename(f)
                src=f[7:];os.makedirs(f'{OUT}/assets/1x',exist_ok=True);shutil.copy(src,f'{OUT}/assets/1x/');c=c.replace(f,new)
            clones.append(c)
    def double(t):
        t=grow(suffix(t,KEEP_NAMES,'_4k'),opt.label_dy,external)
        # small icons are now 32 px: take the large pictures of the game
        t=re.sub(r'(<Name>plain_icon_small</Name>(?:(?!</IconTemplate>).)*?<IconSize>)0(</IconSize>)',r'\g<1>1\2',t,flags=re.S)
        return re.sub(r'<(ListBoxTemplate|ListBoxHeaderTemplate|HorizontalResizeButtonTemplate|ImageAreaTemplate|HorizontalResizeImageButtonDef)>.*?</\1>',fixed,t,flags=re.S)
    def fixed(m):
        """Places where the client itself uses fixed pixels and does not grow with the window."""
        b=m.group(0);has=lambda n:re.search(rf'<Name>{n}</Name>',b)
        if m.group(1)=='ListBoxTemplate' and '>plain_icon_small<' in b:
            # the client sets the column widths, text starts at 16 px + CellPadding, a row is text + LinePadding - CellPadding
            b=re.sub(r'(<LinePadding>)(\d+)',lambda c:c[1]+str(int(c[2])+26),b)
            b=re.sub(r'(<CellPadding>)(\d+)',lambda c:c[1]+str(int(c[2])//Z+16*(Z-1)),b)
            b=b.replace('<Name>TokaSmall</Name>','<Name>Toka4kList</Name>')
            if has('listbox_nobg'):
                w=b.replace('>listbox_nobg<','>listbox_wide_4k<').replace('>Toka4kList<','>TokaSmall<')
                b+='\n    '+re.sub(r'(<LinePadding>)\d+',r'\g<1>22',w)
        if m.group(1)=='ListBoxHeaderTemplate':b=b.replace('<Name>TokaSmallBold</Name>','<Name>Toka4kHeader</Name>')
        if has('(?:emote|channel)_button') or '>tokazerk_chat_button</HR' in b:
            # the client places the two buttons of the chat line next to each other, so they stay small
            b=re.sub(r'(<(?:X|Y|Width)>)(-?\d+)',lambda c:c[1]+str(int(c[2])//Z),b).replace('>tokazerk_buttons<','>tokazerk_buttons_1x<')
        if has('tab_button'):b=b.replace('<Name>TokaSmall</Name>','<Name>Toka4kTab</Name>')
        return b
    def small(m):
        # its own file, the one with the same name may exist in double size
        shutil.copy(m.group(2),f'{OUT}/assets/1x/');return m.group(1)+'custom/assets/1x/'+os.path.basename(m.group(2))
    for p,t in xml.items():
        if p in KEEP:
            t=suffix(t,one,'_1x')
        else:
            t=double(t)
            if p in WIDE:
                if '>listbox_nobg<' not in t:sys.exit(p+': list template has changed')
                t=t.replace('>listbox_nobg<','>listbox_wide_4k<')
            if p=='key_config.xml':  # heading above the second column, which the client places
                t,n=re.subn(r'<X>360(</X>(?:(?!</LabelDef>).)*?<Data>Key</Data>)',r'<X>206\1',t,flags=re.S)
                if n!=1:sys.exit('key_config.xml: heading "Key" has moved')
            if p=='TokaZerkStyles.xml':
                i=t.rindex('</');t=t[:i]+''.join(FONT%f for f in FONTS)+'<!-- normal size, for the windows that must not grow -->\n'+'\n'.join('    '+c for c in clones)+'\n'+t[i:]
        wr(f'{OUT}/{p}',t)
    for p,t in options.items():
        if p.startswith(KEEP_OPTIONS):t=re.sub(r'(<File>\s*)custom/([^<]*?)(?=\s*</File>)',small,suffix(t,one-names(t),'_1x'))
        else:t=double(t)
        if os.path.basename(p) in WIDE:t=t.replace('>listbox_nobg<','>listbox_wide_4k<')
        if p.startswith('Options/MapWindow/'):
            # the surface behind the map has the size of the map picture, which does not grow
            t,n=re.subn(r'(>tokazerk_map_back</TemplateName>\s*<Width>)(\d+)(</Width>\s*<Height>)(\d+)',lambda c:c[1]+str(int(c[2])//Z)+c[3]+str(int(c[4])//Z),t)
            if n!=3:sys.exit(p+': surface behind the map has changed')
        wr(f'{OUT}/{p}',t)
    # textures in double size, the ones without a script are enlarged
    used=set()
    for p in glob.glob(f'{glob.escape(OUT)}/*.xml'):
        used|={f[7:] for f in re.findall(r'<File>\s*(custom/[^<]*?)\s*</File>',rd(p)) if not f.startswith('custom/assets/1x/') and os.path.basename(p) not in KEEP}
        if os.path.basename(p) in KEEP:
            for f in re.findall(r'<File>\s*custom/([^<]*?)\s*</File>',rd(p)):os.makedirs(os.path.dirname(f'{OUT}/{f}'),exist_ok=True);shutil.copy(f,f'{OUT}/{f}')
    # some variants bring pictures that no main window uses, for example the bar compass
    for p in options:
        if not p.startswith(KEEP_OPTIONS):used|={f[7:] for f in re.findall(r'<File>\s*(custom/assets/tokazerk/[^<]*?)\s*</File>',rd(f'{OUT}/{p}'))}
    for n in('pink','red','red_classic'):
        d=f'{OUT}/Options/MapPointer/{n}/assets';os.makedirs(d+'/tokazerk',exist_ok=True);tga(d+'/tokazerk/tokazerk_map_pointer.tga',redrawn('tokazerk_map_pointer_'+n))
        os.makedirs(d+'/1x',exist_ok=True);shutil.copy(f'Options/MapPointer/{n}/assets/tokazerk/tokazerk_map_pointer.tga',d+'/1x/')
    svgkit.own_colours(OUT,Z)
    svgkit.colourblind(OUT,Z,recolour=False)
    svg={os.path.basename(f)[:-4] for f in glob.glob(SVG+'*.svg')}
    todo=[f for f in sorted(used) if f.endswith('.tga')]
    names={f:os.path.basename(f)[:-4] for f in todo};names={f:'tokazerk_map_pointer_pink' if n=='tokazerk_map_pointer' else n for f,n in names.items()}
    done=dict(zip([f for f in todo if names[f] in svg],svgkit.each(redrawn,[names[f] for f in todo if names[f] in svg])))
    for f in sorted(used):
        d=f'{OUT}/{f}';os.makedirs(os.path.dirname(d),exist_ok=True)
        if f.endswith('.ttf'):shutil.copy(f,d)
        elif f.endswith('.tga'):
            old=Image.open(f).convert('RGBA');im=done.get(f)
            if im is None:im=up(old);print('enlarged, not redrawn:',f)
            assert im.size==(old.width*Z,old.height*Z),f
            tga(d,im)
        else:shutil.copy(f,d);print('normal size:',f)
    for f in glob.glob('*.bmp')+glob.glob('oldstyle/*')+['maps/no_map.dds','LICENSE']:
        if os.path.exists(f):os.makedirs(os.path.dirname(f'{OUT}/{f}') or OUT,exist_ok=True);shutil.copy(f,f'{OUT}/{f}')
    if opt.maps:
        for f in glob.glob(glob.escape(opt.maps)+'/*.d[da][st]'):shutil.copy(f,f'{OUT}/maps/')
    print(len(one),'names kept in normal size,',len(used),'files,',len(options),'variants')
if __name__=='__main__':main()
