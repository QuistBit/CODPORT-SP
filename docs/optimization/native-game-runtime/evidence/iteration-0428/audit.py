"""Audit selected, bounded x86 windows against private user inputs. No game files exported."""
from pathlib import Path
import math
import unicorn
from unicorn.x86_const import (UC_X86_REG_EAX as AX, UC_X86_REG_ECX as CX, UC_X86_REG_ESP as SP,
    UC_X86_REG_EIP as IP, UC_X86_REG_ESI as SI, UC_X86_REG_FPCW as CW)
source=Path('docs/optimization/native-game-runtime/evidence/iteration-0402/audit.py')
exec(source.read_text(encoding="utf-8").split("ev=Path(")[0])
work=Path('build/native-game-runtime/iteration-0428')
local=0x70000000
parent,child,client,link,bank,service,stack,end=[local+k for k in (0x1000,0x2000,0x4000,0xd000,0xe000,0xf000,0x1f000,0x1ff00)]
m=unicorn.Uc(unicorn.UC_ARCH_X86,unicorn.UC_MODE_32)
m.mem_map(base,len(image))
m.mem_write(base,bytes(image))
m.mem_map(local,0x20000)
def put(a,*v):m.mem_write(a,struct.pack('<%dI'%len(v),*v))
def get(a):return u(m.mem_read(a,4))
def floats(a,*v):m.mem_write(a,struct.pack('<%df'%len(v),*v))
def vec(a,n=3):return list(struct.unpack('<%df'%n,m.mem_read(a,4*n)))
def compare(a,b):assert len(a)==len(b) and all(math.isclose(x,y,abs_tol=0.0001) for x,y in zip(a,b)),(a,b)
def ret(value=0):
    p=m.reg_read(SP)
    m.reg_write(AX,value&0xffffffff)
    m.reg_write(IP,get(p))
    m.reg_write(SP,p+4)
events=[]
def observe(cpu,ip,n,_):
    p=cpu.reg_read(SP)
    a=lambda k:get(p+4+4*k)
    if ip==service+64:
        assert (a(0),a(1))==(112,16)
        events.append("allocate112")
        return ret(link)
    if ip==service+80:
        assert a(0)==name and a(1)==0
        events.append("intern")
        return ret(7)
    if ip==service+16:
        assert a(0) in (7,9)
        events.append("name"+str(a(0)))
        return ret(local+0xf200)
    if ip==service+32:
        assert get(a(0)-8+0)==parent and a(1)==0
        events.append("clear"+str(get(a(0))&65535))
        put(a(0),0)
        return ret()
    if ip==service+48:
        assert a(1) in (104,112)
        if a(1)==112:
            assert not get({link:child,link+128:child+0x400,link+256:child+0x800}[a(0)]+0x294)
        events.append("release"+str(a(1)))
        return ret()
    if ip==service:
        op=a(0)
        events.append(op)
        if op==93:
            assert a(1)==19
            return ret(available)
        if op==131:
            assert a(1)==19
            return ret(next(answers))
        if op==67:
            assert a(1)==parent and not get(parent+0x298)
            return ret()
        if op==66:
            assert a(1)==child
            return ret()
        if op in [120,124,125,126,132]:
            assert a(1)==19
            if op in (120,124):assert a(2)==2
            return ret(bank if op==132 else ready if op==120 else 0)
    raise AssertionError((hex(ip),events))
m.hook_add(unicorn.UC_HOOK_CODE,observe,begin=service,end=service+255)
put(0x200a4834,service)
def run(start,finish=end,*args,subject=child,receiver=0):
    events.clear()
    put(stack,end,*args)
    for k,v in [(CW,0x37f),(SI,subject),(AX,subject),(CX,receiver),(SP,stack)]:m.reg_write(k,v)
    try:
        m.emu_start(start,finish,count=100000)
        assert m.reg_read(IP)==finish
    except Exception:
        print(hex(m.reg_read(IP)),events)
        raise
    return list(events)
