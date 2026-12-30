from pathlib import Path
import sys,hashlib,json,struct
from unicorn.x86_const import UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('table=vec(')[0])
w=Path('build/native-game-runtime/iteration-0512')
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
from collections import Counter
import itertools
image=Path(sys.argv[2]).read_bytes()
api=Path(sys.argv[2]).with_name('script-api.bin').read_bytes()
fixed=json.loads((ev/'iteration-0079/original-getfloat-contract.json').read_bytes())
assert sha(image)==fixed['decoder_PE']['sha256']
assert sha(api)==fixed['actual_API']['table_sha256'] and len(api)==408
m.mem_map(0x400000,len(image));m.mem_write(0x400000,image)
m.mem_write(0x200e9938,api)
assert get(0x200e9938)==0x469a70 and get(0x200e9964)==0x46a280
actor=heap+0x400000; slot=144
entity=0x2012fa80+slot*712
put(entity+0x108,actor);put(actor,entity)
from unicorn.x86_const import UC_X86_REG_FPTAG,UC_X86_REG_MXCSR
var=actor+0x3000
put(0xa6cf90,var)
original=Path('tools/tests/verify_retail_xanim_commands.py')
fixture=original.read_bytes().replace(b'\r\n',b'\n')
assert sha(fixture)=='de6a5a1bcea4927aa9913bb91a2ff40f608056ac027bfa8851cf2c05bd59c77c'
context={'__name__':'fixture'}
exec(fixture.decode(),context)
Retail=context['Retail'];TREE=context['TREE'];DEFS=context['DEFS'];POOL=context['POOL'];bits=context['bits']
m.mem_map(TREE,0x4000)
m.mem_map(context['STACK']-0xf000,0x10000);m.mem_map(context['RETURN'],4096)
put(0x202db23c,actor-3*0x122c)
w16(entity+6,slot)
put(0x202dfcf0+3*4,TREE)
put(0x202dfd70+7*32,TREE,slot)
put(entity+0x2c0,TREE)
put(0x8d84c8+4*(128+17),DEFS)
assert get(0x44b310+100*4)==0x44acbb and get(0x55b58c)==bits(.001)
assert [get(a) for a in (0x2008aa1c,0x2008aa24,0x200e9940,0x200e9974,0x200e9948)]==[0x20037240,0x20037250,0x469bb0,0x46a550,0x469e10]
dispatch=heap+0x1e000;finish=dispatch+16
put(0x200a4834,dispatch)
def init(reverse):
 r=Retail(image,reverse)
 for start,size in [(TREE,0x4000),(POOL-16,68*40),(0x8d8bf8,4),(0xa8f648,4)]:
    m.mem_write(start,bytes(r.uc.mem_read(start,size)))
 r.uc=m
 m.reg_write(UC_X86_REG_FPCW,0x027f)
 m.reg_write(UC_X86_REG_FPTAG,0xffff)
 m.reg_write(UC_X86_REG_MXCSR,0x1f80)
 return r
events={0x20044860:'tree',0x46a550:'argc',0x469e10:'number',0x469bb0:'anim',0x44acbb:'dispatch',
        0x47d8b0:'knob',0x47d5f0:'siblings',0x47e5d0:'set',0x47dd90:'goal',0x47e490:'ancestors',
        0x47e290:'restart',0x47e190:'refresh',0x47d350:'weighted',0x47d390:'active'}
errors={0x46a960:'arity',0x46aa40:'negative',0x46aa90:'receiver',0x440940:'value',0x462ec0:'value'}
def watch(cpu,pc,length,data):
 p=m.reg_read(SP)
 if p<heap:return # separate stack for fixture-only setup
 if pc==dispatch:
    assert arg(1)==100
    row['call']=vec(p+4,8)
    put(p-8,finish,p+4);m.reg_write(SP,p-8);m.reg_write(PC,0x44a2f0)
 elif pc==finish:
    m.reg_write(SP,p+4);ret(m.reg_read(AX))
 elif pc in errors:
    row['error']=errors[pc]
    if pc==0x46aa40:row['bad_index']=arg(1)
    m.reg_write(PC,end)
 else:
    entry=events[pc]
    if entry in ('number','anim'):entry+=str(arg(1))
    row['order'].append(entry)
