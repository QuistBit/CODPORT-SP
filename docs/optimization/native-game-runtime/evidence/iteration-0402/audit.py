from pathlib import Path
import struct,re,zipfile,sys,json,hashlib
game=Path(sys.argv[1])
raw=game.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
def u(b,o=0):return struct.unpack_from('<I',b,o)[0]
pe=u(raw,60)
base=u(raw,pe+52)
image=bytearray(u(raw,pe+80))
for k in range(struct.unpack_from('<H',raw,pe+6)[0]):
    _,_,rva,n,off=struct.unpack_from('<8sIIII',raw,pe+24+struct.unpack_from('<H',raw,pe+20)[0]+40*k)
    image[rva:rva+n]=raw[off:off+n]
def z(a):
    if not base<a<base+len(image):return ''
    return bytes(image[a-base:a-base+64]).split(b'\0',1)[0].decode('ascii','replace')
def row(a):
    i=a-base
    return (hex(a),z(u(image,i)),hex(u(image,i+4)))
ev=Path('docs/optimization/native-game-runtime/evidence')
work=Path('build/native-game-runtime/iteration-0402')
game_dir=work/'candidate-src/src/game'
sites=json.loads((ev/'iteration-0388/PATHFINDER_METHOD_ADMISSION.json').read_bytes())['receiver_audit']['sites']
source=(game_dir/'cod1_gsc/gsc_fixture.c').read_bytes().decode('latin1')
region=source[source.index('enum {ENTITY_METHOD_ACTOR_DROP='):source.index('static int entity_method_arity(')]
ranges=[(0x200891d8,5),(0x20089540,59),(0x2008a600,23),(0x2008a828,12),(0x2008a888,89),(0x2008b128,14),(0x2008b1f8,37)]
names={}
origins={}
for start,n in ranges:
    origins[hex(start)]=[hex(base+m.start()) for m in re.finditer(re.escape(struct.pack('<I',start)),image[:0x87000])]
    assert origins[hex(start)]
    for a in range(start,start+n*8,8):
        entry,word,func=row(a)
        assert re.fullmatch('[a-zA-Z0-9_]{2,62}',word) and 0x20001000<=int(func,16)<0x20087000
        names.setdefault(word.lower(),[]).append([entry,func])
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ESP,UC_X86_REG_EIP
uc=Uc(UC_ARCH_X86,UC_MODE_32)
uc.mem_map(base,len(image));uc.mem_write(base,bytes(image))
stack=0x70001000
uc.mem_map(stack-4096,0x3000)
stop,buf,nameptr,flag=stack+128,stack+256,stack+512,stack+520
order=[0x20069e10,0x20074750,0x20016b40,0x2003a080,0x2003fc30,0x2001a780,0x200388c0]
visits=[]
def enter(cpu,ip,size,ctx):visits.append(ip)
for ip in order:uc.hook_add(UC_HOOK_CODE,enter,begin=ip,end=ip)
def query(name):
    visits.clear()
    uc.mem_write(stack,struct.pack('<III',stop,nameptr,flag))
    uc.mem_write(buf,name.encode()+b'\0')
    uc.mem_write(nameptr,struct.pack('<III',buf,0,1234))
    uc.reg_write(UC_X86_REG_ESP,stack)
    uc.emu_start(0x20038930,stop,count=50000)
    assert uc.reg_read(UC_X86_REG_EIP)==stop and uc.reg_read(UC_X86_REG_ESP)==stack+4
    assert u(uc.mem_read(flag,4))==0 and visits==order[:len(visits)]
    handler=uc.reg_read(UC_X86_REG_EAX)
    canonical=u(uc.mem_read(nameptr,4))
    if not handler:
        assert canonical==buf and visits==order
        return None
    assert z(canonical)==name
    return [hex(visits[-1]),hex(handler)]
report=[]
for s in sites:
    spelling=s['method'].lower()
    actual=query(spelling)
    assert actual and actual[1] in [r[1] for r in names[spelling]],(spelling,actual)
    direct=actual if spelling==s['method'] else query(s['method'])
    report.append(dict(name=s['method'],lookup=actual,verbatim=bool(direct),site=[s['module'],s['line'],s['argc'],s['kind']],rows=names.get(spelling,[]),
      in_fixture_region=('"'+spelling+'"') in region.lower()))
assert len(report)==64 and all(s['rows'] for s in report)
obj=dict(order=[hex(x) for x in order],table_base_references=origins,game=hashlib.sha256(raw).hexdigest(),
    scope='First 64 spellings from E0390. Original 38930 resolver on lowercased names and verbatim spellings. Port direct descriptor literals do not establish profile selection. No method bodies called here.',
    unique_folded=len(set(s['name'].lower() for s in report)),
    table_hits=sum(bool(s['rows']) for s in report),
    literal_hits=sum(s['in_fixture_region'] for s in report),sites=report)
(work/'BINDINGS.json').write_bytes((json.dumps(obj,indent=2)+'\n').encode())
print(obj['unique_folded'],obj['table_hits'],obj['literal_hits'])
print('direct literals:',[x['name'] for x in report if x['in_fixture_region']])
print('no table row:',[x['name'] for x in report if not x['rows']])
