from pathlib import Path
import hashlib,sys,json,struct
d=Path('docs/optimization/native-game-runtime/evidence')
source=d/'iteration-0534/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('def signal(')[0])
go(0x20078b38)
assert get(0x2009f598)==0x2007f279
m.mem_map(0,4096);put(0,0xffffffff)
from unicorn import UC_HOOK_CODE
from itertools import product
from collections import Counter
w=Path('build/native-game-runtime/iteration-0552')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
parent=d/'iteration-0546/ORIGINAL.json'
old=parent.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(old).hexdigest()==json.loads((parent.parent/'MANIFEST.json').read_bytes())['files'][parent.name]['sha256']
base=json.loads(old)
assert base['game']==hashlib.sha256(game).hexdigest()
assert textat(get(0x200a4e14))=='precachestring' and get(0x200a4e18)==0x200355a0
assert get(0x200e99ec)==0x46a960 and get(0x200e9958)==0x46a180
flags=[v[1] for row in base['rows']for v in row['events']if v[0] in ('call','release')]
assert flags and set(flags)=={1}
buf=heap+0x800000
gate=0x202db248
def hook(emu,pc,size,user):
    sp=reg(SP)
    if pc==0x46a960:
        assert get(sp+4)==0x20092480 and not get(gate)
        trace.append('error')
        emu.emu_stop()
        return
    if pc==0x46a180:
        assert not get(sp+4) and get(gate)
        trace.append('arg0')
        emu.reg_write(AX,buf)
    elif pc==0x20044480:
        assert reg(BX)==buf and reg(DI)==0x3ef
        assert get(sp+4)==512 and get(sp+8)==get(gate) and get(sp+12)==0x2008eaa0
        assert get(gate) and textat(buf)=='VALUE'
        trace.append('publish')
        emu.reg_write(AX,42)
    else:return
    emu.reg_write(PC,get(sp));emu.reg_write(SP,sp+4)
m.hook_add(UC_HOOK_CODE,hook)
results=[]
for flag,secondary,value in product((0,1),(0,1,2),('', 'VALUE')):
    trace=[]
    put(gate,flag);put(0x202dc138,secondary)
    m.mem_write(buf,value.encode()+b'\0')
    put(stack,end);m.reg_write(SP,stack)
    m.emu_start(0x200355a0,end,count=100)
    assert reg(PC)==(end if flag else 0x46a960)
    assert get(gate)==flag and get(0x202dc138)==secondary
    assert trace==(['arg0']+['publish']*bool(value) if flag else ['error'])
    results.append([flag,secondary,bool(value),trace])
out=dict(game=base['game'],engine=base['engine'],outer=len(flags),cases=results)
data=(json.dumps(out,indent=1)+'\n').encode()
print(len(results),len(flags),hashlib.sha256(data).hexdigest())
if not (w/'ORIGINAL.json').exists():(w/'ORIGINAL.json').write_bytes(data)
assert (w/'ORIGINAL.json').read_bytes()==data
