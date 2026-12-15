"""Replay actual 20 Hz server steps with controlled slot/definition and VM owner.
The independent loader comparison has already called the original interner.
Here the integer payloads are normalized for the controlled VM string table."""
from pathlib import Path
import runpy,sys,struct,json
module=runpy.run_path(str(Path(__file__).with_name('catalog.py')),run_name='verify')
w=module['w']
table,leaves=module['sources'](Path(sys.argv[3]))
lookup={module['sha'](a):a for a in table.values()}
samples=json.loads((w/'BASE.json').read_bytes())
original=json.loads((w/'ORIGINAL.json').read_bytes())
old=module['pin'](412,'clock.py').decode()
setup=module['pin'](412,'original.py').decode().split('\nsetdef(5)')[0]
body=old[old.index('setdef(2)'):old.index('def packed():')]
def change(a,b):
    global body
    assert body.count(a)==1,a
    body=body.replace(a,b)
change('put(parts,frames-1);floats(parts+8,[fps/(frames-1)])','put(parts,intervals);put(parts+8,hz)')
change('get(p+4)==18','get(p+4)==10+8*len(markers)')
change("""        assert name in (b'detach player\\0',b'end\\0')
        return ret(63 if a==source+1 else 64)""","""        assert name in handles
        return ret(handles[name])""")
change('assert get(parts+20)==notes and [word(notes+i*8) for i in range(3)]==[63,64,0]',
       '''assert get(parts+20)==notes
assert [get(notes+8*i+4) for i in range(len(expected))]==phases
assert [word(notes+8*i) for i in range(len(expected)+1)]==expected+[0]''')
# Keep the loader source away from the constructor's local vectors.
change('0x70003100,0x70003200','0x70008000,0x70009000')
tail_code=r'''
steps=[]
dt=0x3d4ccccd
for tick in range(1,stop+1):
    m.reg_write(AX,dobj)
    call(0x47cc60,dt)
    for attempt in range(16):
        before=len(sent)
        m.reg_write(CX,dobj)
        resume=call(0x47ccd0,dt,1)
        assert resume in (0,1) and len(used)==len(steps)+1 and not get(0xa6cfd4) and get(0xa6cf90)==tos
        assert all(not word(strings+8*h) for h in handles.values())
        assert all(s[2:4]==[owner_id,42] for s in sent[before:])
        st=state(1)
        bits=lambda f:struct.unpack('<I',struct.pack('<f',f))[0]
        steps.append([tick,attempt,resume,used[-1],st[1],bits(st[2]),bits(st[3]),[s[4] for s in sent[before:]]])
        if not resume:break
    else:raise AssertionError(tick)
assert no_wait==[s[0] for s in sent]
'''
def play(data,marks,v,meta):
    intervals=v[4]
    _,tail,_,markers=module['split'](data,v+[x for mark in marks for x in mark])
    assert not v[5]&1
    handles={b'end\0':64}
    for i,mark in enumerate(markers):handles.setdefault(mark+b'\0',80+i)
    expected=[handles[mark+b'\0'] for mark in markers]+[64]
    env=dict(mode='uninterrupted',__name__='witness',intervals=intervals,markers=markers,handles=handles,
             expected=expected,hz=meta[0],phases=meta[1:],tail=tail,stop=(intervals*20+v[6]-1)//v[6] if intervals else 3)
    exec(setup+'\n'+body+'\n'+tail_code,env)
    trace=env['steps']
    assert bool(env['sent'])==bool(intervals)
    if not all(markers):assert [s[4] for s in env['sent']].count(handles[b'\0'])==1
    return dict(trace=trace,owner=env['owner_id'],sites=env['sites'],sent=len(env['sent']),ticks=env['stop'])
cases=[]
for nodes,key,size,flags,v,marks in samples['observed']:
    if 'metadata' not in flags:continue
    report=play(lookup[key],marks,v,dict(original['rows'])[key])
    cases.append(dict(nodes=nodes,clip=key,**report))
out=dict(inputs=original['inputs'],cases=cases,steps=sum(len(q['trace']) for q in cases),
         ticks=sum(q['ticks'] for q in cases),calls=sum(q['sent'] for q in cases))
assert len(cases)==34
(w/'CLOCK.json').write_bytes((json.dumps(out,separators=(',',':'))+'\n').encode())
print(len(cases),out['steps'],out['ticks'],out['calls'])
