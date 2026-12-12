"""Exercise retail GAME stages 1..4 and real ENGINE 123/122. Only VM bucket imports are observed substitutes in that range."""
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0417')
ev=Path('docs/optimization/native-game-runtime/evidence/iteration-0412')
a=(ev/'clock.py').read_text(encoding="utf-8").split('\nfor tick in range(1,135):')[0]
exec(a.replace('Path(__file__).with_name("original.py")','(ev/"original.py")').replace('mode=sys.argv[3]',"mode='uninterrupted'"))
from unicorn.x86_const import UC_X86_REG_EDX as DX
table=0x2012fa80
stage,cursor,count,clock=0x202dc160,0x202dc168,0x202db22c,0x202db258
def mark(i,flags=0):
    e=table+712*i
    assert i!=slot
    put(e+6,i);put(e+0x118,1);put(e+0x134,flags)
    assert not word(server+i*2)
assert ent==table+712*slot
put(ent+0x118,1)
put(count,146)
put(0x202dcdc8,0)
for i in [3,4,143,145]:mark(i,65536 if i==143 else 0)
obs=0x70016400
put(0x200a4834,obs)
put(0x200e9ab8,obs+16)
put(0x200e9ab4,obs+32)
ticks={}
counts={}
seen=[]
def observe(cpu,ip,n,_):
    global attempt,before
    p=reg(SP)
    st=get(stage);k=get(cursor)
    if ip==obs:
        op=get(p+4)
        assert op in (123,122) and get(p+8)==k and get(p+12)==dt
        assert st==(2 if op==123 else 3) and (op==123 or get(p+16)==1)
        calls.append([op,k])
        if k==144 and op==122:
            attempt+=1
            before=len(sent)
        put(p-8,finish,p+4);m.reg_write(SP,p-8);jump(0x44a2f0)
        return
    if ip==0x2001f418:
        if k!=144:
            assert not reg(AX)
            return
        assert st==3 and reg(AX) in (0,1)
        steps.append([tick,attempt,reg(AX)])
        event=sent[-1] if len(sent)>before else [0]*5
        assert len(sent)-before<=1 and len(used)==len(steps)
        trace.extend(struct.pack('<6I',tick,attempt,reg(AX),used[-1],*event[3:])+packed())
        return
    if ip in (0x449d50,0x449d20):
        assert reg(AX)==k
        counts[hex(ip)]=counts.get(hex(ip),0)+1
        return
    if ip==obs+16:
        assert st in (1,3)
        calls.append([96,0 if st==1 else k])
        if st==3:
            assert k==144 and tick in [99,134] and not attempt
            if tick==99:
                # A higher slot appears and a lower inactive slot becomes live.
                mark(146);put(count,147);mark(5)
                # The next slot had been prepared but must be skipped on Step.
                put(table+712*145+0x118,0)
        return ret()
    if ip==obs+32:
        assert st==4 and get(p+4)==17000+50*tick
        calls.append([95,0])
        return ret()
    if ip==0x2001f4a4:
        assert st==5
        cpu.emu_stop()
        return
    assert ip in (0x2001f316,0x2001f36f,0x2001f3b0,0x2001f42c,0x2001f46a,0x2001f499)
    # Control sampled clock, never cursor or branch. Budget expires exactly
    # after preparation of 144 and after current on the first partial.
    cpu.reg_write(AX,200 if (ip==0x2001f36f and k==144) or ip==0x2001f42c else 1)
for ip in (obs,obs+16,obs+32,0x449d50,0x449d20,0x2001f418,0x2001f4a4,0x2001f316,
           0x2001f36f,0x2001f3b0,0x2001f42c,0x2001f46a,0x2001f499):
    m.hook_add(UC_HOOK_CODE,observe,begin=ip,end=ip)
for tick in range(1,135):
    put(clock,17000+50*tick)
    put(stage,1)
    attempt=-1
    calls=[]
    for run in range(4):
        put(stack,end,int(tick!=99),100)
        m.reg_write(SP,stack)
        m.emu_start(0x2001f0c0,end,count=500000)
        if reg(IP)==0x2001f4a4:break
        assert reg(IP)==end and reg(SP)==stack+4,(hex(reg(IP)),hex(reg(SP)))
        seen.append([tick,get(stage),get(cursor)])
        calls.append(['slice',get(cursor)])
    else:raise AssertionError(tick)
    assert get(stage)==5
    prep=[4,143,144,145] if tick<=99 else [4,5,143,144,146]
    step=[4,144,145] if tick<99 else [4,144,146] if tick==99 else [4,5,144,146]
    want=[[96,0]]
    for k in prep:
        want.append([123,k])
        if tick==99 and k==144:want.append(['slice',145])
    for k in step:
        want.append([122,k])
        if k==144 and tick in (99,134):
            want.append([96,k])
            if tick==99:want.append(['slice',144])
            want.append([122,k])
    assert calls==want+[[95,0]],(tick,calls)
    if tick in (1,99,100,134):ticks[tick]=calls
assert seen==[[99,2,145],[99,3,144]]
expected=json.loads((ev/'iteration-0412/uninterrupted.json').read_bytes())
assert sent==expected['events'] and sha(trace)==expected['trace_sha256']
assert counts=={'0x449d50':571,'0x449d20':439}
result=dict(steps=len(steps),game=sha(raw),engine=sha(eng),checkpoints=ticks,returns=seen,
    wrappers=counts,events=sent,trace_sha256=sha(trace),clip_sha256=sha(data),
    boundary='GAME enters stage 1 with no triggers. 96 and 95 observed, no waiter. Controlled slots, flags and sampled time on tick 99. Only 144 owns DObj.')
(w/'scheduler.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
print(counts,seen,sent,sha(trace))
