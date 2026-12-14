"""Separate outer Think and scheduler from repeated state dispatch.
State returns, services and damage completion are controlled in this probe."""
from pathlib import Path
import struct,hashlib,sys,json
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX as AX,UC_X86_REG_ESP as SP,UC_X86_REG_EIP as IP,UC_X86_REG_ECX as CX
ev=Path('docs/optimization/native-game-runtime/evidence')
out=Path('build/native-game-runtime/iteration-0465')
exec((ev/'iteration-0402/audit.py').read_text(encoding="utf-8-sig").split("def row")[0])
assert hashlib.sha256(raw).hexdigest()==json.loads((out/'REFERENCE.json').read_bytes())['game']
actor=0x70011000
ent=0x2012fa80+712*155
stack=0x70010000
stop=0x7001c400
handler=u(image,0x89da0+2*36)
assert base<=handler<base+len(image)
def visit(values,pending=2,enabled=1,marked=1):
    m=Uc(UC_ARCH_X86,UC_MODE_32)
    m.mem_map(base,len(image));m.mem_write(base,bytes(image));m.mem_map(0x70000000,0x20000)
    def ints(a,*values):m.mem_write(a,struct.pack('<%dI'%len(values),*values))
    def get(a):return u(m.mem_read(a,4))
    m.mem_write(ent,bytes(712));ints(ent+0x108,actor,actor+0x2000);ints(actor,ent,actor+0x2000,2)
    ints(actor+0xa4,pending);ints(actor+0xd0,marked);ints(ent+0x1d8,25)
    ints(0x2029492c,enabled);ints(0x202db258,17000);ints(0x20295d6c,0)
    ints(stack,stop,ent);m.reg_write(SP,stack)
    flow=[];queue=list(values)
    observed={0x2004e500:'outer',0x2004e170:'visit',0x2004e6e8:'pending_check',0x2004e765:'schedule'}
    services={0x2006b3e0:'prepare',0x20073a80:'sentient',0x2005ed40:'tail',
              0x20018800:'deferred',0x2004e2d0:'normal',0x2004d4d0:'alternate',handler:'state2'}
    def sample(m,pc,size,user):
        if pc in observed:
            flow.append(observed[pc])
            return
        assert pc in services
        flow.append(services[pc])
        sp=m.reg_read(SP)
        result=0
        if pc==handler:
            assert get(sp)==0x2004e597 and m.reg_read(CX)==actor
            result=queue.pop(0)
        if pc==0x20018800:
            assert get(sp)==0x2004e740 and get(sp+4)==ent and get(sp+24)==26
        m.reg_write(AX,result);m.reg_write(SP,sp+4);m.reg_write(IP,get(sp))
    for k in (*observed,*services):m.hook_add(UC_HOOK_CODE,sample,begin=k,end=k)
    m.emu_start(0x2004e500,stop,count=5000)
    assert m.reg_read(IP)==stop and m.reg_read(SP)==stack+4 and not queue
    assert get(ent+0x1a4)==17050
    expect=['outer']
    if enabled:
        expect+=['prepare','sentient']+['visit','state2']*len(values)+['tail','pending_check']
        if marked and pending==2:expect+=['deferred']
        expect+=['alternate' if values[-1]==2 else 'normal','schedule']
    assert flow==expect,flow
    return dict(returns=values,enabled=enabled,prospective=pending,flag=marked,flow=flow,next=17050)
cases=[visit([],enabled=0),visit([0],marked=0),visit([1,0]),visit([1,1,2]),visit([1,1,2],9),visit([2],11)]
print([(len(x['returns']),x['flow'].count('deferred'),x['next']) for x in cases])
(out/'THINK.json').write_bytes((json.dumps(dict(game=hashlib.sha256(raw).hexdigest(),handler=hex(handler),cases=cases),indent=2)+'\n').encode())
