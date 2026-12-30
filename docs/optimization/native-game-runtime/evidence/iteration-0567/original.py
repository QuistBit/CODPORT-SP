"""Replay the three real GAME calls and ENGINE services on a reduced tree."""
from pathlib import Path
import hashlib,json
e=Path("docs/optimization/native-game-runtime/evidence/iteration-0482")
raw=(e/'original.py').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(raw).hexdigest()==json.loads((e/'MANIFEST.json').read_bytes())['files']['original.py']['sha256']
s=raw.decode()
def change(old,new):
    global s
    assert s.count(old)==1,old
    s=s.replace(old,new)
change('iteration-0482','iteration-0567')
change('source={};port={}',"source={};port={};ordinals=[]")
change("    if tag=='path':","    if tag=='ordinals':ordinals=list(map(int,values))\n    if tag=='path':")
change("order=[0]","""assert source=={0:(0,6,0),4:(0,2,1),2040:(0,18,1),2059:(0,18,1)}
# Keep all six direct root children and the three operand branch widths.
# No calls on descendants. Stand-in terminal nodes keep definitions small.
source.update({n:(0,0,0)for n in (1,2,3)})
for n in ordinals:
    for j in range(source[n][1]):source[n+1+j]=(n,0,0)
    source[n]=(0,source[n][1],0)
order=[0]""")
change('{273,282,284}<=set(order)','len(set(ordinals))==3 and set(ordinals)<=set(order)')
change('targets=[273,273,282,284,273]','')
change('assert arg(1)==0 and arg(2)==tree','assert arg(1)==len(refs)%3 and arg(2)==tree')
change('        ret(active)','        ret(active[(len(refs)-1)%3])')
change('109:7','109:7,97:3')
change("        if op==109:assert args[1:]==[tree,active,0x3f800000,0x3e4ccccd,0x3f800000,0,int(label.endswith('restart'))],args",'''        if op in (97,109):
            stage=(len(services)-97)%3
            if stage==2:assert args==[109,tree,active[0],0x3f800000,0,0x3f800000,0,0],args
            else:assert args==[97,tree,active[stage+1],0],args
            assert len(refs)==3*((len(services)-97)//3+1)
            assert [get(baseActor+0x204+j*4)for j in range(3)]==active
            assert get(baseActor+0x210)==previous
            assert get(baseActor+0x1f8)==int(step>0)''')
s=s[:s.index('        def sample():')]+r'''        baseActor=actor+0x122c*index
        assert bytes(m.mem_read(get(0x20089590),19)).lower()==b"setlookatanimnodes\0"
        assert get(0x20089594)==0x20067380
        previous=77
        put(baseActor+0x1dc,1,2,3,4,5,6,7,0,9,10,11,12,13,previous,15,16)
        probe=bytes(m.mem_read(baseActor,0x122c))
        clients={}
        for step in range(6):
            label='nodes'+str(step)
            active=[order.index(ordinals[(step//2+j)%3])for j in range(3)]
            now=17050+step*50
            put(0x202db258,now)
            execute(0x20067380,slot)
            actual=bytes(m.mem_read(baseActor,0x122c))
            assert actual==probe[:0x1f8]+words(1,9,10,*active,now,0,0)+probe[0x21c:]
            previous=now
            mapped={}
            assert not half(0x886f10+slot*2) and not get(tree+4)
            for i,n in enumerate(order):
                row=half(tree+8+i*2)
                if not row:continue
                addr=0xa6d010+68*row
                halves=[flat(struct.unpack('<ffHHffff',m.mem_read(addr+off,28)))for off in (12,40)]
                assert halves[1]==port[step,n],(step,n,halves,port[step,n])
                if n in clients:assert clients[n]==halves[0]
                clients[n]=halves[0]
                mapped[n]=[row,*halves]
            assert set(mapped)=={n for phase,n in port if phase==step}
            assert len(mapped)==get(0xa6d000)-pre
            steps.append(dict(nodes=active,tick=now,observed=mapped))
        assert trees==headers() and get(0xa6d000)==pre+4
        rec['actors'].append(dict(actor=index,entity=slot,steps=steps))
    assert services[97:]==[97,97,109]*12 and len(refs)==36
    return dict(order=order,source=ordinals,actors=rec['actors'],services=services[97:],allocations=alloc,arguments=len(refs))
result=run(len(order),order.index(ordinals[0]))
result.update(engine=digest(engine),game=digest(raw),scope='Two controlled GAME actors in authentic slots 0 and 31. Synthetic reduced hierarchy, translated service calls, real ENGINE dispatch. Stubbed GetAnim checks receiver tree and argument order. Commands within each actor use six steps without clock advance. Both row halves sampled. Only server compares to the port.')
body=(json.dumps(result,indent=1,sort_keys=True)+'\n').encode()
p=w/'ORIGINAL.json'
if not p.exists():p.write_bytes(body)
assert p.read_bytes()==body
print(len(order),len(port),result['source'],result['arguments'],digest(body))
'''
exec(compile(s,'E0569_look_service','exec'))
