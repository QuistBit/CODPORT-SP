from pathlib import Path
import runpy
import struct
from copy import deepcopy
m=runpy.run_path(str(Path(__file__).with_name('read.py')))
read,u,hash63=m['read'],m['u'],m['checksum']
def fixture(i):
    n=i%7
    slot=sorted(m['owners'])[n]
    q=i//7
    now=1000+q*50
    tree=now-50 if q%2==0 else now
    p=[i+1,slot,1,77,0,n+1,0,n+101,0,now,now-50,tree,tree,tree,6*q+3,0,6*q+4,0,
       now-50,now,282,284,280,282,284,0,u(.5),u(.5),u(.7),u(.1),u(1.),3,2,1,n]
    # The first command starts two leaves. Later temporary targets revert to .5.
    new=q==0
    for step in range(3):
        for leaf in [280,282,284,282,284]:
            if leaf==280 or (new and step==0):
                p.extend([0]*4)
            else:
                p.extend([u(.000700000033) if new else u(.5),u(.7 if step==1 else .5),0,0])
    assert len(p)==95
    return p
def pack(p):
    prefix=f'[417 prone] owner={p[1]} tick={p[9]} method=9 start=900 duration=100 fit=1 terrain=0,0,0 traces=0\n'
    return prefix.encode()+b'[A63] '+struct.pack('>96I',*p,hash63(p)).hex().encode()+b'\n'
data=list(map(fixture,range(28)))
raw=b''.join(map(pack,data))
d=read(raw)
assert d['matches_E0333_split'] and d['events'][141][0]['pair_changed']==[282,284]
assert d['events'][141][1]['pair_intermediate_only']==[282,284]
assert not d['events'][141][1]['pair_changed']
alt=deepcopy(data)
alt[0][11:14]=[1000]*3
assert read(b''.join(map(pack,alt)))['previous']==13
rejected=0
def refuse(b):
    global rejected
    try:
        read(b)
    except (AssertionError,ValueError):
        rejected+=1
        return
    raise AssertionError('false acceptance')
for i,v in [(0,2),(2,2),(5,9),(7,33),(11,700),(12,1050),(13,1000),(16,9),
            (20,280),(22,282),(25,u(.1)),(31,2),(32,1),(33,0),(34,1),
            (60,u(.4)),(80,0),(83,u(.1)),(90,4)]:
    p=data[0].copy()
    p[i]=v
    refuse(pack(p)+raw[len(pack(data[0])):])
for b in [raw[:-1],raw[raw.index(b'\n')+1:],raw+pack(data[-1]),raw[:-len(pack(data[-1]))],
          raw.replace(b'[A63] ',b'[A63] f',1),raw.replace(b'tick=1000',b'tick=999',1),
          raw.replace(b'00000001',b'00000002',1),raw.replace(b'traces=0',b'traces=3',1)]:
    refuse(b)
assert m['goal'](0,u(.0001),.05)==[0,0]
assert m['goal'](u(.5),u(.501),.05)==[u(.501)]*2
print('synthetic 28, previous 14 and 13, rejections',rejected)
