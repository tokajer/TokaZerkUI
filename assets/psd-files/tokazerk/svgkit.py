"""Zeichenwerkzeug der Bauskripte: jede Textur entsteht als SVG mit Ebenen, daraus werden TGA/BMP und PSD gerendert.

Braucht Pillow, resvg-py und freetype-py. svg/*.svg sind die von Hand gezeichneten Symbole (Quellen),
svg/textures und svg/oldstyle schreiben die Bauskripte (Ergebnis, frei skalierbar).
"""
import contextlib,functools,io,math,re,struct
import xml.etree.ElementTree as ET
from PIL import Image,ImageDraw,ImageFont
HERE='assets/psd-files/tokazerk/'
SVGNS='http://www.w3.org/2000/svg';XL='http://www.w3.org/1999/xlink';INK='http://www.inkscape.org/namespaces/inkscape'
for p,u in(('',SVGNS),('xlink',XL),('inkscape',INK)):ET.register_namespace(p,u)
ZOOM=4  # Ueberabtastung zusaetzlich zur Kantenglaettung von resvg
def C(h,a=255):h=h.lstrip('#');return tuple(int(h[i:i+2],16) for i in(0,2,4))+(a,)
W=(255,255,255)
def num(v):return f'{v:.4f}'.rstrip('0').rstrip('.') if v%1 else str(int(v))
def paint(c,kind='fill'):
    a=c[3] if len(c)>3 else 255
    return f'{kind}="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"'+('' if a==255 else f' {kind}-opacity="{num(a/255)}"')
# ---- Pfade
def poly_d(pts,close=True):return 'M'+'L'.join(f'{num(x)} {num(y)}' for x,y in pts)+('Z' if close else '')
def rect_d(x,y,w,h):return f'M{num(x)} {num(y)}h{num(w)}v{num(h)}h{num(-w)}Z'
def rr_d(x,y,w,h,r):
    r=max(0,min(r,w/2,h/2))
    if r==0:return rect_d(x,y,w,h)
    a=f'a{num(r)} {num(r)} 0 0 1 ';H,V=num(w-2*r),num(h-2*r);R=num(r)
    return f'M{num(x+r)} {num(y)}h{H}{a}{R} {R}v{V}{a}-{R} {R}h{num(2*r-w)}{a}-{R} -{R}v{num(2*r-h)}{a}{R} -{R}Z'
def oval_d(x0,y0,x1,y1):
    a,b=(x1-x0)/2,(y1-y0)/2;q=f'a{num(a)} {num(b)} 0 0 1 ';return f'M{num(x0)} {num(y0+b)}{q}{num(2*a)} 0{q}{num(-2*a)} 0Z'
def dot_d(x,y,r):return oval_d(x-r,y-r,x+r,y+r)
@functools.cache
def _face(path,size):
    import freetype
    f=freetype.Face(path);f.set_pixel_sizes(0,size);return f
def text_d(x,y,t,font,size,k=1,anchor='mm'):
    """Schrift als Pfad. k=1: Umrisse wie sie der Client-Text in dieser Groesse hat (gehintet), k=8: glatte Form."""
    import freetype
    F=ImageFont.truetype(font,size*k);f=_face(font,size*k);o=[]
    asc,desc=F.getmetrics();w=F.getlength(t)
    X=x*k-(math.floor(w/2+.5) if anchor[0]=='m' else 0);Y=y*k+((asc-desc)/2 if anchor[1]=='m' else 0)
    Y=math.floor(Y+.5)
    P=lambda v,px:f'{num((px+v.x/64)/k)} {num((Y-v.y/64)/k)}'
    for i,ch in enumerate(t):
        px=math.floor(X+F.getlength(t[:i+1])-F.getlength(ch)+.5);f.load_char(ch,freetype.FT_LOAD_DEFAULT|freetype.FT_LOAD_NO_BITMAP);s=[]
        f.glyph.outline.decompose(s,move_to=lambda a,c:c.append(('Z' if c else '')+'M'+P(a,px)),line_to=lambda a,c:c.append('L'+P(a,px)),
            conic_to=lambda a,b,c:c.append('Q'+P(a,px)+' '+P(b,px)),cubic_to=lambda a,b,d,c:c.append('C'+P(a,px)+' '+P(b,px)+' '+P(d,px)))
        if s:o.append(''.join(s)+'Z')
    return ''.join(o)
