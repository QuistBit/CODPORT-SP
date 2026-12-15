from pathlib import Path
import hashlib,json,sys
ev=Path('docs/optimization/native-game-runtime/evidence')
def recorded(n,name):
    f=ev/f'iteration-{n:04d}'/name
    data=f.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((f.parent/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data.decode()
for n,k in [(402,'audit.py'),(404,'exchange.py'),(407,'original.py'),(411,'original.py'),(412,'original.py')]:recorded(n,k)
head=recorded(415,'original.py').split('calls=[]')[0]
exec(head)
w=Path('build/native-game-runtime/iteration-0522')
assert hashlib.sha256(raw).hexdigest()==json.loads(recorded(521,'ORIGINAL.json'))['game']
assert hashlib.sha256(eng).hexdigest()==json.loads(recorded(521,'ORIGINAL.json'))['engine']
assert get(0x2008a644)==0x20040290
def byte(a):return m.mem_read(a,1)[0]
def poke(a,v):m.mem_write(a,bytes([v]))
def w16(a,v):m.mem_write(a,struct.pack('<H',v))
def label(a):return bytes(m.mem_read(a,64)).split(b'\0')[0].decode('ascii')
assert label(get(0x2008a640))=='freevehicle'
for p,write,k,name in [(0x2002f571,0x2002f589,0x202e061c,'script_vehicle'),(0x2002f584,0x2002f59f,0x202e061e,'script_vehicle_corpse'),(0x2002f060,0x2002f078,0x202e0596,'death')]:
    assert byte(p)==104 and label(get(p+1))==name and get(write+2)==k
def entaddr(i):return 0x2012fa80+712*i
v=0x200b9abc-0x154
mode=sys.argv[3]
which=int(sys.argv[4])
when=int(sys.argv[5])
held=int(sys.argv[6])
assert mode in ('reuse','held') and (mode=='held')==bool(held)
m.mem_write(v,bytes(0x218))
w16(0x202e061c,70);w16(0x202e061e,71);w16(0x202e0596,72)
for a in range(70,80):w16(strings+8*a,9)
for a in [0x38,0x3a,0x78,0x7a]:w16(v+a,73+([0x38,0x3a,0x78,0x7a].index(a)))
for a in [0xa6cef8,0xa6cfd4]:put(a,0)
put(0xa6cf90,0x70016400)
put(0x200e9a98,0x468640);put(0x200e9a90,0x45d5b0)
put(0x200a4834,0x70017100)
if held:w16(0x9a8e68+12*original,word(0x9a8e68+12*original)+1)
put(v+0x154,slot);put(v+0x1c0,1,146 if which&1 else 2047,147 if which&2 else 2047)
floats(v+0x1cc,[.25,.75]);w16(v+0x158,0)
put(ent+0x110,v);w16(ent+0x12e,70);put(ent+0x1d8,when&0xffffffff)
poke(ent,14);poke(ent+1,36)
for a in [0x1a8,0x1bc,0x1c0,0x1b4,0x1b8,0x1c8,0x1c4,0x1a4,0x188,0x10,0x14,0x38]:put(ent+a,880+a)
poke(ent+0x129,1);poke(ent+0x12a,1)
for i in [146,147]:
    e=entaddr(i);m.mem_write(e,bytes(712));w16(e+6,i);put(e+0x98,4);w16(e+4,0x3333);put(e+0x90,0x44444444)
def status():
    return [byte(ent),word(ent+0x12e),int(bool(get(ent+0x110))),get(ent+0x1d8),get(v+0x154),owner(original)[2],get(ent+0x98)]
h=server_id()
assert h==client_id() and mask(h)==3 and tree(h)==t
S=states()
calls=[]
def observe(cpu,ip,n,_):
    p=reg(SP)
    if ip==0x70017100:
        op=get(p+4);idx=(get(p+8)-0x2012fa80)//712 if op!=94 else get(p+8)
        assert op in (66,67,94) and idx in (146,147),(op,idx)
        if op==66:assert not word(entaddr(idx)+4) and not get(entaddr(idx)+0x90)
        calls.append([str(op),idx,status()]);return ret()
    if ip==0x20046200:
        calls.append(['free',(get(p+4)-0x2012fa80)//712,status()])
    if ip==0x45d5b0 and get(p+4)==ent+0x12e:
        calls.append(['class',get(p+8),status()])
    if ip==0x468640:
        assert [get(p+4*i) for i in [1,2,3,4]]==[slot,0,72,0]
        calls.append(['notify',slot,status()])
    if ip==0x467f50:
        assert word(p+4)==original and word(p+8)==72
        calls.append(['dispatch',slot,status()])
    if ip==0x45f8f0:
        assert not get(p+8)
        calls.append(['release',get(p+4),status()])
    if ip==0x4688e0:calls.append(['cancel',slot,status()])
for a in [0x70017100,0x20046200,0x45d5b0,0x468640,0x467f50,0x45f8f0,0x4688e0]:m.hook_add(UC_HOOK_CODE,observe,begin=a,end=a)
before=status()
try:execute('convert',0x20040290,[])
except:
    print('ip',hex(reg(IP)),hex(get(reg(SP))),calls);raise
after=status()
assert after==[15,71,0,0,2047,17,3]
assert all(get(ent+a)==0 for a in [0x1a8,0x1bc,0x1c0,0x1b4,0x1b8,0x1c8,0x1a4,0x188,0x10,0x14,0x38])
assert get(ent+0x1c4)==2 and not byte(ent+1) and not byte(ent+0x129) and not byte(ent+0x12a)
assert all(word(v+a)==0 for a in [0x38,0x3a,0x78,0x7a])
assert [word(strings+8*i) for i in range(70,77)]==[8,10,9,8,8,8,8]
assert server_id()==client_id()==h and mask(h)==3 and tree(h)==t and field()==t and S==states()
assert identity(h)==original and byte(ent+0x12d)==3
helpers=[146+i for i in range(2) if which&(1<<i)]
prefix=[('66',i) for i in helpers]+[(op,i) for i in helpers for op in ('free','67','94','release')]
assert [(op,i) for op,i,s in calls]==prefix+[('class',71),('notify',slot),('dispatch',slot),('release',slot),('cancel',slot)]
assert all(state==[14,70,1,0,144,13,3] for op,i,state in calls[:-5])
assert calls[-5][2]==[15,70,0,0,2047,13,3]
assert all(a[2]==[15,71,0,0,2047,13,3] for a in calls[-4:-1])
assert calls[-1][2]==after
assert [get(entaddr(i)+0x98) for i in [146,147]]==[4+(i in helpers) for i in [146,147]]
def resolve(create):
    m.reg_write(SP,stack);put(stack,end,slot,0);m.reg_write(AX,slot);m.reg_write(CX,0)
    m.emu_start(0x45fd60 if create else 0x45fd00,end,count=50000)
    assert reg(IP)==end
    return reg(AX)&0xffff
assert not resolve(False)
second=resolve(True)
assert second==resolve(False) and owner(second)[1:]==[slot,13]
assert (second!=original)==bool(held)
assert identity(h)==original
n=len(calls)
put(0x200a4834,dispatch)
try:execute('physical release',0x20046200,[67,94])
except:
    print('ip',hex(reg(IP)),hex(get(reg(SP))),calls);raise
assert get(ent+0x98)==generation+1 and not field() and not server_id() and client_id()==h
assert not resolve(False) and owner(second)[2]==17
assert [op for op,i,s in calls[n:]]==['free','class','release','cancel']
publish('drain',[105,90])
assert not client_id() and not server_id() and not mask(h) and not get(owned) and not tree(h)
result=dict(which=which,health=when,held=held,before=before,after=after,old=original,new=second,
    calls=[[op,i] for op,i,s in calls[:n]],late=[[op,i] for op,i,s in calls[n:]],
    release_generation=get(ent+0x98),changed=second!=original,dobj_survived=True,drained=True)
print('RESULT',json.dumps(result,separators=(',',':')))
