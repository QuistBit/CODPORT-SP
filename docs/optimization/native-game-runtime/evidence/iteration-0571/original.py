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
from unicorn import UC_HOOK_CODE
from itertools import product
from collections import Counter
w=Path('build/native-game-runtime/iteration-0571')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
from unicorn.x86_const import UC_X86_REG_EBX
from random import Random
assert [fl(get(p)) for p in (0x2009a1b4,0x2009a2d0)]==[0.5,1.5]
actor=heap+0x80000
pool=heap+0x82000
def entity(i):return ent(i+144 if i<32 else i-32)
def ref(i):return pool+i*0x60
def stamp(i):return actor+0x800+64*i
def capture(em,pc,size,u):
    sp=reg(SP)
    if pc==0x2006abc1:
        assert reg(DI)==actor and not entries
        for j in range(reg(BP)):
            address=get(sp+0x30+j*8)
            index=(address-pool)//0x60
            assert 0<=index<36 and ref(index)==address
            entries.append([index,get(sp+0x34+j*8)])
    elif pc==0x2006a2b0:
        assert get(sp)==0x2006ac21 and reg(AX)==actor
        assert get(sp+8)==0x3c23d70a and get(sp+12)==0x4c800000
        i=(reg(SI)-pool)//0x60
        assert ref(i)==reg(SI) and get(sp+4)==entity(i)
        calls.append(i)
        # Controlled perception boundary. The original loop only consumes
        # the counter change. Skip the discarded x87 return with the call.
        if len(calls)==stop:put(actor+0xf0,(get(actor+0xf0)+1)&0xffffffff)
        em.reg_write(PC,0x2006ac23);em.reg_write(SP,sp+16)
    else:
        assert pc==0x20074920 and get(sp+8)>1 and get(sp+12)==8 and get(sp+16)==0x2006aa60
        sorts.append(get(sp+8))
for pc in (0x2006abc1,0x2006a2b0,0x20074920):m.hook_add(UC_HOOK_CODE,capture,begin=pc,end=pc)
rnd=Random(0x6aa70)
def point_for(k,j):
    if k%8==0:return [0,0,0]
    if k%8==1:return binary([16*(j%3),2*(j%3),0])
    if k%8==2:return binary([j*64,-j*64,(-1)**j*16])
    if k%8==3:return binary([4096.5+j/512,1/16384*j,32*j])
    return binary([rnd.uniform(-65536,65536) for _ in range(3)])
def case(k):
    index=k%32
    team=[1,2,1,2,1,2,0,3,4][k%9]
    now=[0,1,50,100,101,150,300,17050,100000,0x7ffffff0][k%10]
    qty=(k//9)%36
    if k<324:qty=k//9
    else:qty=rnd.randrange(36)
    active=[j for j in range(36)if j!=index]
    rnd.shuffle(active)
    other=2 if team!=2 else 1
    cells=[]
    for j in range(36):
        if j==index:t=team;activation=now
        elif j in active[:qty]:
            t=other if (k+j)%17 else other+32
            activation=0 if j%2 else now
        else:t=rnd.choice([team,3,4,0]);activation=0xffffffff if (k+j)%3==0 else now
        if k%11==0:tick=0
        elif k%11==1:tick=now
        elif k%11==2:tick=now+1
        else:tick=rnd.choice([0,1,now,now+1,max(0,now-1),max(0,now-100),max(0,now-101),0xffffffff,0x80000000,rnd.randrange(0,0xffffffff)])
        cells.append([activation,t,tick]+point_for(k,j))
    return index,now,cells
raw=bytearray();allrows=[];total=Counter();chosen=[]
for k in range(648):
    self,now,cells=case(k)
    team=cells[self][1];opp=[0,2,1,0,0][team]
    mask=1<<opp if opp else 0
    bucket=[i for i,v in enumerate(cells) if v[0]>>31==0 and (1<<(v[1]&31))&mask]
    m.mem_write(actor,bytes(0x1300));m.mem_write(pool,bytes(0x60*36))
    put(0x202db238,pool);put(0x202db258,now)
    put(actor,entity(self),ref(self));put(actor+0x7d8,0x3c23d70a,0x4c800000)
    for i,(lifetime,t,time,x,y,z) in enumerate(cells):
        put(ref(i),entity(i),t);put(ref(i)+0x5c,lifetime)
        put(entity(i)+0xe0,x,y,z);put(stamp(i),time)
    for stop in (0,1,3):
        start=[0,19,0xffffffff][k%3]
        put(actor+0xf0,start)
        fp();entries=[];calls=[];sorts=[]
        m.reg_write(SP,stack);put(stack,end,actor)
        m.emu_start(0x2006aa70,end,count=65000)
        assert reg(PC)==end and reg(SP)==stack+8,(k,hex(reg(PC)))
        assert sorted(i for i,v in entries)==bucket,(k,bucket,entries)
        assert sorts==([len(bucket)] if len(bucket)>1 else [])
        assert all(entries[j][1]>=entries[j+1][1] for j in range(len(entries)-1))
        eligible=[i for i,v in entries if cells[i][2]==0 or cells[i][2]>>31 or cells[i][2]<now]
        assert calls==(eligible[:stop] if stop else eligible)
        final=get(actor+0xf0)
        changed=int(bool(stop and len(calls)==stop))
        assert final==(start+changed)&0xffffffff
        ties=len(entries)-len(set(score for i,score in entries))
        total.update(samples=1,ranked=len(bucket),calls=len(calls),sorts=len(sorts),
                     changed=changed,skipped=len(bucket)-len(eligible),ties=ties,
                     exhausted=int(not calls),neutral=int(not opp),wrap=int(final<start))
        total['largest']=max(total['largest'],len(entries))
        if k in [0,10,72,81,315,316,568] and not stop:chosen.append([k,self,now,entries,calls])
        values=[self,now,start,stop,len(entries),len(calls),final]+sum(cells,[])+sum(entries,[])+calls
        raw+=struct.pack('<%dI'%len(values),*values)
        allrows.append([k,stop,entries,calls,final])
def sha(data):return hashlib.sha256(data).hexdigest()
summary=dict(game=sha(game),engine=sha(image),counts=total,perception='controlled 6A2B0',rows=chosen,
    transcript=sha(json.dumps(allrows,separators=(',',':')).encode()),vectors=dict(bytes=len(raw),sha256=sha(raw)))
print(dict(total),summary['vectors'])
for key,data in [('order.bin',raw),('ORDER.json',(json.dumps(summary,indent=1)+'\n').encode())]:
    dest=w/key
    if not dest.exists():dest.write_bytes(data)
    assert dest.read_bytes()==data
