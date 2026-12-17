"""Private, explicitly classified rows for the first 53500 pass."""
from pathlib import Path
import json,struct,hashlib,itertools,sys,random
assert __debug__
w=Path('build/native-game-runtime/iteration-0650')
e=Path('docs/optimization/native-game-runtime/evidence')
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def read(p):return json.loads(p.read_bytes())
def save(p,obj):
    data=(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    if not p.exists():p.write_bytes(data)
    assert p.read_bytes()==data
def verified(k,key):
    folder=e/f'iteration-{k:04d}'
    data=(folder/key).read_bytes().replace(b'\r\n',b'\n')
    assert pin(data)==read(folder/'MANIFEST.json')['files'][key]
    return data
def f(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def word(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def value(x):return struct.unpack('<f',struct.pack('<I',x))[0]
def vec(text):return tuple(f(float(i))for i in text.split(','))
pf=json.loads(verified(647,'ENTRY.json'))['pathfinder']
request=pf['staged_route']['request']
where=vec(request['origin'])
peers=[r for r in pf['early_inputs']['active_peers']if r['frame']==472]
assert [r['slot']for r in peers]==[178,536,537] and vec(peers[0]['xyz'])==where
path=bytearray(984)
for item in pf['staged_route']['nonzero']:
    struct.pack_into('<I',path,4*item['n'],int(item['value'],16))
assert pin(path)==json.loads(verified(649,'BUILD_INPUTS.json'))['controls']['path']
clock=request['now']
assert clock==24750
def plus(q,v):return tuple(f(a+b) for a,b in zip(q,v))
def other(index,slot,team,actor,trajectory,current=None):
    return [index,slot,team,actor,trajectory,current if current is not None else trajectory]
def series():
    measured=[other(i,r['slot'],1,1,vec(r['xyz'])) for i,r in enumerate(peers[1:],1)]
    def test(label,origin=where,team=1,category=4,mode=0,timeout=0,interval=96.,move=(0.,0.),
             mask=0x02820011,look=32768.,tail=2047,deadline=0,rows=None,own=0):
        return dict(label=label,origin=origin,team=team,category=category,mode=mode,timeout=timeout,interval=interval,move=move,
            mask=mask,look=look,tail=tail,deadline=deadline,rows=measured if rows is None else rows,own=own)
    yield test('map_inputs')
    for category,mode,timeout,tail,deadline in itertools.product((4,1,7),(0,1),(clock-1,clock,clock+1),(2047,0),(0,clock,clock+1)):
        yield test('timers',category=category,mode=mode,timeout=timeout,tail=tail,deadline=deadline)
    zero=(0.,0.,0.)
    def single(label,pos,otherTeam=1,actor=1,current=None,at=1,**kwargs):
        return test(label,origin=zero,rows=[other(at,536 if actor else 0,otherTeam,actor,pos,current)],**kwargs)
    for ours,his,actor,mask in itertools.product(range(4),range(4),(0,1),(0x02820011,0x02820031)):
        yield single('teams',(24.,0.,0.),his,actor,team=ours,mask=mask)
    for category,axis,sign in itertools.product((1,4,7),range(3),(-1.,1.)):
        for distance in (0.,1.,30.,50.,79.,80.,81.,96.,189.,190.,191.):
            pos=[0.]*3;pos[axis]=sign*distance
            if axis==2:pos[0]=10.
            yield single('axis',tuple(pos),category=category)
    for n in (30.,80.,96.,190.,250.):
        for d in (-1,0,1):
            varying=value(word(n)+d)
            for x,y,z in ((varying,0.,0.),(10.,0.,varying)):
                yield single('edge',(x,y,z),move=(1.,0.),interval=n)
    for u,v,spacing in itertools.product((0.,f(.049999),f(.05),2.,10.,-10.),(0.,2.),(0.,29.,30.,60.,96.,192.,300.)):
        yield single('radius',(120.,0.,0.),interval=spacing,move=(u,v))
    for look,dirx,diry in itertools.product((0.,value(0x3a83126f),value(0x3a831270),32768.),
                                             (-30.,0.,30.),(-30.,0.,30.)):
        yield single('behind',(dirx,diry,0.),look=look)
    for far,actor in itertools.product((0,1),(0,1)):
        points=((20.,0.,0.),(500.,0.,0.))
        yield single('separate',points[far],actor=actor,current=points[1-far],mask=0x02820031,at=35)
    for own in (0,1,17,35):
        for first in (2,18,34):
            rows=[other(16,87,1,1,(200.,200.,5.)),other(first,535,1,1,(28.,0.,0.)),other(33,537,1,1,(50.,0.,0.))]
            yield test('order',origin=zero,own=own,rows=rows)
    rng=random.Random(650)
    for j in range(256):
        a=tuple(f(rng.uniform(-4096,4096))for _ in range(3))
        b=plus(a,(f(rng.uniform(-215,215)),f(rng.uniform(-215,215)),f(rng.uniform(-92,92))))
        cur=plus(a,(500.,0.,0.))
        yield test('sample',origin=a,team=j%4,category=(4,1,7)[j%3],mask=0x02820011|(j&0x20),
            interval=f(rng.uniform(.25,280.)),move=tuple(f(rng.uniform(-9,9))for _ in range(2)) if j%2 else (0.,0.),
            rows=[other(1+j%35,536 if j%5 else 0,j%3,int(bool(j%5)),b,cur)])
