from pathlib import Path
import sys,hashlib,json,struct
from unicorn.x86_const import UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('table=vec(')[0])
w=Path('build/native-game-runtime/iteration-0516')
base=0x200ea5d0
mapped=0x201245d0
naddr=0x200ea5c8
def go(pc,*args):
 m.reg_write(SP,stack);put(stack,end,*args)
 try:m.emu_start(pc,end,count=5000)
 except Exception:
    print('stop',hex(m.reg_read(PC)),hex(arg(0)));raise
 assert m.reg_read(PC)==end,hex(m.reg_read(PC))
def w16(a,t):m.mem_write(a,struct.pack('<H',t&65535))
def u16(a):return struct.unpack('<H',rd(a,2))[0]
def sig(d):return {'bytes':len(d),'sha256':sha(d)}
def save(name,v):(w/name).write_bytes((json.dumps(v,indent=2)+'\n').encode())
from unicorn.x86_const import UC_X86_REG_FPTAG,UC_X86_REG_MXCSR
image=Path(sys.argv[2]).read_bytes()
api=Path(sys.argv[2]).with_name('script-api.bin').read_bytes()
fixed=json.loads((ev/'iteration-0079/original-getfloat-contract.json').read_bytes())
assert sha(image)==fixed['decoder_PE']['sha256']
assert sha(api)==fixed['actual_API']['table_sha256'] and len(api)==408
m.mem_map(0x400000,len(image));m.mem_write(0x400000,image)
m.mem_write(0x200e9938,api)
methods={}
for i,name in enumerate(('allowedstances','isstanceallowed')):
    label,pc=vec(0x20089610+8*i,2)
    assert rd(label,24).split(b'\0')[0].decode('ascii')==name
    methods[name]=pc
assert tuple(methods.values())==(0x200682b0,0x200683a0)
actor=heap+0x200000
ent=0x2012fa80+144*712
sentient=actor+0x2000
path=actor+0x374
var=actor+0x5000
pool=actor+0x8000
def raw(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def stop(reason):
    errors.append(reason);m.reg_write(PC,end);m.emu_stop()
def trace(uc,pc,size,u):
    if pc in (0x469eb0,0x46a550,0x46a580,0x20063080,0x20072230):
        calls.append(['%X'%pc,get(actor+0x234)])
    if pc==0x2004ad70:ret(heap+0x400)
    if pc==0x46a960:stop('method')
    if pc==0x46aa40:stop('argument')
    if pc==0x46aa90:stop('receiver')
    if pc==0x462ec0:stop('value')
def write(uc,ty,address,size,value,u):
    if address==actor+0x234:
        assert size==4
        stores.append([len(calls),value])
m.hook_add(UC_HOOK_CODE,trace)
m.hook_add(UC_HOOK_MEM_WRITE,write,begin=actor+0x234,end=actor+0x237)
put(0x8d8bf8,pool)
for at,label,key in zip((0x202e0632,0x202e0590,0x202e0606,0,0),('stand','crouch','prone','STAND','unknown'),(1,2,4,8,16)):
    if at:w16(at,16+3*key)
    w16(pool+8*(16+3*key),40);m.mem_write(pool+8*(16+3*key)+4,label.encode()+b'\0')
def original(write,args,mask=5,node=None,route=None,valid=True):
    global errors,calls,stores
    errors=[];calls=[];stores=[]
    for key in (1,2,4,8,16):w16(pool+8*(16+3*key),40)
    m.mem_write(actor,bytes(0x1300))
    put(actor,ent,sentient);put(ent+0x108,actor if valid else 0)
    put(ent+0xe0,0,0,0)
    put(actor+0x234,mask)
    put(sentient+0x40,base if node else 0)
    if node:
        flags,x,y,z=node;w16(base+0x2a,flags);put(base+0x38,raw(x),raw(y),raw(z))
    if route:
        cursor,match,ids=route
        w16(path+0x380,len(ids));w16(path+0x386,cursor)
        for i,k in enumerate(ids):
            put(path+i*28,raw(i+1),raw(1),raw(3))
            put(path+i*28+24,k&0xffffffff)
            if k>=0:w16(base+116*k+0x2a,4<<((k-1)%3))
        put(path+0x3c8,raw(len(ids) if match else -1),raw(1),raw(3))
    put(0xa6cf90,var);put(0xa6cef8,len(args));put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0)
    put(0xa68e68,var+0x400);put(var+8,0,0)
    for i,k in enumerate(args):
        if k==0:put(var-8*i,0,0)
        else:put(var-8*i,16+3*k,1)
    m.reg_write(UC_X86_REG_FPCW,0x27f);m.reg_write(UC_X86_REG_FPTAG,0xffff);m.reg_write(UC_X86_REG_MXCSR,0x1f80)
    name=list(methods)[0 if write else 1]
    go(methods[name],144)
    result=None
    if not write and not errors:
        top=get(0xa6cf90)
        assert get(top+4)==5 and get(top) in (0,1)
        result=get(top)
    return dict(setter=write,args=args,mask=mask,node=node,route=route,actor=valid,after=get(actor+0x234),calls=calls,stores=stores,errors=errors,result=result)
