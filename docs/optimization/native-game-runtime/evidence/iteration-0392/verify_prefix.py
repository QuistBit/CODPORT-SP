"""Check the real category visible when the previous MAIN is about to retire."""
from pathlib import Path
import runpy,hashlib,sys,json
from unicorn.x86_const import (UC_X86_REG_EAX,UC_X86_REG_ESP,UC_X86_REG_EDI,UC_X86_REG_EIP)
ref=runpy.run_path("docs/optimization/native-game-runtime/evidence/iteration-0339/verify_retail_actor_grenade_reference.py")
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()==ref['GAME_SHA256']
class Probe(ref['Fixture']):
    def observe(self,*_): pass
p=Probe(raw)
u=p.cpu
a,sp=ref['ACTORS'],ref['STACK']+0xf000
records=[]
for forced,mode in ((0,6),(1,0)):
    p.put(a+0x23c,0x202dfa88 if forced else 0)
    p.put(a+0x250,forced)
    p.put(a+0x134,3)
    p.put(a+0x1170,9)
    p.put(a+0x258,7)
    p.put(a+0x25c,7)
    p.put(a+0x264,mode)
    p.put(a+0x268,0x101)
    p.put(p.entity+0x134,0x1000c)
    for ip,end in [(0x20057550,ref['STOP']),(0x200570d0,0x20057080)]:
        u.reg_write(UC_X86_REG_ESP,sp)
        u.reg_write(UC_X86_REG_EAX,a)
        u.reg_write(UC_X86_REG_EDI,a)
        p.put(sp,ref['STOP'])
        u.emu_start(ip,end,count=2000)
        assert u.reg_read(UC_X86_REG_EIP)==end
    assert p.get(a+0x258)==7 and p.get(a+0x25c)==p.get(a+0x260)==(mode or 4)
    assert not any(p.get(a+n) for n in (0x134,0x1170,0x250,0x264,0x268))
    assert p.get(p.entity+0x134)==12
    records.append(dict(forced=forced,mode_before=mode,mode_at_entry=0,
                        active=p.get(a+0x25c),pending=p.get(a+0x260),prior=p.get(a+0x258)))
result=dict(game=ref['GAME_SHA256'],until='0x20057080 excluded',cases=records)
Path('build/native-game-runtime/iteration-0392/PREFIX.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print('PASS changed source and forced restart to previous MAIN service entry')