for pc in [dispatch,finish,*events,*errors]:m.hook_add(UC_HOOK_CODE,watch,begin=pc,end=pc)
def invoke(r,typ,target,restart,values=(),receiver=144,animkind=11):
 global row
 put(entity,typ);w16(entity+6,slot)
 put(0x202dfcf0+3*4,TREE if typ==11 else 0)
 put(0x202dfd70+7*32,TREE if typ==13 else 0,slot)
 put(entity+0x2c0,TREE if typ not in (11,13) else 0)
 put(0xa6cef8,1+len(values));put(var,(17<<16)|r.order[target],animkind)
 for i,v in enumerate(values,1):
    if type(v)==int:put(var-8*i,v&0xffffffff,5)
    else:put(var-8*i,bits(v),4)
 before=r.snapshot()
 row=dict(type=typ,target=target,restart=restart,values=values,slot=receiver,kind=animkind,order=[],error=None)
 go(0x20037250 if restart else 0x20037240,receiver)
 after=r.snapshot()
 row['before']=sha(json.dumps(before).encode())
 row['after']=sha(json.dumps(after).encode())
 if row['error']:
    assert before==after and 'call' not in row
 else:
    parms=list(values)+[1,.2,1][len(values):]
    assert row['call']==[100,TREE,r.order[target],*map(bits,parms),0,restart],row
    prefix=['tree','argc']+['number'+str(i) for i in range(len(values),0,-1)]+['anim0','dispatch','knob','siblings','set']
    assert [a for a in row['order'] if a not in ('weighted','active')][:len(prefix)]==prefix,row
    assert row['order'].count('restart')==1 and row['order'].index('set')<row['order'].index('restart'),row
    def phase(snap):
        a=next((v for v in snap if v[0]==target),None)
        return a[5:7]+a[11:13] if a else None
    row['source_clocks']=[phase(before),phase(after)]
 return row
def original_order(reverse):
 r=init(reverse)
 commands=[];expected=[];calls=[];checks=[]
 def record(cmd):
    commands.append(cmd);expected.append(r.snapshot())
 def setup(cmd):
    r.execute(cmd);record(cmd)
 def method(typ,target,force,values=()):
    result=invoke(r,typ,target,force,values)
    assert not result['error']
    calls.append(result)
    record((2,target,0,0,*(list(values)+[1,.2,1][len(values):]),force))
    return result
 # Warm a real parent branch and its descendants. No notify on command 100.
 # Give a sibling a live token to check its cancellation on the next selection.
 for n in (8,9,6,7):
    setup((0,n,0,21 if n in (7,9) else 0,1,0,1,0))
 for typ in (11,13,6):
    for n in (8,6,2,3):
        for force in (0,1):
            # make the chosen subtree active independently of earlier sibling clears
            for j in (8 if n in (8,3) else 6,n):
                setup((0,j,0,0,1,0,1,0))
            for j in [1,3,8,2,6]:
                if r.row_address(j):setup((6,j,0,0,.75,.5,1.5,0))
            ans=method(typ,n,force,(1,0,1.25))
            before,after=ans['source_clocks']
            assert before==[bits(.75),bits(.5),31,30]
            assert after==([0,0,0,0] if force and n!=2 else before),(typ,n,force,ans)
            checks.append([typ,n,force,int(before!=after)])
    for args in [(),(1,),(.5,.375),(.0005,0,1),(0.,.5,0),(.5,.25,2)]:
        method(typ,9,1,args)
    # A true restart request with no intervening time cannot distinguish
    # a playback from a second write yielding the same clocks.
    method(typ,8,1,(1,0,1));repeat=method(typ,8,1,(1,0,1))
    assert repeat['source_clocks']==[[0]*4,[0]*4]
 invalid=[]
 for values,why,k in [((1,1,1,1),'arity',0),((1,-1,-1),'negative',3),((-1,-1,1),'negative',2),((-1,1,1),'negative',1)]:
    result=invoke(r,11,8,1,values)
    assert result['error']==why and result.get('bad_index',0)==k
    invalid.append(result)
 for slot_value,kind,why in [(2048,11,'receiver'),(144,5,'value')]:
    result=invoke(r,11,8,1,(1,),slot_value,kind)
    assert result['error']==why
    invalid.append(result)
 data=(json.dumps(expected,separators=(',',':'))+'\n').encode()
 (w/('snapshots-%d.json'%reverse)).write_bytes(data)
 return dict(reverse=reverse,commands=commands,observations=calls,errors=invalid,active_checks=checks,expected=sig(data),
    rows=sum(map(len,expected)),operations=dict(Counter(pc for q in calls for pc in q['order'])))
orders=[original_order(r) for r in (0,1)]
for v in orders:print(len(v['observations']),len(v['errors']),v['rows'],len(v['commands']),v['operations'])
save('REFERENCE.json',dict(game=sha(game),engine=sha(image),api=sha(api),fixture=sha(fixture),orders=orders,
    controlled=['GSC argument slots','synthetic definition and resources','entity and live tree banks','intervening clock values','error exits']))
