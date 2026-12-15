from pathlib import Path
import hashlib,json,sys
ev=Path('docs/optimization/native-game-runtime/evidence')
def recorded(n,name):
    f=ev/f'iteration-{n:04d}'/name
    data=f.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((f.parent/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data.decode()

exec(recorded(463,'original.py').split('def actor_state')[0])
w=Path('build/native-game-runtime/iteration-0522')
assert sha(game)==json.loads(recorded(521,'ORIGINAL.json'))['game']
from unicorn.x86_const import UC_X86_REG_EDI as DI
def w16(a,t):m.mem_write(a,struct.pack('<H',t&65535))
def trial(dev,remote):
    body=b'''first(){self waittill("death");x=1;}
second(){self waittill("death");x=2;}
cancel(){self endon("death");self waittill("death");x=3;}
unrelated(){self waittill("other");x=4;}
other(v){v waittill("death");x=6;}
external(v){v waittill("other");x=7;}
fire(){self endon("death");self freevehicle();x=5;if(isdefined(self))x=10;else x=11;wait 0.05;x=9;}
a(){self waittill("script_vehicle");}
b(){self waittill("script_vehicle_corpse");}
'''
    if remote:body=body.replace(b'fire(){self endon("death");self freevehicle();x=5;if(isdefined(self))', b'fire(v){v endon("death");v freevehicle();x=5;if(isdefined(v))')
    code,nodes=seed(body,dev)
    def token(label,wanted):
        t=int.from_bytes(code[nodes[label]+2:nodes[label]+4],'little')
        assert name(t)==wanted
        return t
    death=token('first','death');vehicle=token('a','script_vehicle');corpse=token('b','script_vehicle_corpse')
    for offset in (0x68,0x6c,0x74,0x60,0x8c,0x7c,0x198,0x190,0xec,0xf8,0x1cc,0x48,0x100):
        put(0x200e9900+offset,get(0x8d88d0+offset))
    assert get(0x200e9a98)==0x468640 and get(0x200e9a00)==0x45f8f0 and get(0x200e9a90)==0x45d5b0
    w16(0x202e061c,vehicle);w16(0x202e061e,corpse);w16(0x202e0596,death)
    ent=0x2012fa80+144*712
    v=0x200b9abc-0x154
    m.mem_write(ent,bytes(712));m.mem_write(v,bytes(0x218))
    put(ent+6,144);put(ent+0x110,v);put(ent+0x1d8,1);put(ent+0x98,3);put(v+0x154,144)
    put(v+0x1c0,1,2047,2047)
    run(0x45d5b0,ent+0x12e,vehicle)
    events=[];tasks={};resumed=[];flow=[];writes=[];offers=[];lookup=[];archive=[]
    def label(tid):return tasks.get(tid,phase)
    def step(p):
        fp=m.reg_read(BP);off=get(fp+12)-heap;tid=get(fp+16)&65535
        op=code[off];sp=get(fp+8)
        if phase!='drain':tasks[tid]=phase
        who=label(tid)
        if op==0x21:
            assert get(sp+4)==5
            writes.append([who,get(sp)])
            flow.append('store '+who+' '+str(get(sp)))
        if op==0x50:flow.append('wait '+who)
        if op==0:flow.append('end '+who)
    targets={0x20040290:'method',0x2003e830:'detach',0x468640:'notify',0x467f50:'dispatch',
             0x45f8f0:'release',0x4688e0:'cancel'}
    pending=[];deadlines=[]
    def edge(p):
        if p==0x464670:deadlines.append(m.reg_read(DI))
        if p in targets:
            events.append(targets[p]);flow.append(targets[p])
            if p==0x468640:assert [arg(1),arg(2),arg(3)&65535,arg(4)]==[144,0,death,0]
            if p==0x45f8f0:assert [arg(1),arg(2)]==[144,0]
        if p==0x4682a3:offers.append(label(m.reg_read(AX)&65535));flow.append('offer '+offers[-1])
        if p==0x467dc0:pending.append(label(m.reg_read(AX)&65535))
        if p==0x467dde:
            name0=pending.pop();present=bool(m.reg_read(AX)&65535)
            lookup.append([name0,present]);flow.append('terminate '+name0+' '+('archive' if present else 'active'))
        if p==0x467a20:
            who=label(arg(3)&65535);archive.append(who)
        if p==0x468d68:flow.append('owner type '+str(m.reg_read(AX)&31))
        if p==0x468ccd:
            who=label(get(m.reg_read(BX)+10)&65535)
            resumed.append(who);flow.append('restore '+who)
    hook(0x463887,step)
    for p in [*targets,0x464670,0x4682a3,0x467dc0,0x467dde,0x467a20,0x468ccd,0x468d68]:hook(p,edge)
    start=get(0xa68e6c)
    for phase in ('first','cancel','unrelated','other','external','second','fire')+('drain',)*2:
        if phase=='drain':
            run(0x4695b0)
            assert deadlines==[start+50]
            put(0xa68e6c,deadlines[-1])
        else:
            ext=phase in ('other','external') or (remote and phase=='fire')
            if ext:run(get(0x200e998c),144,0)
            tid=run(0x4693f0,145 if ext else 144,0,nodes[phase],int(ext))&65535
            run(0x469560,tid)
        assert not get(0xa6cfc8) and get(0xa6cf90)==0xa68e70 and not get(0xa6cfd4)
    assert events==['method','detach','notify','dispatch','release','cancel']
    assert writes==[['fire',5],['fire',11],['other',6]]+([['fire',9]] if remote else [])
    assert lookup==[['fire',False],['cancel',True]]
    assert archive==['first','cancel','unrelated','other','external','second','fire']
    assert offers==['second','other','cancel','first']
    assert resumed==['first','other','second','fire']
    assert [int(f.split()[-1]) for f in flow if f.startswith('owner type')]==[17,13,17,13 if remote else 17]
    print(dev,remote,writes,lookup,resumed)
    return dict(dev=dev,remote=remote,start=start,deadline=deadlines[0],source=sha(body),events=events,writes=writes,offers=offers,lookup=lookup,archive=archive,resumed=resumed,flow=flow)
cases=[trial(dev,remote) for dev in (0,1) for remote in (False,True)]
(w/'FLOW.json').write_bytes((json.dumps(dict(cases=cases,game=sha(game),engine=sha(image),prior=sha(prior)),indent=2)+'\n').encode())
