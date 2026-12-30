"""Verify the staged CGAME without running cl, link, the DLL or the game."""
from prepare37 import *
import struct,re,importlib.util
def headers(path):
    b=path.read_bytes()
    def u(pos):return struct.unpack_from('<I',b,pos)[0]
    def s(pos):return struct.unpack_from('<H',b,pos)[0]
    pe=u(60)
    assert b[:2]==b'MZ' and b[pe:pe+4]==b'PE\0\0'
    opt=pe+24
    assert s(pe+4)==0x14c and s(opt)==0x10b and s(pe+22)&0x2000
    sections=opt+s(pe+20)
    def off(v):
        for i in range(sections,sections+40*s(pe+6),40):
            if 0<=v-u(i+12)<u(i+16):return v-u(i+12)+u(i+20)
        raise ValueError(v)
    def string(v):
        i=off(v);return b[i:b.index(b'\0',i)].decode('ascii')
    e=off(u(opt+96));exports={}
    assert u(e+20)==u(e+24)==2
    for i in range(2):
        j=s(off(u(e+36))+i*2)
        assert j<2 and u(off(u(e+28))+4*j)
        exports[string(u(off(u(e+32))+i*4))]=u(e+16)+j
    assert set(exports)=={'dllEntry','vmMain'}
    imports=set();d=off(u(opt+104))
    while u(d+12):
        lib=string(u(d+12)).lower()
        at=off(u(d) or u(d+16))
        while u(at):
            v=u(at)
            imports.add(lib+'!'+(str(v&65535) if v>>31 else string(v+2)))
            at+=4
        d+=20
    return exports,imports
def strings(path):
    data=path.read_bytes()
    formats=re.findall(rb'\[A(?:28C|30C)\][ -~]+\n\x00',data)
    assert len(formats)==6
    expect={b'[A28C] B %u %u',b'[A28C] R %u%s',b'[A28C] E %u %u %u %u %u',
        b'[A30C] R %u %u %u%s',b'[A30C] B %u %u %llu %u',b'[A30C] E %u %u %u %u %u %u'}
    assert {f[:-2] for f in formats}==expect and b'[A30G]' not in data
    return canonical(sorted(f.decode() for f in formats))
def image_size(path):
    b=path.read_bytes()
    pe=struct.unpack_from('<I',b,60)[0]
    return struct.unpack_from('<I',b,pe+24+56)[0]
def standalone(path,result):
    assert pin(path)==result['dll'] and strings(path)==result['format']
    names,imports=headers(path)
    assert names==result['exports'] and canonical(sorted(imports))==result['imports']
    assert result['abi']==[86,61] and result['protocol']==61
    assert image_size(path)==result['image_size']
    assert result['capacity']==32768
    assert all(t['rc']==(2 if k=='reject' else 0) for k,t in result['operations'].items())
def full(root,w,kit):
    worker=w/'build/worker'
    logs=kit.parent/'logs'
    old=worker/'a31/set01/bin/cgamex86.dll'
    meta=read(prior/'RESULT.json')
    source=check(root,w,kit,'compiled')
    assert source==read(logs/'prepare.log')==read(logs/'closure.log')
    assert (source['local'],source['foreign'])==(100,145)
    dll=kit/'bin/cgamex86.dll'
    obj=kit/'obj/cg_ents.obj'
    names,imports=headers(dll)
    assert (names,imports)==headers(old)
    assert image_size(dll)-image_size(old)==(32768-1024)*136
    assert strings(old)==strings(dll)==strings(obj)
    assert all(obj.read_bytes().count(s.encode())==1 for s in meta['symbols'])
    ops=read(logs/'operations.json')
    assert set(ops)=={'cl','prepare','link','closure','pack','check','long','longlink','reject'}
    for k,t in ops.items():
        cp=read(worker/'checkpoint-history'/t['record'])['last_operation']
        assert cp['exit_code']==t['rc']==(2 if k=='reject' else 0)
        assert cp['name']=='A37 '+k and t['log']==pin(logs/(k+'.log'))
        assert cp['logs'][0]['sha256']==t['log']['sha256']
    files={k:pin(kit.parent/k) for k in ('training37.pyz','link37.pyz')}
    assert {k:t['sha256'] for k,t in files.items()}==read(logs/'pack.log')
    assert read(logs/'reject.log')['failures']==['A28C'] and not read(logs/'reject.log')['accepted']
    assert read(logs/'long.log')['accepted'] and read(logs/'long.log')['insertions']['tracked_inserts']==8190
    assert read(logs/'longlink.log')['observer_lower_bound']['A28_cgame_copies']==8190*3
    effective=read(here.parent/'audio-a30/RESULT.json')['bindings']['cgame']
    hashes={k:pin(kit/'inputs'/k) for k in effective}
    assert sorted(k for k in hashes if hashes[k]!=effective[k]['effective'])==list(source['changed'])
    return dict(experiment='A37',base='A31',source=source,inputs=hashes,
      abi=meta['abi'],protocol=meta['protocol'],capacity=32768,original_capacity=1024,operations=ops,
      dll=pin(dll),image_size=image_size(dll),object=pin(obj),dependencies=pin(kit/'obj/cg_ents.json'),
      exports=names,imports=canonical(sorted(imports)),format=strings(dll),symbols=meta['symbols'],
      readers=files,tests=read(logs/'check.log'),synthetic=pin(kit.parent/'synthetic.txt'),
      rejected_interval=read(logs/'reject.log')['interval_sha256'],
      drivers_lf={k:digest((here/k).read_bytes().replace(b'\r\n',b'\n')) for k in
                 ('prepare37.py','verify37.py','single.cmd','pack.py','check.py')})
if __name__=='__main__':
    expected=read(here/'RESULT.json')
    if len(sys.argv)==2:standalone(Path(sys.argv[1]),expected)
    else:
        folder=Path(sys.argv[2]).resolve()
        assert full(Path(sys.argv[1]).resolve(),Path.cwd().resolve(),folder)==expected
        standalone(folder/'bin/cgamex86.dll',expected)
    print(json.dumps(expected['dll']))
