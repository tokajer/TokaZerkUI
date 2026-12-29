"""Writes tokazerk.json and versioninfo.txt, the files by which the TokaZerk UI Manager recognises the UI.

Usage: python3 assets/psd-files/tokazerk/manager_files.py [VERSION]

Releases have both files, a cloned folder does not. Git ignores them. Without VERSION the newest tag
in the history is used. Run it again after a new release.
"""
import datetime,json,os,re,subprocess,sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
if len(sys.argv)>1:v=sys.argv[1]
else:
    try:r=subprocess.run(['git','describe','--tags','--abbrev=0'],capture_output=True,text=True)
    except FileNotFoundError:sys.exit('git not found, give the version: manager_files.py 2.1.0')
    if r.returncode:sys.exit('no tag found, run "git fetch --tags" or give the version: manager_files.py 2.1.0')
    v=r.stdout.strip()
v=v.removeprefix('v')
if not re.fullmatch(r'\d+\.\d+\.\d+(-beta\.\d+)?',v):sys.exit(f'"{v}" is no version like 2.1.0 or 2.1.0-beta.5')
with open('.github/versioninfo.txt',encoding='utf-8') as f:text=f.read().replace('@VERSION@',v)
with open('versioninfo.txt','w',encoding='utf-8',newline='\n') as f:f.write(text)
with open('tokazerk.json','w',encoding='utf-8',newline='\n') as f:
    f.write(json.dumps({'name':'TokaZerkUI','version':v,'built':datetime.date.today().isoformat()},indent=2)+'\n')
print(f'tokazerk.json and versioninfo.txt written, version {v}')
