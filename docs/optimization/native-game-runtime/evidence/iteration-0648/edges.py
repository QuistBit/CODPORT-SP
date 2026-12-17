"""Controlled variations of the same seven-position trial, retaining individual receipts."""
from reference import *
def bits(f):return struct.unpack('<I',struct.pack('<f',f))[0]
def asfloat(i):return struct.unpack('<f',struct.pack('<I',i))[0]
delta=[x-y for x,y in zip(world,turn2)]
d2=math.sqrt(sum(v*v for v in delta[:2]))
ds=scalar(delta[0])**2+delta[1]**2+delta[2]**2
d3=math.sqrt(ds)
low=bits(d3)-(int(scalar(d3)>d3))
assert d2 < asfloat(low) < d3 < asfloat(low+1)
fields=0x898dc
assert [u(image,fields+i*4)for i in range(5)]==[0x2008da88,0x754,3,0,0]
assert bytes(image[0x8da88:0x8da88+9])==b'walkdist\0'
assert h(raw)=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
variations={
    'flag1':dict(flag=1),'long':dict(threshold=2048.),'zero':dict(threshold=0.),
    'flat':dict(threshold=scalar((d2+d3)*.5)),
    'lo':dict(threshold=asfloat(low)),'hi':dict(threshold=asfloat(low+1)),
    'above':dict(threshold=asfloat(low+2)),'neglo':dict(threshold=-asfloat(low)),
    'neghi':dict(threshold=-asfloat(low+1)),
    'expired':dict(timeout=24749),'exact':dict(timeout=24750),'future':dict(timeout=24751),
    'defer':dict(timeout=25250,flag=1),'occupied':dict(blocked=True),
    'gap':dict(graph='broken'),'no_start':dict(lookup='none'),'no_goal':dict(lookup='start'),
    'old_dead':dict(alive=0),'no_support':dict(support=False),'uninitialized':dict(initialize=False),
    'deadline':dict(until=25250),'reset_look':dict(trim=True)
}
def details(t):
    m=describe(t)
    return dict(name=m['label'],choice=m['choice'],code=m['classifier'],far=[p['far']for p in hits(t,'locomotion')],
        lengths=m['path'],traces=m['same'],mismatch=[len(p['diff'])for p in hits(t,'classify')],last=m['last'])
if __name__=='__main__':
    primary=json.loads((w/'BASE.json').read_bytes())
    print('XY, XYZ, lo, hi',d2,d3,asfloat(low),asfloat(low+1),flush=True)
    print(details(primary),flush=True)
    cases={}
    (w/'trials').mkdir(exist_ok=True)
    for label,kwargs in variations.items():
        p=w/'trials'/(label+'.json')
        t=trial(label,**kwargs)
        save(p,t)
        cases[label]=pin(p.read_bytes())
        print(details(t),flush=True)
    save(w/'CASES.json',cases)
