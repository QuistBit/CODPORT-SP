"""Isolated lifetime observations, reusing the supplied E0430 local GAME mapper."""
from pathlib import Path
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0428/audit.py').read_text(encoding="utf-8-sig")
exec(src.split('events=[]')[0])
work=Path('build/native-game-runtime/iteration-0429')
table=0x2012fa80
stage,cursor,frame,clock=0x202dc160,0x202dc168,0x202db254,0x202db258
head,tail=0x202db230,0x202db234
def entity(slot):return table+712*slot
def slot(p):
    n,r=divmod(p-table,712)
    assert not r and 144<=n<=146
    return n
def snapshot(p):return [get(cursor),slot(p),get(p+0x98),int(bool(get(p+0x118)&255)),get(p+0x140)]
def observe(cpu,ip,n,_):
    p=cpu.reg_read(SP)
    if ip==0x2001ef10:attempts.append(snapshot(cpu.reg_read(AX)))
    elif ip==0x2001ef2b:bodies.append(snapshot(cpu.reg_read(SI)))
    elif ip==0x2001e8f0:visits.append(snapshot(cpu.reg_read(SI)))
    elif ip==service:
        owner=get(p+4)
        assert not get(owner+0x1a4) and get(owner+0x140)==get(frame)
        due.append(snapshot(owner))
        cpu.emu_stop()
    elif ip==0x2001f7a9:cpu.reg_write(AX,200 if get(cursor)==144 else 1)
    elif ip==0x2001f801:
        assert get(stage)==7
        cpu.emu_stop()
    else:
        a=lambda k:get(p+4+k*4)
        if ip==service+16:
            op=a(0)
            assert op in (67,94),op
            events.append(op)
        elif ip==service+32:
            assert a(1)==0
        elif ip==service+48:
            assert a(1)==112
            events.append('release-link')
        elif ip==service+64:
            assert a(0) in (144,145,146)
            events.append('retire')
        else:assert ip in (0x2004dac0,0x20046090)
        ret()
for port,offset in [(0x200a597c,0),(0x200a4834,16),(0x200e9a90,32),(0x200e9acc,48),(0x200e9a00,64)]:put(port,service+offset)
for target in [0x2001ef10,0x2001ef2b,0x2001e8f0,0x2001f7a9,0x2001f801,0x2004dac0,0x20046090]+[service+i*16 for i in range(5)]:
    m.hook_add(unicorn.UC_HOOK_CODE,observe,begin=target,end=target)
put(0x202db224,table)
put(0x202db22c,147)
put(0x202db238,local+0x7600)
def execute(start):
    try:m.emu_start(start,end,count=100000)
    except Exception:
        print(hex(m.reg_read(IP)),events)
        raise
    return m.reg_read(IP)
def release(k):
    owner=entity(k)
    assert not get(head) and not get(tail)
    p=stack-0x5000
    put(p,end,owner)
    m.reg_write(SP,p)
    assert execute(0x20046200)==end
    assert get(head)==get(tail)==owner and snapshot(owner)[2:]==[4,0,0]
    history.append(['free',snapshot(owner)])
def allocate(k):
    assert get(head)==entity(k)
    p=stack-0x5000
    put(p,end)
    m.reg_write(SP,p)
    assert execute(0x20045fa0)==end and m.reg_read(AX)==entity(k)
    assert not get(head) and not get(tail)
    owner=entity(k)
    assert get(owner+6)&65535==k
    history.append(['birth',snapshot(owner)])
    put(owner+0x1a4,get(clock),1)
def pair(k,r):
    a=link+128*(k-144)
    put(entity(k)+0x294,a)
    put(a,entity(r),get(entity(r)+0x298),0,0xffffffff)
    put(entity(r)+0x298,entity(k))
def callback():
    context=m.context_save()
    k,n,gen,live,mark=due[-1]
    if k==144 and n==146 and gen==3:
        if label in ('remove','replace','late'):
            release(144)
            if label=='replace':allocate(144)
        elif label=='self':
            release(146)
            allocate(146)
        elif label=='sibling':
            release(145)
            allocate(145)
    if label=='late' and k==145 and n==145:
        allocate(144)
        pair(146,144)
    m.context_restore(context)
    ret()
rows={}
for label in ['remove','replace','self','sibling','late']:
    for sliced in [False,True]:
        m.mem_write(entity(144),bytes(3*712))
        m.mem_write(link,bytes(3*128))
        put(head,0,0)
        put(stage,6);put(cursor,0);put(frame,61);put(clock,3050)
        for k in (144,145,146):
            e=entity(k)
            put(e+6,k)
            put(e+0x118,1)
            put(e+0x98,3)
            put(e+0x1a4,get(clock),1)
        pair(144,146)
        attempts=[];bodies=[];visits=[];due=[];pauses=[];events=[];history=[]
        for part in range(3):
            put(stack,end,int(not sliced),100)
            m.reg_write(SP,stack)
            ip=execute(0x2001f0c0)
            while ip==service:
                callback()
                ip=execute(m.reg_read(IP))
            if ip==0x2001f801:break
            assert sliced and ip==end
            pauses.append([get(stage),get(cursor)])
            if get(stage)==7:break
        else:raise AssertionError(label)
        assert get(stage)==7 and get(cursor)==147
        assert pauses==([[6,145],[7,147]] if sliced else [])
        print(label,sliced,[(x[1],x[2]) for x in due],history,events)
        rows[label+('_sliced' if sliced else '_whole')]=dict(attempts=attempts,bodies=bodies,visits=visits,callbacks=due,returns=pauses,history=history,events=events)
        want={'remove':[(146,3),(145,3)],'replace':[(146,3),(144,4),(145,3)],
              'self':[(146,3),(144,3),(145,3),(146,4)],'sibling':[(146,3),(144,3),(145,4)],
              'late':[(146,3),(145,3)]}[label]
        assert [tuple(x[1:3]) for x in due]==want
        assert [x[:4] for x in bodies]==[x[:4] for x in visits]
        assert all(x[4]==61 for x in visits)
        assert events==([] if label=='sibling' else ['release-link'])+[67,94,'retire']
        if label in ('remove','late'):
            assert visits[1]==[144,144,4,0,61]
        if label=='late':
            assert attempts[-2]==[146,144,4,1,61]
            assert history[1]==['birth',[145,144,4,1,61]]
            assert get(entity(144)+0x1a4)==3050
            put(frame,62);put(stage,6);put(cursor,0);put(clock,3100)
            attempts=[];bodies=[];visits=[];due=[]
            put(stack,end,1,100);m.reg_write(SP,stack)
            ip=execute(0x2001f0c0)
            while ip==service:
                ret()
                ip=execute(m.reg_read(IP))
            assert ip==0x2001f801 and due==[[144,144,4,1,62]]
            rows[label+('_sliced' if sliced else '_whole')]['next_frame_due']=due
for label in ['remove','replace','self','sibling','late']:
    def no_pause(row):return {k:v for k,v in row.items() if k!='returns'}
    assert no_pause(rows[label+'_whole'])==no_pause(rows[label+'_sliced'])
report=dict(game=hashlib.sha256(raw).hexdigest(),unicorn=unicorn.__version__,
    scope="Actual dispatch, release, free list and reallocation. Empty non-Actor dependencies, controlled registry, string, engine, link topology, budget, due callbacks. The late case installs an additional relation on slot 145's turn.",
    columns=['cursor','owner_slot','generation','in_use','frame_stamp'],cases=rows)
(work/'LIFETIME.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
print('PASS',len(rows))
