"""E0475. Continuous state 6 dispatcher with controlled spatial replies."""
from pathlib import Path
import json,sys,hashlib
from unicorn.x86_const import UC_X86_REG_ECX as CX
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
ev=Path('docs/optimization/native-game-runtime/evidence')
out=Path('build/native-game-runtime/iteration-0473')
def pinned(n,f):
    p=ev/('iteration-%04d'%n)/f
    d=p.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(d).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return d
exec(pinned(472,'original.py').decode().split('results=[]')[0])
out=Path('build/native-game-runtime/iteration-0473')
from unicorn.x86_const import UC_X86_REG_EDX as DX
results=[]
def trial(label,delta=(1.5,-.25,.5),ground=2047,mode=0,request=0,plane=8.,times=(0,),team=2):
    ent,a=actor()
    assert get(a+0x38)==1 and get(a+0x3c)==6
    mask=0x0281c011 if label=='low' else 0x02820011
    put(a+0x18c,0,0,0,bits(1.5),bits(9),bits(-9))
    put(a+0x25c,mode,0,request)
    put(ent+0x13c,mask);put(ent+0xc4,0x2000000);put(ent+0x134,0x1c)
    put(0x2012f968,bits(800));put(a+0x284,ground);put(a+0x2a8,144)
    put(a+0x2b4,50,*[bits(v) for v in [-15,-15,0,15,15,72]],0x02820011);put(a+0x35c,2047)
    put(get(a+4)+4,team)
    sent=get(a+4)
    assert get(0x2002f8a2)==0x20093f44 and get(0x2002f8bb)==0x202e0670
    token=run(get(0x8d88d0+0x194),0x20093f44,1)&65535
    assert name(token)=='groundEntChanged'
    m.mem_write(0x202e0670,token.to_bytes(2,'little'))
    root=[0,bits(1.),*[bits(x) for x in delta]]
    def snap():
        assert get(a)==ent and get(ent+0x108)==a and get(ent+0x10c)==sent and get(a+4)==sent and get(sent)==ent
        return dict(sent_team=get(sent+4),cells=vec(a+0x18c,6),clock=[get(a+k) for k in (0x24,0x28,0x2c,0x34)],
            origin=vec(ent+0xe0,3),yaw=get(ent+0xf0),flags=get(ent+0x134),contents=get(ent+0xc4),
            mode=get(a+0x25c),ground=get(ent+10)&65535,physical=get(a+0x284)&65535)
    def service(_):
        op=arg(1)
        if op==112:
            assert arg(0)==0x20052abd
            calls.append('root')
            row['use_goal']=arg(6)
            put(arg(4),*root[:2]);put(arg(5),*root[2:])
        elif op==122:
            assert arg(2)==144 and arg(3)==bits(.05) and arg(4)==1
            calls.append('step')
        elif op==66:
            assert arg(2)==ent
            calls.append('link')
            row['link']=snap()
        elif op==68:
            assert arg(5)==2048
            calls.append('area')
            row['areas'].append([hex(arg(0)),arg(6),vec(arg(2),3),vec(arg(3),3),vec(ent+0xe0,3)])
        elif op==51:
            assert arg(7)==144
            tr=arg(2);p=vf(arg(3));dest=vf(arg(6))
            fraction=1.;point=dest[:]
            if plane!=None and dest[2]<p[2] and p[2]>=plane>=dest[2]:
                fraction=(p[2]-plane)/(p[2]-dest[2]);point[2]=plane
            ans=[bits(fraction),*[bits(v) for v in point],0,0,bits(1.),0,1,0,2046 if fraction<1 else 2047,0]
            put(tr,*ans)
            traces=row[phase]
            if not traces:row[phase+'_visible']=snap()
            traces.append(dict(pc=hex(arg(0)),q=[vec(arg(i),3) for i in [3,4,5,6]],mask=arg(8),response=ans))
        else:raise AssertionError((op,hex(arg(0))))
        ret(0)
    hook(source+0x100000,service);put(0x200a4834,source+0x100000)
    points={0x2004e170:'dispatch',0x20059450:'enter6',0x200595b0:'think6',0x200570d0:'select',
        0x20072f60:'retire_team',0x2005957f:'retired_team',0x200530c0:'motion',0x20052dc0:'turn',0x20051180:'move',0x200669b0:'solve',0x20051388:'solved',
        0x20051672:'publish',0x200516d0:'notify',0x20011b00:'touch',0x20011e10:'team',0x20011c10:'other',
        0x2005967d:'tail',0x2004d310:'body',0x20059510:'finish',0x20059790:'group',0x4693f0:'start'}
    def observe(pc):
        nonlocal phase
        event=points[pc]
        if event=='body':
            phase=event='refresh' if arg(1) else 'initial'
        if event=='solve':
            phase='physics'
            assert m.reg_read(DX)==a+0x26c
            row['input']=vec(a+0x26c,66)
            row['old_count']=get(0x20125634)
            row['old_local']=vec(0x200ea568,23)
        if event=='solved':
            row['result']=m.reg_read(AX)
            row['new_count']=get(0x20125634)
            row['local']=vec(0x200ea568,23)
        if event=='notify':
            assert arg(0)==144 and arg(1)==arg(3)==0 and arg(2)==token
            row['note']=name(arg(2))
            row['notify']=snap()

        if event=='touch':row['output']=vec(a+0x26c,66)
        if event=='group':assert arg(1)==ent and arg(2)==6 and m.reg_read(AX)==1<<team
        if event=='turn':row['life']=vec(a+0x26c,66)
        if event in ('team','other'):
            assert get(ent+0x104)==get(ent+0x110)==get(ent+0x294)==0
            row[event+'_state']=[get(sent+4),*vec(ent+0xe0,3)]
        if event in ('enter6','motion','tail','move','retire_team','retired_team'):
            row[event]=snap()
        calls.append(event)
    for pc in points:hook(pc,observe)
    phase=None
    for t in times:
        calls=[]
        row=dict(label=label,time=t,before=snap(),calls=calls,initial=[],refresh=[],physics=[],areas=[],root=root,team=team,mask=mask)
        put(0x202db258,17000+t);put(0x202db25c,16950+t)
        m.reg_write(SI,a);m.reg_write(SP,stack);put(stack,end)
        m.emu_start(0x2004e170,end,count=1000000)
        assert m.reg_read(PC)==end and get(a+8)==6 and get(a+0xa0)==0
        row.update(after=snap(),dispatch_result=m.reg_read(AX))
        if t in (0,800,850):print(label,t,row['after']['sent_team'],row.get('note'),row['after']['mode'],vf(ent+0xe0),len(row['physics']))
        results.append(row)
trial('walk',times=range(0,851,50))
trial('idle',(0,0,0),2046)
trial('fall',plane=None)
trial('direct',request=5)
trial('slide',request=6)
trial('bypass_entry',mode=8)
trial('low',plane=7.875,team=1)
trial('steady',(0,0,0),times=(0,50),team=3)
trial('force_class',request=2)
(out/'REFERENCE.json').write_bytes((json.dumps(dict(game=sha(game),fixed_engine=sha(image),prior_engine=sha(prior),cases=results),separators=(',',':'))+'\n').encode())
