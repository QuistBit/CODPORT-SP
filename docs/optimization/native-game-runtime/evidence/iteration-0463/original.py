"""Event subscription, cancellation and dispatch. Use E0422 ENGINE compiler fixture with new synthetic waiters."""
import sys,json,hashlib
from pathlib import Path
from unicorn.x86_const import UC_X86_REG_EBX as BX
ev=Path('docs/optimization/native-game-runtime/evidence')
work=Path('build/native-game-runtime/iteration-0463')
p=ev/'iteration-0420/compiler.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files']['compiler.py']['sha256']
source_code=src.decode().split('def snapshot(root):')[0]
exec(source_code[:source_code.index('raw=Path')]+source_code[source_code.index('def sha'):source_code.index('assert sha(raw)')]+source_code[source_code.index('heap,source,stack,end='):])
x=json.loads((ev/'iteration-0288/NOTIFY_ARGUMENT_FLOW.json').read_bytes())
prior=Path(sys.argv[2]).read_bytes()
assert sha(prior)==x['original_ENGINE_image_sha256']
assert sha(image)=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
for span in x['ENGINE_spans']:
    a=int(span['address'],16)-0x400000
    b=a+span['bytes']
    assert sha(prior[a:b])==sha(image[a:b])==span['sha256']
from unicorn import UC_HOOK_MEM_INVALID
def invalid(u,access,a,size,value,d):
    print('invalid',hex(u.reg_read(PC)),hex(a),size)
    return False
def seed(src,dev):
    root=parse(src,dev)
    m.mem_map(0,0x1000)
    m.hook_add(UC_HOOK_MEM_INVALID,invalid)
    code,nodes,edges,refs=full(root)
    run(0x462d90)
    run(0x469610)
    root=run(0x45e8b0)
    rootID=(root-0x9a8e68)//12
    put(root,0,0x6e);put(0x13f9d58,rootID)
    idx=run(0x45dfa0,rootID,0)&65535
    slot=get(0x968e68+4*idx)&65535
    assert slot and not get(0x9a8e68+12*slot+4)&31
    m.reg_write(AX,slot);run(0x45f700)
    return code,nodes
def actor_state(tok,health):
    pool=0x2012fa80
    ent=pool+712*144
    actor=source+0x200000
    put(0x200a84e4,0)
    # Use real ENGINE dispatch entries, including variable access and API88.
    for offset in (0x74,0x60,0x8c,0x7c,0x198,0x190,0xec,0xf8,0x1cc,0x48):
        put(0x200e9900+offset,get(0x8d88d0+offset))
    assert get(0x200e9a98)==0x468640
    put(0x20298cac,0);put(0x202bdd6c,0);put(0x202db258,17000)
    put(0x20127e48,0x40800000)
    put(0x200a935c,203)
    put(0x202e0594,tok)
    put(pool+712*2046+6,2046)
    m.mem_write(ent,bytes(712));put(ent+6,144);put(ent+0x1d8,health)
    m.mem_write(ent+0x118,b'\1');m.mem_write(ent+0x129,b'\1')
    m.mem_write(ent+0xe0,struct.pack('<fff',4.,6.,8.))
    put(ent+0x108,actor);put(actor,ent,actor+0x800);put(actor+0x800,ent,2);put(ent+0x10c,actor+0x800)
    put(actor+8,2);put(actor+0xa4,2)
    put(ent+0x1bc,1,1);put(actor+0x21c,77);put(actor+0x2a4,1)
    return ent,actor

