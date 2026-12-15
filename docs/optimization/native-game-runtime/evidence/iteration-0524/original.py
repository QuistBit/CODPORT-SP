from pathlib import Path
import hashlib,json
ev=Path('docs/optimization/native-game-runtime/evidence')
source=ev/'iteration-0517/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('\nrows=[]')[0])
w=Path('build/native-game-runtime/iteration-0524')
from unicorn.x86_const import UC_X86_REG_EBP as BP
from unicorn.x86_const import UC_X86_REG_EBX as BX
text,pc=vec(0x2008a9b0,2)
assert pc==0x20033370 and rd(text,16).split(b'\0')[0]==b'shootturret'
assert get(0x44b310+4*0x83)==0x44b059
assert ent(2047)==0x202937b8 and ent(2046)==0x202934f0
trap=actor+0x10000;table=actor+0x11000;definition=actor+0x12000;player=actor+0x15000
put(0x200a4834,trap);put(0x20125650,table);put(table+4,definition)
reg=m.reg_read
def audit(uc,ip,n,_):
    if ip==trap:
        op=arg(1)
        if op==0:
            order.append('print');ret();return
        assert op==0x83 and arg(2)==145
        order.append('tag')
        if missing==len([q for q in order if q=='tag']):
            assert not u16(0x886f10+2*145)
            m.reg_write(AX,145);m.reg_write(CX,arg(3));m.reg_write(PC,0x449e70);return
        ret(4);return
    if ip==0x20045b40:
        assert arg(1)==ent(145) and arg(2)==4
        m.mem_write(arg(3),struct.pack('<12f',1,0,0,0,1,0,0,0,1,1,0,0));order.append('matrix');ret();return
    if ip==0x20075225:
        m.mem_write(arg(1),b'\0');ret();return
    if ip==0x20020a20:
        assert reg(AX)==ent(145) and reg(SI)==ent(owner)
        order.append('invoke')
    if ip==0x200205b0:
        assert reg(AX)==ent(owner) and arg(1)==ent(145) and get(obj+0x64)==3*duration
        assert arg(3)==int(owner!=0 and bool(flags&0x40))
        order.append('timer')
    if ip==0x200203b0:
        assert reg(AX)==ent(2046 if owner==2047 else owner) and reg(CX)==ent(145)
        order.append('world' if owner==2047 else 'client' if owner==0 else 'actor')
    if ip==0x20048b70:
        assert reg(BX)==ent(145) and arg(1)==ent(2046 if owner==2047 else owner)
        assert not arg(2) and arg(3)==0x2a
        order.append('effect');ret();return
    if ip==0x20046610:
        assert reg(AX)==ent(145)
        order.append('event')
        ring.append([arg(1),arg(2),get(ent(145)+0x84),get(0x202db258)])
    if ip==0x20074d05:
        order.append('random');ret(0x4000);return
for entry in [trap,0x20045b40,0x20075225,0x20020a20,0x200205b0,0x200203b0,0x20048b70,0x20046610,0x20074d05]:
    m.hook_add(UC_HOOK_CODE,audit,begin=entry,end=entry)
