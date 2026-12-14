"""E0472. Enter from the original scheduler through a compiled synthetic script."""
from pathlib import Path
import json,sys,hashlib
from unicorn.x86_const import UC_X86_REG_ECX as CX
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
ev=Path('docs/optimization/native-game-runtime/evidence')
out=Path('build/native-game-runtime/iteration-0470')
def pinned(n,f):
    p=ev/('iteration-%04d'%n)/f
    d=p.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(d).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return d
exec(pinned(469,'original.py').decode().split("exercise('field'")[0])
out=Path('build/native-game-runtime/iteration-0470')
from unicorn.x86_const import UC_X86_REG_ESI as SI
from unicorn.x86_const import UC_X86_REG_EDX as DX
def tick(label,amount,wait,times,base=2,mode=8):
    code,nodes=seed(b'died(){self.dmark=6;'+wait+b'} pained(){self.pmark=7;'+wait+b'} watch(){self waittill("damage");} gone(){self waittill("death");} label(){self waittill("head");} hurt(){self waittill("pain");} fire(){self dodamage('+str(amount).encode()+b',(4,6,8));}',0)
    def token(key):
        start=nodes[key]+2
        return int.from_bytes(code[start:start+2],'little')
    ent,a=actor_state(token('watch'),100)
    for pc,slot,key in [(0x2002fec6,0x202dfa88,b'death'),(0x2002fef3,0x202dfaa0,b'pain')]:
        assert get(pc+1)==slot and rd(get(pc+6),8).split(b'\0')[0]==key and pc+15+get(pc+11)-2**32==0x2002fdb0
    sent=a+0x28000
    put(sent,ent,2);put(a+4,sent);put(ent+0x10c,sent)
    put(0x202db23c,a)
    for i in range(1,32):put(a+0x122c*i+0x11ac,0xffffffff)
    for k,target in [('gone',0x202e0596),('hurt',0x202e05fe),('label',0x200a935c)]:put(target,token(k))
    for offset in (0x9c,0xa0,0x1b4,0xe4,0xe8,0xd4,0x184):put(0x200e9900+offset,get(0x8d88d0+offset))
    put(a+8,base);put(a+0xa4,base);put(a+0x25c,mode)
    run(0x469560,run(0x4693f0,144,0,nodes['fire'],0)&65535)
    run(0x4695b0)
    put(0x202dfa88,nodes['died'])
    put(0x202dfaa0,nodes['pained'])
    put(0x202db25c,16950)
    def sys122(_):
        assert arg(1)==122 and arg(2)==144 and arg(3)==0x3d4ccccd and arg(4)==1
        events.append('step122:empty')
        ret(0)
    put(0x200a4834,source+0x100000)
    hook(source+0x100000,sys122)

    row=lambda state:vec(0x20089d90+36*state,5)
    target=6 if amount==150 else 7
    callbacks={0x2004dc40:'drain',0x200570d0:'select',0x20057080:'stop_check',0x20059510:'finish6',
        0x20059790:'group',0x20059c60:'listener',0x200530c0:'motion',0x2004d310:'body',
        0x2004d1b2:'trace',0x468640:'notify',0x4693f0:'start',0x45f7e0:'live',0x2004dca4:'resume_result',
        0x2004dd43:'drained',0x2005c700:'suspend'}
    for state in [2,4,6,7]:
        for idx,tag in [(0,'enter'),(1,'exit'),(3,'resume'),(4,'think')]:
            addr=row(state)[idx]
            if addr not in callbacks:callbacks[addr]=tag+str(state)
    def hit(p):
        key=callbacks[p]
        if key=='notify':key+=':'+name(arg(3)&65535)
        if key=='start':
            assert arg(1)==144 and arg(3)==nodes['died' if target==6 else 'pained']
            key+=':'+str(target)
        if key=='live':assert arg(1)==get(a+0x238)&65535
        if key=='resume_result':key+=':'+str(m.reg_read(AX))
        if key=='group':
            assert arg(1)==ent and arg(3)==ent+0xe0 and m.reg_read(AX)==4
            key+=':'+str(arg(2))
        events.append(key)
        if key in ['motion','trace','think4','think2']:m.emu_stop()
    # Log the table boundary separately from shared implementations and tail jumps.
    def table(p):
        if p in entries:
            phase=entries[p]
            state=get(a+8+get(a+0x20)*4)
            assert m.reg_read(CX)==a
            service.append([phase,state,m.reg_read(DX),0])
        else:
            assert service
            if service[-1][0] in (1,4):service[-1][-1]=m.reg_read(AX)
    entries={0x2004dca4-7:4,0x2004dc80:2,0x2004dcb8:2,0x2004dcd0:3,0x2004dcea:2,0x2004dbae:1}
    for p in entries:
        hook(p,table)
        hook(p+7,table)
    for p in callbacks:
        if p:hook(p,hit)
    def snap():
        return dict(base_time=get(a+0x24),actual=vec(a+8,1+get(a+0x20)),pending=vec(a+0xa4,1+get(a+0xbc)),
            queue=vec(a+0x38,2*get(a+0xa0)),source=bool(get(ent+0x200)),thread=get(a+0x238)&65535,
            current=hex(get(a+0x23c)),request=hex(get(a+0x240)),force=get(a+0x250)&255,
            mode=get(a+0x25c),substate=get(a+0x28),times=[get(a+0x2c),get(a+0x34),get(a+0xc0)])
    record=dict(label=label,amount=amount,base=base,wait=bool(wait),before=snap(),calls=[])
    for t in times:
        events=[];service=[]
        put(0x202db258,17000+t);put(0x202db25c,16950+t)
        m.reg_write(SI,a);m.reg_write(SP,stack);put(stack,end)
        m.emu_start(0x2004e170,end,count=1000000)
        pc=m.reg_read(PC)
        assert pc==end or callbacks[pc] in ['motion','trace','think4','think2']
        result=m.reg_read(AX) if pc==end else None
        record['calls'].append(dict(delta=t,service=service,events=events,stop=hex(pc),result=result,after=snap()))
        if service:print(label,t,service,snap()['actual'],snap()['pending'])
    output.append(record)
hold=b'wait 2;'
tick('hurt',12,hold,[0,50,450,500,550])
tick('pop',12,b'',[0,0,50,50])
tick('death',150,hold,[0,50,750,800,850])
tick('finish',150,b'',[0,50])
tick('body',150,hold,[0],mode=0)
tick('pop4',12,b'',[0,50,50],base=4)
tick('death4',150,hold,[0,50],base=4)

for r in output:
    calls=r['calls']
    target=6 if r['amount']==150 else 7
    if r['label']=='body':
        assert calls[0]['events'][-2:]==['body','trace']
        continue
    assert sum(c['events'].count('start:'+str(target)) for c in calls)==1
    assert calls[0]['after']['thread'] and calls[0]['after']['current']==('0x202dfa88' if target==6 else '0x202dfaa0')
    assert all(c['after']['request']=='0x0' and not c['after']['force'] for c in calls)
    for c in calls:
        if c['service']:assert 'drained' in c['events']
        if 'select' in c['events']:assert calls[0]['after']['thread']==c['after']['thread']
receipt=dict(game=sha(game),fixed_engine=sha(image),prior_engine=sha(prior),cases=output)
(out/'REFERENCE.json').write_bytes((json.dumps(receipt,indent=1)+'\n').encode())