results=[]
def case(native,late,stop,dev):
    src=('first(){self waittill("damage",n,w);x=n;} '
         'second(){self waittill("damage",n,w);x=n;} '
         'delayed(){self waittill("go");self waittill("damage",n,w);x=n;} '
         'cancel(){self endon("damage");self waittill("damage",a,b);x=a;} '
         'fire(){x=3;self endon("stop");self endon("damage");'+
         ('self dodamage(12,(1,2,8));' if native else 'self notify("damage",48,self);')+
         'x=x+1;self waittill("damage",b,y);v=x+b;} '
         'again(){self notify("damage",13,self);} '
         'go(){self notify("go");} halt(){self notify("stop");}').encode()
    code,nodes=seed(src,dev)
    tok=int.from_bytes(code[nodes['first']+2:nodes['first']+4],'little')
    assert name(tok)=='damage'
    ent,actor=actor_state(tok,100)
    flow=[];ids={};post=[];lookup=[];offers=[];archive=[];resumes=[];outputs=[];writes=[]
    pc_ref=[];state=[];phase='';cleanup=[]
    def role(tid):return ids.get(tid,phase)
    def step(p):
        fp=m.reg_read(BP);off=get(fp+12)-heap;tid=get(fp+16)&65535
        op=code[off];sp=get(fp+8)
        if phase!='drain':
            if phase not in ('go','again','halt'):ids[tid]=phase
            who=phase
        else:who=role(tid)
        if op==0x21:
            assert get(sp+4)==5
            writes.append([who,get(sp)])
            flow.append('store '+who+' '+str(get(sp)))
        if op==0x1e:
            kind=get(sp+4);v=get(sp)
            if kind==7:
                obj=0x9a8e68+12*(v&65535)
                assert get(obj+4)&31==13
                v=get(obj)>>16
            else:assert kind==5
            outputs.append([who,kind,v])
        if op==0x50:flow.append('wait '+who)
        if op==0:flow.append('end '+who)
    def edge(p):
        if p in (0x45e5da,0x45e5df):
            tid=m.reg_read(BP)//12
            if ids.get(tid)=='fire':
                cell=0x9a8e68+12*tid
                count=0
                while True:
                    child=get(0x968e68+4*(get(cell+8)>>16))&65535
                    if child==tid:break
                    count+=1
                    assert child and count<10
                    cell=0x9a8e68+12*child
                cleanup.append([phase,count])
                flow.append('locals '+('before' if p==0x45e5da else 'after'))
        elif p==0x467f50:
            event=name(arg(2))
            post.append(event)
            flow.append('notify '+event)
        elif p==0x4682a3:
            who=role(m.reg_read(AX)&65535)
            offers.append(who);flow.append('offer '+who)
        elif p==0x467dc0:pc_ref.append(role(m.reg_read(AX)&65535))
        elif p==0x467dde:
            who=pc_ref.pop();present=bool(m.reg_read(AX)&65535)
            lookup.append([who,present])
            flow.append('terminate '+who+' '+('archive' if present else 'active'))
        elif p==0x467a20:
            who=role(arg(3)&65535)
            assert arg(4)==0
            archive.append(who)
        elif p==0x468ccd:
            assert phase=='drain'
            who=role(get(m.reg_read(BX)+10)&65535)
            resumes.append(who);flow.append('restore '+who)
        else:
            tag={0x20032f50:'method',0x20018800:'apply',0x468640:'api88',0x2004e860:'hurt'}[p]
            if tag=='api88':
                assert [arg(1),arg(2),arg(3)&65535,arg(4)]==[144,0,tok,2]
            state.append([tag,get(ent+0x1d8),get(actor+0x21c)])
            flow.append(tag)
    hook(0x463887,step)
    for p in (0x45e5da,0x45e5df,0x467a20,0x4682a3,0x467f50,0x467dc0,0x467dde,0x468ccd,0x20032f50,0x20018800,0x468640,0x2004e860):hook(p,edge)
    sequence=['delayed' if late else 'first','cancel','second']
    if late:sequence+=['go','drain']
    sequence+=['fire','again']
    if stop:sequence+=['halt']
    sequence+=['drain']
    for phase in sequence:
        if phase=='drain':
            run(0x4695b0)
        else:
            tid=run(0x4693f0,144,0,nodes[phase],0)&65535
            if phase in ids.values():assert ids.get(tid)==phase
            run(0x469560,tid)
        assert not get(0xa6cfc8) and get(0xa6cf90)==0xa68e70 and not get(0xa6cfd4)
    start=['delayed'] if late else []
    order=['second','delayed'] if late else ['first','second']
    tail=[] if stop else ['fire']
    print('case',native,late,stop,dev,cleanup,writes)
    assert cleanup==([['halt',1],['halt',0]] if stop else [['drain',4],['drain',0]])
    assert archive==[sequence[0],'cancel','second']+start+['fire']
    assert offers==start+(['delayed','second','cancel'] if late else ['second','cancel','first'])+['fire']
    assert lookup==[['fire',False],['cancel',True]]+([['fire',True]] if stop else [])
    assert resumes==start+tail+order
    assert writes==[['fire',3],['fire',4]]+[[t,17] for t in tail]+[[t,48] for t in order]
    assert outputs==sum(([[t,5,13],[t,7,144]] for t in tail),[])+sum(([[t,5,48],[t,7,2046 if native else 144]] for t in order),[])
    assert post==(['go'] if late else [])+['damage','damage']+(['stop'] if stop else [])
    assert state==([['method',100,77],['apply',100,77],['api88',52,77],['hurt',52,77]] if native else [])
    if native:assert get(actor+0x21c)==48
    results.append(dict(native=native,late=late,stop=stop,developer=dev,source_hash=sha(src),
        sequence=sequence,flow=flow,archives=archive,offers=offers,termination_has_archive=lookup,
        restored=resumes,cleanup=cleanup,outputs=outputs,stores=writes,state=state))