# ---- Symbole aus svg/
@functools.cache
def _source(n):
    t=open(f'{HERE}svg/{n}.svg',encoding='utf-8').read();m=re.search(r'<svg[^>]*?viewBox="([^"]*)"[^>]*>(.*)</svg>',t,re.S)
    return t,m[1],re.sub(r'\s*<title>.*?</title>','',m[2]).strip('\n')
def raster(text,w,h,k=ZOOM):
    import resvg_py
    i=Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=text,width=w*k,height=h*k,skip_system_fonts=True)))).convert('RGBa')
    i=i.resize((w,h),Image.Resampling.BOX).convert('RGBA')
    # halb durchsichtige Farben verlieren beim Rendern (8 Bit, vormultipliziert) ein paar Stufen: zurueck auf die Farbe aus der Datei
    pal=[C(c)[:3] for c in sorted(set(re.findall('#([0-9a-fA-F]{6})',text)))]
    @functools.cache
    def snap(r,g,b,a):
        if 0<a<255 and pal:
            q=min(pal,key=lambda q:max(abs(q[0]-r),abs(q[1]-g),abs(q[2]-b)))
            if max(abs(q[0]-r),abs(q[1]-g),abs(q[2]-b))<=1+160/a:return bytes((*q,a))
        return bytes((r,g,b,a))
    return Image.frombytes('RGBA',(w,h),b''.join([snap(*q) for q in zip(*[iter(i.tobytes())]*4)]))
