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
w=Path('build/native-game-runtime/iteration-0602')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

import math
a0=heap+0x86000
u0=ent(141)
stop_points={0x2004e331:'notification',0x2004e33c:'far',0x2004e343:'orientation',
 0x20067b73:'inside',0x20067b9a:'outside'}
armed=[]
def border(uc,pc,n,d):
    if pc==0x2004e331:
        assert vec(reg(SP),4)==[141,us(0x202e05cc),0,0]
        assert reg(SI)==a0
    if pc==0x20067b9a:assert get(reg(SP))==0
    if pc in (0x20067b73,0x20067b9a):
        assert reg(DI)==a0 and reg(BX)==sentient
        assert floats(reg(SP)+(0x14 if pc==0x20067b9a else 0x10))==list(want)
    armed.append(stop_points[pc])
    uc.emu_stop()
for k in stop_points:m.hook_add(UC_HOOK_CODE,border,begin=k,end=k)
def setup(origin,dest,radius):
    m.mem_write(u0,bytes(712))
    m.mem_write(a0,bytes(0x1400))
    m.mem_write(sentient,bytes(0x140))
    w16(u0+6,141)
    put(u0+0x108,a0,sentient)
    put(u0+0xe0,*binary(origin))
    put(a0,u0,sentient,4)
    put(a0+0x120,4)
    put(sentient,u0,2)
    put(sentient+0xc,*binary(dest),bits(radius),bits(radius*radius))
    fp()
    m.reg_write(SP,stack)
    armed.clear()
def notify_gate(origin,dest,radius=128.0,length=None,extra=0,turn=False):
    setup(origin,dest,radius)
    if length is not None:
        w16(a0+0x6f4,2)
        w16(a0+0x6fa,int(turn))
        w16(a0+0x6fc,0)
        put(a0+0x700,*binary(dest))
        put(a0+0x720,bits(extra))
        put(a0+0x728,bits(length))
    put(stack,end)
    m.reg_write(AX,a0)
    m.emu_start(0x2004e2d0,end,count=1200)
    assert len(armed)==1 and reg(PC) in stop_points and armed[0] in ('notification','far'),armed
    assert rd(a0+0x78f,1)[0]==int(armed[0]=='notification')
    return armed[0]=='notification'
def move_gate(goal,vector,radius=128.0):
    global want
    setup((0,0,0),goal,radius)
    put(0xa6cf90,var);put(0xa6cef8,1);put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0);put(0xa68e68,var+0x1000)
    put(point-4,2);put(point,*binary(vector))
    put(var-16,9,5,4,5,point,3,0,0)
    want=floats(point)
    put(stack,end,141)
    m.emu_start(0x20067ae0,end,count=1200)
    assert len(armed)==1 and reg(PC) in stop_points and armed[0] in ('inside','outside'),armed
    return armed[0]=='inside'
