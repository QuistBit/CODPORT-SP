"""Conditioned 32-bit reference with the seven positions actually observed in Pathfinder."""
from pathlib import Path
import struct,json,hashlib,sys,runpy,math
assert __debug__
e=Path(__file__).resolve().parent
docs=Path('docs/optimization/native-game-runtime/evidence')
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def evidence(n,k):
    folder=docs/f'iteration-{n:04d}'
    data=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(data)==json.loads((folder/'MANIFEST.json').read_bytes())['files'][k],k
    return data
for name in ('source.py','graph.py','choice.py','initialized.py','ORDER.json'):
    evidence(643,name)
entry=json.loads(evidence(647,'ENTRY.json'))
pair=json.loads(evidence(647,'PAIR.json'))
assert entry['observed_source']==pair['observed_source']['after']
assert pair['source']['after']==json.loads(evidence(646,'BUILD_INPUTS.json'))['source']['after']
assert entry['private_hashes']['console.log']==pin(Path('build/native-campaign-runtime/e0649-placed-loop/profile/main/console.log').read_bytes())
assert entry['private_hashes']['console.log']['sha256']=='265c8ce9588dd3e97fe60c4e077d712e9d23f9765308da17c9b11aa4bdfb931b'
pf=entry['pathfinder']
plan=pf['staged_route']
node_inputs=pf['physical_goals']['commits']
route=plan['points']
scalar=lambda v:struct.unpack('<f',struct.pack('<f',float(v)))[0]
def coordinates(s):return [scalar(f)for f in s.split(',')]
expected=bytearray(984)
for word in plan['nonzero']:
    assert word['n'] in range(246) and int(word['value'],16)
    struct.pack_into('<I',expected,word['n']*4,int(word['value'],16))
assert pin(expected)==plan['generated_path'] and plan['generated_path']['sha256']=='849de6fafef4dd2b8771b876e6e828118e418b32118a6caf01eeb7702901192d'
assert plan['committed']==False and plan['response']['unchanged']==1
assert [x['physical'] for x in node_inputs]==[0,1] and [x['authored'] for x in node_inputs]==[1007,996]
indices=[v['node'] for v in route]
positions={v['node']:coordinates(v['pos']) for v in route}
assert indices==[1,994,993,991,990,878,96] and len(positions)==7
assert plan['state']['walkdist']==128 and plan['request']['team']==1
assert not plan['state']['timerKnown'] and not plan['state']['modeKnown']
for j,v in enumerate(route):
    assert struct.unpack_from('<6fi',expected,28*j)==(*positions[v['node']],*coordinates(v['dir']),scalar(v['length']),v['node'])
prior_dir=docs/'iteration-0643'
sys.path.insert(0,str(prior_dir.resolve()))
adapter=runpy.run_path(str(prior_dir/'initialized.py'),run_name='verify')
src=adapter['s']
def change(a,b):
    global src
    assert src.count(a)==1,a
    src=src.replace(a,b)
