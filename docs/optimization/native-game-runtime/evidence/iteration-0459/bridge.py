"""Trace selected hint fields through the original GAME and CGAME. Controlled candidates and snapshot copy."""
from pathlib import Path
import sys,hashlib,struct,json
from unicorn.x86_const import UC_X86_REG_ESI as SI
here=Path(__file__).parent
wd=Path('build/native-game-runtime/iteration-0459')
exec((here/'hint.py').read_text(encoding="utf-8-sig").split("a=(2,b'KEY_ONE')")[0])
source=(ev/'iteration-0402/audit.py').read_text(encoding="utf-8-sig")
old='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
cg='6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b'
scope=dict(sys=sys)
exec(source.split("def row")[0].replace(old,cg).replace("argv[1]","argv[2]"),scope)
client=bytes(scope['image'])
assert scope['base']==0x30000000
m.mem_map(0x30000000,len(client));m.mem_write(0x30000000,client)
clientTrap=trap+20
m.mem_write(clientTrap,b'\xc3')
put(0x300657e8,clientTrap)
human=0x2012fa80
ps=0x7001b000
snapshot=0x7001d000
put(human+0x104,ps)
put(human+0x1d8,100)
put(0x20298cac,0)
put(0x3010b8a8,snapshot)
put(0x3011e0b0,0)
def services(m,pc,n,_):
    s=m.reg_read(SP)
    def arg(k):return get(s+4*k+4)
    if pc==clientTrap:
        if arg(0)==81:
            i=arg(1)-975
            observed.append([81,i])
            assert 0<=i<32
            m.mem_write(data,pool[i]+b'\0')
            m.reg_write(AX,data)
        else:
            assert arg(0)==58 and arg(1)==data
            assert text(arg(1))==pool[observed[0][1]]
            observed.append([58,len(text(data))])
            m.emu_stop()
        return
    if pc in (0x3001d8a2,0x3001d942):
        observed.append(hex(pc));m.emu_stop();return
    if pc==0x2001d270:
        assert arg(0)==human
        put(arg(1),selected,0)
        m.reg_write(AX,1)
    else:assert pc==0x2001d150 and m.reg_read(AX)==human
    m.reg_write(SP,s+4);m.reg_write(IP,get(s))
for addr in (clientTrap,0x3001d8a2,0x3001d942,0x2001d150,0x2001d270):
    m.hook_add(UC_HOOK_CODE,services,begin=addr,end=addr)
def call(pc,*args):
    put(stack,stop,*args)
    m.reg_write(SP,stack)
    m.emu_start(pc,stop,count=300000)
    assert m.reg_read(IP)==stop and m.reg_read(SP)==stack+4,hex(m.reg_read(IP))
records=[]
def trace(label,owner,kind,ordinal):
    global observed,selected
    slot=155 if owner=='trigger' else 156
    selected=human+712*slot
    m.mem_write(selected+6,struct.pack('<H',slot))
    put(selected+0x94,kind if owner=='trigger' else 0)
    sentient=0x7001a000
    put(selected+0x10c,sentient if owner=='actor' else 0)
    put(sentient+4,kind)
    call(0x2001d730,human)
    hint,index=get(ps+0x378),get(ps+0x380)
    target=struct.unpack('<H',m.mem_read(ps+0x3ac,2))[0]
    assert hint==(kind if owner=='trigger' else 10 if kind in (2,3) else 0)
    assert index==ordinal&0xffffffff and target==(slot if hint else 2047),(label,hint,index,target)
    # Only the three measured words are copied. The engine is not executed.
    m.mem_write(snapshot+0x380,bytes(m.mem_read(ps+0x378,12)))
    put(0x30125c68,0x11223)
    put(0x30125c78,0x44556)
    call(0x30010770)
    observed=[]
    if not hint:
        assert get(0x30125c68)==0x11223 and get(0x30125c78)==0x44556
    else:
        assert get(0x30125c68)==hint and get(0x30125c78)==index and get(0x30125c74)==0
        # Directly enter the original generic hint-text branch.
        m.reg_write(SI,hint);m.reg_write(SP,stack)
        m.emu_start(0x3001d6ea,stop,count=20000)
        if ordinal<0:assert observed==['0x3001d8a2']
        elif not pool[ordinal]:assert observed==[[81,ordinal],'0x3001d942']
        else:assert observed==[[81,ordinal],[58,len(pool[ordinal])]]
    records.append(dict(case=label,owner=owner,selector=kind,hint=hint,target=target,index=ordinal,dispatch=observed))
a=(2,b'KEY_ONE')
empty=(1,b'')
run('write','trigger',[a],0,1,1)
trace('trigger_zero','trigger',7,0)
trace('trigger_no_hint','trigger',0,-1)
run('reuse','actor',[a],0,1,0)
for team in [1,2,3]:trace('actor_'+str(team),'actor',team,0)
run('clear','actor',[empty],-1,0,0)
trace('cleared_actor','actor',2,-1)
run('clear','trigger',[empty],-1,0,0)
trace('cleared_trigger','trigger',7,-1)
pool[1:31]=[b'other']*30
run('last','trigger',[(2,b'LAST_KEY')],31,32,1)
trace('last','trigger',7,31)
pool[31]=b''
trace('missing_text','trigger',7,31)
report=dict(game=old,cgame=cg,cases=records)
(wd/'BRIDGE.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
print('PASS',len(records))
