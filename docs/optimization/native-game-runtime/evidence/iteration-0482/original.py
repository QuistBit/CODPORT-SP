"""E0484. Original x86 components over synthetic state. Output contains measurements only."""
import struct,hashlib,sys,json
from pathlib import Path
import unicorn as uc
from unicorn.x86_const import (UC_X86_REG_EAX as AX, UC_X86_REG_EIP as IP, UC_X86_REG_ESP as SP,
    UC_X86_REG_ECX as CX, UC_X86_REG_FPCW as CW)
assert __debug__ and uc.__version__=='2.1.4'
w=Path('build/native-game-runtime/iteration-0482')
ev=Path('docs/optimization/native-game-runtime/evidence')
def digest(data):return hashlib.sha256(data).hexdigest()
raw=Path(sys.argv[1]).read_bytes()
engine=Path(sys.argv[2]).read_bytes()
assert digest(raw)=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert digest(engine)=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
def val(b,i):return struct.unpack_from('<I',b,i)[0]
pe=val(raw,60)
base=val(raw,pe+52)
game=bytearray(val(raw,pe+80))
for k in range(struct.unpack_from('<H',raw,pe+6)[0]):
    _,_,rva,n,off=struct.unpack_from('<8sIIII',raw,pe+24+struct.unpack_from('<H',raw,pe+20)[0]+40*k)
    game[rva:rva+n]=raw[off:off+n]
assert base==0x20000000
def words(*v):return struct.pack('<%dI'%len(v),*v)
source={};port={}
for line in (w/'plain.txt').read_text(encoding="utf-8").splitlines():
    tag,*values=line.split()
    if tag=='path':
        node,parent,children,flags=map(int,values)
        assert not flags&4
        source[node]=(parent,children,flags)
    if tag=='sample':
        step,node,*data=map(int,values)
        port[step,node]=data
order=[0]
for parent in order:
    order.extend(sorted(i for i,v in source.items() if i and v[0]==parent))
assert len(order)==len(source) and {273,282,284}<=set(order)
targets=[273,273,282,284,273]
def flat(x):
    return [int(i) if j in (2,3) else struct.unpack('<I',struct.pack('<f',i))[0] for j,i in enumerate(x)]