change("iteration-0643')","iteration-0648')")
change("receipt=json.loads(prior('ENTRY.json'))","receipt=json.loads(prior('ENTRY.json',647))")
change("goals=(1,2),slot=155","goals=(1007,996),slot=178")
change("graph=\"direct\",threshold=0.","graph=\"observed\",threshold=128.")
change("initialize=True,support=True,trim=False","initialize=True,support=True,trim=False,timeout=0")
change('    if delay:put(actor+0x770,24800)','    put(actor+0x770,timeout)')
change("    put(0x200ea5c8,3)"+src.split('    put(0x200ea5c8,3)',1)[1].split('    dispatch={}')[0],"""    assert graph in ('observed','broken')
    put(0x200ea5c8,1057)
    remap={1007:0,996:1}
    f(actor+0x754,threshold);put(actor+0x748,until)
    if blocked:put(actor+0x35c,slot)
    put(actor+0x770,timeout)
    for j,dst in {0:turn1,**positions}.items():
        node=nodeBase+j*116
        m.mem_write(node,bytes(116));put(node,1);f(node+0x38,*dst)
        put(node+0x24,1);half(node+0x28,{0:1007,1:996}.get(j,j))
    for alias,j in remap.items():half(0x201245d0+alias*2,j)
    half(nodeBase+116+0x2a,0x8000);f(nodeBase+116+0x44,90.)
    # Only the six arcs of the selected chain. No assertion about unseen neighbours.
    for j,(start,dst) in enumerate(zip(indices[:0:-1],indices[-2::-1])):
        key=nodeBase+start*116;address=0x70054000+j*64
        put(key+0x58,address);half(key+0x20,1)
        teams=[0]*4
        if graph=='broken' and j==2:teams[team]=1
        cost=sum((x-y)**2 for x,y in zip(positions[start],positions[dst]))**.5
        m.mem_write(address,struct.pack('<H2x4Bf',dst,*teams,cost))
    traces_used=0
""")
assert src.count('nodeBase+choice*116')==3
src=src.replace('nodeBase+choice*116','nodeBase+remap[choice]*116')
change('result=(nodeBase if lookup',"result=(nodeBase+96*116 if lookup")
change('arg(4)==nodeBase and arg(5)','arg(4)==nodeBase+96*116 and arg(5)')
change("            current=nodeBase+2*116","            current=nodeBase+116")
change("            for j in range(3):","            for j in range(7):")
change("current<nodeBase+3*116","current<nodeBase+1057*116")
change("if current==nodeBase:break","if current==nodeBase+96*116:break")
change("assert row['chain']==([0,1,2] if graph=='bend' else [0,2])","assert row['chain']==indices[::-1]")
change("    def hook(m,pc,size,user):","    def hook(m,pc,size,user):\n        nonlocal traces_used")
first=src.index('            if support and')
last=src.index('            ret()',first)
change(src[first:last],"""            traces_used+=1
            if traces_used<=2:
                requested=plan['traces'][traces_used-1]
                row['same_start']=row['start']==coordinates(requested['from'])
                row['same_end']=row['end']==coordinates(requested['to'])
                row['observed']=row['same_start'] and row['same_end']
            else:row['observed']=False
            if support and row['start'][:2]==row['end'][:2] and row['start'][2]-row['end'][2]>60:
                frac=scalar(plan['traces'][1]['fraction'])
                row['fraction']=frac
                start,endpos=row['start'],row['end']
                pos=[x+frac*(y-x) for x,y in zip(start,endpos)]
                # The engine log includes solidity, fraction and endpoints, not normal or hit id.
                f(p,frac,*pos,0.,0.,1.);half(p+40,2046)
""")
change("        trace.append(row)","""        row.update(assigned_yaw=get(sent+0x20),raw_target=vec(sent+0xc),yaw_mode=b(actor+0x78e),timeout=get(actor+0x770))
        if op in ('locomotion','classify','classified','stationary','selector','step','motion'):
            path=bytes(m.mem_read(actor+0x374,984))
            row.update(words=pin(path),diff=[(i,u(path,i),u(expected,i))for i in range(0,984,4) if path[i:i+4]!=expected[i:i+4]])
        trace.append(row)""")
change('delayed=delay,','timeout=timeout,')
change('            assert run(0x200743f0,slot)==stop and reg(SP)==stack+4',"""            assert run(0x200743f0,slot)==stop and reg(SP)==stack+4
            i=remap[choice]
            assert vec(sent+0xc)==coordinates(node_inputs[i]['xyz']) and get(sent+0x20)==(0x42b40000 if i else 0xbf800000)
            assert b(actor+0x78f)==1-i""")
for k in (0x4e500,0x4e170,0x65320,0x636e0,0x53500,0x1eeb0):
    assert f'0x{0x20000000+k:x}' in src
exec(compile(src,'conditioned.py','exec'))
assert positions[1]==turn2 and world==coordinates(plan['request']['origin'])
def describe(t):
    m=hits(t,'classify')
    return dict(label=t['label'],last=phases(t)[-1],
        choice=[[hex(r['request']),r['requested']]for r in hits(t,'selector')[1:]],
        classifier=[r['result'] for r in hits(t,'classified')],path=[r['path'] for r in m],
        same=[r['observed'] for r in hits(t,'trace')],diff=[r['diff'][:5]for r in m])
if __name__=='__main__':
    t=trial('pathfinder-flag0')
    print(describe(t))
    print(phases(t))
    save(w/'BASE.json',t)
