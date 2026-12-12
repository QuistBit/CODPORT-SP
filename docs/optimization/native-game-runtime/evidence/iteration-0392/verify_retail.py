"""Verify pending vs active Actor fields in the user's original x86 GAME."""
from pathlib import Path
import runpy,struct,hashlib,sys,json
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.x86_const import (UC_X86_REG_EAX,UC_X86_REG_ESP,UC_X86_REG_ESI,
    UC_X86_REG_ECX,UC_X86_REG_EDI,UC_X86_REG_EIP,UC_X86_REG_FPCW)
ref=runpy.run_path("docs/optimization/native-game-runtime/evidence/iteration-0339/verify_retail_actor_grenade_reference.py")
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()==ref['GAME_SHA256']
a,stop,sp=ref['ACTORS'],ref['STOP'],ref['STACK']+0xf000
class Probe(ref['Fixture']):
    def observe(self,*_): pass
p=Probe(raw)
u=p.cpu
writes=[]
def write(cpu,access,address,size,value,data):
    if a<=address<a+0x122c:
        writes.append((address-a,size))
u.hook_add(UC_HOOK_MEM_WRITE,write)
source=0x202dfa88
def run(ip,*args):
    for reg,value in [(UC_X86_REG_ESP,sp),(UC_X86_REG_EAX,a),(UC_X86_REG_EDI,a),
                      (UC_X86_REG_ESI,a+0x120),(UC_X86_REG_ECX,source),(UC_X86_REG_FPCW,0x27f)]:
        u.reg_write(reg,value)
    for i,arg in enumerate([stop,*args]):
        p.put(sp+i*4,arg)
    writes.clear()
    u.emu_start(ip,stop,count=2000)
    assert u.reg_read(UC_X86_REG_EIP)==stop
    return list(writes)
def bit(offset):
    return u.mem_read(a+offset,1)[0]
rows=[]
for producer,prior,mode,category,kind in [
    (0x20057230,7,6,7,1),(0x20057550,7,6,6,0),(0x20057550,7,0,4,0),
    (0x20057580,7,0,1,1),(0x20057580,1,0,1,1),(0x20057580,7,6,6,1)]:
    p.put(a+0x23c,source)
    p.put(a+0x240,0)
    p.put(a+0x25c,prior)
    p.put(a+0x264,mode)
    p.put(a+0x268,0xaaaa0101)
    p.put(p.entity+0x134,0x10ff)
    u.mem_write(a+0x11d4,b'\xcc'*84)
    queued=run(producer,1,1)
    assert sorted(queued)==[(0x240,4),(0x260,4),(0x269,1)]
    assert p.get(a+0x240)==source and p.get(a+0x260)==category and bit(0x269)==kind
    final=run(0x200570d0,0)
    reset=prior!=1 and category==1
    assert u.mem_read(a+0x11d4,84)==(b'\0' if reset else b'\xcc')*84
    assert p.get(p.entity+0x134)==(0x10f3 if reset else 0x10ff)
    expected=([(0x25c,4)] if prior!=category else [])+[(0x268,1),(0x240,4),(0x260,4),(0x254,4),(0x258,4)]
    assert [w for w in final if w[0]<0x11d4]==expected
    assert len(final)==len(expected)+21*reset
    assert p.get(a+0x258)==p.get(a+0x25c)==category and p.get(a+0x264)==mode
    assert p.get(a+0x254)==source and not p.get(a+0x240) and not p.get(a+0x260)
    assert bit(0x268)==bit(0x269)==kind and bit(0x26a)==0xaa
    rows.append(dict(producer=hex(producer),active_before=prior,mode=mode,category=category,
                     class_byte=kind,history_cleared=reset,actor_stores=len(final)))
p.put(a+0x130,0xdecafbad)
assert run(0x20054a60,a+0x120,0x42b40000)==[(0x12c,4)]
assert run(0x20054aa0,0x42340000,0x42b40000)==[(0x124,4),(0x128,4),(0x12c,4)]
assert struct.unpack('<3f',u.mem_read(a+0x124,12))==(45.,90.,90.)
assert p.get(a+0x130)==0xdecafbad
record=dict(game=ref['GAME_SHA256'],same_source_publish='0x200570d0',cases=rows,
            default_angle_writes={'0x20054a60':['0x12c'],'0x20054aa0':['0x124','0x128','0x12c']},
            word130='both setters preserve the fifth word, meaning unknown')
Path('build/native-game-runtime/iteration-0392/ORIGINAL.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
print('PASS',len(rows),'same-source selection cases and two default angle setters')
