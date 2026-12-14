"""E0290 output-node gap. Use E0422 ENGINE compiler fixture with new synthetic waiters."""
import sys,json,hashlib
from pathlib import Path
from unicorn.x86_const import UC_X86_REG_EBX as BX
ev=Path('docs/optimization/native-game-runtime/evidence')
work=Path('build/native-game-runtime/iteration-0461')
p=ev/'iteration-0420/compiler.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files']['compiler.py']['sha256']
source_code=src.decode().split('def snapshot(root):')[0]
exec(source_code[:source_code.index('raw=Path')]+source_code[source_code.index('def sha'):source_code.index('assert sha(raw)')]+source_code[source_code.index('heap,source,stack,end='):])
x=json.loads((ev/'iteration-0288/NOTIFY_ARGUMENT_FLOW.json').read_bytes())
prior=Path(sys.argv[2]).read_bytes()
assert sha(prior)==x['original_ENGINE_image_sha256']
for span in x['ENGINE_spans']:
    a=int(span['address'],16)-0x400000
    b=a+span['bytes']
    assert sha(prior[a:b])==sha(image[a:b])==span['sha256']
cases=[]
def restore(code,entries,at,payload):
    # Fresh locals, controlled synthetic restored stack. No archive allocation here.
    thread=run(0x45e8b0)
    tid=(thread-0x9a8e68)//12
    put(thread,0x10001,0x6c)
    # Controlled class root and class-0 map. Real factory, cache and API 21/17.
    root=run(0x45e8b0)
    rootID=(root-0x9a8e68)//12
    put(root,0,0x6e);put(0x13f9d58,rootID)
    idx=run(0x45dfa0,rootID,0)&65535
    slot=get(0x968e68+4*idx)&65535
    assert slot and not get(0x9a8e68+12*slot+4)&31
    m.reg_write(AX,slot);run(0x45f700)
    wid=None
    fp=stack-0x3000
    sentinel=source+0x200000
    sp=sentinel
    put(sp,0,6)
    put(0xa6cef8,0);put(0xa6cf90,sp);put(0xa6cfd4,0);put(0xa68e68,sp+256)
    for val in payload:
        sp+=8
        if val=='object':
            run(0x46a630,2046,0)
            wid=get(sp)&65535;world=0x9a8e68+12*wid
            assert wid and get(sp+4)==7 and get(world+4)==0x6d and get(world)==(2046<<16)|1
            assert run(0x45fd60,2046,0)&65535==wid and get(world)==(2046<<16)|1
        else:
            run(0x46a580,val)
            assert get(sp)==val and get(sp+4)==5
    assert get(0xa6cf90)==sp and get(0xa6cfd4)==len(payload)
    put(0xa6cfd4,0);put(0xa6cf90,sentinel)
    put(0xa6cfc8,1);put(0xa6cf98,2)
    put(fp+8,sp,heap+at,tid,0,sentinel)
    m.reg_write(BP,fp);m.reg_write(SP,fp-0x500);m.reg_write(SI,sp)
    trace=[]
    def step(*_):
        pc=get(fp+12)-heap
        trace.append(pc)
        if pc==len(code)-1:m.emu_stop()
    handle=m.hook_add(UC_HOOK_CODE,step,begin=0x463887,end=0x463887)
    try:m.emu_start(0x463887,end,count=50000)
    finally:m.hook_del(handle)
    assert trace==[q[2] for q in entries]+[len(code)-2,len(code)-1] and get(fp+8)==sentinel
    out={}
    for key,pos,off in entries:
        local=int.from_bytes(code[off+1:off+3],'little')
        m.reg_write(AX,tid)
        index=run(0x45def0,local)&65535
        if not index:
            out[key]=None;continue
        cell=0x9a8e68+12*(get(0x968e68+4*index)&65535)
        typ=get(cell+4)&31
        if typ==7:
            assert get(cell)&65535==wid and get(world)==(2046<<16)|1
            out[key]='object'
        else:
            assert typ==5,typ
            out[key]=get(cell)
    return out,trace
def case(event,params,dev):
    src=('main(){self waittill("'+event+'"'+''.join(', '+x for x in params)+');}').encode()
    root=parse(src,dev)
    output=[]
    def operand(p):
        key=name(m.reg_read(BX))
        pos=m.reg_read(BP)
        offset=get(0x13f9d60)-1
        output.append([key,pos,offset])
    hook(0x458ea2,operand)
    code,nodes,edges,refs=full(root)
    assert [v[0] for v in output]==params and code[-2:]==bytes([31,0])
    for key,pos,off in output:
        assert code[off]==30 and src[pos:pos+len(key)]==key.encode()
    assert [x[2] for x in output]==list(range(7,len(code)-2,3))
    payload={'damage':['object',48],'death':['object'],'pain':[],'multi':[33,22,11]}[event]
    result,trace=restore(code,output,7,payload)
    expected=dict(zip(params,payload[::-1]+[None]*len(params)))
    assert result==expected,(params,result,expected)
    cases.append(dict(developer=dev,event=event,outputs=output,restored=payload,locals=result,dispatch=trace))
for dev in [0,1]:
    for event,names in [('damage',['amount','attacker']),('damage',['attacker','amount']),('death',['source']),('pain',[]),('damage',['first']),('damage',['first','second','extra']),('multi',['zz','aa','bb'])]:
        case(event,names,dev)
r=dict(fixed_engine=sha(image),prior_engine=sha(prior),matching_E0290_spans=len(x['ENGINE_spans']),
       game=sha(game),compiler_fixture=sha(src),cases=cases,scope='Original parser, compiler, class-0 lookup/create, API21 and 17 pushes, VM output opcodes. Synthetic source, class root and frame. Push cells supplied as restored stack. No live subscription, archive, or retirement.')
(work/'OUTPUT_ORDER.json').write_bytes((json.dumps(r,indent=2)+'\n').encode())
print('PASS',len(cases),r['matching_E0290_spans'])
