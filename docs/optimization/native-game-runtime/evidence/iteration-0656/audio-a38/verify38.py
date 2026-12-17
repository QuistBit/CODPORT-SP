"""Verify the staged CGAME without running cl, link, the DLL or the game."""
from prepare38 import *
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
def receipt38(path):
    tags=re.findall(rb'\[A38C\][ -~]+\n\x00',path.read_bytes())
    assert len(tags)==3 and {t[:-2] for t in tags}=={b'[A38C] B %u %u',b'[A38C] R %u %u%s',b'[A38C] E %u %u %u %u %u'}
    assert b'[A38S]' not in path.read_bytes()
    return canonical(sorted(t.decode() for t in tags))
def codec(root,w):
    i=root/'build/native-game-runtime/iteration-0653'
    key='src/qcommon/msg.c'
    msg=i/'candidate-src'/key
    inputs=read(w/'a23/set01/INPUTS.json')
    result=read(here.parent/'audio-a23/RESULT.json')
    assert canonical(inputs)==result['archives']
    assert read(i/'wolf-inputs.json')[key]==pin(msg)==inputs['iteration-0626/candidate-src/'+key]
    text=msg.read_text()
    table=re.findall(r'NETF\( (cod1TurretActor(?:Current|Phases|GenericCurrent)\[[0-9]+\](?:\[[0-9]+\])?) \), 0}',text)
    expected=[f'cod1TurretActorCurrent[{i}][{k}]' for i in range(2) for k in range(25)]
    expected+=[f'cod1TurretActorPhases[{i}][{k}]' for i in range(2) for k in range(21)]
    expected+=[f'cod1TurretActorGenericCurrent[{i}]' for i in range(98)]
    assert table==expected
    lines=text.splitlines()
    assert 'fullFloat == 0.0f' in lines[1418] and 'MSG_WriteBits( msg, 0, 1 )' in lines[1419]
    assert 'MSG_ReadBits( msg, 1 ) == 0' in lines[1568] and '*(float *)toF = 0.0f;' in lines[1569]
    obj=root/'build/native-game-runtime/iteration-0624/rebuilt/obj/wolf/msg.obj'
    assert pin(obj)==inputs['iteration-0624/rebuilt/obj/wolf/msg.obj']
    assert str(obj) in (w/'a33/set01/link.rsp').read_text(encoding='utf-16').split()
    assert pin(w/'a33/set01/link.rsp')==read(here.parent/'audio-a33/RESULT.json')['files']['link.rsp']
    return dict(words=len(table),source=pin(msg),object=pin(obj))
def standalone(path,result):
    assert pin(path)==result['dll'] and strings(path)==result['format'] and receipt38(path)==result['format38']
    names,imports=headers(path)
    assert names==result['exports'] and canonical(sorted(imports))==result['imports']
    assert result['abi']==[86,61] and result['protocol']==61
    assert image_size(path)==result['image_size']
    assert result['capacity']==32768 and result['keys']==1024
    assert all(t['rc']==(2 if k in ('reject','oldreject') else 0) for k,t in result['operations'].items())
def full(root,w,kit):
    worker=w/'build/worker'
    logs=kit.parent/'logs'
    old=worker/'a37/set01/bin/cgamex86.dll'
    meta=read(prior37/'RESULT.json')
    source=check38(root,w,kit,'compiled')
    assert source==read(logs/'prepare.log')==read(logs/'closure.log')
    assert (source['local'],source['foreign'])==(100,145)
    dll=kit/'bin/cgamex86.dll'
    obj=kit/'obj/cg_ents.obj'
    names,imports=headers(dll)
    assert (names,imports)==headers(old)
    assert image_size(dll)-image_size(old)==819200
    assert strings(old)==strings(dll)==strings(obj)
    assert receipt38(dll)==receipt38(obj)
    symbols=meta['symbols']+['A38Visit','A38Flush']
    assert all(obj.read_bytes().count(s.encode())==1 for s in symbols)
    ops=read(logs/'operations.json')
    assert set(ops)=={'cl','overlay','overlay-check','prepare','link','closure','pack','fixture','accept','details','reject','oldreject'}
    for k,t in ops.items():
        cp=read(worker/'checkpoint-history'/t['record'])['last_operation']
        assert cp['exit_code']==t['rc']==(2 if k in ('reject','oldreject') else 0)
        assert cp['name']=='A38 '+k and t['log']==pin(logs/(k+'.log'))
        assert cp['logs'][0]['sha256']==t['log']['sha256']
    files={k:pin(kit.parent/k) for k in ('training38.pyz','link38.pyz')}
    assert {k:t['sha256'] for k,t in files.items()}==read(logs/'pack.log')
    assert not read(logs/'reject.log')['accepted'] and not read(logs/'oldreject.log')['accepted']
    test=read(logs/'accept.log')
    assert test['accepted'] and test['A38']['negative_zero_words']==21 and test['A38']==read(logs/'details.log')['A38']
    hashes={k:pin(kit/'inputs'/k) for k in meta['inputs']}
    assert sorted(k for k in hashes if hashes[k]!=meta['inputs'][k])==list(source['changed'])
    return dict(experiment='A38',base='A37',source=source,inputs=hashes,game=read(here/'SOURCE.json')[game],
      abi=meta['abi'],protocol=meta['protocol'],capacity=32768,keys=1024,operations=ops,
      dll=pin(dll),image_size=image_size(dll),object=pin(obj),dependencies=pin(kit/'obj/cg_ents.json'),
      exports=names,imports=canonical(sorted(imports)),format=strings(dll),format38=receipt38(dll),symbols=symbols,
      readers=files,tests=read(logs/'fixture.log'),synthetic=pin(kit.parent/'synthetic.txt'),codec=codec(root,worker),
      drivers_lf={k:digest((here/k).read_bytes().replace(b'\r\n',b'\n')) for k in
                 ('prepare38.py','stage38.py','verify38.py','single.cmd','pack.py','fixture.py','main38.py','wire38.py','capture.inc')})
if __name__=='__main__':
    expected=read(here/'RESULT.json')
    if len(sys.argv)==2:standalone(Path(sys.argv[1]),expected)
    else:
        folder=Path(sys.argv[2]).resolve()
        assert full(Path(sys.argv[1]).resolve(),Path.cwd().resolve(),folder)==expected
        standalone(folder/'bin/cgamex86.dll',expected)
    print(json.dumps(expected['dll']))