def run(count,leaf=None):
    m=uc.Uc(uc.UC_ARCH_X86,uc.UC_MODE_32)
    for start,buf in [(base,bytes(game)),(0x400000,engine)]:
        m.mem_map(start,(len(buf)+4095)&~4095)
        m.mem_write(start,buf)
    m.mem_map(0x30000000,0x400000)
    sp=0x303f0000
    done=0x303ffff0
    def get(p):return val(m.mem_read(p,4),0)
    def half(p):return get(p)&65535
    def put(p,*v):m.mem_write(p,words(*v))
    def h(p,v):m.mem_write(p,struct.pack('<H',v))
    def arg(k):return get(m.reg_read(SP)+4*k)
    def ret(result=0):
        m.reg_write(AX,result)
        m.reg_write(IP,arg(0))
        m.reg_write(SP,m.reg_read(SP)+4)
    def intercept(pc,f):
        m.hook_add(uc.UC_HOOK_CODE,lambda m,a,size,u:f(),begin=pc,end=pc)
    def execute(pc,*args,ax=0,until=done):
        put(sp,done,*args)
        m.reg_write(SP,sp)
        m.reg_write(AX,ax)
        m.reg_write(CW,0x27f)
        try:m.emu_start(pc,until,count=3000000)
        except Exception:
            print('stop',hex(m.reg_read(IP)),label)
            raise
        assert m.reg_read(IP)==until,(label,hex(m.reg_read(IP)))
        if until==done:assert m.reg_read(SP)==sp+4
        return m.reg_read(AX)
    bank,body,extra=0x202dfcf0,0x202dfd70,0x202e0570
    pool,actor=0x2012fa80,0x20298ee0
    defs=0x30001000
    model=0x3000c000
    put(defs+4,count)
    if leaf is not None:
        assert count==len(order)
        for i,k in enumerate(order):
            nodes=[order.index(j) for j in order if j and source[j][0]==k]
            assert bool(nodes)==bool(source[k][1]) and not source[k][2]
            put(defs+8+i*8,len(nodes)+(order.index(source[k][0])<<16),nodes[0]<<16 if nodes else defs+0x8000)
    put(defs+0x8004,defs+0x8100)
    put(defs+0x810c,defs+0x8200)
    put(defs+0x8200,1)
    for off,to in [(4,16),(16,32),(36,48),(48,64),(64,80)]:put(model+off,model+to)
    put(model+80,7)
    put(0x200bdc78+4,model)
    put(0x886f08,0)
    for p,n in [(0x886f10,4096),(0x89fc88,4096),(0x887f10,256),(0x888020,88*8),(0xa6d010,68*32)]:m.mem_write(p,bytes(n))
    put(0xa6d000,0)
    put(0xa8f648,1)
    put(0xa8f658,0)
    for i in range(31):h(0xa6d01a+i*68,i+1)
    seq=[];trees=[];services=[];refs=[];alloc=[]
    label='cold'
    def mark(k):seq.append(k)
    for pos,k in [(0x2001dff0,'bank'),(0x2001e2b6,'clear_entities'),(0x2001e30f,'actor_base'),
                  (0x2004cc10,'actor_init'),(0x2001e386,'register_entities')]:
        intercept(pos,lambda k=k:mark(k))
    # External setup, unrelated initializers and model follow-up. Stop before placement.
    for p in (0x2004a900,0x20074cf8,0x2001ded0,0x2004ad70,0x2000ab30,0x2003e290,
              0x2002fe20,0x2002f940,0x2002fa30,0x2002ffc0,0x2002ef90,0x200182f0,
              0x2003e5a0,0x200450c0):intercept(p,ret)
    def retained():
        assert label=='retained'
        ret(1)
    intercept(0x2002d7f0,retained)
    def lookup():
        assert bytes(m.mem_read(arg(1),14))==b'generic_human\0'
        mark('definition')
        ret(defs)
    def getter():
        assert arg(1)==0 and arg(2)==tree
        refs.append(label)
        ret(active)
    def reg():
        put(0x202dfa2c,1)
        ret()
    def heap():
        n=m.reg_read(AX)
        assert m.reg_read(CX)==32 and n==10+8*count and arg(0)==0x4313bc
        ptr=0x30100000+len(trees)*((n+63)&~31)
        trees.append(ptr)
        m.mem_write(ptr,b'\xa5'*(n+8))
        ret(ptr)
    intercept(0x42ade0,heap)
    intercept(0x47d2d0,lambda:alloc.append([label,arg(2)]))
    def bridge():
        op=arg(1)
        if op==15:
            assert arg(2)==384
            ret(0x3000e000);return
        if op in (43,4,8,42):
            if op==42:assert arg(2)==pool and arg(4)==712
            ret();return
        nargs={88:1,94:2,92:5,109:7}[op]
        args=[arg(i) for i in range(1,nargs+2)]
        if op==88:assert args[1]==defs and label=='cold'
        if op==94:assert args[1:]==[slot,0]
        if op==92:assert args[2:5]==[1,tree,slot] and get(args[1])==model
        if op==109:assert args[1:]==[tree,active,0x3f800000,0x3e4ccccd,0x3f800000,0,int(label.endswith('restart'))],args
        services.append(op)
        # Translate cdecl arguments to the real ENGINE service vector.
        put(0x3000f000,*args)
        put(m.reg_read(SP)+4,0x3000f000)
        m.reg_write(IP,0x44a2f0)
    for k,(cell,func) in enumerate([(0x200a4834,bridge),(0x200e99b4,ret),(0x200e99bc,ret),
        (0x200e9a7c,reg),(0x200e99c4,ret),(0x200e9a78,lookup),(0x200e99c0,ret),
        (0x200e9a04,ret),(0x200e9974,lambda:ret(1)),(0x200e9940,getter)]):
        p=0x30000010+k*16
        put(cell,p)
        intercept(p,func)
    for i,name in enumerate((b'setanim\0',b'setanimrestart\0')):
        ptr=0x2008aa38+i*8
        assert bytes(m.mem_read(get(ptr),len(name)))==name and get(ptr+4)==0x20037580+i*16
    def headers():
        return [get(bank+i*4) for i in range(32)]+[get(extra)]+[get(body+i*32) for i in range(64)]
    execute(0x2001e110,17000,0,0,0,until=0x2001e40d)
    assert seq==['definition','bank','clear_entities','actor_base','actor_init','register_entities'],seq
    assert len(set(trees))==97 and trees==headers() and services==[88]*97
    assert get(0x202db23c)==actor and get(0x202dfa28)==defs
    assert all(get(actor+0x122c*i+0x11ac)==0xffffffff for i in range(32))
    assert all(get(body+i*32+4)==0xffffffff for i in range(64))
    for p in trees:assert bytes(m.mem_read(p,10+8*count+8))==words(defs)+bytes(6+8*count)+b'\xa5'*8
    rec=dict(count=count,leaf=leaf,requested_each=10+8*count,total_requested=97*(10+8*count),cold=seq[:],
        actor_headers=32,body_headers=64,extra_headers=1,live_rows=get(0xa6d000),actors=[])
    assert rec['live_rows']==0
    seq.clear();label='retained'
    execute(0x2001e110,17000,1,1,0,until=0x2001e40d)
    assert trees==headers() and len(trees)==97 and services==[88]*97
    assert seq==rec['cold'][2:]
    rec.update(retained=seq[:],retained_allocations=0)
    if leaf is None:return rec
    for index,slot in ((0,144),(31,17)):
        tree=trees[index]
        ent=pool+712*slot
        m.mem_write(ent,b'\x0b')
        h(ent+6,slot)
        put(ent+0x108,actor+0x122c*index)
        m.mem_write(ent+0x12d,b'\1')
        put(ent+0x2c0,trees[32])
        assert execute(0x20044860,ax=ent)==tree
        assert execute(0x2004cdc0,ax=actor+0x122c*index)==tree
        pre=get(0xa6d000)
        steps=[]
        def sample():
            ids=[half(tree+8+i*2) for i in [0,leaf]]
            row=0xa6d010+68*ids[1]
            return dict(point=label,live=get(0xa6d000)-pre,rows=ids,
                server=list(struct.unpack('<ffHHffff',m.mem_read(row+40,28))),
                client=list(struct.unpack('<ffHHffff',m.mem_read(row+12,28))),
                dobj=half(0x886f10+slot*2),region=get(tree+4))
        def match(step):
            wanted={n for (s,n) in port if s==step}
            observed={}
            for n in order:
                row=half(tree+8+2*order.index(n))
                if not row:continue
                addr=0xa6d010+68*row
                state=flat(struct.unpack('<ffHHffff',m.mem_read(addr+40,28)))
                assert state==port[step,n],(step,n,state,port[step,n])
                observed[n]=row
            assert set(observed)==wanted
            snapshot=steps[-1]
            snapshot.update(checked=len(observed),live=get(0xa6d000)-pre)
            assert snapshot['live']==len(wanted)
        label='placed'
        steps.append(sample())
        def bind():
            execute(0x200448f0,ax=ent)
            ix=half(0x886f10+slot*2)
            obj=0x888020+ix*88
            assert ix and get(obj)==tree and get(obj+12)==tree+8+2*count
            assert get(tree+4)==1 and bytes(m.mem_read(obj+22,2))==bytes([1,7])
            assert get(ent+0x2c0)==trees[32]
            steps.append(sample())
        if not index:
            label='bind'
            bind()
        active=leaf
        label='first'
        execute(0x20037580,slot)
        steps.append(sample())
        match(0)
        if index:
            label='bind'
            bind()
        target=half(tree+8+2*leaf)
        root=half(tree+8)
        row=0xa6d010+68*target
        prior=0xa6d010+68*root
        assert root and target and root!=target
        # A supplied phase/cycle, not a simulated frame or a measured clip.
        m.mem_write(row+40,struct.pack('<ffHHffff',.25,.125,4,3,0.,1.,1.,1.))
        m.mem_write(row+12,struct.pack('<ffHHffff',.75,.625,8,7,0.,1.,1.,1.))
        for step,label in enumerate(('repeat','correction_A','correction_B','restart'),1):
            active=order.index(targets[step])
            execute(0x20037590 if step==4 else 0x20037580,slot)
            steps.append(sample())
            match(step)
            assert steps[-1]['rows']==[root,target]
            assert steps[-1]['client']==[.75,.625,8,7,0.,1.,1.,1.]
            assert steps[-1]['server'][:4]==([0.,0.,0,0] if step==4 else [.25,.125,4,3])
        assert trees==headers() and get(0xa6d000)==pre+len(order)
        rec['actors'].append(dict(actor=index,entity=slot,steps=steps))
    rec.update(services=services[97:],getters=refs,allocations=alloc)
    assert services[97:]==[94,92]+[109]*6+[94,92]+[109]*4
    assert len(alloc)==2*count and all(x[0] in ('first','correction_A','correction_B') for x in alloc)
    return rec
result=dict(game=digest(raw),fixed_engine=digest(engine),unicorn=uc.__version__,
    controlled_widths=[run(n) for n in (4,50,2078)],source_order=order,comparison=run(len(order),order.index(273)))
(w/'REFERENCE.json').write_bytes((json.dumps(result,indent=1)+'\n').encode())
print('PASS',order,result['comparison']['allocations'])
