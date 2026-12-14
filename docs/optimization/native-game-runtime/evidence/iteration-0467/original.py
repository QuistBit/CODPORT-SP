"""E0469. Trace WORLD post-event handlers inside the supplied GAME."""
from pathlib import Path
import hashlib,json,sys
from unicorn.x86_const import UC_X86_REG_EDI as DI, UC_X86_REG_EBX as BX
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0461/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
source=src.decode().split('    cases.append(r)')[0]+'    cases.append(r)\n'
source=source.replace('table=load_table()',"""table=prior('iteration-0461','REFERENCE.json')['table']""")
exec(source)
out=Path('build/native-game-runtime/iteration-0467')
assert hashlib.sha256(raw).hexdigest()==prior('iteration-0461','REFERENCE.json')['game']
from unicorn.x86_const import UC_X86_REG_ECX as CX,UC_X86_REG_EDX as DX
assert z(u(image,0x8a270))=='targetname' and u(image,0x8a274)==0x182
assert z(u(image,0x898b4))=='damagelocation' and u(image,0x898b8)==0x230
pain=[u(image,0x89dac+i*36) for i in range(12)]
exit_fn=[u(image,0x89d94+i*36) for i in range(12)]
assert set(pain[1:])=={0x200591f0,0x2006d1c0,0x2005c750}
assert [i for i,f in enumerate(pain) if f==0x200591f0]==[1]
assert [i for i,f in enumerate(pain) if f==0x2006d1c0]==[3]
assert [i for i,f in enumerate(exit_fn) if f==0x2005c6f0]==[6,8,10,11]
assert image[0x5c750:0x5c753]==bytes([194,20,0]) and image[0x5c6f0]==195
native=service
def word(a):return struct.unpack('<H',m.mem_read(a,2))[0]
def sample(tag):
    rows.append([tag,*state(),field(0x2a4),word(actor+0x230),word(ent+0x182),
                 int(get(ent+0x200)==world),int(get(ent+0x29c)!=0),get(trap+0xa14)])
extra={0x200591f0:'node',0x2006d1c0:'mounted',0x2004e900:'after_callback',
       0x2004e9dc:'after_request',0x2004e11d:'after_exit',0x2005c6f0:'empty_exit',
       0x2004e0a3:'after_reduce'}
def write_world(m,kind,address,size,value,_):
    assert size==4 and value==world
    world_writes.append(hex(m.reg_read(IP)))
def service(m,pc,size,user):
    if pc==0x20018800:
        m.hook_add(UC_HOOK_MEM_WRITE,write_world,begin=ent+0x200,end=ent+0x203)
        for addr in extra:m.hook_add(UC_HOOK_CODE,service,begin=addr,end=addr)
        ints(ent+0x182,44);ints(actor+0x230,19)
        assert not get(world+0x10c) and not get(ent+0x200)
        if node:
            ints(trap+0x804,team);ints(trap+0x840,trap+0xa00)
    if pc in set(pain[1:]):
        assert m.reg_read(CX)==actor and m.reg_read(DX)==world
        assert get(m.reg_read(SP)+4)==field(0x21c)
        sample('dispatch_'+str(state()[2]))
        if pc!=0x2005c750:return
    if pc in extra:
        sample(extra[pc]);return
    if pc in (0x2004e060,0x2004e0f0,0x20057610,trap+32):
        sample({trap+32:'release104',0x2004e060:'push',0x2004e0f0:'set',0x20057610:'exit9'}[pc])
    if pc==trap+20:
        a=get(m.reg_read(SP)+4);v=get(m.reg_read(SP)+8)
        assert (a,v) in ((actor+0x230,203),(ent+0x182,0))
        sample('location_write' if v else 'name_clear')
    if pc==trap+16:
        event=tokens[get(m.reg_read(SP)+12)][0]
        sample(event)
        if event=='damage' and mutate:
            ints(actor+8,mutate);ints(actor+0xa4,2,11);ints(actor+0xbc,1)
    native(m,pc,size,user)
observed=[]
def observe(label,cur,queue,damage,change=0,with_node=0,side=1,rec=False):
    global rows,node,team,mutate,world_writes
    rows=[];world_writes=[];node=with_node;team=side;mutate=change
    run(label,damage,current=cur,pending=queue,record=rec,allow=1)
    sample('return')
    tags=[x[0] for x in rows]
    print(label,tags,rows[-1][1:])
    assert rows[0][0]=='damage' and rows[0][2]==77 and rows[0][7:10]==[19,44,0]
    if damage==12:
        assert world_writes==['0x2004e900'] and vec(ent+0x168)==list(point)
        assert vec(ent+0x228)==vec(actor+0x224)
        assert tags[1]=='location_write' and tags[2]=='dispatch_'+str(change or cur)
        assert rows[2][2]==48 and rows[2][7:10]==[203,44,0]
        assert rows[-2][0]=='push' or rows[-3][0]=='push'
        assert rows[tags.index('push')][9]==1 and rows[-1][8]==44
        assert rows[-1][-1]==(22000 if with_node and side==1 and (change or cur)==1 else 0)
    elif cur==6:
        assert tags==['damage','death','return'] and rows[-1][2:9]==rows[0][2:9] and rows[-1][9]==1
        assert world_writes==['0x20018bef']
    else:
        assert world_writes==['0x20018bef','0x2004e9ea'] and vec(ent+0x168)==[0,0,0] and vec(ent+0x228)==[0,0,0]
        assert tags[:4]==['damage','death','location_write','set']
        assert rows[-3][0]=='after_request' and rows[-3][4:10]==[6,1,1,203,44,1]
        assert rows[-2][0]=='name_clear' and rows[-2][6:10]==[0,203,44,1]
        assert rows[-1][6:10]==[0,203,0,1]
        assert tags.count('release104')==int(rec)
        if rec:assert rows[tags.index('release104')][10]==1 and rows[-1][10]==0
    observed.append(dict(name=label,initial=cur,prospective=list(queue),changed=change,team=side,
                         node=with_node,record=rec,world_writes=world_writes,trace=rows,commands=r['queue'],pending=r['prospective']))
for st in range(1,12):observe('state'+str(st),st,(2,),12,with_node=int(st==1))
observe('other_team',1,(2,),12,with_node=1,side=2)
observe('change_inside_notify',2,(2,),12,1,1)
observe('protected',4,(4,9),12)
observe('prune',4,(4,8),12)
observe('death',2,(2,),300)
observe('already6',6,(6,),300)
observe('live9',(4,9),(4,),300,rec=True)
observe('absent9',(4,9),(4,),300)
observe('nested',(4,9,8),(4,9,8),300,rec=True)
(out/'REFERENCE.json').write_bytes((json.dumps(dict(game=hashlib.sha256(raw).hexdigest(),
     columns=['stage','health','amount','actual','pending','commands','life','location','name','world','record','node_deadline'],
     hurt=list(map(hex,pain)),exits=list(map(hex,exit_fn)),cases=observed),indent=1)+'\n').encode())