@functools.cache
def _ref(n):
    vb=[int(float(v)) for v in _source(n)[1].split()];im=raster(_source(n)[0],vb[2],vb[3],16)
    v=sorted(max(q[:3]) for q in zip(*[iter(im.tobytes())]*4) if q[3]>200 and max(q[:3])>60);return v[len(v)*3//4]
def tinted(n,c):
    """Farbregel: Helligkeit bleibt, der Farbton wird c; nur Glanzlichter gehen Richtung Weiss."""
    ref=_ref(n)
    def f(r,g,b):
        k=max(r,g,b)/ref;return tuple(round(q*k) if k<=1 else round(q+(255-q)*min(1,k-1)) for q in c[:3])
    return f
class Layer:
    def __init__(s,atlas):s.a=atlas;s.e=[]
    def add(s,t):s.e.append(t);return s
    def path(s,d,c,evenodd=False):return s.add(f'<path {paint(c)}{" fill-rule=\"evenodd\"" if evenodd else ""} d="{d}"/>')
    def line(s,pts,c,w,close=False):
        return s.add(f'<path fill="none" {paint(c,"stroke")} stroke-width="{num(w)}" stroke-linecap="round" stroke-linejoin="round" d="{pts if isinstance(pts,str) else poly_d(pts,close)}"/>')
    def rectangle(s,b,fill):x0,y0,x1,y1=b;return s.path(rect_d(x0,y0,x1-x0+1,y1-y0+1),fill)
    def text(s,p,t,size,c,k=1,font='assets/fonts/TokaFontBold.ttf',anchor='mm'):return s.path(text_d(*p,t,font,size,k,anchor),c)
    def symbol(s,n,x,y,w,h,colour=None,extra=''):
        """Symbol aus svg/ in ein Feld w x h, colour(r,g,b) faerbt jede Farbe um."""
        _,vb,t=_source(n);p=f'{n}_{s.a.uid()}_'
        t=re.sub(r'\bid="',f'id="{p}',t);t=re.sub(r'(url\(|href=")#',rf'\1#{p}',t)
        if colour:t=re.sub('#([0-9a-fA-F]{6})',lambda m:'#%02x%02x%02x'%colour(*C(m[1])[:3]),t)
        return s.add(f'<svg x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" viewBox="{vb}"{extra}>\n{t}\n</svg>')
    @contextlib.contextmanager
    def group(s,attr):s.add(f'<g {attr}>');yield s;s.add('</g>')
    def clip(s,x,y,w,h):return s.cut(rect_d(x,y,w,h))
    def cut(s,d):
        i=f'clip{s.a.uid()}';s.a.defs.append(f'<clipPath id="{i}"><path clip-rule="evenodd" d="{d}"/></clipPath>');return s.group(f'clip-path="url(#{i})"')
class Atlas:
    def __init__(s,name,size,folder='textures'):s.name=name;s.size=size;s.layers=[];s.map={};s.defs=[];s.n=0;s.folder=folder
    def uid(s):s.n+=1;return s.n
    def L(s,n):
        for k,i in s.layers:
            if k==n:return i
        i=Layer(s);s.layers.append((n,i));return i
    def cell(s,n,x,y,w,h):
        assert x+w<=s.size[0] and y+h<=s.size[1],n
        for m,(a,b,c,d) in s.map.items():assert x>=a+c or a>=x+w or y>=b+d or b>=y+h,(n,m)
        s.map[n]=[x,y,w,h]
    def svg(s):
        w,h=s.size;o=[f'<svg xmlns="{SVGNS}" xmlns:xlink="{XL}" xmlns:inkscape="{INK}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',f'<title>{s.name}</title>']
        if s.defs:o+=['<defs>',*s.defs,'</defs>']
        for n,l in s.layers:o+=[f'<g inkscape:groupmode="layer" inkscape:label="{n}">',*l.e,'</g>']
        return '\n'.join(o+['</svg>',''])
    def render(s):
        p=f'{HERE}svg/{s.folder}/{s.name}.svg';open(p,'w',encoding='utf-8',newline='\n').write(s.svg());return Picture(p,s.map)
class Picture:
    """Gerenderte SVG-Datei: eine Pixelebene je SVG-Ebene, in Texturgroesse mal z."""
    def __init__(s,path,cells={},z=1,colour=None):
        # colour: alle Farben ausser Schwarz (der Spur) durch diese ersetzen
        t=open(path,encoding='utf-8').read()
        if colour:t=re.sub('(fill|stroke)="#(?!000000)[0-9a-f]{6}"',rf'\1="#{colour.lower()}"',t)
        s.map=cells;r=ET.fromstring(t);s.size=tuple(round(float(v))*z for v in r.get('viewBox').split()[2:]);s.layers=[]
        ls=[g for g in r if g.get(f'{{{INK}}}groupmode')=='layer']
        for g in ls:
            q=ET.Element(r.tag,r.attrib);q.extend(e for e in r if e not in ls);q.append(g)
            s.layers.append((g.get(f'{{{INK}}}label'),raster(ET.tostring(q,encoding='unicode'),*s.size)))
    def flat(s):
        o=Image.new('RGBA',s.size,(0,0,0,0))
        for _,i in s.layers:o=Image.alpha_composite(o,i)
        return o
# ---- Dateiformate
def tga(p,im):
    px=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes('raw','BGRA')
    open(p,'wb').write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,*im.size,32,8)+px+bytes(8)+b'TRUEVISION-XFILE.\0')
def packbits(row):
    o=bytearray();i=0;n=len(row)
    while i<n:
        j=i+1
        while j<n and j-i<128 and row[j]==row[i]:j+=1
        if j-i>1:o+=bytes((257-(j-i),row[i]));i=j;continue
        while j<n and j-i<128 and (j+1>=n or row[j]!=row[j+1]):j+=1
        o+=bytes((j-i-1,))+row[i:j];i=j
    return bytes(o)
def rle(ch):
    w,h=ch.size;b=ch.tobytes();return [packbits(b[y*w:y*w+w]) for y in range(h)]
