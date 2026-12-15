"""Lock previous native samples, then exercise the installed spawn-source declarations."""
from pathlib import Path
import hashlib,json,sys,struct
from collections import Counter
home=Path('docs/optimization/native-game-runtime/evidence')
out=Path('build/native-game-runtime/iteration-0562')
def prior(num):
 p=home/f'iteration-{num:04d}/original.py'
 data=p.read_bytes().replace(b'\r\n',b'\n')
 assert hashlib.sha256(data).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
 return data.decode('utf-8-sig')
def measure():
 ctx={'__name__':'declared'}
 exec(prior(555).split('for key,val in sorted(kv)')[0].replace('iteration-0555','iteration-0562'),ctx)
 assert ctx['decl']==(out/'keys.bin').read_bytes()
 wire=bytearray()
 records=Counter();values=Counter();types=Counter();names=Counter();groups=Counter()
 for j in range(len(ctx['sp'])):
    for i,pairs in enumerate(ctx['entities'](j)):
        row={}
        for k,v in pairs:row.setdefault(k.lower(),v)
        if not row.get('classname','').startswith('actor_') or not (int(row.get('spawnflags')or'0')&1):continue
        records[j]+=1
        assert 0<len(pairs)<=64 and sum(len(k)+len(v)+2 for k,v in pairs)<=4096
        wire.extend(struct.pack('<IIII',j,i,len(pairs),int(row['spawnflags'])))
        used=set()
        for k,v in pairs:
            ctx['verify'](k,v,'bsp')
            raw=ctx['rows'][-1]
            wire.extend(raw)
            t,bits=struct.unpack('<II',raw[-8:])
            if not t:continue
            assert k.lower() not in used
            used.add(k.lower())
            values[j]+=1;types[t]+=1
            if j==12:
                names[k.lower()]+=1
                if k.lower()=='script_health':groups[bits]+=1
 assert sum(records.values())==1918 and records[12]==92 and values[12]==69 and names['script_health']==10
 report=dict(maps=33,records=sum(records.values()),private=dict(bytes=len(wire),sha256=hashlib.sha256(wire).hexdigest()),
    samples=dict(ctx['cases']),types=dict(types),rows=[records[i]for i in range(33)],published=[values[i]for i in range(33)],
    pathfinder=dict(keys=dict(names),health_group_sizes=sorted(groups.values())),
    scope='All original SP actor spawn-source BSP key/value pairs. GAME 20040f70 stops at native dispatch or captures declared argument and setter arguments via the packed ENGINE table. Observations exclude script execution, actual registration order and random selection.')
 for name,data in [('spawners.bin',wire),('SPAWNERS.json',(json.dumps(report,indent=2,sort_keys=True)+'\n').encode())]:
    dest=out/name
    if not dest.exists():dest.write_bytes(data)
    assert dest.read_bytes()==data
 print(report['samples'],report['types'],report['pathfinder'],hashlib.sha256(data).hexdigest())
exec(prior(560).replace('iteration-0560','iteration-0562'),{'__name__':'baseline'})
measure()