identity=[1,0,0,0,1,0,0,0,1]
yaw=[0,1,0,-1,0,0,0,0,1]
pitch=[0,0,-1,0,1,0,1,0,0]
def seed(player,tag,axes,level=60,flag=100):
    m.mem_write(parent,bytes(0xe000))
    put(parent+6,19)
    put(parent+0x298,child)
    floats(parent+0xe0,11,22,33)
    put(child+0x294,link)
    put(link,parent,0,7 if tag else 0,2 if tag else 0xffffffff)
    floats(link+0x10,*identity,0,0,0)
    for j in range(3):floats(bank+128+j*16,*axes[3*j:3*j+3],777)
    floats(bank+176,5,7,9,888)
    if player:put(child+0x104,client)
    floats(client+0xc0,level)
    put(client+0xe4,flag)
    floats(client+0x74c8,1,0.5,0.25)
    floats(client+0x364,10,20,30)
    floats(child+0xec,1,2,3)
    put(child+0x38,9)
def result():
    return dict(events=list(events),position=vec(child+0xe0),angles=vec(child+0xec),
        trajectory=[get(child+0x14),get(child+0x38)],mode=get(client+4),client=vec(client+0x14),
        previous=vec(client+0x74bc),accumulated=vec(client+0x364))
def player_run():return run(0x20012acc,0x20012b4c)
put(0x200e9aa0,service+16)
put(0x200e9a90,service+32)
put(0x200e9acc,service+48)
m.mem_write(local+0xf200,b"sample\x00")
assert vec(0x2009a1bc,1)==[0]
rows={}
def save(label):
    assert label not in rows
    rows[label]=result()
for ready in [1,0]:
    for label,axes,angle in [('none',None,[0,0,0]),('unit',identity,[0,0,0]),('yaw',yaw,[0,90,0]),('pitch',pitch,[90,0,0])]:
        for player in [False,True]:
            seed(player,axes!=None,axes or identity)
            if player:player_run()
            else:run(0x20045670)
            assert events==([66] if axes is None else [120,132,66] if ready else [120,124,125,126,132,66])
            expected=[11,22,33] if axes is None else [16,29,42]
            if player and label=='pitch':expected=[76,29,-18]
            state=result()
            compare(state['position'],expected)
            compare(vec(child+0x20),expected)
            compare(state['angles'],[1,2,3] if player else angle)
            assert state['trajectory']==[1,9 if player else 1]
            if player:
                compare(state['previous'],angle)
                compare(state['accumulated'],[10+angle[0],20+angle[1]/2,30])
                compare(state['client'],expected)
                assert state['mode']==1
            save(f'{label}_{ready}_'+('player' if player else 'ordinary'))
ready=1
seed(True,True,yaw,flag=0)
floats(client+0x74bc,0,350,0)
player_run()
assert get(client+4)==5
compare(vec(client+0x364),[10,70,30])
save('wrap')
player_run()
assert events==[120,132,66]
compare(vec(client+0x364),[10,70,30])
save('same_orientation')
for offset in (0x7444,0x7448):
    put(client+offset,1)
    before=result()
    player_run()
    assert not events and dict(before,events=[])==result()
    save('skip_'+hex(offset))
    put(client+offset,0)
def detach():
    assert get(child+0x294)==link and get(parent+0x298)==child
    state=result()
    run(0x20044d70)
    assert events==['clear7','release112'] and not get(child+0x294) and not get(parent+0x298)
    assert result()['trajectory']==[0,0]
    for field in ('position','angles','client','mode','previous','accumulated'):
        assert result()[field]==state[field]
detach()
save('unlink')
player_run()
assert not events and get(client+4)==4
save('after_unlink')
seed(True,True,pitch,level=0)
player_run()
compare(vec(child+0xe0),[16,29,42])
save('zero_height')
detach()
player_run()
assert not events and get(client+4)==0
save('after_unlink_mode1')
seed(False,True,yaw)
floats(parent+0xec,0,90,0)
floats(link+0x34,1,2,3)
run(0x20045670)
compare(vec(child+0xe0),[3,25,45])
save('rotated_parent')
for tagged in (False,True):
    seed(False,tagged,yaw)
    floats(child+0xe0,20,24,18)
    floats(child+0xec,0,90,0)
    run(0x20045280,end,child,0)
    expected=[120,132] if tagged else []
    assert events==expected
    delta=vec(link+0x34)
    compare(delta,[-5,-4,-24] if tagged else [9,2,-15])
    floats(parent+0xe0,12,24,36)
    run(0x20045670)
    assert events==expected+[66]
    compare(vec(child+0xe0),[21,26,21])
    compare(vec(child+0xec),[0,90,0])
    save('relative_'+str(tagged))
    rows['relative_'+str(tagged)].update(offset=delta)
