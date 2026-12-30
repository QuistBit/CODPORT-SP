"""Observe the unmodified script brush constructor, link method and mover branch."""
from pathlib import Path
import math,sys,struct,hashlib,json
ev=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0579')
def script(k,f):
 p=ev/f'iteration-{k:04d}'/f
 x=p.read_bytes().replace(b'\r\n',b'\n')
 assert hashlib.sha256(x).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
 return x.decode('utf-8-sig')
for k,f in [(433,'original.py'),(433,'link.py')]:script(k,f)
env={}
exec(script(435,'world.py').split('for target in (0,2,7):')[0],env)
body=script(435,'methods.py').split('body2=r"""')[1].split('scale=read(client')[0]
before,after=body.split('assert slot(child)==0')
init=env['prefix'].replace('child=0x2012fa80','child=0x2012fa80+712*151')
assert init!=env['prefix']
getter=after[after.index("assert get(0x2008a8cc)"):].replace('(target if target else 0xffffffff)','(target if argc>1 else 0xffffffff)')
def inittrial(argc,target,flags):
 scope=dict(implicit=int(argc<4),record=0,kind='tag' if argc>=2 else 'root',target=target,math=math,
            argc=argc,player=0,flags=flags,binary=binary)
 sys.argv=env['inputs']+['joined']
 for code in (env['fixture'],init,env['setup'],before,spawn,getter,update):exec(code,scope)
 return scope['observed']
spawn=r"""
from unicorn.x86_const import UC_X86_REG_FPSW as SW, UC_X86_REG_FPTAG as FT, UC_X86_REG_FP0 as R0
assert slot(child)==151 and get(0x2008a5d4)==0x200397b0
assert bytes(m.mem_read(get(0x2008a5d0),18))==b'script_brushmodel\0'
put(child+0x130,flags)
m.mem_write(child+6,struct.pack('<H',151))
put(child+0x134,0x400000)
put(child+12,2)
assert not get(child+0x294)
beforelinks=[]
def register(cpu,ip,n,_):
    s=reg(SP)
    if ip==0x200750ab:
        assert get(s+4)==0x200958fc
        sw=reg(SW);top=((sw>>11)-1)&7
        cpu.reg_write(SW,(sw&~0x3800)|(top<<11))
        cpu.reg_write(FT,reg(FT)&~(3<<(top*2)))
        cpu.reg_write(R0+top,(0xc800000000000000,0x4005))
        return ret()
    if ip==0x20074e51:
        assert get(s+4)==0x20094f5c
        for i in [3,4,5]:put(get(s+4*i),0x3f800000)
        return ret(3)
    if ip==0x20040d70:
        assert get(s+4) in (0x2008f4e8,0x2008f500)
        put(get(s+12),get(s+8));return ret(0)
    if ip==ns['DISPATCH']:
        args=get(s+4)
        if get(args)==49:
            assert get(args+4)==child
            beforelinks.append(49);return ret()
for k in (0x200750ab,0x20074e51,0x20040d70,ns['DISPATCH']):m.hook_add(UC_HOOK_CODE,register,begin=k,end=k)
try:run(0x200397b0,child)
except Exception:
    print('brush',hex(reg(IP)),calls,steps)
    raise
assert calls==[49,66] and beforelinks==[49] and published==[1]
assert get(child+0xc4)==1 and get(child+0x134)==0x408000+(0x3000 if flags&1 else 0)
assert m.mem_read(child,1)[0]==7 and not get(child+0x14) and not get(child+0x38)
calls.clear()
if argc==4 and not target:offset=(0,)*6
"""
update=r"""
cold=[120,124,125,126,132];warm=[120,132]
observed=dict(argc=argc,tag=target if argc>1 else -1,flags=hex(get(child+0x134)),calls=list(calls),
             constructor=[49,66],delayed=not get(p+4),frames=[])
assert calls==([93,131]+(cold if argc==2 else []) if argc>1 else [])
assert bool(get(p+4))==(argc==2) and allocated==[112]
local=read(link+16,12)
assert read(child+0xe0,6)==initial and not get(child+0x14) and not get(child+0x38)
pack((argc,target,flags),initial,offset,local)
for i,parent in enumerate(parents):
    if i==2:put(stamp,get(stamp)+1)
    floats(ent+0xe0,parent)
    calls.clear()
    m.reg_write(AX,child)
    run(0x20026720)
    assert calls==((cold if (not i and argc==4) or i==2 else warm) if argc>1 else [])+[66],calls
    observed['frames'].append(list(calls))
    assert get(child+0xc4)==1 and get(child+12)==2 and get(child+0x14)==get(child+0x38)==1
    assert get(child+0x294)==link and get(link)==ent and get(ent+0x298)==child
    assert read(link+16,12)==local
    assert read(child+0xe0)==read(child+0x20) and read(child+0xec)==read(child+0x44)
    model=identity
    if argc>1:
        matrix=read(get(p+4)+48+64*target,16)
        model=tuple(x for j,x in enumerate(matrix) if j%4!=3)
    pack(parent,model,read(child+0xe0,6))
last=read(child+0xe0,6)
m.reg_write(SI,child)
run(0x20044d70)
assert retired==[1,2] and not get(child+0x294) and not get(ent+0x298)
assert get(child+0xc4)==1 and get(child+12)==2 and read(child+0xe0,6)==last
assert not get(child+0x14) and not get(child+0x38) and len(published)==5
observed.update(detached=True,kept=True)
"""
binary=bytearray()
trials=[inittrial(argc,target,flags)for flags in (0,1) for argc,target in ((1,0),(2,0),(2,2),(4,0),(4,2),(4,7))]
assert len(binary)==12*(27+4*24)*4
out=dict(trials=trials,rows=len(trials)*4,
    note='Supplied local GAME and ENGINE with E0437 geometry. Controlled inline assignment, unset light/color and CRT answers, script getters, storage and LinkEntity boundary. No record. Real 397B0, 31560, 26720 and 44D70.',
    vectors=dict(bytes=len(binary),sha256=hashlib.sha256(binary).hexdigest()))
print(out['rows'],out['vectors'])
for k,b in [('brush.bin',binary),('BRUSH.json',(json.dumps(out,indent=2)+'\n').encode())]:
    dest=w/k
    if not dest.exists():dest.write_bytes(b)
    assert dest.read_bytes()==b
