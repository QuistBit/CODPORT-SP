"""Run the ENGINE definition sizing path with controlled, already-retained symbol lists."""
from pathlib import Path
import struct,re,hashlib,runpy,sys,json,zipfile
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_EAX as AX, UC_X86_REG_ESP as SP, UC_X86_REG_EIP as IP, UC_X86_REG_ESI as SI)
ev=Path('docs/optimization/native-game-runtime/evidence')
work=Path('build/native-game-runtime/iteration-0404')
ref=runpy.run_path(str(ev/'iteration-0341/verify_retail_grenade_engine_paths.py'))
eng=Path(sys.argv[2]).read_bytes()
assert hashlib.sha256(eng).hexdigest()==ref['ENGINE_SHA256']
assets=json.loads((ev/'iteration-0403/ORIGINAL.json').read_bytes())['resources']
m=Uc(UC_ARCH_X86,UC_MODE_32)
ref['map_engine'](m,eng)
m.mem_map(0x70000000,0x20000)
stack,end,alloc,definition=0x70010000,0x70011000,0x70012000,0x70014000
def put(p,*a):m.mem_write(p,struct.pack('<%dI'%len(a),*a))
def get(p):return struct.unpack('<I',m.mem_read(p,4))[0]
def trace(cpu,ip,n,_):
    p=m.reg_read(SP)
    if ip==alloc:
        sizes.append(get(p+4))
    m.reg_write(AX,definition if ip==alloc else 0)
    m.reg_write(IP,get(p));m.reg_write(SP,p+4)
for ip in (alloc,0x4254b0):m.hook_add(UC_HOOK_CODE,trace,begin=ip,end=ip)
def node(i):return 0x9a8e68+12*i
def branch(children):
    global seq
    seq+=1
    head=root=seq
    put(node(root),0,0,0)
    for child in children:
        prev=root
        if isinstance(child,list):value=branch(child)
        else:value=0
        seq+=1
        put(node(seq),value,7 if value else 0x1000000 if child=='meta' else 0x100,0)
        put(0x968e68+seq*4,seq)
        put(node(prev)+8,seq<<16)
        root=seq
    return head
def verify(name,children,expected):
    global seq
    seq=0;sizes.clear()
    put(0x968e68,0);put(node(0),0,0,0)
    put(0x8d88cc,branch(children))
    put(stack+0x24,alloc)
    m.reg_write(SP,stack);m.reg_write(SI,0)
    m.emu_start(0x455a77,0x455add,count=50000)
    assert m.reg_read(IP)==0x455add and sizes==[8+8*expected] and get(definition+4)==expected
    put(stack,end,stack+128);put(stack+128,145,definition)
    m.reg_write(SP,stack);m.emu_start(0x44a2f0,end,count=100)
    assert m.reg_read(IP)==end and m.reg_read(AX)==expected
    results[name]=dict(compiled_size=expected,definition_bytes=sizes[0],within_limit=expected<=32)
sizes=[];results={}
with zipfile.ZipFile(Path(sys.argv[1])/'main/pak5.pk3') as z:
    for name,pin in assets.items():
        if not name.endswith('.atr'):continue
        raw=z.read(name)
        assert hashlib.sha256(raw).hexdigest()==pin['sha256']
        values=[l.split(b'//')[0].strip() for l in raw.splitlines()]
        values=[l for l in values if l]
        assert len(values)==pin['flat_rows'] and all(re.fullmatch(rb'[A-Za-z0-9_]+',v) for v in values)
        verify(name,values,len(values)+1)
verify('flat31',[1]*31,32)
verify('flat32',[1]*32,33)
verify('nested',[[1,2],3,'meta'],5)
verify('only metadata',['meta'],0)
obj=dict(engine=ref['ENGINE_SHA256'],controlled='Final retained symbol lists. Flat catalog cases assume every named row retained. Lookup and allocation controlled. No full resource compilation.',sizes=results)
(work/'SIZES.json').write_bytes((json.dumps(obj,indent=2)+'\n').encode())
print({k:v['compiled_size'] for k,v in results.items()})