print('position and clock-independent checks',len(rows))
def chain():
    seed(False,True,yaw)
    put(link+4,child+0x400)
    put(child+0x400+0x294,link+128)
    put(link+128,parent,child+0x800,0,0xffffffff)
    put(child+0x800+0x294,link+256)
    put(link+256,parent,0,9,3)
def links():
    node=get(parent+0x298)
    live=[]
    while node:
        assert node in (child,child+0x400,child+0x800) and len(live)<3
        a=get(node+0x294)
        assert get(a)==parent
        live.append([int((node-child)/1024),get(a+12)])
        node=get(a+4)
    return live
chain()
answers=iter([-1,11])
run(0x200450c0,end,1,subject=parent)
assert events==['name7',131,'clear7','release112','name9',131]
assert links()==[[1,4294967295],[2,11]]
rows['new_model']={'events':list(events),'remaining':links()}
run(0x200450c0,end,0,subject=parent)
assert events==['clear9','release112'] and links()==[[1,4294967295]]
rows['no_model']={'events':list(events),'remaining':links()}
chain()
put(parent+0x29c,local+0xd400)
put(child+0x29c,local+0xd500)
put(child+0x800+0x29c,local+0xd600)
run(0x20046200,0x20046288,parent)
assert events==['release104','release104','clear7','release112','clear0','release112','release104','clear9','release112',67]
assert not links() and all(not get(x+0x29c) and not get(x+0x294) for x in (parent,child,child+0x400,child+0x800))
rows['free_prefix']={'events':list(events),'remaining':links()}
put(0x200e9ac8,service+64)
put(0x200e9aa8,service+80)
name,origin,angles,record=[local+i for i in [0xf200,0xf300,0xf400,0xd400]]
floats(origin,1,2,3)
floats(angles,0,0,0)
def attach(target=parent):
    return run(0x20044ce0,end,name,origin,angles,subject=target,receiver=child)
available=1
seed(False,True,identity)
answers=iter([2])
assert attach()==['clear7','release112',93,131,'allocate112','intern']
assert m.reg_read(AX)==1
compare(vec(link+0x34),[1,2,3])
rows['replace']={'events':list(events),'remaining':links()}
for label,available,index in [('no_object',0,2),('no_tag',1,-1)]:
    seed(False,True,identity)
    answers=iter([index])
    assert attach()==['clear7','release112',93]+([131] if available else [])
    assert not get(child+0x294) and not links() and m.reg_read(AX)==0
    rows[label]={'events':list(events),'remaining':links()}
seed(False,True,identity)
put(parent+0x294,link+128)
put(link+128,child)
answers=iter([2])
assert attach()==['clear7','release112',93,131]
assert not get(child+0x294) and not links() and not m.reg_read(AX)
rows['cycle']={'events':list(events),'remaining':links()}
seed(False,True,identity)
put(child+0x294,0)
put(parent+0x298,0)
put(child+0x29c,record)
floats(record,*identity,2,3,4,1,2,3,0,0,0)
answers=iter([2])
assert attach()==[93,131,'allocate112','intern',120,132]
compare(vec(link+0x40,12),identity+[-16,-29,-42])
rows['record_attach']={'events':list(events),'reference':vec(link+0x40,12)}
floats(parent+0xe0,13,25,37)
floats(parent+0xec,0,90,0)
run(0x20044d70)
compare(vec(record,18),yaw+[32,16,8,-2,1,3,0,0,0])
assert get(child+0x29c)==record and events==[120,132,'clear7','release112']
rows['record_detach']={'events':list(events),'transformed':vec(record,18)}
report=dict(game=hashlib.sha256(raw).hexdigest(),unicorn=unicorn.__version__,mapper=hashlib.sha256(source.read_bytes()).hexdigest(),
    scope="Isolated x86 GAME observations. Synthetic entities, owner flags, tag transforms, memory, string and engine responses. No client graphics, live scheduler or campaign script.",
    windows=['20012acc..20012b4c','20045670','20045280','20044d70','200450c0','20046200..20046288','20044ce0'],cases=rows)
assert len(rows)==36
(work/'ORIGINAL.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
print('GAME',len(rows),'observations verified')
