from pathlib import Path
import hashlib,json,sys
d=Path('docs/optimization/native-game-runtime/evidence')
provider=d/'iteration-0535/original.py'
raw=provider.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(raw).hexdigest()==json.loads((provider.parent/'MANIFEST.json').read_bytes())['files'][provider.name]['sha256']
program=raw.decode().split('def checked(')[0]
def sub(a,b):
    global program
    assert program.count(a)==1
    program=program.replace(a,b)
sub('assert arg(1)==0x2008b6f0',"""assert arg(1)in (0x2008b6f0,0x2008b724)
        result['format']='missing' if arg(1)==0x2008b6f0 else 'bad-vector'""")
sub("if pc==0x469560:","""if pc==0x469560:
        if arg(1)==0x6713:change()""")
sub("result['target']=[","""result['copied']=vec(pool+0x7e4,5)
            result['target']=[""")
sub("result['entity']=(arg(2)-ent(0))//712","result['entity']=(arg(2)-ent(0))//712 if arg(2)else -1")
sub('assert reg(PC)==end and reg(SP)==stack+4,hex(reg(PC))',"""if reg(PC)==0x20073400 or (reg(PC)==0x4693f0 and edit=='teams' and order[-1]=='init'):return result
        assert reg(PC)==end and reg(SP)==stack+4,hex(reg(PC))""")
sub("return ret(call+1)","""if call==0x7613 and edit=='teams':
            m.emu_stop()
            return
        return ret(call+1)""")
exec(program)
def search(cpu,pc,n,d):
    assert reg(AX)==sense and pc==0x20073400
    event('search')
    result['copied']=vec(pool+0x7e4,5)
    result['selected']=(get(sense+8)-ent(0))//712
    result['teams']=[get(sense+4),get(get(get(sense+8)+0x10c)+4)]
    m.emu_stop()
m.hook_add(UC_HOOK_CODE,search,begin=0x20073400,end=0x20073400)
w=Path('build/native-game-runtime/iteration-0536')
assert get(0x200a52a8+12)==0x220 and get(0x200a5788+12)==0x200
none=intern('no_target')
keys={x:intern(x) for x in ('4','4 7','-','.','-.5 7 .3','0 10 -3tail','+1 2 3',' 1 2 3','103 62 7','1e1 0 1.5','2 3 4','aim_1')}
copies=[0x41424344,1,2,3,4]
def change():
    name=edit
    assert get(new+0x118)and us(new+0x180)==key
    result['before']=us(new+0x180)
    if name in keys:w16(new+0x180,keys[name])
    if name=='clear':w16(new+0x180,0)
    if name=='new-target':w16(new+0x180,wanted)
    if name=='bind-target':w16(new+0x180,wanted);w16(node+116+0x2c,wanted)
    if name=='new-name':w16(new+0x182,wanted)
    if name=='new-pose':
        put(new+0xe0,*binary((251,11,85)));put(new+0xec,*binary((0,665,0)))
    if name in ('second','fallthrough'):
        put(ent(17)+0x118,0)
        if name=='fallthrough':put(ent(18)+0x118,0)
    if name=='new-first':
        w16(ent(5)+6,5);w16(ent(5)+0x12e,origin);w16(ent(5)+0x182,wanted);put(ent(5)+0x118,1)
    if name=='absent-player':
        put(player+0x118,0)
    if name=='new-physical':
        w16(node+0x2c,wanted)
    if name=='match-current':put(node+116+0x38,*binary((103,62,7)))
    if name=='obs':
        put(ent(17)+0x10c,sense+96);put(sense+96,ent(17),0);put(sense+96+0x5c,5000)
        put(pool+0x7f8+64,*copies)
    if name=='legacy-player':
        w16(player+0x12e,origin)
    if name=='rename':w16(ent(17)+0x182,none)
    if name=='no-node':put(0x200ea5c8,0)
    if name=='teams':
        slot=17 if result['kind']=='entity'else 0
        put(ent(slot)+0x10c,sense+96);put(sense+96,ent(slot),theirs);put(sense+96+0x5c,5000)
        put(pool+0x7f8+64,*copies)
        put(sense+4,ours);put(pool+0x760,100 if inverted else 50,75)
        result['follow']=[ours,theirs,inverted]
    result['after']=us(new+0x180)

