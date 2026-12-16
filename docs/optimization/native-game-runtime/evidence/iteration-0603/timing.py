"""Paired CPU and wall intervals from identical x86 test programs.
Run only after the authorized interactive test has returned.
"""
from pathlib import Path
import sys,hashlib,json,subprocess
from fractions import Fraction
s=Path('build/native-game-runtime/iteration-0602/owner-study').resolve()
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def put(p,b):
    if __name__!='verify' and not p.exists():
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
control=read(s.parent/'OWNER_STUDY.json')
candidate=read(s/'PILOT.json')
plan={'A':('plain',control['baseline']),'B':('pilot',candidate['paired']['pilot'])}
for key,(name,obj)in plan.items():
    assert pin((s/name/'test.exe').read_bytes())==obj['binary']
    assert obj['logs']['correct']==control['baseline']['logs']['correct']
    assert obj['calls']==control['baseline']['calls']
out=s/'timing'
if __name__!='verify':
    assert not out.exists() and out.resolve()==out
    out.mkdir()
windows=[]
for i,key in enumerate('ABBABAAB'):
    name,obj=plan[key]
    p=s/name/'test.exe'
    f=out/f'{i}-{key}.txt'
    if __name__!='verify':
        seq=subprocess.run([str(p),'unused','unused','time'],capture_output=True,timeout=120)
        assert not seq.returncode and not seq.stderr,(i,key,seq.returncode,seq.stderr[:160])
        put(f,seq.stdout)
    rows=f.read_bytes().decode().splitlines()
    assert len(rows)==2
    data={n:int(v)for n,v in (a.split('=')for a in ' '.join(rows).split())}
    assert [data[k]for k in ('fields','nodes','refs','pairs','storage','tasks')]==[512,1057,8,24,2022680,503344]
    per=obj['checks'][-1]['full_checks']
    assert data['complete_calls']==data['pairs']*per
    assert data['qpc']>0 and data['frequency']>0 and min(data['user_100ns'],data['kernel_100ns'])>=0
    data.update(key=key,digest=pin(f.read_bytes()))
    windows.append(data)
def summary(key):
    part=[x for x in windows if x['key']==key]
    assert len(part)==4
    n=sum(v['pairs'] for v in part)
    ns=Fraction(sum(v['user_100ns']+v['kernel_100ns']for v in part)*100,n)
    wall=sum(Fraction(v['qpc']*1000000000,v['frequency']) for v in part)/n
    visits=sum(v['complete_calls']for v in part)
    return dict(pairs=n,full_checks=visits,full_checks_per_pair=visits//n,
        bytes_per_side_per_pair=visits*(2022680+503344)//n,
        user_100ns=sum(v['user_100ns']for v in part),kernel_100ns=sum(v['kernel_100ns']for v in part),
        cpu_ns_per_pair=round(ns),qpc_ns_per_pair=round(wall))
report=dict(order='ABBABAAB',case='One fixed retained task, 1057 prepared refs, eight active. Two sides, no trace or ENGINE call.',
            inputs={k:v['binary']for k,(_,v)in plan.items()},windows=windows,summary={k:summary(k)for k in plan},
            original_game_comparison=False,interactive_gameplay=False,limited_thread_time_resolution=True)
put(out/'TIMING.json',(json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
print(report['summary'])