def psd_rle(rows):return struct.pack(f'>{len(rows)}H',*map(len,rows))+b''.join(rows)
def psd(p,a,pack=True):
    # unterste Ebene zuerst; zusaetzlich ausgeblendete Hilfsebene mit den Zellgrenzen
    ls=[(n,i,False) for n,i in a.layers if i.getbbox()]
    if a.map:
        guide=Image.new('RGBA',a.size,(0,0,0,0));g=ImageDraw.Draw(guide)
        for x,y,w,h in a.map.values():g.rectangle((x,y,x+w-1,y+h-1),outline=(255,0,255,255))
        ls.append(('GUIDE cells (hidden, do not export)',guide,True))
    rec=b'';dat=b''
    for n,i,hid in ls:
        bb=i.getbbox();c=i.crop(bb);l,t,r,b=bb;ch=c.split()
        data=[b'\0\1'+psd_rle(rle(ch[k])) if pack else b'\0\0'+ch[k].tobytes() for k in(3,0,1,2)]
        rec+=struct.pack('>4iH',t,l,b,r,4)
        for cid,d in zip((-1,0,1,2),data):rec+=struct.pack('>hI',cid,len(d))
        nm=n.encode('ascii');ps=bytes([len(nm)])+nm;ps+=bytes(-len(ps)%4)
        ex=struct.pack('>II',0,0)+ps
        rec+=b'8BIMnorm'+bytes([255,0,2 if hid else 0,0])+struct.pack('>I',len(ex))+ex
        dat+=b''.join(data)
    li=struct.pack('>h',-len(ls))+rec+dat;li+=bytes(len(li)%2)
    lm=struct.pack('>I',len(li))+li+struct.pack('>I',0)
    f=a.flat();w,h=a.size
    open(p,'wb').write(b'8BPS'+struct.pack('>H6xHIIHH',1,4,h,w,8,3)+struct.pack('>II',0,0)+struct.pack('>I',len(lm))+lm+(b'\0\1'+psd_rle([q for c in f.split() for q in rle(c)]) if pack else b'\0\0'+b''.join(c.tobytes() for c in f.split())))
def export(a):
    """SVG schreiben und daraus TGA und PSD."""
    q=a.render();tga(f'assets/tokazerk/{a.name}.tga',q.flat());psd(f'{HERE}{a.name}.psd',q);return a.name
def each(fn,items):
    """fn ueber alle Eintraege, auf mehrere Prozesse verteilt."""
    import multiprocessing as mp
    if 'fork' not in mp.get_all_start_methods():return [fn(i) for i in items]
    global _job;_job=fn
    with mp.get_context('fork').Pool(min(8,mp.cpu_count())) as p:return p.map(_run,list(items),1)
def _run(i):return _job(i)
# ---- Statusfarben je Stufe von group_status: 1 mez, 2 Krankheit, 3 Gift, 4 Nearsight, 7 Stun, 8 Root
# Fuellung: Farben der Palette (docs/COLOURS.md); Tuerkis und Gelb abgedunkelt, weil der Client den Namen in Cyan und Gelb darauf schreibt
STATUS_FILL={1:'1C534F',2:'93541C',3:'0B6132',4:'800080',7:'1F4169',8:'6E5F17'}
# Rahmen, 3 px breit, damit er den Warnrahmen darunter verdeckt
STATUS_FRAME={1:'00FFFF',2:'FD8F4D',3:'9BFF85',4:'D19DFB',7:'3F6FD8',8:'F1D032'}
STATUS_LEVELS=106  # der Client rechnet die Stufe auf 100 um, mit weniger Zeilen traefe er die falsche. Zeilen ohne Farbe bleiben leer
# ---- Farben der eigenen Balken (Options/BarColors): dieselben Bilder in anderer Farbe
OWN_BARS={
 'Health':('round_health','round_health_23','round_health_13','round_health_9','round_health_small','hud_health','own_health'),
 'Power':('round_power','round_power_11','round_power_13','round_power_9','round_power_small','round_power_half','hud_power','own_power'),
 'Endurance':('round_endurance','round_endurance_11','round_endurance_13','round_endurance_9','round_endurance_small','round_endurance_half','hud_endurance','own_endurance'),
 'Target':('round_target','round_target_wide','round_target_compact','round_target_9','hud_target','own_target')}
OWN_COLOURS={
 'Health':{'green':'0B6132','blue':'1F4169','purple':'800080'},'Power':{'blue':'3F6FD8','purple':'800080'},
 'Endurance':{'yellow':'F1D032','orange':'93541C'},'Target':{'purple':'800080','red':'721010','green':'0B6132','orange':'93541C'}}
def own_colours(out,z=1):
    """Schreibt jeden Farbordner nach out. Gepackte TGAs, sonst waeren es mit 4K ueber 200 MB."""
    import os
    todo=[(b,c,h,n) for b,cs in OWN_COLOURS.items() for c,h in cs.items() for n in OWN_BARS[b]]
    for b,c,_,_ in todo:os.makedirs(f'{out}/Options/BarColors/{b}/{c}/assets/tokazerk',exist_ok=True)
    def one(j):
        b,c,h,n=j;im=Picture(f'{HERE}svg/textures/tokazerk_{n}.svg',z=z,colour=h).flat()
        im.save(f'{out}/Options/BarColors/{b}/{c}/assets/tokazerk/tokazerk_{n}.tga',compression='tga_rle',orientation=-1)
    each(one,todo);return len(todo)
