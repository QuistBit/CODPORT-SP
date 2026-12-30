"""Local supplied GAME and saved ENGINE. Exercise actual exchange, DObj bank lifetime and both retirement queues."""
from pathlib import Path
import struct,hashlib,sys,json,runpy
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_EAX as AX, UC_X86_REG_ESP as SP, UC_X86_REG_EIP as IP,
    UC_X86_REG_EBX as BX,UC_X86_REG_EBP as BP,UC_X86_REG_ECX as CX,UC_X86_REG_EDI as DI)
ev=Path('docs/optimization/native-game-runtime/evidence')
work=Path('build/native-game-runtime/iteration-0404')
exec((ev/'iteration-0402/audit.py').read_text(encoding="utf-8").split("ev=Path")[0])
ref=runpy.run_path(str(ev/'iteration-0341/verify_retail_grenade_engine_paths.py'))
eng=Path(sys.argv[2]).read_bytes()
assert hashlib.sha256(eng).hexdigest()==ref['ENGINE_SHA256']
m=Uc(UC_ARCH_X86,UC_MODE_32)
ref['map_engine'](m,eng)
m.mem_map(base,len(image));m.mem_write(base,bytes(image))
m.mem_map(0x70000000,0x20000)
stack,end,dispatch,finish=0x70010000,0x70011000,0x70012000,0x70012010
slot=144
ent=0x2012fa80+slot*712
server,client,bits,pool=0x886f10,0x89fc88,0x887f10,0x888020
owned,external=0x202dd5cc,0x202de5d0
def put(p,*a):m.mem_write(p,struct.pack('<%dI'%len(a),*a))
def get(p):return u(m.mem_read(p,4))
def word(p):return get(p)&65535
def reg(r):return m.reg_read(r)
def server_id():return word(server+slot*2)
def client_id():return word(client+slot*2)
def mask(h):return (get(bits+h//4)>>(2*(h%4)))&3
def obj(h):return pool+h*88
def tree(h):return get(obj(h)) if h else 0
def field():return get(ent+0x2c0)
def jump(ip):m.reg_write(IP,ip)
def ret(value=0):
    p=reg(SP);m.reg_write(AX,value);jump(get(p));m.reg_write(SP,p+4)
events=[];allocations={};reclaimed=[];constructed=[];destroyed=[];rows=[]
definition=0
def trace(cpu,ip,n,_):
    p=reg(SP)
    if ip==dispatch:
        op=get(p+4)
        assert op in (89,90,92,94,95,105,145,146),op
        events.append(op)
        if op==92:
            assert get(p+12)==1 and get(p+16)==field() and get(p+20)==slot
            assert get(get(p+8))==0x70007000
        if op==94:assert get(p+8)==slot and get(p+12)==0
        if op in (105,90):
            t=get(p+8)
            assert t!=tree(client_id()) and t!=tree(server_id())
        put(p-8,finish,p+4);m.reg_write(SP,p-8);jump(0x44a2f0)
    elif ip==finish:
        m.reg_write(SP,p+4);ret(reg(AX))
    elif ip==0x45b7b0:
        k=0x100+0x40*len(allocations)
        assert get(p+4)==8*get(definition+4)+10 and get(p+8)==5
        allocations[k]=get(p+4)
        m.mem_write(0x8d8d08+k*8,b'\xa5'*get(p+4))
        ret(k)
    elif ip==0x45b8d0:
        k=reg(CX)
        assert k not in reclaimed and reg(AX)==allocations[k]
        reclaimed.append(k);ret()
    elif ip==0x476e73:
        # Keep the actual prefix, including tree and bank selection. No model geometry in this fixture.
        h=server_id();t=field()
        assert h and reg(DI)==obj(h) and tree(h)==t and mask(h)==2
        if t:
            assert get(t)==definition and get(t+4)==1 and get(obj(h)+12)==t+8+2*get(definition+4)
        constructed.append(h);jump(0x477008)
    elif ip==0x477020:
        h=(get(p+4)-pool)//88
        assert h and mask(h)==0
        destroyed.append(h)
    elif ip==0x70013000:ret(definition)
    elif ip==0x70013100:ret(0)
    elif ip==0x70013200:
        events.append('size-error');m.emu_stop()
    elif ip==0x70013300:ret(0x70007100)
    else:raise AssertionError(hex(ip))
for addr in (dispatch,finish,0x45b7b0,0x45b8d0,0x476e73,0x477020,0x70013000,0x70013100,0x70013200,0x70013300):
    m.hook_add(UC_HOOK_CODE,trace,begin=addr,end=addr)
put(0x200a4834,dispatch);put(0x200e9944,0x70013000);put(0x200e9a04,0x70013100)
put(0x200e99f4,0x70013200);put(0x200e9aa0,0x70013300)
put(0x200bdc78+3*4,0x70007000)
m.mem_write(ent,bytes(712));put(ent+6,slot)
put(owned,0);put(external,0)
def execute(label,start,expected,until=end):
    events.clear();put(stack,end,slot)
    m.reg_write(SP,stack);m.reg_write(BP,ent);m.reg_write(BX,0)
    m.emu_start(start,until,count=500000)
    assert events==expected,(label,events,expected)
    if 'size-error' not in events:assert reg(IP)==until,(label,hex(reg(IP)))
    rows.append(dict(step=label,events=list(events),server=server_id(),client=client_id(),
                     server_flags=mask(server_id()),client_flags=mask(client_id()),
                     owned=get(owned),external=get(external),trees_freed=len(reclaimed),objects_disposed=len(destroyed)))
execute('empty pool',0x4311f0,[])
bind,detach=0x20037c30,0x20037ce0
def setdef(n):
    global definition
    definition=0x70002000+n*0x100;put(definition,0,n)
def publish(label,ops):execute(label,0x2001fa29,[146]+ops,0x2001fa3c)
def model(v):m.mem_write(ent+0x12d,bytes([v]))
model(3);setdef(16)
execute('attach',bind,[145,89,94,92])
first=field();h=server_id()
assert first==tree(h) and not client_id() and mask(h)==2
publish('transfer',[])
assert server_id()==client_id()==h and mask(h)==3
execute('repeat',bind,[145,95]);assert field()==first and server_id()==h
setdef(33);execute('reject',bind,[145,'size-error']);assert field()==first and server_id()==h
setdef(32);execute('replace',bind,[145,95,89,94,92])
second=field();j=server_id()
assert second!=first and client_id()==h and mask(h)==1 and mask(j)==2 and get(owned+4)==first
publish('transfer and dispose first',[105,90])
assert mask(j)==3 and tree(h)==0 and mask(h)==0 and destroyed==[h] and reclaimed==[0x100]
execute('detach',detach,[94,92])
assert not field() and server_id()!=j and tree(server_id())==0 and mask(j)==1 and tree(client_id())==second
execute('empty detach',detach,[])
publish('transfer unanimated model',[105,90]);assert not tree(client_id()) and len(reclaimed)==2
model(0);setdef(1)
execute('no model',bind,[145,89,94]);assert not server_id() and field()
execute('no model replace after first',detach,[94])
setdef(3);execute('new before transfer',bind,[145,89,94])
execute('free dynamic',0x20046288,[94],0x20046314)
assert not field() and get(owned)==2
# Controlled live actor bank and DObj-free caller registers. The external tree is not heap-owned by this queue.
actor=0x70006000
put(ent,11);put(ent+0x108,actor);put(0x202db23c,actor);put(0x202dfcf0,0x70005000)
put(0x70005000,definition,0)
execute('free external',0x20046288,[94],0x20046314)
assert get(external)==1 and get(external+4)==0x70005000
publish('two owned and one external',[105,90,105,90,105])
assert not get(owned) and not get(external) and not client_id() and len(reclaimed)==4
assert reclaimed==list(allocations) and destroyed==constructed
publish('empty transfer',[])
result=dict(game=hashlib.sha256(raw).hexdigest(),engine=ref['ENGINE_SHA256'],
            controlled='VM definition, model descriptors, allocator and free boundaries, empty initial handles, constructor after bank setup, zero active nodes, slice entry registers',
            allocation_bytes=list(allocations.values()),rows=rows)
(work/'EXCHANGE.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(len(rows),result['allocation_bytes'],constructed,destroyed)
