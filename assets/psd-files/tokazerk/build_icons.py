"""Icon-Tafeln im Hauptordner (Zauber, Items, Waffen, Kampf) als SVG.

Aufruf: python3 assets/psd-files/tokazerk/build_icons.py           svg/icons/*.svgz -> BMP und PSD (Pillow, resvg-py)
        python3 assets/psd-files/tokazerk/build_icons.py --trace   die SVGs neu aus den alten BMPs erzeugen (zusaetzlich vtracer, numpy)
        python3 assets/psd-files/tokazerk/build_icons.py --mend    nur verlorene Einzelpunkte in die vorhandenen SVGs einsetzen (zusaetzlich numpy)
Dahinter koennen Namen stehen (wpn_900 wpn_1000), dann nur diese Tafeln.
.svgz ist ein mit gzip gepacktes SVG, Inkscape oeffnet es direkt. Jedes Icon ist darin eine eigene Gruppe (r<Zeile>c<Spalte>).
--trace liest die gemalten Originale aus Git (Stand ORIGINAL) und ueberschreibt von Hand geaenderte SVGs.
"""
import glob,gzip,io,os,re,struct,subprocess,sys
from PIL import Image
from svgkit import *
ORIGINAL='2c6c282'                              # letzter Stand mit den gemalten BMPs
PIXEL=('brdr_0',)                               # gerade Rahmen: jede Farbflaeche als Rechteck
SIGNS=('wglg_100','wgsm_0')                     # kleine Zeichen mit durchsichtigem Grund, von Hand gezeichnet (signs)
Z=8;FRAME=40                                    # Vergroesserung beim Nachzeichnen; bis FRAME Teile gilt der Rand als Rahmen
def parse(d):
    o,=struct.unpack_from('<I',d,10);w,h=struct.unpack_from('<ii',d,18);n=struct.unpack_from('<H',d,28)[0]//8;row=(w*n+3)//4*4
    if n==1:
        k,=struct.unpack_from('<I',d,14);q=d[14+k:o];im=Image.frombytes('P',(w,h),bytes(d[o:o+row*h]),'raw','P',row,-1)
        im.putpalette([q[i+j] for i in range(0,len(q),4) for j in(2,1,0)])
        return o,n,row,im
    return o,n,row,Image.frombytes('RGB',(w,h),bytes(d[o:o+row*h]),'raw','BGRX' if n==4 else 'BGR',row,-1)
def rects(px,cells):
    """Gleichfarbige Bildpunkte zu Rechtecken zusammenfassen."""
    left=set(cells);o=[]
    for x,y in sorted(cells,key=lambda p:(p[1],p[0])):
        if (x,y) not in left:continue
        c=px[x,y];w=h=1
        while (x+w,y) in left and px[x+w,y]==c:w+=1
        while all((x+i,y+h) in left and px[x+i,y+h]==c for i in range(w)):h+=1
        left-={(x+i,y+j) for i in range(w) for j in range(h)};o.append((x,y,w,h,c))
    return o
def path(r):return ''.join(f'<path {paint(c)} d="{rect_d(x,y,w,h)}"/>' for x,y,w,h,c in r)
def enlarge(c,z):
    """Vergroesserung, deren Flaechenmittel wieder genau das kleine Icon ergibt. Sonst wuerde das Ergebnis weicher."""
    import numpy as np
    a=np.asarray(c).astype(float);h,w=a.shape[:2]
    R=lambda q:np.stack([np.asarray(Image.fromarray(q[...,k].astype('float32')).resize((w*z,h*z),Image.Resampling.BICUBIC)) for k in range(3)],2)
    u=R(a)
    for _ in range(6):u=np.clip(u,0,255);u+=R(a-u.reshape(h,z,w,z,3).mean((1,3)))
    return Image.fromarray(np.clip(u,0,255).round().astype('uint8'))
