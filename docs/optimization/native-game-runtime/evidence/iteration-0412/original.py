"""Follow the user's supplied GAME through the normal Entity constructor and ENGINE on controlled clips."""
from pathlib import Path
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0411/original.py').read_text(encoding="utf-8")
exec(src.split('\nsetdef(16)')[0].replace('\nexec(header)',"""
header=header.replace('89,90,92,94,95,105,145,146','89,90,92,94,95,99,105,109,111,115,145,146')
header=header.replace('        if op==92:', '        if op in (99,109,111,115):command(op,p)\\\\n        if op==92:')
exec(header)"""))
from unicorn.x86_const import UC_X86_REG_FPCW
work=Path('build/native-game-runtime/iteration-0412')
rec,poolbase,strings=0x70001000,0xa6d010,0x70005000
def floats(a,v):m.mem_write(a,struct.pack('<%df'%len(v),*v))
def node(i):return word(t+8+2*i)
def addr(i):return poolbase+68*node(i)
def state(i):
    if not node(i):return None
    a=addr(i)
    return [word(a+4),word(a+2),*struct.unpack('<2fHH4f',m.mem_read(a+40,28))]
def states():return [state(i) for i in range(5)]
def record():
    return bytes(m.mem_read(rec,104)).hex()
def command(op,p):
    a=lambda k:get(p+4+4*k)
    if op==115:
        assert (a(1),a(2))==(20,index)
        return
    assert a(1)==t
    if op==99:
        assert [a(2),a(3)]==[root,0x3e4ccccd]
    else:
        assert a(2)==index
        if op==109:
            assert [a(j) for j in (3,4,5)]==[0x3f800000,0x3e4ccccd,0x3f800000]
            assert [a(6),a(7)]==([note,int(index!=3)] if note else [0,0])

def bridge(cpu,ip,n,_):
    off=ip-0x70015000
    a=lambda k:get(reg(SP)+4+4*k)
    if off==0x74:return ret(argc)
    if off==0x50:
        assert a(0) in (0,4)
        return ret(50 if a(0) else note)
    if off==0x60:
        assert a(0) in (1,2)
        floats(a(1),origin if a(0)==1 else angles)
        return ret()
    if off==0x40:
        assert a(0) in (3,5) and a(1)==t
        return ret((20<<16)+(index if a(0)==3 else root))
    if off==0x1c0:return ret(20)
    if off==0x1c8:
        assert (a(0),a(1))==(104,17) and not get(ent+0x29c)
        events.append("allocate")
        m.mem_write(rec,b'\x5a'*104)
        return ret(rec)
    if off==0x1cc:
        assert a(0)==rec==get(ent+0x29c) and a(1)==104
        events.append("free")
        return ret()
    if off in (0xf8,0xec):events.append("error");m.emu_stop();return
    raise AssertionError(hex(ip))
for off in (0x74,0x50,0x60,0x40,0x1c0,0x1c8,0x1cc,0xf8,0xec):
    ip=0x70015000+off
    put(0x200e9900+off,ip)
    m.hook_add(UC_HOOK_CODE,bridge,begin=ip,end=ip)
setdef(5)
put(definition+8,2,1<<16,2,3<<16)
for k in (2,3,4):
    a=0x70003000+k*128
    put(definition+8+k*8,(k>2)<<16,a)
    put(a+4,a+32)
    put(a+32,8+((k==3)<<16)+((k!=2)<<24))
    put(a+32+24,a+64)
    put(a+32+20,a+76)
    put(a+76,63,0x3e800000,64,0x3f400000,65,0x3f800000)
    put(a+100,0)
    put(a+64,a+104,0)
    floats(a+104,[k,0,-1.,2.])
put(0xa8f648,1)
put(0x8d84c8+4*(128+20),definition)
put(0x8d8bf8,strings)
for k in range(8):put(poolbase+k*68+8,max(0,k-1)+((k+1)<<16))
put(0xa6d000,0)
put(ent+0x134,0x20000)
put(0x202e05fa,50);put(0x202e0598,51)
generation=3
put(ent+0x98,generation)
model(3)
execute('attach',bind,[145,89,94,92])
t=field()
publish('transfer',[])
origin,angles=[1.,2.,3.],[0.,0.,0.]
current=[21.,4.,-7.,0.,45.,0.]
floats(ent+0xe0,current)
index,root,note,argc=4,0,42,4
m.reg_write(UC_X86_REG_FPCW,0x27f)


def run(label,leaf,token,branch=0,seed=False):
    global index,note,root,argc,angles
    index,note,root=leaf,token,branch
    argc=6 if branch else 4
    angles=[0.,90.,0.] if branch else [0.,0.,0.]
    if seed:
        assert node(leaf)
        floats(addr(leaf)+40,[.625,.5])
        put(addr(leaf)+48,7+(6<<16))
    steps=([95] if not branch else [])+([] if get(ent+0x29c) else ['allocate'])+[99,115,109,111] if note else [109,'free']
    try:execute(label,0x20037050 if note else 0x20036f60,steps)
    except:
        print(hex(reg(IP)),hex(reg(SP)),events,states())
        raise
    assert reg(SP)==stack+4 and get(0xa6d000)==sum(bool(node(i)) for i in range(5))
    assert all(word(strings+8*i)==sum(s is not None and s[0]==i for s in states()) for i in range(42,49))
    assert state(index)[0]==note and state(index)[2:6]==([.625,.5,7,6] if seed and (leaf==3 or not token) else [0]*4)
    assert m.mem_read(rec+88,16)==b'\x5a'*16
    rows[-1].update(leaf=leaf,token=token,root=branch,seed=seed,record=record() if note else None,nodes=states())
    assert get(ent+0x29c)==(rec if note else 0)
run("first",4,42)
run("same",4,43,seed=True)
run("loop",3,44)
run("repeat",3,45,seed=True)
run("outside",2,46)
run("narrow",4,47,1)
run("stop",4,0,seed=True)
execute("idle stop",0x20036f60,[])
run("delete live",3,48,seed=True)
execute("free",0x20046200,["free",67,94,"entity-release"])
assert not get(ent+0x29c) and get(ent+0x98)==generation+1 and not server_id()
assert get(owned)==1 and tree(client_id())==t and state(3)[0]==48 and word(strings+8*48)==1
rows[-1].update(client_token=state(3)[0],client_ref=word(strings+8*48))
publish("drain",[105,90])
assert not any(word(strings+8*i) for i in range(42,49)) and not get(0xa6d000)
assert not get(owned) and not client_id() and reclaimed==list(allocations)
result=dict(game=hashlib.sha256(raw).hexdigest(),engine=ref['ENGINE_SHA256'],rows=rows,
            controlled="Normal Entity, VM arguments, allocation, definition, notes, samples as constant tracks or absent delta, phase seeds, E0413 DObj and release fixture.")
(work/'ORIGINAL.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print('PASS',len(rows),'rows including attach, transfer, 7 starts, stop twice, delete and drain')
