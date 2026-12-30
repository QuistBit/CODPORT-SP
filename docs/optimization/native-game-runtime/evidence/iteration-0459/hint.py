"""E0461. Original GAME hint command. No authored strings or binaries copied out."""
from pathlib import Path
import sys,json,hashlib,struct
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX as AX,UC_X86_REG_ESP as SP,UC_X86_REG_EIP as IP
ev=Path('docs/optimization/native-game-runtime/evidence')
dest=Path('build/native-game-runtime/iteration-0459')
exec((ev/'iteration-0402/audit.py').read_text(encoding="utf-8-sig").split("def row")[0])
assert u(image,0x8aa0c)==0x20033b50
assert b'trigger_use entities and actors.' in image[0x92bb8:0x92c20]
m=Uc(UC_ARCH_X86,UC_MODE_32)
m.mem_map(base,len(image));m.mem_write(base,bytes(image))
m.mem_map(0x70000000,0x30000)
stack=0x70010000
trap=0x70021000
stop=trap+0x100
data=0x70011000
actor=0x70018000
def put(a,*items):m.mem_write(a,struct.pack('<%dI'%len(items),*items))
def get(a):return u(m.mem_read(a,4))
def text(a):return bytes(m.mem_read(a,1025)).split(b'\0')[0]
def enter(m,pc,n,_):
    global failure
    sp=m.reg_read(SP)
    def arg(k):return get(sp+4+4*k)
    result=0
    if pc==trap:result=len(args)
    elif pc==trap+1:
        if arg(0)>=len(args):failure='missing';m.emu_stop();return
        result=args[arg(0)][0]
    elif pc in (trap+2,trap+3):
        i=arg(0)
        if pc==trap+2:assert args[i][0]==2
        result=data+2048*i
    elif pc==trap+4:
        command,index=arg(0),arg(1)-0x3cf
        assert 0<=index<32
        if command==46:
            assert arg(3)==1024
            ops.append(('get',index))
            m.mem_write(arg(2),pool[index]+b'\0')
        else:
            assert command==45
            value=text(arg(2))
            assert not pool[index] and len(value)<=1023
            ops.append(('set',index))
            pool[index]=value
    elif pc in (trap+5,trap+6):
        failure='arg' if pc==trap+6 else 'owner' if arg(0)==0x20092bb8 else 'pool'
        m.emu_stop()
        return
    elif pc==0x2004ad70:
        if arg(0)==0x20092b68:assert arg(1)==32
        result=arg(0)
    elif pc in (0x2007569e,0x200754fe):
        ch=arg(0)&255
        assert ch<128
        result=int(chr(ch).isalnum() if pc==0x2007569e else chr(ch).isalpha())
    else:raise AssertionError(hex(pc))
    m.reg_write(AX,result)
    if pc<trap:
        m.reg_write(SP,sp+4);m.reg_write(IP,get(sp))
m.mem_write(trap,b'\xc3'*7)
for i,slot in enumerate([0x200e9974,0x200e9968,0x200e9958,0x200e994c,0x200a4834,0x200e99ec,0x200e99f4]):
    put(slot,trap+i)
for a,b in [(trap,trap+6),*( (pc,pc) for pc in (0x2004ad70,0x2007569e,0x200754fe))]:
    m.hook_add(UC_HOOK_CODE,enter,begin=a,end=b)
put(0x202984cc,0)
put(0x202972cc,0)
key=0x712
put(0x202e0648,key)
pool=[b'']*32
rows=[]
def run(label,kind,values,expected,gets,sets,error=None):
    global args,ops,failure
    args=values
    ops=[]
    failure=None
    slot={'trigger':155,'actor':156,'both':157,'other':158}[kind]
    entity=0x2012fa80+slot*712
    m.mem_write(entity,bytes(712))
    put(entity+0x12e,key if kind in ('trigger','both') else key+1)
    put(entity+0x108,actor if kind in ('actor','both') else 0)
    m.mem_write(entity+5,b'\x7d')
    put(actor+0x11c4,0x12345678)
    previous=bytes(m.mem_read(entity,712))
    for j,(t,s) in enumerate(args):
        m.mem_write(data+j*2048,s+b'\0')
    put(stack,stop,slot)
    m.reg_write(SP,stack)
    m.emu_start(0x20033b50,stop,count=2000000)
    assert failure==error,(label,failure,ops)
    if not failure:assert m.reg_read(IP)==stop and m.reg_read(SP)==stack+4
    a=m.mem_read(entity+5,1)[0]
    v=get(actor+0x11c4)
    after=bytes(m.mem_read(entity,712))
    assert after[:5]==previous[:5] and after[6:]==previous[6:]
    if failure:assert (a,v)==(125,0x12345678)
    elif kind=='actor':assert a==125 and v==expected&0xffffffff
    else:assert v==0x12345678 and a==expected&255,(label,a,v,ops)
    assert ops==[('get',x) for x in range(gets)]+([('set',expected)] if sets else []),(label,ops)
    rows.append(dict(case=label,receiver=kind,reads=gets,writes=sets,index=expected,error=error))
a=(2,b'KEY_ONE')
b=(2,b'KEY_TWO')
empty=(1,b'')
run('wrong_owner','other',[a],None,0,0,'owner')
run('initial','trigger',[a],0,1,1)
assert pool[0]==b'KEY_ONE\x15',pool[0]
run('shared','actor',[a],0,1,0)
run('actor_write','actor',[b],1,2,1)
run('trigger_precedence','both',[b],1,2,0)
run('clear_first_empty','trigger',[empty,a],-1,0,0)
run('clear_actor','actor',[empty],-1,0,0)
run('still_present','trigger',[b],1,2,0)
run('different_case','trigger',[(2,b'key_two')],2,3,1)
run('two_keys','trigger',[a,b],3,4,1)
run('mixed','actor',[a,(1,b'12'),b],4,5,1)
run('literal','actor',[(1,b'plain')],5,6,1)
run('literal_numbers','trigger',[(1,b'12')],6,7,1)
run('invalid_key','trigger',[(2,b'A-B')],None,0,0,'arg')
run('control','trigger',[(1,b'a\x15b')],None,0,0,'arg')
run('one_char_key','trigger',[(2,b'-')],7,8,1)
examples=[x.decode('ascii') for x in pool[:8]]
assert examples==['KEY_ONE\x15','KEY_TWO\x15','key_two\x15','KEY_ONE\x14KEY_TWO\x15',
                  'KEY_ONE\x1512\x14KEY_TWO\x15','plain','\x1512','-\x15']
print(examples)
run('reserved_terminator','trigger',[(2,b'X'*1022)],8,9,1)
assert len(pool[8])==1023
run('overflow','trigger',[(2,b'X'*1024)],None,0,0,'arg')
pool[9:]=[('item%d'%k).encode() for k in range(9,32)]
run('last_existing','actor',[(1,b'item31')],31,32,0)
run('exhausted','trigger',[(2,b'EXTRA')],None,32,0,'pool')
pool[2]=b''
run('first_gap','trigger',[(1,b'item31')],2,3,1)
report=dict(game=hashlib.sha256(raw).hexdigest(),handler='20033b50',format='20030220',pool='20033a80',
    config_base=0x3cf,capacity=32,examples=examples,cases=rows)
(dest/'HINT.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
print('PASS',len(rows))