def compare(kind,name,wrapper,number=1):
    global edit
    edit=name
    m.mem_write(ent(5),bytes(712))
    a=attempt(kind,wrapper=wrapper,number=number)
    a.update(edit=edit)
    r=a['order']
    if r[-1]=='search' or name=='teams':return a
    assert r.index('aitype')<r.index('end-aitype')<r.index('init')<r.index('end-init')<r.index('notify')<r.index('result')
    assert a['live']==1 and a['count']==2 and a['stamp']==5000
    return a
cases=[('node',name,15) for name in ('clear','new-pose','new-physical','no-node','new-name')]
cases+=[('none','new-target',15),('none','bind-target',15),('entity','rename',1),('entity','second',15),('entity','new-first',2),('entity','obs',1)]
cases+=[('client','absent-player',15),('client','legacy-player',2)]
cases+=[('node','match-current',i)for i in range(1,18)]
cases+=[('entity','fallthrough',i)for i in range(1,18)]
cases+=[('node',key,8)for key in keys]
rows=[]
for args in cases:
    for method in (0,1):rows.append(compare(args[0],args[1],method,args[2]))
for ours,theirs,inverted in product(range(5),range(5),range(2)):
    for kind in ('entity','client'):
        for method in (0,1):rows.append(compare(kind,'teams',method))
from collections import Counter
for a in rows:
    name=a['edit']
    order=a['order']
    assert order.index('aitype')<order.index('end-aitype')<order.index('goal')
    if 'follow' in a:
        i,j,invert=a['follow'];opposite=[0,2,1,0,0][i]
        need_search=j!=opposite and not invert
        assert a['copied']==copies
        assert a['entity']==(0 if a['kind']=='client'else 17)
        if need_search and i!=4:
            assert order[-1]=='search'and a['selected']==a['entity']
        else:
            assert order[-1]=='init'
            assert a['target']==[a['entity'],binary([63,81,73] if a['kind']=='client'and not need_search else [103,62,7]),bits(47),1]
        continue
    if name=='new-name':
        assert order[-1]=='search' and a['selected']==145 and a['teams']==[3,3]
        continue
    assert a['copied']==(copies if name=='obs'else [0]*5)
    assert a.get('format')==('bad-vector'if name in ('4','4 7','-','.')else
                            'missing' if name in ('+1 2 3',' 1 2 3','no-node','new-target')else None)
    if name=='clear':assert 'target' not in order and not a['after']
    if name in ('absent-player','legacy-player'):
        assert a['entity']==-1 and 'node-target'not in order and 'warning'not in order
    physical=name in ('new-pose','new-physical','bind-target','match-current','fallthrough','aim_1')
    assert ('node'in a)==physical
    if physical:
        assert a['node']==int(name!='new-physical')
        assert order.count('perception')==order.count('ranking')==1+(2<=a['number']<=12)
        if 2<=a['number']<=12:assert order.index('node-target')<order.index('perception')<order.index('ranking')<order.index('init')
    target={'-.5 7 .3':[-.5,7,.3],'0 10 -3tail':[0,10,-3],'103 62 7':[103,62,7],'1e1 0 1.5':[10,0,1.5],'2 3 4':[2,3,4]}.get(name)
    if physical:target=[103,62,7]if name=='match-current'else [130,95,36]if name=='new-physical'else [131,94,36]
    slot={'rename':18,'second':18,'new-first':5,'obs':17}.get(name,-1)
    assert a['target']==[slot,binary(target or [103,62,7]),bits(-1 if target else 47),1],a
assert len(rows)==318
counts=dict(inputs=len(rows),boundary=Counter(a['order'][-1]for a in rows),
    warn=Counter(a['format']for a in rows if 'format'in a),
    node=sum('node'in a for a in rows),entity=sum('entity'in a for a in rows),
    early=sum(a['order'].count('perception')==2 for a in rows))
assert counts['boundary']=={'result':116,'init':136,'search':66}
doc=dict(game=sha(game),engine=sha(image),api=sha(api),counts=counts,rows=rows,
    scope='E0537 owner and fixtures. Controlled changes when aitype returns, including team, follow range, observation words and live pose/name/target. Team cases stop at real follow-search entry or global INIT invocation. Other cases except self follow the E0537 return path. No execution of real VM tasks, follow search, path claims or evictions.')
payload=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'ORIGINAL.json').write_bytes(payload)
print(counts,sha(payload))
