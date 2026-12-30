"""Confirm the combined branch on the observed path, using the reference classifier."""
from pathlib import Path
import sys,hashlib,json,itertools
assert __debug__
d=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0649')
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def verified(k,name):
    folder=d/f'iteration-{k:04d}'
    raw=(folder/name).read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((folder/'MANIFEST.json').read_bytes())['files'][name]
    return raw
def run():
    for k in ('boundary.py','edges.py','reference.py','ORDER.json','BUILD_INPUTS.json'):verified(648,k)
    sys.path.insert(0,str((d/'iteration-0648').resolve()))
    import boundary as n
    assert pin(n.raw)==json.loads(verified(648,'BUILD_INPUTS.json'))['reference']
    n.begin()
    m=n.m
    seen={}
    def watch(m,pc,size,user):
        off=pc-n.base
        if off==0x548c0:
            assert not seen
            seen['far']=n.get(m.reg_read(n.SP)+4)
        if off==0x548c7:
            assert list(seen)==['far']
            seen['code']=m.reg_read(n.AX)
        if off==0x53330:seen['stationary']=seen.get('stationary',0)+1
    for off in (0x548c0,0x548c7,0x53330):
        m.hook_add(n.UC_HOOK_CODE,watch,begin=n.base+off,end=n.base+off)
    rows=[]
    for threshold,obs,mode,timeout,deadline,inside in itertools.product(
           (128.,n.asfloat(n.low),n.asfloat(n.low+1),2048.),(2047,0),(0,1),(0,n.when+1),
           (0,n.when-1,n.when+199,n.when+200),(0,1)):
        seen.clear()
        n.frame((1,2))
        n.put(n.actor+0x23c,n.oldsource)
        n.put(n.actor+0x11d0,mode);n.put(n.actor+0x770,timeout)
        n.put(n.actor+0x748,deadline);n.half(n.actor+0x6fe,obs)
        n.f(n.actor+0x754,threshold)
        n.half(n.actor+0x78e,inside<<8)
        n.put(n.actor+0x268,0xabcdef98)
        n.compute(0x65482,n.base+0x6552e,-4)
        assert seen.get('stationary',0)==int(seen['code']==1)
        assert seen['code'] in (0,1,2) and n.get(n.actor+0x268)==0xabcd0098
        assert bytes(m.mem_read(n.actor+0x700,12))==n.expected[0x38c:0x398]
        assert n.get(n.actor+0x748)==deadline and n.get(n.actor+0x11d0)==mode
        assert n.get(n.actor+0x278)==n.get(n.actor+0x27c)==0
        assert bytes(m.mem_read(n.actor+0x78f,1))==bytes([inside])
        request=n.get(n.actor+0x240)
        assert request in (n.idle,n.idle-16,n.idle+16)
        rows.append([n.bits(threshold),obs,mode,timeout,deadline,inside,seen['far'],seen['code'],
          seen.get('stationary',0),request,n.get(n.actor+0x260),n.get(n.actor+0x120),n.short(n.actor+0x6fe),n.get(n.actor+0x770)])
    assert len(rows)==256
    n.save(w/'JOINT.json',rows)
    from collections import Counter
    print(len(rows),Counter((r[7],hex(r[9]),r[10],r[11]) for r in rows))
if __name__=='__main__':run()