def picture(t,w,h):
    import resvg_py
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=t,width=w*Z,height=h*Z,skip_system_fonts=True)))).convert('RGB').resize((w,h),Image.Resampling.BOX)
TRY=((4,8,1.),(4,4,1.),(3,8,None),(2,16,None),(2,4,.5),(1,24,None),(6,2,None),(2,1,None))   # filter_speckle, layer_difference, simplify
GLOW=8;KEY=(255,0,255)                          # so weit darf ein Bildpunkt vom Schein abweichen; Platzhalter fuer den Schein
def glow(c):
    """Runder Farbschein hinter dem Motiv: Mitte, Farbe je Abstand und welche Bildpunkte dazugehoeren. None = keiner da."""
    import numpy as np
    a=np.asarray(c).astype(float);n=a.shape[0];yy,xx=np.mgrid[:n,:n]+.5;tried={}
    def fit(m):
        if m not in tried:
            r=np.hypot(xx-m[0],yy-m[1]);k=r.astype(int);p=[]
            for i in range(k.max()+1):p.append(np.median(a[k==i],0) if (k==i).any() else p[-1] if p else a[n//2,n//2])
            p=np.array(p);at=np.arange(len(p))+.5;g=np.stack([np.interp(r,at,p[:,j]) for j in range(3)],2);ok=abs(g-a).max(2)<=GLOW
            tried[m]=(int(ok.sum()),m,p,ok,g)
        return tried[m]
    b=fit((n/2,n/2))
    for d in(2,1,.5):
        while True:
            q=max((fit((b[1][0]+i*d,b[1][1]+j*d)) for i in(-1,0,1) for j in(-1,0,1) if max(abs(b[1][0]+i*d-n/2),abs(b[1][1]+j*d-n/2))<=n/6),key=lambda f:f[0])
            if q[0]<=b[0]:break
            b=q
    ok,g=b[3],b[4]
    return b if b[0]>.35*n*n and np.ptp(b[2],0).max()>40 and (ok&(g.max(2)>16)).sum()>.1*n*n else None
def glow_shapes(c,n,z,i):
    """Wie shapes, aber der Schein ist ein echter Verlauf und nur das Motiv davor wird nachgezeichnet."""
    import numpy as np,vtracer
    f=glow(c)
    if not f:return None
    (cx,cy),p,ok=f[1:4];a=np.asarray(c).astype(int);R=(len(p)-.5)*z
    m=np.asarray(Image.fromarray((ok*255).astype('uint8')).resize((n*z,n*z),Image.Resampling.BICUBIC))>127
    u=np.array(enlarge(c,z));u[m]=KEY;b=io.BytesIO();Image.fromarray(u).save(b,'PNG');best=None
    stops=''.join(f'<stop offset="{num((k+.5)*z/R)}" stop-color="#{"%02x%02x%02x"%tuple(int(round(v)) for v in q)}"/>' for k,q in enumerate(p))
    base=f'<radialGradient id="glow{i}" gradientUnits="userSpaceOnUse" cx="{num(cx*z)}" cy="{num(cy*z)}" r="{num(R)}">{stops}</radialGradient>'
    for sp,ld,si in TRY:
        t=vtracer.convert_bytes(b.getvalue(),vtracer.Config(filter_speckle=sp,color_precision=8,layer_difference=ld,path_precision=0,simplify=si,optimize=2))
        d=[base];o=[f'<path fill="url(#glow{i})" d="{rect_d(0,0,n*z,n*z)}"/>']
        for e in re.findall(r'<path[^>]*/>',t):
            v=re.search(r'fill="#([0-9a-fA-F]{6})"',e);v=v and [int(v[1][k:k+2],16) for k in(0,2,4)]
            if v and v[0]-v[1]>90 and v[2]-v[1]>90 and min(v[0],v[2])>170:   # Loch im Motiv: dort scheint der Verlauf durch
                s=re.search(r'translate\(([-\d.]+)[ ,]*([-\d.]*)\)',e);j='glow'+i
                if s:
                    j=f'glow{i}_{len(d)}';d.append(f'<radialGradient id="{j}" xlink:href="#glow{i}" gradientTransform="translate({num(-float(s[1]))} {num(-float(s[2] or 0))})"/>')
                e=re.sub(r'fill="[^"]*"',f'fill="url(#{j})"',e)
            o.append(e)
        t=f'viewBox="0 0 {n*z} {n*z}"><defs>{"".join(d)}</defs>{"".join(o)}</svg>'
        t,g,e=mend(t,n,z,a)
        if best is None or e<best[0]:best=(e,t)
        if e<5:break
    return *best,best[0]<5
def mend(t,n,z,a):
    """Verlorene Einzelpunkte (Abweichung ueber 45) als kleine Rechtecke in Originalfarbe obenauf setzen."""
    import numpy as np
    g,e,d=rate(t,n,a);k=[(int(x),int(y)) for y,x in np.argwhere(d>45)]
    if not k:return t,g,e
    px={(x,y):tuple(int(v) for v in a[y,x]) for x,y in k}
    t=t[:-6]+''.join(f'<path {paint(c)} d="{rect_d(x*z,y*z,w*z,h*z)}"/>' for x,y,w,h,c in rects(px,k))+'</svg>'
    return t,g,rate(t,n,a)[1]
def rate(t,n,a):
    """Abweichung vom Original: gut genug?, Fehlermass."""
    import numpy as np
    d=abs(np.asarray(picture(f'<svg xmlns="{SVGNS}" xmlns:xlink="{XL}" '+t,n,n)).astype(int)-a).max(2)
    return d.max()<=45 and d.mean()<6,d.mean()+max(0,d.max()-40)/5,d
def shapes(c,n,z,i):
    """Icon als Pfade. Der Umwandler laesst selten eine Flaeche weg: nachmessen und mit anderen Werten wiederholen."""
    import numpy as np,vtracer
    f=glow_shapes(c,n,z,i)
    if f and f[2]:return f[1]
    b=io.BytesIO();enlarge(c,z).save(b,'PNG');best=None;a=np.asarray(c).astype(int)
    for sp,ld,si in TRY:
        t=vtracer.convert_bytes(b.getvalue(),vtracer.Config(filter_speckle=sp,color_precision=8,layer_difference=ld,path_precision=0,simplify=si,optimize=2))
        t=f'viewBox="0 0 {n*z} {n*z}">'+''.join(re.findall(r'<path[^>]*/>',t))+'</svg>'
        t,g,e=mend(t,n,z,a)
        if best is None or e<best[0]:best=(e,t)
        if g:break
    return f[1] if f and f[0]<best[0] else best[1]
def drawn(job):return shapes(*job)
def trace(name):
    """Erst alle Icons der Tafel sammeln, dann auf mehrere Prozesse verteilt nachzeichnen, dann zusammensetzen."""
    jobs=[];sheet(name,lambda *j:jobs.append(j) or '');sheet_svg(name,*sheet(name,lambda *j,r=iter(each(drawn,jobs)):next(r)))
def mend_sheet(name):
    """Wie mend, aber fuer eine fertige Tafel: die Rechtecke kommen in das innere SVG ihres Icons."""
    import numpy as np
    a=parse(subprocess.run(['git','show',f'{ORIGINAL}:{name}.bmp'],capture_output=True,check=True).stdout)[3].convert('RGB');px=a.load()
    f=f'{HERE}svg/icons/{name}.svgz';t=gzip.decompress(open(f,'rb').read()).decode();w,h=a.size;s=16 if name.lower().endswith('_s') else 32
    d=abs(np.asarray(picture(t,w,h)).astype(int)-np.asarray(a).astype(int)).max(2);todo={}
    for y,x in np.argwhere(d>45):todo.setdefault(f'r{y//s}c{x//s}',[]).append((int(x),int(y)))
    L=t.split('\n');n=0
    for i,l in enumerate(L):
        m=re.match(r'<g id="(r\d+c\d+)">.*?<svg x="(\d+)" y="(\d+)" width="(\d+)" height="\d+" viewBox="0 0 (\d+) ',l)
        if m and m[1] in todo and l.endswith('</svg></g>'):
            x0,y0,q,v=map(int,m.groups()[1:]);z=v/q;n+=len(todo[m[1]])
            L[i]=l[:-10]+''.join(f'<path {paint(c)} d="{rect_d((x-x0)*z,(y-y0)*z,b*z,g*z)}"/>' for x,y,b,g,c in rects(px,todo[m[1]]))+'</svg></g>'
    if n:open(f,'wb').write(gzip.compress('\n'.join(L).encode(),9,mtime=0))
    return name,n,sorted(todo)
def sheet(name,draw):
    d=subprocess.run(['git','show',f'{ORIGINAL}:{name}.bmp'],capture_output=True,check=True).stdout
    im=parse(d)[3].convert('RGB');W_,H_=im.size;s=16 if name.lower().endswith('_s') else 32;b=2 if s==32 else 0
    F=[];I=[];seen={}
    if name in PIXEL:F.append(path(rects(im.load(),[(x,y) for y in range(H_) for x in range(W_)])))
    else:
        for r in range(H_//s):
            for q in range(W_//s):
                x,y=q*s,r*s;c=im.crop((x,y,x+s,y+s));k=c.tobytes();i=f'r{r}c{q}'
                if k in seen:
                    u,v=seen[k];I.append(f'<use xlink:href="#r{v}c{u}" x="{(q-u)*s}" y="{(r-v)*s}"/>');continue
                seen[k]=(q,r);px=c.load();ring=rects(px,[(m,n) for n in range(s) for m in range(s) if min(m,n,s-1-m,s-1-n)<b]);e=b
                if len(ring)>FRAME:ring=[];e=0
                n=s-2*e;g=f'<g id="{i}">'
                if ring:g+=f'<g transform="translate({x} {y})">{path(ring)}</g>'
                a=c.crop((e,e,s-e,s-e));col=a.getcolors(4)
                g+=(f'<path {paint(col[0][1])} d="{rect_d(x+e,y+e,n,n)}"/>' if col and len(col)==1 else
                    f'<svg x="{x+e}" y="{y+e}" width="{n}" height="{n}" {draw(a,n,Z*32//s,i)}')
                I.append(g+'</g>')
    return im.size,F+I
class Sheet:
    map={}
    def __init__(s,im):s.size=im.size;s.layers=[('Icons',im)]
    def flat(s):return s.layers[0][1]
# ---- Zeichen: Farbflaechen in Bildpunkten, der schwarze Rand kommt als Kontur dazu
def shield(x,y):return f'M{x-.75} {y}H{x+.75}Q{x+1.5} {y} {x+1.5} {y+.9}V{y+2.4}Q{x+1.4} {y+3.1} {x+.6} {y+3.7}L{x} {y+4.1}L{x-.6} {y+3.7}Q{x-1.4} {y+3.1} {x-1.5} {y+2.4}V{y+.9}Q{x-1.5} {y} {x-.75} {y}Z'
def capsule(x,y,w):return rr_d(x-w/2,y,w,1,.45)
def bracket(x,y,s):   # Klammer, 4 hoch; s=1 offen nach rechts, -1 nach links
    X=lambda v:num(x+s*v);e=f'A.5 .5 0 0 {int(s<0)} ';return f'M{X(1.25)} {y}H{X(.8)}Q{X(0)} {y} {X(0)} {y+.8}V{y+3.2}Q{X(0)} {y+4} {X(.8)} {y+4}H{X(1.25)}{e}{X(1.25)} {y+3}H{X(1.2)}Q{X(1)} {y+3} {X(1)} {y+2.75}V{y+1.25}Q{X(1)} {y+1} {X(1.2)} {y+1}H{X(1.25)}{e}{X(1.25)} {y}Z'
def arc(x,y,s):       # Bogen, 4 hoch; s=1 Bauch rechts, -1 Bauch links
    X=lambda v:num(x+s*v);return f'M{X(.05)} {y+.15}Q{X(.35)} {y-.1} {X(.75)} {y+.1}Q{X(2)} {y+.9} {X(2)} {y+2}Q{X(2)} {y+3.1} {X(.75)} {y+3.9}Q{X(.35)} {y+4.1} {X(.05)} {y+3.85}Q{X(1)} {y+3} {X(1)} {y+2}Q{X(1)} {y+1} {X(.05)} {y+.15}Z'
def eye(x,y):return f'M{x-3.6} {y}C{x-3.6} {y-.85} {x-1.3} {y-1.95} {x} {y-1.95}C{x+1.3} {y-1.95} {x+3.6} {y-.85} {x+3.6} {y}C{x+3.6} {y+.85} {x+1.3} {y+1.95} {x} {y+1.95}C{x-1.3} {y+1.95} {x-3.6} {y+.85} {x-3.6} {y}Z'
def slits(x,y):return rr_d(x-1.5,y-1.1,1,2.2,.3)+rr_d(x+.5,y-1.1,1,2.2,.3)
def hat(x,y):return f'M{x} {y}Q{x+.4} {y} {x+.6} {y+.7}L{x+1.5} {y+1.6}V{y+2.65}H{x+.5}V{y+2.4}Q{x+.5} {y+2} {x} {y+2}Q{x-.5} {y+2} {x-.5} {y+2.4}V{y+2.65}H{x-1.5}V{y+1.6}L{x-.6} {y+.7}Q{x-.4} {y} {x} {y}Z'
# je Zeile: Farbflaechen, dazu schwarze Teile obenauf
GLYPHS=((bracket(12,5,1)+bracket(17,5,-1),''),(shield(15.5,17),''),None,(eye(13.5,43),slits(13.5,43)),(eye(13.5,53)+capsule(13.5,56,3),slits(13.5,53)),
    (eye(7.5,67)+arc(14,65,1),slits(7.5,67)),(arc(11,77,1)+arc(15,77,1),''),(eye(13.5,91)+hat(13.5,85),slits(13.5,91)),(bracket(8,101,1)+shield(12.5,101)+bracket(17,101,-1),''),
    (capsule(14.5,116,5),''),(arc(8,122,-1)+shield(12.5,122)+arc(17,122,1)+capsule(12.5,129,3),rect_d(10,130,5,1)),(shield(15.5,134)+capsule(15.5,141,3),rect_d(13,142,5,1)),(arc(8,149,-1)+eye(11.5,151)+arc(15,149,1),slits(11.5,151)))
TINTS=('636363','61ac77','3779c2','c3be2c','c73232','dbdcdb','ffffff')
TOP={7:85,8:101}                                # diese Zeilen haben oben keinen schwarzen Rand (im Original durchsichtig)
def signs():
    K=C('000000');o=['<defs>',*(f'<clipPath id="top{r}"><path d="{rect_d(0,y,20,12)}"/></clipPath>' for r,y in TOP.items()),'</defs>']
    for q,c in enumerate(TINTS):
        for r,g in enumerate(GLYPHS):
            col=C('27bd53' if q==1 and r<2 else c);o.append(f'<g id="r{r}c{q}" transform="translate({q*20} 0)"'+(f' clip-path="url(#top{r})">' if r in TOP else '>'))
            if g is None:
                # Ring: schwarze Raender, Farbe, innen ein dunkler Saum. Der gruene ist im Original halb durchsichtig, zwei haben keinen Saum
                R=lambda a,b,col:o.append(f'<path {paint(col)} fill-rule="evenodd" d="{dot_d(14.5,30.5,a)+dot_d(14.5,30.5,b)}"/>');edge=1.35 if q in(0,5) else 1.75
                R(3.45,2.65,K);R(1.35,.6,K);R(2.65,edge,col[:3]+(128 if q==1 else 255,))
                if edge>1.4:R(edge,1.35,tuple(v//2 for v in col[:3])+(192 if q==1 else 255,))
            else:o.append(f'<path {paint(K)} {paint(K,"stroke")} stroke-width="1.7" stroke-linejoin="round" d="{g[0]}"/><path {paint(col)} d="{g[0]}"/>'+(f'<path {paint(K)} d="{g[1]}"/>' if g[1] else ''))
            o.append('</g>')
    sheet_svg('wglg_100',(140,156),o)
    Y,T,R,B,G=map(C,('f5e350','68ecfa','e62b2b','479ff2','52d95e'));o=[]
    P=lambda c,*p:o.append(f'<path {paint(c)} d="{poly_d(p)}"/>')
    tl=lambda x,y,c:P(c,(x,y),(x+3,y),(x+3,y+.3),(x+.3,y+3),(x,y+3))
    tr=lambda x,y,c:P(c,(x,y),(x-3,y),(x-3,y+.3),(x-.3,y+3),(x,y+3));br=lambda x,y,c:P(c,(x,y),(x-3,y),(x-3,y-.3),(x-.3,y-3),(x,y-3))
    o.append(f'<path {paint(Y)} d="{rect_d(2,2,3,3)}"/>')
    for x,y in((12,2),(22,2),(24,4),(32,2),(34,4),(36,6)):tl(x,y,Y)
    P(T,(42,3),(45,5.5),(42,8));P(T,(58,3),(55,5.5),(58,8));P(T,(63,2),(68,2),(65.5,5));P(T,(72,8),(77,8),(74.5,5))
    tr(88,2,R);tr(98,2,B);tr(108,2,G);br(118,8,B);br(128,8,R)
    sheet_svg('wgsm_0',(130,10),o)
def sheet_svg(name,size,parts):
    w,h=size;t='\n'.join([f'<svg xmlns="{SVGNS}" xmlns:xlink="{XL}" xmlns:inkscape="{INK}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',f'<title>{name}</title>','<g inkscape:groupmode="layer" inkscape:label="Icons">',*parts,'</g>','</svg>',''])
    open(f'{HERE}svg/icons/{name}.svgz','wb').write(gzip.compress(t.encode(),9,mtime=0))
def crisp(t,w,h):
    """Originalgroesse ohne Kantenglaettung: ein Bildpunkt ist an, wenn seine Mitte getroffen ist."""
    import resvg_py
    k=9;i=Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=t.replace('<svg ','<svg shape-rendering="crispEdges" ',1),width=w*k,height=h*k,skip_system_fonts=True)))).convert('RGBA')
    return Image.frombytes('RGBA',(w,h),b''.join(bytes(i.getpixel((x*k+k//2,y*k+k//2))) for y in range(h) for x in range(w)))
def build(name):
    t=gzip.decompress(open(f'{HERE}svg/icons/{name}.svgz','rb').read()).decode();p=f'{name}.bmp';d=bytearray(open(p,'rb').read());o,n,row,old=parse(d);w,h=old.size
    if name in SIGNS:
        im=crisp(t,w,h);g=Image.new('RGBA',(w,h),(155,155,155,0));g.paste(im,(0,0),im.getchannel('A').point(lambda v:255 if v else 0));q=g.tobytes('raw','BGRA',row,-1)
        d[o:o+row*h]=q
        open(p,'wb').write(d);psd(f'{HERE}icons/{name}.psd',Sheet(im));return name
    im=picture(t,w,h)
    if n==1:px=im.quantize(palette=old,dither=Image.Dither.NONE).tobytes('raw','P',row,-1)
    elif n==3:px=im.tobytes('raw','BGR',row,-1)
    else:
        # vierter Kanal bleibt, wie er war
        px=bytearray(d[o:o+row*h]);q=im.tobytes('raw','BGRX',row,-1)
        for k in(0,1,2):px[k::4]=q[k::4]
    d[o:o+row*h]=px;open(p,'wb').write(d);psd(f'{HERE}icons/{name}.psd',Sheet(im.convert('RGBA')))
    return name
if __name__=='__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
    for k in('svg/icons','icons'):os.makedirs(HERE+k,exist_ok=True)
    only=[a for a in sys.argv[1:] if a[:2]!='--'];want=lambda n:not only or n in only
    if '--trace' in sys.argv:
        for n in sorted(p[:-4] for p in glob.glob('*.bmp') if p[:-4] not in SIGNS and want(p[:-4])):trace(n)
        if any(map(want,SIGNS)):signs()
    if '--mend' in sys.argv:
        for n,k,c in each(mend_sheet,sorted(p[:-4] for p in glob.glob('*.bmp') if p[:-4] not in SIGNS and want(p[:-4]))):
            if c:print(n,k,'Punkte in',*c)
    print(len(each(build,sorted(n for n in(os.path.basename(p)[:-5] for p in glob.glob(HERE+'svg/icons/*.svgz')) if want(n)))),'Tafeln')
