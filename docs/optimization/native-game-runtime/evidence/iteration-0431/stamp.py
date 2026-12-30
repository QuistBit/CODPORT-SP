"""Additional same-object comparison. Controlled physical stamp, unmodified original command and playback."""
from animated import *
def joined(main,engine):
    model,rig,clip=sources(main)
    project=observed(main,rig,clip)
    # Use the same supplied rig input and tag track prepared for the projection.
    import inspect
    prepare=inspect.getsource(observed).split('    def read(raw):')[0]
    env=globals().copy()
    exec(prepare+'    return u,obj,base,mapping,ns\n',env)
    src,srcobj,base,mapping,ns=env['observed'](main,rig,clip)
    record={}
    ref=iter(trace('stop',(work.parent/'iteration-0412/stop.bin').read_bytes()))
    def install(d):
        m,put,get=d['m'],d['put'],d['get']
        obj=d['dobj']
        m.mem_map(ns['ARENA'],0x14000)
        m.mem_write(ns['ARENA'],bytes(src.mem_read(ns['ARENA'],0x14000)))
        m.mem_map(base,0x300000)
        m.mem_write(base,bytes(src.mem_read(base,0x2000)))
        put(0x13f9e38,base+0x10000)
        put(0x885e64,0x200000)
        for k in (0x885e78,0x885e8c,0x885e90):put(k,0)
        put(ns['STAMP'],12)
        # Keep the original object's tree, selected server bank and script owner.
        assert get(obj)==d['t'] and get(obj+12)==d['t']+12
        m.mem_write(obj+20,bytes(src.mem_read(srcobj+20,68)))
        m.mem_write(get(0x8d8bf8)+12,bytes(4))
        m.mem_write(get(0x8d8bf8)+804,bytes(src.mem_read(mapping,46)))
        m.mem_write(get(obj+12),struct.pack('<2H3B',0,100,0,0,0))
        for k in (12,16,28):put(d['parts']+k,int.from_bytes(src.mem_read(base+768+k,4),'little'))
        put(0x70019000,ns['DISPATCH'])
        seq=[]
        def seen(cpu,ip,n,_):
            seq.append(get(get(d['reg'](d['SP'])+4)))
        m.hook_add(d['UC_HOOK_CODE'],seen,begin=ns['DISPATCH'],end=ns['DISPATCH'])
        def ask(label,fresh):
            if fresh:put(ns['STAMP'],get(ns['STAMP'])+1)
            saved=m.context_save()
            prev=get(0x200a4834),get(ns['ACTIVE_VM'])
            put(0x200a4834,ns['SYSCALL']);put(ns['ACTIVE_VM'],0x70019000)
            seq.clear()
            m.reg_write(d['AX'],2)
            m.reg_write(d['CX'],d['ent'])
            ptr=d['call'](ns['TAG_BONE'])
            assert ptr==get(obj+4)+0x30+128
            row=bytes(m.mem_read(ptr,64))
            put(0x200a4834,prev[0]);put(ns['ACTIVE_VM'],prev[1])
            m.context_restore(saved)
            record[label]=list(seq)
            return tuple(x for k,x in enumerate(struct.unpack('<16f',row)) if k%4!=3)
        return ask
    hits=[]
    def verify(d,tick,attempt):
        t,j,_,raw=next(ref)
        assert (t,j)==(tick,attempt) and raw==d['packed']()
        if t not in (0,1,10,98,99,100,134):return
        value=project(raw)
        xyz=tuple(x for k,x in enumerate(struct.unpack('<16f',value)) if k%4!=3)
        key=f'{tick}_{attempt}'
        if tick==1:
            same=d['ask']('warm_step',False)
            assert same==d['after_start'] and same!=xyz
        actual=d['ask'](key,True)
        assert actual==xyz and record[key]==[120,124,125,126,132],(key,record[key])
        hits.append((t,j))
        if tick==0:
            assert actual!=d['before_start']
            d['after_start']=actual
        if tick==99 and not attempt:d['before_stop']=actual
    f=ev/'iteration-0412/clock.py'
    source=f.read_text(encoding='utf-8-sig').split('assert sent==')[0]
    source=source.replace('execute(\'start\',',"""ask=install(globals())
before_start=ask('before_start',True)
execute('start',""")
    source=source.replace('owner_id=word(dobj+18)',"""warm_start=ask('warm_start',False)
owner_id=word(dobj+18)""")
    source=source.replace('dt=0x3d4ccccd',"""verify(globals(),0,0)
dt=0x3d4ccccd""")
    source=source.replace('        if not resume:break',"""        verify(globals(),tick,attempt)
        if not resume:break""")
    source=source.replace('            assert not get(ent+0x29c)',"""            warm_stop=ask('warm_stop',False)
            assert not get(ent+0x29c)""")
    args=sys.argv
    d=dict(__file__=str(f),install=install,verify=verify)
    try:
        sys.argv=[str(f),str(main.parent/'gamex86.dll'),str(engine),'stop']
        exec(compile(source,str(f),'exec'),d)
    finally:sys.argv=args
    assert next(ref,None)==None and len(hits)==8
    assert d['trace']==(work.parent/'iteration-0412/stop.bin').read_bytes()
    for k in ('warm_start','warm_stop','warm_step'):assert record[k]==[120,132]
    result=dict(calls=record,warm_step_preserves_prior=True,matched_live=len(hits),trace_unchanged=True,
        warm_start_same_as_previous=d['before_start']==d['warm_start'],
        warm_stop_same_as_previous=d['before_stop']==d['warm_stop'])
    print(result)
    (work/'STAMP.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
if __name__=='__main__':joined(Path(sys.argv[1]),Path(sys.argv[2]))
