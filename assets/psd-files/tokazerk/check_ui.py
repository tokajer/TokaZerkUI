"""Prueft alle XML-Dateien: fehlende Dateien, Texturen, Templates und doppelte tokazerk-Namen.

Aufruf: python3 assets/psd-files/tokazerk/check_ui.py
"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
import glob,re,collections,os,xml.etree.ElementTree as E
FS=glob.glob('*.xml')+glob.glob('Options/**/*.xml',recursive=True)
N=collections.Counter();W=collections.defaultdict(list);T=set();R=[]
for p in FS:
    for d in E.parse(p).getroot():
        n=(d.findtext('Name')or'').strip().lower()
        if d.tag=='Texture':
            T.add(n);f=d.findtext('File').strip()
            if f.lower().startswith('custom/') and not os.path.exists(f[7:]):print('DATEI FEHLT',p,f)
        else:N[d.tag,n]+=1;W[d.tag,n,os.path.basename(p)].append(p)
        for e in d.iter():
            if e.text and e.text.strip():R.append((p,e.tag,e.text.strip().lower()))
names={n for _,n in N}
print('fehlende Texturen',{(p,t) for p,g,t in R if g=='TextureName' and t not in T and t!='none'})
print('fehlende Templates',{(p,g,t) for p,g,t in R if ('emplate' in g) and t not in names and t not in('none','true','false') and not t.isdigit()})
# eine Variante in Options darf dieselben Namen haben wie das Fenster, das sie ersetzt
print('doppelt',[k for k in N if 'tokazerk' in k[1] and (sum(w[:2]==k for w in W)>1 or any(len(v)>len(set(v)) for w,v in W.items() if w[:2]==k))])
for p in glob.glob('assets/**/tokazerk*.tga',recursive=True)+glob.glob('Options/**/*.tga',recursive=True):
    b=open(p,'rb').read();w,h=b[12]|b[13]<<8,b[14]|b[15]<<8
    if b[-18:-2]!=b'TRUEVISION-XFILE':print('TGA-KENNUNG FEHLT',p)
    if w&(w-1) or h&(h-1):print('KEINE ZWEIERPOTENZ',p,w,h)
# Der Client kuerzt lange Texturnamen und verwechselt dann Bilder, deren Anfang gleich ist
short=collections.defaultdict(set)
for p in FS:
    for n in re.findall(r'<Texture>\s*<Name>([^<]*)',open(p,encoding='latin-1').read()):short[n[:30]].add(n)
for v in short.values():
    if len(v)>1:print('TEXTURNAMEN ZU LANG, der Client verwechselt sie',sorted(v))
# Eden baut die vierte Quickbar nur in dieses genaue Layout ein (siehe docs/HANDOVER.md)
w=next(d for d in E.parse('options_window.xml').getroot() if d.tag=='WindowTemplate')
opt=[w.findtext('Width'),w.findtext('Height')]
for c in w.iter('CheckBoxDef'):
    if c.findtext('ControlId') in('1017','1018','1019'):opt+=[c.findtext(k) for k in('Position/X','Position/Y','TemplateName','Data','LabelWidth')]
if opt!=['390','600','170','485','generic_check','One','35','215','485','generic_check','Two (Alt)','70','290','485','generic_check','Three (Ctrl)','70']:print('OPTIONEN: Layout passt nicht zu Eden, vierte Quickbar fehlt',opt)
for c in w:
    y=int(c.findtext('Position/Y') or 0)
    if y>=485 and c.findtext('ControlId') not in('1017','1018','1019') and (y<497 or c.tag not in('LabelDef','ButtonDef','CheckBoxDef')):print('OPTIONEN: Element stoert die vierte Quickbar',c.tag,y)
# Jede Variante in Options muss auch im Manager waehlbar sein (Submodul, siehe docs/HANDOVER.md)
M='external/tokazerk-ui-manager/src/Domain/'
if not os.path.exists(M+'Variant.cs'):print('Manager nicht geprueft, zuerst: git submodule update --init --recursive')
else:
    known=set(re.findall(r'"(Options/[^"]+)"',''.join(open(f,encoding='utf-8').read() for f in glob.glob(M+'*.cs'))))
    # NF, OF_3D und der Pfeil in Pink sind Standard, MapWindow waehlt die Kartengroesse
    known|={'Options/RealmWar/NF','Options/MapPointer/pink'}|set(glob.glob('Options/MapWindow/*'))
    print('fehlt im Manager',sorted(({os.path.dirname(p) for p in glob.glob('Options/**/*.xml',recursive=True)}|{p.split('/assets/')[0] for p in glob.glob('Options/**/assets/**/*.tga',recursive=True)})-known))
    print('nur im Manager',sorted(f for f in known if not os.path.isdir(f)))
