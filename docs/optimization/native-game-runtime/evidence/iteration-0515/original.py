from pathlib import Path
import sys,hashlib,json,struct
from unicorn.x86_const import UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('table=vec(')[0])
w=Path('build/native-game-runtime/iteration-0515')
base=0x200ea5d0
mapped=0x201245d0
naddr=0x200ea5c8
def go(pc,*args):
 m.reg_write(SP,stack);put(stack,end,*args)
 try:m.emu_start(pc,end,count=100000000)
 except Exception:
    print('stop',hex(m.reg_read(PC)),hex(arg(0)));raise
 assert m.reg_read(PC)==end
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
for i,name in enumerate(('getnormalhealth','setnormalhealth','shellshock','stopshellshock')):
    label,pc=vec([0x2008a960,0x2008a968,0x2008aad0,0x2008aad8][i],2)
    assert rd(label,24).split(b'\0')[0].decode('ascii')==name
    methods[name]=pc
assert tuple(methods.values())==(0x20032ce0,0x20032d90,0x20037de0,0x20037f30)
client=heap+0x200000
var=client+0x8000
pool=client+0x9000
put(0x8d8bf8,pool)
fictitious=heap+0x100
put(0x200a4834,fictitious)
tls=heap+0x3000
put(tls+0x64,get(0x2009f0bc))
assert get(get(0x2009f0bc)+20)==0
def raw(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def stop(reason):
    errors.append(reason);m.reg_write(PC,end);m.emu_stop()
def trace(uc,pc,size,u):
    if pc in (0x469e10,0x469f50,0x46a550,0x46a5a0,0x20030110,0x20081ebf):
        calls.append('%X'%pc)
    if pc==0x20076ccd:ret(tls)
    if pc==fictitious:
        assert arg(1)==46 and 0x360<=arg(2)<=0x36e and arg(4)==1024
        slot=arg(2)-0x35f
        scans.append(slot)
        m.mem_write(arg(3),table.get(slot,'').encode()+b'\0')
        ret()
    if pc in (0x2004ad70,0x440940):ret(heap+0x400)
    if pc in (0x2001d010,0x2001e5e0):
        calls.append('warn');ret()
    if pc==0x46a960:stop('method')
    if pc==0x46aa40:stop('argument')
    if pc==0x46aa90:stop('receiver')
    if pc==0x462ec0:stop('value')
m.hook_add(UC_HOOK_CODE,trace)
def original(kind,player,health,maximum,value=None,tag=4,fp=0x27f,name='effect',ordinal=2,args=None):
    global errors,scans,table,calls
    calls=[];errors=[];scans=[]
    table={1:'first',ordinal:'Effect'}
    slot=0 if player else 144
    e=0x2012fa80+slot*712
    m.mem_write(e,bytes(712));m.mem_write(client,bytes(0x74e8))
    w16(e+6,slot);put(e+0x104,client if player else 0)
    put(e+0x1d8,health&0xffffffff,199 if player else maximum&0xffffffff)
    put(client+0x7440,maximum&0xffffffff);put(client+0xec,17)
    put(client+0x3d4,8,200,70);put(0x202db258,17050)
    def state():return [get(e+0x1d8),get(e+0x1dc),get(client+0x7440),get(client+0xec),*vec(client+0x3d4,3)]
    before=state()
    if args is None:args=[0,1,2,0][kind]
    put(0xa6cf90,var);put(0xa6cef8,args);put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0)
    put(0xa68e68,var+0x400)
    v=raw(value or 0) if tag==4 else int(value or 0)&0xffffffff
    put(var-16,0,0,0,0,0,0,0,0)
    if kind==1:put(var,v,tag)
    elif kind==2:
        put(var-8,v,tag,17,1)
        w16(pool+17*8,10)
        m.mem_write(pool+17*8+4,name.encode()+b'\0')
    m.reg_write(UC_X86_REG_FPCW,fp);m.reg_write(UC_X86_REG_FPTAG,0xffff);m.reg_write(UC_X86_REG_MXCSR,0x1f80)
    op=list(methods)[kind]
    go(methods[op],slot)
    returned=None
    if not errors and kind==0:
        top=get(0xa6cf90)
        assert get(top+4)==4
        returned=get(top)
    after=state()
    assert before[1:4]==after[1:4]
    if errors:assert before==after
    return dict(method=op,client=player,health=health,maximum=maximum,bits=v,tag=tag,cw=fp,argc=args,
             effect=name if kind==2 else None,ordinal=ordinal if kind==2 else None,before=before,after=after,
             returned=returned,reads=scans,calls=calls,errors=errors)
