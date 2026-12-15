from pathlib import Path
import hashlib,sys,json,struct
d=Path('docs/optimization/native-game-runtime/evidence')
source=d/'iteration-0534/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('def signal(')[0])
go(0x20078b38)
assert get(0x2009f598)==0x2007f279
m.mem_map(0,4096);put(0,0xffffffff)
item=lambda i:0x200a7148+i*48
from itertools import product
from unicorn import UC_HOOK_CODE
w=Path('build/native-game-runtime/iteration-0539')
assert get(0x200a5990)==0x2001c080
table={i:[textat(get(item(i))),textat(get(item(i)+8)),get(item(i)+32)]for i in range(67,70)}
assert [x[0]for x in table.values()]==['item_health_small','item_health','item_health_large']
assert [x[1]for x in table.values()]==['xmodel/health_small','xmodel/health_medium','xmodel/health_large']
assert all(x[2]==3 for x in table.values())
names={0:0,1:intern('auto1636'),2:intern('other_marker')}
classes={n:intern(x[0]) for n,x in table.items()}
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
def local(cpu,pc,n,d):
    if pc==0x20076ccd:
        put(heap+0x44064,get(0x2009f0bc))
        return ret(heap+0x44000)
    if pc==0x20044600:
        assert reg(DI)==get(item(kind)+8)
        row['models']+=1
        return ret(27)
    if pc==0x200448f0:
        assert reg(AX)==e and rd(e+0x12d,1)==bytes([27])
        row['dobj']+=1
        return ret()
    if pc==0x20040d70:
        a=textat(arg(1))
        assert a in ('wait','random','noise')
        put(arg(3),arg(2))
        row['fields'].append(a)
        return ret()
    if pc==0x20045d50:
        return ret(heap+0x260)
    if pc==0x2001cfb0:
        row['diagnostics']+=1
        return ret()
    if pc==0x20046200:
        row['release_entry']=True
        m.reg_write(PC,end);m.emu_stop()
        return
    assert pc==service
    op=arg(1)
    if op==66:
        assert arg(2)==e
        row['links']+=1
        return ret()
    assert op==51,op
    assert arg(7)==144 and arg(8)==0x411
    q=dict(start=floats(arg(3)),mins=floats(arg(4)),maxs=floats(arg(5)),end=floats(arg(6)),mask=arg(8))
    row['traces'].append(q)
    r=arg(2)
    m.mem_write(r,bytes(48))
    blocked=pattern in (2,3) and len(row['traces'])==1 or pattern==3
    frac=1 if pattern==1 else 0 if blocked else .5
    xy=q['start'][:2];endz=q['start'][2]+frac*(q['end'][2]-q['start'][2])
    put(r,bits(frac),*binary([*xy,endz]),*binary(normals[pattern]))
    w16(r+40,2047 if frac==1 else 2046)
    if blocked:m.mem_write(r+47,b'\1')
    ret()
for a in [0x20076ccd,0x20040d70,0x20044600,0x200448f0,0x20045d50,0x2001cfb0,0x20046200,service]:
    m.hook_add(UC_HOOK_CODE,local,begin=a,end=a)
def snap():
    return dict(pos=floats(e+0xe0),angles=floats(e+0xec),box=list(struct.unpack('<6f',rd(e+0xac,24))),
        flags=get(e+0x134),contents=get(e+0xc4),server=get(e+0xa0),state=get(e+0x10),
        name=us(e+0x182),mode=us(e+12),handler=get(e+0x1a8),next=get(e+0x1a4),
        ground=us(e+10),linked=row['links'])
def call(pc,*args):
    fp()
    m.reg_write(SP,stack);put(stack,end,*args)
    try:m.emu_start(pc,end,count=60000)
    except Exception:
        print(hex(reg(PC)),hex(arg(0)),row)
        raise
    assert reg(PC)==end,hex(reg(PC))
    assert row['release_entry'] or reg(SP)==stack+4
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
def access(cpu,mode,address,size,value,u):
    if address<e+0x184 and address+size>e+0x182:
        row['name_access']+=1
m.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,access,begin=e,end=e+711)
normals=[(0,0,1)]*4+[(.6,0,.8),(0,-.8,.6),(-.36,.48,.8)]
poses=[(0,47,0),(-12,179,13),(27,315,-16)]
def sample(k,tag,delayed,flags,reply,pose=0):
    global kind,pattern,row
    kind=k;pattern=reply
    row=dict(name_access=0,kind=k,pose=pose,tag=tag,delayed=delayed,flags=flags,pattern=reply,fields=[],models=0,dobj=0,links=0,traces=[],diagnostics=0,release_entry=False)
    m.mem_write(e,bytes(712))
    w16(e+6,144);w16(e+0x12e,classes[k]);w16(e+0x182,names[tag])
    put(e+0x118,1);put(e+0x130,flags);put(e+0xe0,*binary((224,-64,2304)),*binary(poses[pose]))
    put(0x202db248,1);put(0x202db258,5000);put(0x202db26c,delayed)
    put(0x2012eea0+4*k,0)
    call(0x2001c5a0,e,item(k))
    row['birth']=snap()
    assert get(e+0x240)==item(k)
    if delayed:
        assert row['birth']['handler']==6 and row['birth']['next']==5200
        put(0x202db258,5200);put(e+0x1a4,0)
        call(get(0x200a5990),e)
    row['final']=snap()
    return row

rows=[]
for k,t,i in product(range(67,70),range(3),range(3)):
    for delayed,flags,outcomes in [(0,0,[0]),(0,1,[0]),(1,1,[0]),(1,0,range(7))]:
        for f in outcomes:
            a=sample(k,t,delayed,flags,f,i)
            assert not a['name_access'] and a['birth']['name']==a['final']['name']==names[t]
            rows.append(a)
assert len(rows)==270
doc=dict(game=sha(game),engine=sha(image),api=sha(api),table=table,names=names,normals=normals,poses=poses,rows=rows)
payload=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'ORIGINAL.json').write_bytes(payload)
print('GAME',doc['game'],'samples',len(rows),'record',len(payload),sha(payload))
