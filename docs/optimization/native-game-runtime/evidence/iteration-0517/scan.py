from pathlib import Path
import sys,hashlib,zipfile,json,re
assets=Path(sys.argv[1])
w=Path('build/native-game-runtime/iteration-0517')
def sha(b):return hashlib.sha256(b).hexdigest()
idx={}
for pak in sorted(assets.glob("pak*.pk3")):
    with zipfile.ZipFile(pak) as z:
        for x in z.infolist():
            name=x.filename.lower().replace('\\','/')
            if name.endswith('.gsc'):idx[name]=(pak.name,z.read(x))
def clean(t):
    return re.sub(r'//[^\n]*|/\*.*?\*/',lambda m:'\n'*m.group(0).count('\n'),t,flags=re.S)
from collections import Counter
rx=re.compile(r'(?i)\b(useturret|getturret|stopuseturret|settargetentity|cleartargetentity|setmode|isfiringturret|startfiring|stopfiring|shootturret)\s*\(([^()]*)\)')
sites=[];count=Counter();forms=Counter()
for name,(pak,b) in sorted(idx.items()):
    t=clean(b.decode('cp1252','replace'))
    rows=[]
    for f in rx.finditer(t):
        kind=f[1].lower();count[kind]+=1
        args=f[2].strip();forms[(kind,args)]+=1
        line=t.count('\n',0,f.start())+1
        rows.append(dict(kind=kind,line=line,argument_hash=sha(args.encode())))
    if rows:sites.append(dict(path=name,pak=pak,source=sha(b),calls=rows))
print(count,len(idx),len(sites),len(forms))
print(forms.most_common(14))
doc=dict(paths=sites,stats=count,scripts=len(idx),forms=len(forms))
if __name__!='__main__':assert len(idx)==809
else:(w/'SITES.json').write_bytes((json.dumps(doc,indent=2)+'\n').encode())
