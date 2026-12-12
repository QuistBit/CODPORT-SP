"""Isolated observation of the original GSC grammar. No process access or file edits."""
import hashlib,struct,sys,json
from pathlib import Path
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX as AX,UC_X86_REG_ESP as SP,UC_X86_REG_EIP as PC,UC_X86_REG_FPCW
image=Path(sys.argv[1]).read_bytes()
raw=Path(sys.argv[2]).read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(image)=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
assert sha(raw)=='bfbda770825e513c19be2d0cd5200bf70a9421e2ec70bd9c0fe40b593e78bb56'
heap,source,stack,end=0x30000000,0x31000000,0x31300000,0x31400000
def rd(p,n):return bytes(m.mem_read(p,n))
def get(p):return int.from_bytes(rd(p,4),'little')
def put(p,*v):m.mem_write(p,struct.pack('<%dI'%len(v),*v))
def vec(p,n):return [get(p+4*j) for j in range(n)]
def arg(i):return get(m.reg_read(SP)+4*i)
def ret(x=0):
    m.reg_write(AX,x)
    pc=arg(0)
    m.reg_write(SP,m.reg_read(SP)+4)
    m.reg_write(PC,pc)
def hook(a,f):
    m.hook_add(UC_HOOK_CODE,lambda u,p,n,d:f(p),begin=a,end=a)
def number(_):
    token=rd(arg(1),32).split(b'\0')[0]
    if rd(arg(2),2)==b'%d':put(arg(3),int(token)&0xffffffff)
    else:m.mem_write(arg(3),struct.pack('<f',float(token)))
    ret(1)
def error(p):raise RuntimeError(hex(p),hex(arg(0)),arg(1),get(0xa6cff0))
def run(a,*args):
    m.reg_write(SP,stack)
    put(stack,end,*args)
    try:
        m.emu_start(a,end,count=16000000)
        assert m.reg_read(PC)==end
    except Exception:
        print(hex(m.reg_read(PC)),hex(arg(0)),get(0xa6cff0))
        raise
    return m.reg_read(AX)
def parse(data,developer):
    global m
    m=Uc(UC_ARCH_X86,UC_MODE_32)
    m.mem_map(0x400000,len(image))
    m.mem_write(0x400000,image)
    m.mem_map(heap,0x1500000)
    m.mem_write(source,data+b'\0\0')
    m.reg_write(UC_X86_REG_FPCW,0x37f)
    put(0x13f9e38,heap)
    put(0x885e64,source-heap)
    for p in (0x885e78,0x885e8c,0x885e90,0x13f9d60,0x13f9d5c,0x8d88d8,0x8d88d4,0xa6cfec,0x13f9d38):put(p,0)
    put(0x8d8ab4,developer)
    hook(0x51b706,number)
    hook(0x51b3dd,lambda _:ret(bytes([arg(1)&255]).lower()[0]))
    hook(0x51c128,lambda _:ret(arg(3)))
    for a in (0x45c460,0x42e660,0x51d45a):hook(a,error)
    run(0x46d730,source,source+0x100000)
    root=get(source+0x100000)
    assert heap<=root<source
    return root

from unicorn.x86_const import UC_X86_REG_ESI as SI,UC_X86_REG_EBP as BP
def walk(node):
    while node:
        yield node,get(node)
        node=get(node+4)
def name(t):
    return rd(get(0x8d8bf8)+8*(t&65535)+4,96).split(b'\0')[0].decode('ascii')
def body(root,which):
    for _,h in walk(get(get(root+4))):
        fn=get(h)
        if fn and get(fn)==66 and name(get(fn+4))==which:return list(walk(get(get(get(fn+12))+4)))
    raise AssertionError(which)
def lookup(owner,t):
    m.reg_write(AX,owner)
    idx=run(0x45def0,t)&65535
    slot=get(0x968e68+4*idx)&65535
    p=0x9a8e68+12*slot
    assert slot and (get(p+4)&31)==7
    return get(p)&65535
