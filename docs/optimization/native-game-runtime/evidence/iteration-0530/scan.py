from pathlib import Path
import sys,hashlib,zipfile,json,re
assets=Path(sys.argv[1])
w=Path('build/native-game-runtime/iteration-0530')
def sha(b):return hashlib.sha256(b).hexdigest()
idx={}
for pak in sorted(assets.glob("pak*.pk3")):
    with zipfile.ZipFile(pak) as z:
        for x in z.infolist():
            name=x.filename.lower().replace('\\','/')
            if name.endswith('.gsc'):idx[name]=(pak.name,z.read(x))
def clean(t):
    return re.sub(r'//[^\n]*|/\*.*?\*/',lambda m:'\n'*m.group(0).count('\n'),t,flags=re.S)
rx=re.compile(r'(?i)\b(getstance|getanimtime|isSuppressed|canAttackEnemyNode|isInCriticalSection|getHitEntType|getHitYaw|isDeflected|getGroundEntType|isFiringTurret|getspeedmph|getwheelsurface)\s*\(')
from collections import Counter
sites=[];count=Counter()
for name,(pak,b) in sorted(idx.items()):
    t=clean(b.decode('cp1252','replace'))
    rows=[]
    for f in rx.finditer(t):
        kind=f[1].lower();count[kind]+=1
        line=t.count('\n',0,f.start())+1
        context=t[t.rfind('\n',0,f.start())+1:f.start()].strip().split()
        argument=t[f.end():].split(')',1)[0].strip()
        rows.append(dict(kind=kind,line=line,receiver=context[-1] if context else None,argument_hash=sha(argument.encode())))
        if kind=='getstance':print(name,line,context[-1:] or '-',kind,argument[:70])
    if rows:sites.append(dict(path=name,pak=pak,source=sha(b),calls=rows))
print(count,len(idx))
assert len(idx)==809 and count['getstance']
(w/'SITES.json').write_text(json.dumps(dict(total=len(idx),calls=count,sites=sites),indent=2)+'\n')