from itertools import product
rows=[]
def check(*a,**kw):
    d=original(*a,**kw)
    rows.append(d)
    return d
for length in (1,2,3):
    for seq in product((1,2,4),repeat=length):
        t=check(True,seq)
        bits=0;stores=[[1,bits]]
        for k,arg0 in enumerate(seq):
            bits|=arg0;stores.append([k+2,bits])
        assert t['after']==bits and t['stores']==stores and not t['errors']
for seq in [(1,4,0,2),(4,16,2),(1,8),(0,),(16,1),(8,)]:
    t=check(True,seq)
    assert t['errors'] and t['after']==t['stores'][-1][-1]
assert check(True,[])['after']==5
assert check(True,[1],valid=False)['errors']==['receiver']
assert check(False,[1],valid=False)['errors']==['receiver']
assert check(False,[4,1])['result']==1
for arg0 in (0,8,16):
    t=check(False,[arg0]);assert t['errors'] and not t['stores']
def decision(mask,path_mask,bit):
    return int(bool(((mask&path_mask) or mask)&bit))
for mask in range(8):
    for bit in (1,2,4):
        t=check(False,[bit],mask)
        assert not t['stores'] and t['result']==decision(mask,7,bit)
        for k in range(8):
            t=check(False,[bit],mask,(k*4,1,1,-81))
            assert t['result']==decision(mask,7^k,bit)
for x,y,z in [(0,0,0),(0,0,80),(0,0,-80),(0,0,-80.00001),(0,0,80.00001),(1.99,0,81),(2,0,81),(0,-2,81),(1.5,1.5,81),(1,1,81),(1,1,-81),(0,0,81),(0,0,79)]:
    t=check(False,[1],7,(4,x,y,z))
    effect=(x*x+y*y<4 and z*z>6400)
    assert t['result']==int(not effect) and (['20072230',7] in t['calls'])==effect
for ids in ([1],[1,2],[1,2,-1],[1,-1,3],[-1,-1,-1],[1,2,3,4],list(range(1,33))):
    for cursor in sorted({0,len(ids)-1}):
        for match in [True,False]:
            n=len(ids)-1-(not match)
            while n>=cursor and ids[n]<0:n-=1
            if n<cursor:n=len(ids)-1
            pm=7 if ids[n]<0 else 7^(1<<((ids[n]-1)%3))
            for bit in [1,2,4]:
                t=check(False,[bit],7,(28,0,0,85),(cursor,match,ids))
                assert ['20063080',7] in t['calls'] and t['result']==decision(7,pm,bit)
for r in rows:
    assert r['setter'] or (not r['stores'] and r['after']==r['mask'])
summary=dict(total=len(rows),errors=sum(bool(t['errors']) for t in rows),setters=sum(t['setter'] for t in rows),
             routes=sum(bool(t['route']) for t in rows),occupied=sum(bool(t['node'] and not t['route'])for t in rows))
doc=dict(game=sha(game),engine=sha(image),api=sha(api),methods=methods,summary=summary,rows=rows,
    controlled=['allocated Actor, entity and Sentient','path header and node records','script parameter tags, string identities','terminal error stops, formatting diagnostics'])
save('ORIGINAL.json',doc)
print(summary)