def mod():
    token=(image.index(b'animscripts\\setposemovement\0')+0x400000-get(0x8d8bf8)-4)//8
    assert name(token)==r'animscripts\setposemovement'
    return lookup(get(0x8d8abc)&65535,token)
game=Path(sys.argv[3]).read_bytes()
assert sha(game)=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
def game_symbols():
    pe=struct.unpack_from('<I',game,60)[0]
    n,sz=struct.unpack_from('<H12xH',game,pe+6)
    assert struct.unpack_from('<I',game,pe+24+28)[0]==0x20000000
    m.mem_map(0x20000000,0x500000)
    for j in range(n):
        rva,size,off=struct.unpack_from('<III',game,pe+24+sz+40*j+12)
        if size:m.mem_write(0x20000000+rva,game[off:off+size])
def full(root):
    game_symbols()
    hook(0x51b1cd,lambda _:ret(int(bytes([arg(1)]).isalnum())))

    run(0x45ddc0)
    for k in range(1,7):
        a=run(0x45e8b0)
        assert a==0x9a8e68+12*k
        put(a,0,0x6e)

    idx=run(0x45dfa0,4,0x9101)&65535
    slot=get(0x968e68+4*idx)&65535
    assert (get(0x9a8e68+12*slot+4)&31)==0
    m.reg_write(AX,slot)
    table=run(0x45f700)&65535
    put(0x8d8ab8,source+0x150000)
    put(0x13f9d78,heap)
    put(0x885e74,0)
    hook(0x4556d0,lambda _:ret(1))
    refs={}
    def ref(_):
        k=name(arg(1))
        refs[m.reg_read(SI)-heap]=k
        ret()
    hook(0x4547f0,ref)
    names={}
    hook(0x459ee0,lambda _:names.update({name(get(arg(1)+4)):get(0x13f9d60)}))
    edges={}
    hook(0x459730,lambda _:edges.update({arg(1):get(0x13f9d60)}))
    m.reg_write(AX,table)
    m.reg_write(SP,stack)
    put(stack,end,root)
    try:m.emu_start(0x45a260,0x45a30e,count=10000000)
    except Exception:print(hex(m.reg_read(PC)),hex(arg(0)));raise
    assert m.reg_read(PC)==0x45a30e
    return rd(heap,get(0x13f9d60)),names,edges,refs


def snapshot(root):
    owner=mod()
    fns={}
    for _,h in walk(get(get(root+4))):
        fn=get(h)
        if fn and get(fn)==66:
            token=get(fn+4)&65535
            m.reg_write(AX,owner)
            idx=run(0x45def0,token)&65535
            slot=get(0x968e68+4*idx)&65535
            p=0x9a8e68+12*slot
            assert slot and (get(p+4)&31)==6
            fns[name(token)]=get(p)-get(0x13f9d78)
    return fns

control=b"""route(){
 if (flag)
  takea();
 else
  /# x=1; #/
  takeb();
}
takea(){}
takeb(){}
"""
braced=control.replace(b'else',b'else {').replace(b'takeb();',b'takeb(); }')

def vm(start,stop,flag,local,real=False):
    thread=run(0x45e8b0)
    tid=(thread-0x9a8e68)//12
    put(thread,0x10001,0x6c)
    idx=run(0x45dfa0,tid,local)&65535
    v=0x9a8e68+12*(get(0x968e68+4*idx)&65535)
    put(v,0x100e5 if real else flag,get(v+4)|(11 if real else 5))
    put(0xa6cfc8,1)
    put(0xa6cf98,2)
    fp=stack-0x3000
    sp=source+0x200000
    put(fp+8,sp,heap+start,tid,0,sp)
    put(sp,0,6)
    if real:
        sp+=8
        put(sp,max(0,flag),5 if flag>=0 else 0)
        put(fp+8,sp)
    m.reg_write(BP,fp)
    m.reg_write(SP,fp-0x500)
    m.reg_write(SI,sp)
    trace=[]
    def step(_):
        pos=get(fp+12)-heap
        trace.append(pos)
        if pos==stop:m.emu_stop()
    handle=m.hook_add(UC_HOOK_CODE,lambda *_:step(None),begin=0x463887,end=0x463887)
    try:m.emu_start(0x463887,end,count=50000)
    finally:m.hook_del(handle)
    assert trace[-1]==stop
    top=get(fp+8)
    if real:
        assert get(0xa6cfc8)==2 and get(top-36)==6 and get(top+4)==11
        return dict(offsets=trace,return_pc=get(top-40)-heap,first_argument=get(top),argc=5)
    assert get(0xa6cfc8)==1 and top==sp and get(fp+16)==tid
    return trace

