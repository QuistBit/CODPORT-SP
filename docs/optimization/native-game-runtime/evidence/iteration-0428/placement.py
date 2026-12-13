"""E0430. Count original dispatch attempts, accepted bodies and due callback slots separately."""
from pathlib import Path
src=Path(__file__).with_name('audit.py').read_text(encoding="utf-8-sig")
exec(src.split('events=[]')[0])
table=0x2012fa80
stage,cursor,frame,clock=0x202dc160,0x202dc168,0x202db254,0x202db258
def entity(slot):return table+712*slot
def slot(p):
    n,r=divmod(p-table,712)
    assert not r and 144<=n<=146
    return n
def observe(cpu,ip,n,_):
    k=get(cursor)
    if ip==0x2001ef10:
        attempts.append([k,slot(cpu.reg_read(AX))])
    elif ip==0x2001ef2b:
        bodies.append([k,slot(cpu.reg_read(SI))])
    elif ip==0x2001e8f0:
        visits.append([k,slot(cpu.reg_read(SI))])
    elif ip==service+16:
        p=cpu.reg_read(SP)
        assert get(p+4)==66
        a=get(p+8)
        published.append([k,slot(a),vec(a+0xe0,1)[0]])
        ret()
    elif ip==service:
        p=cpu.reg_read(SP)
        owner=get(p+4)
        assert not get(owner+0x1a4) and get(owner+0x140)==get(frame)
        if slot(owner)==root:floats(owner+0xe0,vec(owner+0xe0,1)[0]+5)
        due.append([k,slot(owner)])
        ret()
    elif ip==0x2001f7a9:
        cpu.reg_write(AX,200 if k==144 else 1)
    else:
        assert ip==0x2001f801 and get(stage)==7
        cpu.emu_stop()
for target in [0x2001ef10,0x2001ef2b,0x2001e8f0,service,service+16,0x2001f7a9,0x2001f801]:
    m.hook_add(unicorn.UC_HOOK_CODE,observe,begin=target,end=target)
put(0x200a5978+4,service)
put(0x202db22c,147)
put(0x200a4834,service+16)
rows={}
flat=[1,0,0,0,1,0,0,0,1,0,0,0]
for label,edges,root in [('higher',{144:146,145:146},146),('lower',{145:144,146:144},144),('chain',{144:145,145:146},146)]:
    for sliced in [False,True]:
        m.mem_write(entity(144),bytes(3*712))
        for k in (144,145,146):
            e=entity(k)
            put(e+6,k)
            put(e+0x118,1)
            if k in edges:
                addr=link+128*(k-144)
                put(e,2)
                put(e+0x294,addr)
                put(addr,entity(edges[k]),0,0,0xffffffff)
                floats(addr+16,*flat)
        attempts=[];bodies=[];visits=[];due=[];pauses=[];published=[]
        for f in (61,62):
            put(stage,6)
            put(cursor,0)
            put(frame,f)
            put(clock,f*50)
            for k in (144,145,146):put(entity(k)+0x1a4,get(clock),1)
            for part in range(3):
                put(stack,end,int(not sliced),100)
                m.reg_write(SP,stack)
                m.emu_start(0x2001f0c0,end,count=100000)
                if m.reg_read(IP)==0x2001f801:break
                assert sliced and m.reg_read(IP)==end
                pauses.append([f,get(stage),get(cursor)])
                if get(stage)==7:break
            else:raise AssertionError(label)
            assert get(cursor)==147 and get(stage)==7
        expected=[]
        for k in (144,145,146):
            if k in edges:expected.append([k,edges[k]])
            expected.append([k,k])
        once=[]
        for point in expected:
            if point[1] not in [x[1] for x in once]:once.append(point)
        assert attempts==expected*2
        assert bodies==visits==due==once*2
        assert pauses==([[61,6,145],[61,7,147],[62,6,145],[62,7,147]] if sliced else [])
        print(label,sliced,due[:3],published)
        assert [x[2] for x in published]==([0,0,5,5] if label=='chain' else [5,5,10,10])
        rows[label+('_sliced' if sliced else '_whole')]=dict(attempts=attempts,bodies=bodies,think_visits=visits,callbacks=due,returns=pauses,published=published)
result=dict(game=hashlib.sha256(raw).hexdigest(),unicorn=unicorn.__version__,
    scope="Stage 6 only. Synthetic parent with an observed due callback adding 5 to X. Linked type 2 slots with identity local frames. Publication observer [cursor, owner, X]. No gameplay, Actor or partial animation.",
    cases=rows)
(work/'PLACEMENT.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