def grouped():
    src=(b'early(){self waittill("damage",n,w);x=n;} '
         b'late(){self waittill("go");self waittill("damage",n,w);x=n;} '
         b'go(){self notify("go");} fire(){self dodamage(12,(1,2,8));}')
    code,nodes=seed(src,0)
    tok=int.from_bytes(code[nodes['early']+2:nodes['early']+4],'little')
    assert name(tok)=='damage'
    ent,actor=actor_state(tok,100)
    ids={};offers=[];restores=[];outputs=[]
    def edge(p):
        if p==0x4682a3:offers.append(ids[m.reg_read(AX)&65535])
        elif p==0x468ccd:restores.append(ids[get(m.reg_read(BX)+10)&65535])
        else:
            fp=m.reg_read(BP);off=get(fp+12)-heap;tid=get(fp+16)&65535
            if code[off]!=0x1e:return
            sp=get(fp+8)
            if get(sp+4)==5:
                assert get(sp)==48
                outputs.append(ids[tid])
            else:assert get(sp+4)==7 and get(0x9a8e68+12*(get(sp)&65535))>>16==2046
    for p in (0x4682a3,0x468ccd,0x463887):hook(p,edge)
    for k in range(1,7):
        tid=run(0x4693f0,144,0,nodes['late' if k%2 else 'early'],0)&65535
        assert tid not in ids
        ids[tid]=k
        run(0x469560,tid)
    for method in ('go','fire'):
        run(0x469560,run(0x4693f0,144,0,nodes[method],0)&65535)
        run(0x4695b0)
    print('group',offers,restores,outputs)
    assert outputs==[2,4,6,1,3,5] and restores==[1,3,5]+outputs
    assert offers==[5,3,1]+outputs[::-1] and get(ent+0x1d8)==52 and get(actor+0x21c)==48
    return dict(source_hash=sha(src),offers=offers,restored=restores,outputs=outputs)
def mixed():
    src=(b'matchone(){self waittillmatch("signal","one");x=1;} '
         b'anyvalue(){self waittill("signal",n);x=2;} '
         b'matchtwo(){self waittillmatch("signal","two");x=3;} '
         b'one(){self notify("signal","one");} two(){self notify("signal","two");}')
    code,nodes=seed(src,0)
    ids={};offers=[];restores=[];outputs=[]
    def edge(p):
        if p==0x4682a3:offers.append(ids[m.reg_read(AX)&65535])
        elif p==0x468ccd:restores.append(ids[get(m.reg_read(BX)+10)&65535])
        else:
            fp=m.reg_read(BP);off=get(fp+12)-heap
            if code[off]==0x21:outputs.append(get(get(fp+8)))
    for p in (0x4682a3,0x468ccd,0x463887):hook(p,edge)
    for k,fn in enumerate(('matchone','anyvalue','matchtwo'),1):
        tid=run(0x4693f0,144,0,nodes[fn],0)&65535
        assert tid not in ids
        ids[tid]=k
        run(0x469560,tid)
    first=[]
    for method in ('one','two'):
        run(0x469560,run(0x4693f0,144,0,nodes[method],0)&65535)
        run(0x4695b0)
        if method=='one':first=outputs[:]
    print('mixed',offers,restores,first,outputs)
    assert first==[1,2] and outputs==restores==[1,2,3] and offers==[2,1,3]
    return dict(source_hash=sha(src),offers=offers,restored=restores,first=first,outputs=outputs)
for dev in (0,1):
    for native,late,stop in [(0,0,0),(1,0,0),(1,1,0),(1,1,1)]:
        case(native,late,stop,dev)
receipt=dict(fixed_engine=sha(image),prior_engine=sha(prior),matching_E0290_spans=len(x['ENGINE_spans']),
             compiler=sha(src),game=sha(game),cases=results,group=grouped(),mixed=mixed())
(work/'REFERENCE.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode())
print('PASS original',len(results)+2)