# ---- Farbenblind-Modus (Options/Colorblind): dieselben Bilder ohne Rot und Gruen, svg/colorblind ist Ergebnis
CB={'health':'3F6FD8','endurance':'D07A28','target':'505050','dead':'8C8C8C'}
CB_FILL={**dict.fromkeys(('721010',),CB['health']),**dict.fromkeys(('1c7507','0b6132'),CB['endurance']),'2a0808':CB['dead']}
CB_MINI={**CB_FILL,'721010':'1F4169','2a0808':'D8D8D8'}  # Mini Group: der Klassenname auf dem Balken ist grau
CB_TARGET=(*OWN_BARS['Target'],'healer_target')
CB_BARS=('health','endurance',*OWN_BARS['Health'],*OWN_BARS['Endurance'],'minigroup','minigroup_mirrored','group_parts',
 *(f'round_{n}' for n in('tile_health','tile_endurance','group_health','group_tile','group_slim','group_endurance','pet_health','tab_health','tab_endurance')),
 *(f'{s}_{n}_inverted' for s in('round','square') for n in('group_tile','group_slim','group_health','tile_health')),
 'round_tile_missing','square_tile_missing','round_gtile_missing','square_gtile_missing',*(f'healer_{s}{k}' for s in('large','small') for k in('','_inverted','_endurance')),*(f'htile_{s}_{k}' for s in('large','small') for k in('base','top','topinv')))
CB_DEAD=('round_tile_health','round_group_health','round_group_tile','round_group_slim')  # hier steht der Name auf dem Balken
def colourblind(out,z=1,recolour=True):
    """Faerbt die Balken um (recolour) und schreibt alle Bilder aus svg/colorblind nach out."""
    import glob,os
    d=f'{HERE}svg/colorblind/'
    if recolour:
        for n in CB_BARS+CB_TARGET:
            t=open(f'{HERE}svg/textures/tokazerk_{n}.svg',encoding='utf-8').read()
            if n in CB_TARGET:t=re.sub('#(?:721010|1f4169)','#'+CB['target'],t)
            else:
                c=CB_MINI if n.startswith('minigroup') else CB_FILL;t=re.sub('#('+'|'.join(c)+')',lambda m:'#'+c[m[1]],t)
            # Stufe 0 = tot: helles Feld, der Client schreibt den Namen dort dunkelrot
            if n in CB_DEAD:t,k=re.subn(r'(label="Track">\s*<path )fill="#000000" fill-opacity="[^"]*"',rf'\1fill="#{CB["dead"]}"',t);assert k==1,n
            open(f'{d}tokazerk_{n}.svg','w',encoding='utf-8',newline='\n').write(t)
    o=f'{out}/Options/Colorblind/assets/tokazerk';os.makedirs(o,exist_ok=True)
    def one(p):Picture(p,z=z).flat().save(f'{o}/{os.path.basename(p)[:-4]}.tga',compression='tga_rle',orientation=-1)
    fs=sorted(glob.glob(d+'*.svg'));each(one,fs);return len(fs)
# ---- Grundformen
def rr(a,layer,x,y,w,h,r,c,width=0):
    # rundes Rechteck; width>0 = nur Umriss nach innen
    d=rr_d(x,y,w,h,r)
    if width:d+=rr_d(x+width,y+width,w-2*width,h-2*width,max(0,r-width))
    a.L(layer).path(d,c,bool(width))
def rect(d,x,y,w,h,c):d.path(rect_d(x,y,w,h),c)
def poly(a,layer,x,y,s,pts,c,wd):a.L(layer).line([(x+u*s,y+v*s) for u,v in pts],c,wd)
def part(a,layer,x,y,w,h,r,c,ox,cw,ch,width=0):
    # Ausschnitt (ab ox, cw x ch) eines gerundeten Rechtecks w x h, fuer Felder aus mehreren Teilen
    with a.L(layer).clip(x,y,cw,ch):rr(a,layer,x-ox,y,w,h,r,c,width)