from collections import Counter
cases=[]
def record(*args,**kwargs):
    t=original(*args,**kwargs)
    cases.append(t)
    return t
for fp in (0x7f,0x27f,0x37f,0x67f,0xa7f,0xe7f):
    for player in [False,True]:
        for health,maximum in [(0,125),(123,125),(-40,125),(140,125)]:
            row=record(0,player,health,maximum,fp=fp)
            assert row['before']==row['after'] and not row['errors']
        for val,tag in [(0.0001,4),(.5,4),(.123,4),(1,5),(3,5),(0,5),(-1,5)]:
            t=record(1,player,29,125,val,tag,fp)
            assert bool(t['errors'])==(val<=0)
            if val>0:assert 1<=t['after'][0]<=126
    for v in [-1,-.0005,0,.0005,.0625,.3125,.4594,3.0125,60,60.0005,61]:
        row=record(2,True,33,125,v,4,fp)
        assert row['reads']==[1,2] and row['calls'][-1]=='469E10'
        if not row['errors']:assert row['after'][4:6]==[2,17050] and row['after'][-1]<=60000
for maximum in (0,-125):
    row=record(0,False,88,maximum)
    assert ('warn' in row['calls'])==(not maximum)
    assert record(1,False,30,maximum,1,5)['errors']==['method']
for health in (0,-13):
    row=record(1,False,health,125,.5)
    assert row['after'][0]==63 and 'warn' in row['calls']
assert record(0,True,0,0)['returned']==0
for v in [3,5,20,60]:
    t=record(2,True,30,125,v,5)
    assert t['after'][-1]==v*1000
assert record(2,True,30,125,.5,name='EFFecT',ordinal=15)['reads']==list(range(1,16))
t=record(2,True,30,125,1,name='missing')
assert t['errors']==['method'] and len(t['reads'])==15 and '469E10' not in t['calls']
for k in (2,3):
    assert record(k,False,30,125,1)['calls']==['20030110']
    t=record(k,True,30,125,1,args=1)
    assert t['errors']==['method'] and t['calls']==['20030110','46A550']
assert record(3,True,30,125)['after'][4:]==[0,0,0]
assert record(1,False,31,125,1,5,args=2)['after'][0]==125
assert record(0,True,31,125,args=1)['returned']==raw(31/125)
# Keep +7440 distinct from the published +EC. Verify the copy on the original spawn path.
def spawn_copy():
    from unicorn.x86_const import UC_X86_REG_EBP,UC_X86_REG_EDX
    m.reg_write(UC_X86_REG_EBP,client)
    m.reg_write(UC_X86_REG_EDX,0)
    m.reg_write(SP,stack)
    put(client+0x7440,125)
    put(client+0xec,17)
    m.emu_start(0x20014962,0x20014978,count=20)
    assert get(client+0xec)==125 and m.reg_read(PC)==0x20014978
spawn_copy()
summary=Counter(x['method'] for x in cases)
failures=sum(bool(t['errors']) for t in cases)
doc=dict(game=sha(game),engine=sha(image),api=sha(api),methods=methods,
 controlled=['client/non-client entity with divergent maxhealth and +EC cells','stack, script string and table of effect names','CRT locale thread pointer for C locale','configstring read syscall','diagnostics, terminal error stops and warning outputs'],
 count=len(cases),by_method=summary,failed=failures,spawn_maximum=[17,125],rows=cases)
save('ORIGINAL.json',doc)
print(len(cases),summary,failures)