def trial(owner_id,absent,mask,times=1,seq=3,period=60,tail=1):
    global owner,missing,flags,order,ring,calls,stores,errors,reply,duration
    owner=owner_id;missing=absent;flags=mask;duration=period
    order=[];ring=[];calls=[];stores=[];errors=[];reply=[]
    install(-1,owner,3,146,147,17050)
    for n in (2046,2047):
        m.mem_write(ent(n),bytes(712));w16(ent(n)+6,n)
    m.mem_write(player,bytes(0x400));put(ent(0)+0x104,player)
    w16(0x886f10+2*145,0);put(definition+0x1d4,duration)
    put(ent(145)+0x1e0,42)
    put(ent(145)+0x84,seq,0x11121314,0x21222324)
    m.mem_write(ent(145)+3,b'\x01')
    put(obj,1,2,flags)
    m.mem_write(obj+0x9c,bytes([7,9 if tail else 0]))
    put(obj+0x68,0x3f800000)
    m.reg_write(UC_X86_REG_FPCW,0x27f);m.reg_write(UC_X86_REG_FPTAG,0xffff)
    start=rd(ent(145)+0x88,8)
    for i in range(times):
        assert not missing or times==1
        put(0xa6cef8,i&1);put(0xa6cf90,var);put(var,777,5)
        go(pc,145)
        assert not errors and get(obj+4)==2 and (get(obj+8)&~0x80)==(flags&~0x80)
        assert get(obj+0x64)==duration*3
        assert get(player+0x35c)==(2 if owner==0 else 0)
    snapshot=order[:]
    ticks=[]
    for j in range(1,2+(3*period+49)//50):
        put(0x202db258,17050+50*j)
        m.reg_write(AX,ent(145));go(0x20020b10)
        ticks.append([get(obj+0x64),rd(ent(145)+1,1)[0],get(ent(145)+0x84)])
    assert not errors
    return dict(owner=owner,missing=absent,flags=flags,times=times,seq=seq,duration=period,tail=tail,operation=snapshot,
                ring=ring,ticks=ticks,word=get(obj+8),client=get(player+0x35c),event_time=get(ent(145)+0x100),
                start=start.hex(),final=rd(ent(145)+0x88,8).hex())
episodes=[]
for receiver in (144,2047,0):
    for absent in ([0,1,2] if not receiver else [0,1]):
        for mask in (3,7,0x44):
            for tail,period in ((1,60),(0,50)):
                a=trial(receiver,absent,mask,times=1 if absent else 5,seq=0xfffffffe if tail else 3,period=period,tail=tail)
                unit=['invoke','timer','world' if receiver==2047 else 'client' if not receiver else 'actor','tag']
                if absent!=1:
                    unit+=['matrix']
                    if not receiver:
                        unit+=['tag']
                        if not absent:unit+=['matrix']
                if absent:unit+=['print']
                else:unit+=['random']*(7 if receiver and mask&64 else 0)+['effect','event']
                assert a['operation']==unit*a['times']
                index=a['seq'];marks=[];data=bytearray.fromhex(a['start'])
                def push(event,byte,tick):
                    global index
                    marks.append([event,byte,index,tick])
                    data[index&3]=event;data[4+(index&3)]=byte;index=(index+1)&0xffffffff
                if not absent:
                    for _ in range(a['times']):push(168,0,17050)
                left=period*3
                for j,tick in enumerate(a['ticks'],1):
                    loop=0
                    if left>0:
                        left-=50;loop=7
                        if left<=0 and tail:loop=0;push(172,9,17050+j*50)
                    assert tick==[left&0xffffffff,loop,index]
                assert a['ring']==marks and data.hex()==a['final'] and a['event_time']==(marks[-1][-1] if marks else 0)
                episodes.append(a)
denied=[]
for receiver in (147,0x10091):
    calls=[];stores=[];errors=[];reply=[]
    install(-1,144,3,146,147,17050);order=[];ring=[]
    go(pc,receiver)
    assert not order and not ring and not stores and len(errors)==1
    denied.append(errors[0])
assert denied==['method','receiver']
summary=dict(episodes=len(episodes),commands=sum(x['times'] for x in episodes),
    effects=sum(x['operation'].count('effect') for x in episodes),prints=sum(x['operation'].count('print') for x in episodes),
    active_tags=sum(x['operation'].count('matrix') for x in episodes),a8=sum(y[0]==168 for x in episodes for y in x['ring']),
    ac=sum(y[0]==172 for x in episodes for y in x['ring']),ticks=sum(len(x['ticks']) for x in episodes),denied=denied)
print(summary)
save('ORIGINAL.json',dict(game=sha(game),engine=sha(image),api=sha(api),episodes=episodes,summary=summary,
    controlled=['owner links and original class fields, no actual pose services',
        'missing tag uses ENGINE 449E70 with zero handle; present tag number and matrix controlled separately',
        'positive timer and event aliases, deterministic random, CRT formatting, caller time and VM arguments',
        'effect stops at 20048B70 and returns; actual GAME event ring, no simulation of hit, visual result or client']))
