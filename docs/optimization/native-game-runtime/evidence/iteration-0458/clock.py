"""Observe GAME consumption after the last partial return, using the E0414 real clip."""
import sys,json,hashlib
from pathlib import Path
from unicorn.x86_const import UC_X86_REG_ESI as SI
base458=Path("docs/optimization/native-game-runtime/evidence/iteration-0412")
dest458=Path("build/native-game-runtime/iteration-0458")
sys.argv.append("uninterrupted")
def change(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
clock=(base458/'clock.py').read_text(encoding="utf-8-sig")
clock=change(clock,'Path(__file__).with_name("original.py")','(base458/"original.py")')
clock=change(clock,"exec(src.split(","src=src.replace('109,111,115,145','109,111,115,134,145')\nexec(src.split(")
clock=change(clock,'model(3)',r'''m.reg_write(SI,ent)
call(0x20045f30)
assert word(ent+6)==slot and get(ent+0x2bc)==0x44070000
m.mem_write(ent,bytes([7]))
requested=3
model(3)''')
clock=change(clock,'[1.,2.,3.],[0.,0.,0.]','[4.,5.,6.],[0.,90.,0.]')
clock=change(clock,'[21.,4.,-7.,0.,45.,0.]','[1.,2.,3.,0.,0.,0.]')
clock=change(clock,'for tick in range(1,135):',r'''stream=bytearray()
orders=[]
def consume458(tick):
    global note
    put(0x202db254,tick+61,17000+tick*50)
    events.clear()
    if tick==134:note=0
    m.reg_write(AX,ent)
    call(0x2001ef10)
    expected=([111,66] if tick==0 else [111,134,66] if tick<134 else
              [111,134,109,66] if tick==134 else ['free',66])
    assert events==expected,(tick,events,expected)
    orders.append(list(events))
    alive=tick<135
    assert bool(get(ent+0x29c))==alive and get(ent+0x14)==get(ent+0x38)==int(alive)
    assert m.mem_read(ent+0x20,12)==m.mem_read(ent+0xe0,12)
    assert m.mem_read(ent+0x44,12)==m.mem_read(ent+0xec,12)
    if alive:
        assert get(rec+80)==1 and bool(get(rec+72))==(tick<134)
        assert m.mem_read(rec+88,16)==b'\x5a'*16
    stream.extend(m.mem_read(ent+0xe0,24))
    stream.extend(m.mem_read(rec,88) if alive else bytes(88))
consume458(0)
for tick in range(1,135):''')
clock=change(clock,'    else:raise AssertionError(tick)','    else:raise AssertionError(tick)\n    consume458(tick)\nconsume458(135)')
exec(clock.split("(work/f'{mode}.bin')")[0])
saved=json.loads((base458/'uninterrupted.json').read_bytes())
for k in ('events','steps','clip_sha256','metadata','checkpoints','dispatch_returns'):
    assert saved[k]==result[k],k
assert not get(ent+0x29c) and not state(1)[0] and not word(strings+8*42)
counts={str(k):sum(order.count(k) for order in orders) for k in (111,134,109,66,'free')}
report=dict(game=sha(raw),engine=sha(eng),clip=sha(data),private_bytes=len(stream),private_sha256=sha(stream),
    operations=counts,events=sent,steps=len(steps),rate=get(ent+0x2bc),first=orders[0],last=orders[-2:])
(dest458/'game.bin').write_bytes(stream)
(dest458/'CLOCK.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
print('PASS',counts,len(stream))