def retail():
    root=parse(raw,0)
    assert get(0xa6cff0)==len(raw)
    saved=snapshot(root)
    seq=body(root,'crouchruntoprone')
    a,b=seq[-2][1],seq[-1][1]
    yes,dev=get(a+8),get(a+12)
    assert [get(t) for t in (a,yes,dev,b)]==[33,21,41,21]
    def line(pos):return 1+raw[:pos].count(b'\n')
    lines=[line(p) for p in (get(a+16),get(get(yes+4)+12),get(dev+8),get(get(b+4)+12))]
    assert lines==[1087,1088,1090,1091]
    code,n,e,refs=full(root)
    assert len(n)==len(saved)==38 and {saved[k]-n[k] for k in n}=={16640}
    start=e[a]
    target=n['playtransitionanimation']
    assert [start,e[yes],e[dev],e[b]]==[6712,6727,6762,6763]
    assert code[start+4]==0x23 and get(heap+start+6)==0x20067ae0
    assert code[start+10]==0x36 and code[start+45]==0x3a and code[start+50]==0x57
    assert start+15+get(heap+start+11)==e[dev] and start+46+get(heap+start+46)==e[b]
    assert refs[start+69]=='crouch2prone_gunsupport'
    assert code[start+32]==0x11 and code[start+68]==0x0e
    for offset in (35,73):
        assert code[start+offset]==0x26 and vec(heap+start+offset+1,2)==[heap+target,5]
    local=int.from_bytes(code[start+33:start+35],'little')
    yes_path=vm(start+10,target,1,local,True)
    no_path=vm(start+10,target,0,local,True)
    continuation=vm(yes_path['return_pc'],target,-1,local,True)
    assert yes_path['return_pc']==start+44 and yes_path['first_argument']==0x100e5
    assert no_path['return_pc']==continuation['return_pc']==start+82
    assert no_path['first_argument']==continuation['first_argument']==0xffffffff
    assert no_path['offsets'][1:]==[e[dev]]+continuation['offsets'][2:]
    return dict(lines=lines,kinds=[33,21,41,21],functions=len(saved),common_base_delta=16640,
        generated_bytes=len(code),generated_sha256=sha(code),layout_agreement='all function starts relative to first',
        movement_method='20067ae0',if_false_destination=e[dev],skip_else_destination=e[b],
        target=target,true_until_entry=yes_path,false_until_entry=no_path,
        separate_after_normal_return=continuation,bindings='synthetic local animation token and unresolved external animation')
def cases():
    for src in (control,braced):
        root=parse(src,0)
        code,n,edges,refs=full(root)
        assert sorted(n.values())==[1,39,41] and code[2]==0x11
        local=int.from_bytes(code[3:5],'little')
        for flag in (1,0):
            steps=vm(2,38,flag,local)
            order=''.join('A' if v==n['takea'] else 'B' for v in steps if v in (39,41))
            assert order==('B' if not flag else 'A' if src==braced else 'AB')
            yield dict(braces=src==braced,condition=flag,calls=order,offsets=steps)
print(json.dumps(dict(engine=sha(image),game=sha(game),module=sha(raw),developer_script=0,retail=retail(),controls=list(cases())),indent=2))
