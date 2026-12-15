from pathlib import Path
import hashlib,sys,json,struct
d=Path('docs/optimization/native-game-runtime/evidence')
source=d/'iteration-0534/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('def signal(')[0])
from unicorn.x86_const import UC_X86_REG_EBP as BP,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW as CW,UC_X86_REG_FPSW as SW
from collections import Counter
import math
w=Path('build/native-game-runtime/iteration-0554')
slot=heap+0x800000
code=slot+0x100
frame=slot+0x2000
def reg(k):return m.reg_read(k)
from unicorn import UC_HOOK_CODE
from itertools import product
assert get(0x467640+4*0x3a)==0x465a3f and get(0x467640+4*0x3b)==0x465a2f
stamp=0xa6cfc4
assert rd(0x465a30,2)==b'\x0f\x31'
assert rd(0x468bb8,2)==rd(0x46938b,2)==rd(0x46ada1,2)==b'\x0f\x31'
def instruction(emu,pc,size,user):
    if pc==0x463887:
        if seen:
            emu.emu_stop()
            return
        seen.append('dispatch')
    elif pc==0x465a32:
        # Keep the actual time instruction and the actual subtraction.
        # Set the test origin to produce both sides of the wrap boundary.
        seen.append('clock')
        put(stamp,(reg(AX)-delta)&0xffffffff)
    elif pc in (0x465aee,0x465b29,0x465bc4):
        seen.append({0x465aee:'warning',0x465b29:'kill',0x465bc4:'error'}[pc])
        emu.emu_stop()
m.hook_add(UC_HOOK_CODE,instruction)
rows=[]
for op,delta,pause,developer,jump in product((0x3a,0x3b),(0,1,0x7fffffff,0x80000000,0x80000001,0xffffffff),(0,1),(0,1),(-7,17)):
    seen=[];put(code,op);put(code+1,jump&0xffffffff);put(frame+12,code)
    put(slot,1,5);put(stamp,0x13572468)
    put(0xa6cfd0,pause);put(0x8d8ac0,developer)
    m.reg_write(SP,stack);m.reg_write(BP,frame);m.reg_write(SI,slot)
    m.emu_start(0x463887,end,count=100)
    assert reg(SI)==slot and reg(SP)==stack
    assert seen[:1]==['dispatch'] and ('clock'in seen)==(op==0x3b)
    if op==0x3a or delta<0x80000000:
        assert reg(PC)==0x463887 and get(frame+12)==code+1+jump
        if op==0x3a:assert get(stamp)==0x13572468
        outcome='continued'
    else:
        outcome='warning' if pause else 'error' if developer else 'kill'
        assert seen==['dispatch','clock',outcome]
    rows.append([op,delta,pause,developer,jump,outcome])
states=Counter(row[-1]for row in rows)
assert states=={'continued':72,'warning':12,'error':6,'kill':6}
out=dict(engine=hashlib.sha256(image).hexdigest(),cases=len(rows),outcomes=dict(states),
    trace=hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest())
data=(json.dumps(out,indent=1)+'\n').encode()
print(out)
if not (w/'ORIGINAL.json').exists():(w/'ORIGINAL.json').write_bytes(data)
assert (w/'ORIGINAL.json').read_bytes()==data
