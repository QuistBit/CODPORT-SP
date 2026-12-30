from pathlib import Path
import sys,hashlib,json,struct
from unicorn.x86_const import UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('table=vec(')[0])
w=Path('build/native-game-runtime/iteration-0518')
base=0x200ea5d0
mapped=0x201245d0
naddr=0x200ea5c8
def go(pc,*args):
 m.reg_write(SP,stack);put(stack,end,*args)
 try:m.emu_start(pc,end,count=5000)
 except Exception:
    print('stop',hex(m.reg_read(PC)),hex(arg(0)));raise
 assert m.reg_read(PC)==end,hex(m.reg_read(PC))
def w16(a,t):m.mem_write(a,struct.pack('<H',t&65535))
def u16(a):return struct.unpack('<H',rd(a,2))[0]
def sig(d):return {'bytes':len(d),'sha256':sha(d)}
def save(name,v):(w/name).write_bytes((json.dumps(v,indent=2)+'\n').encode())
from unicorn.x86_const import UC_X86_REG_FPTAG,UC_X86_REG_MXCSR
image=Path(sys.argv[2]).read_bytes()
api=Path(sys.argv[2]).with_name('script-api.bin').read_bytes()
fixed=json.loads((ev/'iteration-0079/original-getfloat-contract.json').read_bytes())
assert sha(image)==fixed['decoder_PE']['sha256']
assert sha(api)==fixed['actual_API']['table_sha256'] and len(api)==408
m.mem_map(0x400000,len(image));m.mem_write(0x400000,image)
m.mem_write(0x200e9938,api)

from unicorn.x86_const import UC_X86_REG_EBP as BP
import runpy
module=runpy.run_path(str(Path(__file__).with_name('catalog.py')),run_name='verify')
catalog,leaves=module['sources'](Path(sys.argv[3]))
samples=json.loads((w/'BASE.json').read_bytes())
lookup={sha(a):a for a in catalog.values()}
assert module['digest']({k:[sha(a),len(a)] for k,a in catalog.items()})==samples['inputs']
a,src,notes,allocate,caller=[heap+0x800000+x for x in (0,0x1000,0x20000,0x30000,0x40000)]
m.reg_write(UC_X86_REG_FPCW,0x27f)
requests=[]
def hook(cpu,pc,n,_):
    if pc==allocate:
        assert arg(1)==len(names)*8+10
        return ret(notes)
    assert pc==0x45cfa0 and arg(2)==0 and arg(4)==3
    requests.append(bytes(rd(arg(1),arg(3))))
for pc in [allocate,0x45cfa0]:
    m.hook_add(UC_HOOK_CODE,hook,begin=pc,end=pc)
strings=get(0x8d8bf8)
def value(handle):
    length=rd(strings+8*handle+2,1)[0]
    assert handle and length
    return bytes(rd(strings+8*handle+4,length))
rows=[];empty=[];same=0
for ids,key,size,flags,v,marks in samples['observed']:
    if 'metadata' not in flags:continue
    data=lookup[key]
    assert len(data)==size
    frames,bones,bits,fps=struct.unpack_from('<HHBH',data,2)
    assert (frames,bones,bits,fps)==(v[3],v[7],v[5],v[6])
    raw=[x for mark in marks for x in mark]
    _,tail,_,names=module['split'](data,v+raw)
    # Enter the loader after the two header words were read and parts allocated.
    m.mem_write(a,b'\0'*32)
    m.reg_write(SP,stack);m.reg_write(AX,a);m.reg_write(BP,caller)
    put(caller-0x1c,fps);put(caller-0x2c,frames)
    m.mem_write(caller-6,bytes([bits&1,(bits>>1)&1]))
    m.emu_start(0x4783b2,0x478413,count=128)
    assert m.reg_read(PC)==0x478413 and u16(a)==v[4] and rd(a+2,1)[0]==bits&1
    m.mem_write(src,tail);requests.clear()
    m.mem_write(notes,b'\xcc'*(8*len(names)+10))
    m.reg_write(AX,src)
    go(0x4781a0,0,a,allocate)
    assert m.reg_read(AX)==src+len(tail) and get(a+20)==notes
    expected=[name+b'\0' for name in names]+[b'end\0']
    ids32=[u16(notes+i*8) for i in range(len(expected))]
    assert expected==requests==[value(handle) for handle in ids32]
    assert u16(notes+8*len(expected))==0
    phases=[get(notes+8*i+4) for i in range(len(expected))]
    assert phases[-1]==0x3f800000
    if not v[4]:assert get(a+8)==0 and all(p==0 for p in phases[:-1])
    for i,name in enumerate(names):
        if not name:
            empty.append([key,i,ids32[i],marks[i][0]])
            assert (i and phases[i]==phases[i-1]) or phases[i]==phases[i+1]
            same+=1
    rows.append([key,[get(a+8),*phases]])
assert len(rows)==34 and len(empty)==same==4 and len(set(k[2] for k in empty))==1
result=dict(engine=sha(image),game=sha(game),inputs=samples['inputs'],rows=rows,empty=empty,
            stringTable=hex(strings),end_id=u16(0x13f9d30),zero_after_end=True)
save('ORIGINAL.json',result)
print(len(rows),same,[k[2:] for k in empty],sum(len(v)-1 for k,v in rows))
