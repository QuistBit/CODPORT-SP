"""Follow the original model replacement and child rescans with controlled symbol IDs."""
import sys,json,hashlib
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0439')
ev=Path('docs/optimization/native-game-runtime/evidence')
def source(f):return (ev/f).read_text(encoding="utf-8-sig")
e=source('iteration-0433/original.py').split('\ngeometry()\n')[0]
# Extend the E0409 syscall monitor, retaining its original dispatch.
f=source('iteration-0413/original.py')
e=e.replace("exec(src.split('if separated:')[0])","exec(modified.split('if separated:')[0])")
f=f.replace("exec(src.split('model(0);setdef(16)')","exec(adapted.split('model(0);setdef(16)')")
adapted=source('iteration-0407/original.py').replace('exec(header)',"exec(header.replace('(89,90,92,94,95,105,145,146)','(89,90,92,94,95,105,145,146,131)'))")
args=sys.argv[:3]
begin=source('iteration-0433/link.py').split('body=r"""')[1].split('child=0x2012fa80')[0]
body=r"""
from unicorn.x86_const import UC_X86_REG_ESI as SI
base=0x2012fa80
children=[base+i*712 for i in (121,122,123,124)]
links=[0x70015000+i*128 for i in range(4)]
texts=[0x70015800+i*128 for i in range(4)]
vec=0x70015c00
ids=[203,0,204,203]
for i,(c,x) in enumerate(zip(children,ids)):
    m.mem_write(c,bytes(712))
    put(c+6,121+i)
    m.mem_write(texts[i],(labels[x-201] if x else b'')+b'\0')
    m.mem_write(c+0xe0,struct.pack('<6f',14+i,-8,3,7,9,10))
    put(c+20,1,1,1,0,0,0,1,1,1,1,1,1)
namesById={x:texts[i] for i,x in enumerate(ids) if x}
sequence=[];disposed=[];saved=[]
put(ns['ACTIVE_VM'],ns['VM'])
def watch(cpu,ip,n,_):
    s=reg(SP)
    if ip==0x51b3dd:
        c=get(s+4)
        assert c<128
        return ret(bytes([c]).lower()[0])
    if ip==0x45cdc0:
        label=bytes(m.mem_read(get(s+4),96)).split(b'\0')[0]
        return ret(201+labels.index(label))
    if ip==0x70016000:
        assert get(s+4)==112 and get(s+8)==16
        return ret(links[i])
    if ip==0x70016100:
        assert get(s+4)==texts[i] and get(s+8)==0
        return ret(ids[i])
    if ip==0x70016200:
        x=get(s+4)
        sequence.append('name'+str(x))
        return ret(namesById[x])
    if ip==0x70016300:
        p=get(s+4)
        assert get(s+8)==0 and p-8 in links
        m.mem_write(p,bytes(2))
        return ret()
    if ip==0x70016400:
        k=links.index(get(s+4))
        assert not get(children[k]+0x294) and get(s+8)==112
        disposed.append(k)
        sequence.append('free'+str(k))
        m.mem_write(links[k],b'\xcd'*112)
        return ret()
    if ip==0x200450c0:
        sequence.append('scan'+str(get(s+4)))
        if get(s+4):
            geometry()
            table=arena+0x2200
            assert get(table)&65535==48
            v=list(range(201,249))
            if mode=='move':v[2],v[8]=v[8],v[2];v[3]=500
            if mode=='drop':v[2]=500
            m.mem_write(table+2,struct.pack('<48H',*v))
    elif ip==0x20044d70:
        sequence.append('unlink'+str(children.index(reg(SI))))
    elif ip==0x20045130:raise AssertionError('unexpected pose demand')
    elif ip==dispatch:
        op=get(s+4)
        if op in (94,92,131,66):sequence.append(op)
def run(ip,*argv):
    put(stack,end,*argv)
    m.reg_write(SP,stack)
    try:m.emu_start(ip,end,count=500000)
    except Exception:
        print(hex(reg(IP)),calls,events,sequence);raise
    assert reg(IP)==end
for j,address in enumerate([0x200e9ac8,0x200e9aa8,0x200e9aa0,0x200e9a90,0x200e9acc]):
    put(address,0x70016000+j*256)
for addr in (0x51b3dd,0x45cdc0,0x70016000,0x70016100,0x70016200,0x70016300,0x70016400,0x200450c0,0x20044d70,0x20045130):
    m.hook_add(UC_HOOK_CODE,watch,begin=addr,end=addr)
put(0x200a4834,ns['SYSCALL'])
for i,c in enumerate(children):
    m.mem_write(vec,struct.pack('<6f',1,2,i,0,20,0))
    m.reg_write(AX,ent);m.reg_write(CX,c);m.reg_write(SI,c)
    run(0x20044ce0,texts[i],vec,vec+12)
    l=links[i]
    assert reg(AX)==1 and get(c+0x294)==l and get(l)==ent
    assert get(l+4)==(children[i-1] if i else 0)
    assert get(l+8)&65535==ids[i]
    assert get(l+12)==(ids[i]-201 if ids[i] else 0xffffffff)
    saved.append(bytes(m.mem_read(l+16,48)))
put(0x200a4834,dispatch)
if published:publish('before',[])
prior=server_id()
retired=len(destroyed)
sequence.clear()
requested={'same':3,'move':4,'drop':4,'clear':0}[mode]
expected=[94]+([92,131,131,131] if requested else [])+[66]
try:execute('setmodel',0x20032c70,expected)
except Exception:
    print(hex(reg(IP)),events,sequence);raise
assert len(destroyed)==retired+int(not published)
assert client_id()==(prior if published else 0)
assert bool(server_id())==bool(requested)
assert disposed=={'same':[],'move':[2],'drop':[3,0],'clear':[3,2,0]}[mode]
remain=[]
head=get(ent+0x298)
for k in (3,2,1,0):
    c=children[k]
    if k in disposed:
        assert not get(c+0x294)
        assert m.mem_read(c+0x20,12)==m.mem_read(c+0xe0,12)
        assert m.mem_read(c+0x44,12)==m.mem_read(c+0xec,12)
        for ofs in (0x14,0x2c,0x38,0x50):assert not any(m.mem_read(c+ofs,12))
        continue
    l=links[k]
    assert head==c and get(c+0x294)==l and get(l)==ent
    assert get(l+8)&65535==ids[k] and m.mem_read(l+16,48)==saved[k]
    index=get(l+12)
    assert index==(0xffffffff if not ids[k] else 8 if mode=='move' else ids[k]-201)
    remain.append([k,-1 if index==0xffffffff else index])
    head=get(l+4)
assert not head
publish('after',[])
assert len(destroyed)==retired+1 and client_id()==server_id()
result.append(dict(mode=mode,prior_client=published,syscalls=expected,scan=list(sequence),
    removed=disposed,remaining=remain,old_disposed='transfer' if published else 'setmodel'))
print(result[-1])
"""
result=[]
try:
    for mode in ('same','move','drop','clear'):
        for published in (False,True):
            sys.argv=args+['joined']
            scope=dict(modified=f,adapted=adapted,mode=mode,published=published,result=result)
            exec(e+begin+body,scope)
finally:sys.argv=args
report={'game':hashlib.sha256(Path(args[1]).read_bytes()).hexdigest(),
    'engine':hashlib.sha256(Path(args[2]).read_bytes()).hexdigest(),'observations':result}
(w/'original.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
