"""Execute the original trigger constructor and use selection, controlling spatial imports."""
from pathlib import Path
import sys,struct,json,hashlib
from unicorn.x86_const import UC_X86_REG_ESI as SI,UC_X86_REG_EDX as DX
ev=Path('docs/optimization/native-game-runtime/evidence')
wd=Path('build/native-game-runtime/iteration-0460')
exec((ev/'iteration-0459/hint.py').read_text(encoding="utf-8-sig").split("a=(2,b'KEY_ONE')")[0])
assert z(u(image,0x8a560))=='trigger_use' and u(image,0x8a564)==0x20029390
assert z(u(image,0x89a08))=='useable' and u(image,0x89a0c)==0x11b8
assert z(0x20094dec)=='cursorhint' and z(0x20094dd0)=='hintstring'
human=0x2012fa80
def ent(k):return human+712*k
ps=0x70019000
sentient=0x70017000
trigger=ent(155)
npc=ent(156)
put(human+0x104,ps)
put(human+0x1d8,100)
put(0x20298cac,0)
m.mem_write(trap+12,b'\xc3')
put(0x200a4834,trap+12)
def floats(a):return struct.unpack('<3f',m.mem_read(a,12))
def service(m,pc,n,_):
    s=m.reg_read(SP)
    def arg(k):return get(s+4*k+4)
    if pc==trap+12:
        op=arg(0)
        if op in (49,66):
            assert arg(1)==trigger
            events.append(op)
        elif op in (45,46):
            enter(m,trap+4,1,None)
        elif op==68:
            assert arg(4)==2048 and arg(5)==0x204000
            events.append(op)
            put(arg(3),*slots)
            m.reg_write(AX,len(slots))
        elif op==50:
            assert arg(7)==17
            k=centers[floats(arg(5))]
            events.append(k)
            m.mem_write(arg(1)+40,struct.pack('<H',2046 if k in blocked else 2047))
        else:raise AssertionError(op)
        return
    if pc==0x20040d70:
        name=text(arg(0)).decode()
        events.append(name)
        value=fields.get(name)
        p=data+4096*len(events)
        if value is not None:m.mem_write(p,value+b'\0')
        put(arg(2),p if value is not None else arg(1))
        m.reg_write(AX,int(value is not None))
    elif pc==0x20049520:
        assert m.reg_read(SI)==human
        put(m.reg_read(DX),0,0,0)
    elif pc==0x2001d150:pass
    else:raise AssertionError(hex(pc))
    m.reg_write(SP,s+4);m.reg_write(IP,get(s))
for addr in (trap+12,0x20040d70,0x20049520,0x2001d150):
    m.hook_add(UC_HOOK_CODE,service,begin=addr,end=addr)
def call(pc,*args):
    put(stack,stop,*args)
    m.reg_write(SP,stack)
    try:m.emu_start(pc,stop,count=500000)
    except Exception:
        print(hex(m.reg_read(IP)),events)
        raise
    assert m.reg_read(IP)==stop and m.reg_read(SP)==stack+4,hex(m.reg_read(IP))
spawn=[]
def born(label,hint,value,kind,ordinal):
    global events,fields,ops
    fields=dict(cursorhint=hint,hintstring=value)
    events=[];ops=[]
    m.mem_write(trigger,bytes(712));put(trigger+6,155);put(trigger+0x12e,key)
    call(0x20029390,trigger)
    assert events==[49,66,'cursorhint','hintstring'],events
    assert get(trigger+0x94)==kind&0xffffffff and get(trigger+0xc4)==0x200000
    assert m.mem_read(trigger+5,1)[0]==ordinal&255
    spawn.append(dict(case=label,kind=kind,index=ordinal,operations=ops))
born('no_fields',None,None,2,-1)
born('inherit',b'hint_inherit',b'KEY',-1,0)
assert pool[0]==b'KEY'
born('activate',b'Hint_Activate',b'KEY',2,0)
born('unknown',b'UNKNOWN',None,2,-1)
born('none_name',b'HINT_NONE',None,1,-1)
for k in range(1,11):
    born('table_'+str(k),z(u(image,0xa4fdc+4*k)).encode(),None,k,-1)
run('script_on_spawn','actor',[(1,b'KEY')],0,1,0)
run('script_localized','actor',[(2,b'KEY')],1,2,1)
born('script_reuse',None,b'KEY\x15',2,1)
assert pool[:2]==[b'KEY',b'KEY\x15']
put(npc+6,156);put(npc+0x10c,sentient)
m.mem_write(npc,b'\x01')
cases=[]
def selection(label,ts,ns,expected,kind,index,order,team=2,usable=1,wall=(),contents=0,reverse=False,override=2):
    global events,centers,slots,blocked
    events=[];slots=[];centers={};blocked=wall
    put(trigger+0x94,override&0xffffffff)
    put(sentient+4,team)
    put(actor+0x11b8,usable)
    put(npc+0xc4,contents)
    for k,point in [(155,ts),(156,ns)]:
        if point is None:continue
        point=(point,0,0) if isinstance(point,int) else point
        slots.append(k)
        m.mem_write(ent(k)+0xc8,struct.pack('<6f',*(point+point)))
        centers[floats(ent(k)+0xc8)]=k
    if reverse:slots.reverse()
    call(0x2001d730,human)
    hint,a,value=struct.unpack('<iii',m.mem_read(ps+0x378,12))
    target=struct.unpack('<H',m.mem_read(ps+0x3ac,2))[0]
    assert (target,hint,a,value,events)==(expected,kind,0,index,[68]+order),(label,target,hint,a,value,events)
    cases.append(dict(case=label,target=target,kind=hint,index=value,trace=events[1:]))
selection('only_trigger',42,None,155,2,1,[155])
selection('only_actor',None,12,156,10,1,[156])
selection('actor_disabled',None,12,2047,0,-1,[],usable=0)
selection('actor_low_byte',None,12,2047,0,-1,[],usable=256)
selection('actor_contents',None,12,156,10,1,[156],usable=0,contents=0x200000)
selection('actor_team_3',None,12,156,10,1,[156],team=3)
selection('actor_team_1',None,12,2047,0,1,[156],team=1)
selection('reach',72,None,155,2,1,[155])
selection('outside',73,None,2047,0,-1,[])
selection('side',(30,40,0),None,2047,0,-1,[])
selection('trigger_wins',66,12,155,2,1,[155])
selection('reverse',66,12,155,2,1,[155],reverse=True)
selection('actor_fallback',66,12,156,10,1,[155,156],wall=(155,))
selection('all_occluded',66,12,2047,0,-1,[155,156],wall=(155,156))
selection('no_second',66,12,2047,0,-1,[155],override=0)
selection('inherit',66,12,155,-1,1,[155],override=-1)
selection('oblique',(40,33,0),12,156,10,1,[156])
selection('actor_selected_no_hint',(40,33,0),12,2047,0,1,[156],team=1)
r=dict(game=hashlib.sha256(raw).hexdigest(),spawn=spawn,shared_pool=rows,selection=cases)
(wd/'ORIGINAL.json').write_bytes((json.dumps(r,indent=2)+'\n').encode())
print('PASS',len(spawn),len(rows),len(cases))
