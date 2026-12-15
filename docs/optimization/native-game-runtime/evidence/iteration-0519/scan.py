from pathlib import Path
import sys,hashlib,zipfile,json,re
assets=Path(sys.argv[1])
w=Path('build/native-game-runtime/iteration-0519')
def sha(b):return hashlib.sha256(b).hexdigest()
idx={}
for pak in sorted(assets.glob("pak*.pk3")):
    with zipfile.ZipFile(pak) as z:
        for x in z.infolist():
            name=x.filename.lower().replace('\\','/')
            if name.endswith('.gsc'):idx[name]=(pak.name,z.read(x))
def clean(t):
    return re.sub(r'//[^\n]*|/\*.*?\*/',lambda m:'\n'*m.group(0).count('\n'),t,flags=re.S)
rx=re.compile(r'(?i)\b(giveMaxAmmo|setViewmodel|stopEngineSound|setTurretTargetEnt|clearTurretTarget|freevehicle|startfiring|stopfiring|ShootTurret|maketurretunusable)\s*\(')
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
        if kind in ('givemaxammo','setviewmodel') and not name.startswith(('character/mp','maps/mp/')):print(name,line,context[-1:] or '-',kind,argument[:70])
    if rows:sites.append(dict(path=name,pak=pak,source=sha(b),calls=rows))
print(count,len(idx))
assert len(idx)==809 and sum(count.values())==157
def sp(name):return not name.startswith(('character/mp','maps/mp/'))
coverage=Counter()
for site in sites:
    if sp(site['path']):
        for item in site['calls']:
            coverage[item['kind']]+=1
            if item['kind'] in ('givemaxammo','setviewmodel'):assert item['receiver']=='level.player'
a=clean(idx['maps/_spawner.gsc'][1].decode('cp1252')).splitlines()
assert a[1396].strip()=='return;' and 'givemaxammo' in a[1403].lower()
assert coverage['givemaxammo']==coverage['setviewmodel']==4
print(coverage)
(w/'SITES.json').write_bytes((json.dumps(dict(paths=sites,stats=count,scripts=len(idx),sp_names=coverage,spawner_return=1397),indent=2)+'\n').encode())
