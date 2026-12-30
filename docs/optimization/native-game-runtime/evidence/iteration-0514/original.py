from pathlib import Path
import sys,hashlib,json,struct
from unicorn.x86_const import UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('table=vec(')[0])
w=Path('build/native-game-runtime/iteration-0514')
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
info={}
for n,name in enumerate(('enter','leave','isin')):
    text,pc=vec(0x200895e8+8*n,2)
    assert rd(text,32).split(b'\0')[0].decode('ascii').lower()==name+'criticalsection'
    info[name]=pc
assert tuple(info.values())==(0x20068020,0x20068100,0x20068190)
actor=heap+0x400000; slot=144
entity=0x2012fa80+slot*712
pool=actor+0x10000
var=actor+0x3000
script=actor+0x4100
vector=actor+0x8000
put(0x8d8bf8,pool)
def reset(tail=(),disable=0,label=0,live=1):
    m.mem_write(actor,bytes(0x2000))
    put(entity+0x108,actor);put(actor,entity)
    put(actor+8,4);put(actor+0xa4,4,*tail);put(actor+0xbc,len(tail));put(actor+0x2a4,live)
    put(actor+0x23c,script);w16(script+4,18);w16(actor+0xc8,label)
    put(0x2012f60c,disable&0xffffffff)
    for k in range(1,40):
        put(pool+8*k,10)
    m.mem_write(pool+8*11+4,b'old\0')
def state():
    return [*vec(actor+0x38,34),u16(actor+0xc8)]
def raw(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def stop(reason):
    taken.append(reason);m.reg_write(PC,end);m.emu_stop()
def trace(uc,pc,size,u):
    if pc in (0x2004e060,0x2004df20,0x2004df80,0x2004dea0,0x46a550,0x469eb0,0x463200,0x45d530,0x46a580):
        events.append('%X'%pc)
    if pc==0x45d5b0:
        assert arg(1)==actor+0xc8
        events.append('%X'%pc)
    if pc==0x45cfa0:
        string=rd(arg(1),arg(3)).rstrip(b'\0').decode('ascii')
        formatted.append(string);ret(19)
    if pc==0x45ec30:
        assert arg(1)==vector
        events.append('vector-release');ret()
    if pc==0x2004ad70:
        events.append('diagnostic');ret(heap+0x300)
    if pc==0x2001d010:
        events.append('warning');ret()
    if pc==0x440940:ret(heap+0x300)
    if pc==0x46a960:stop('duplicate')
    if pc==0x46aa90:stop('receiver')
    if pc==0x462ec0:stop('label')
    if pc==0x45d9a0 and tag not in (1,3,4,5):ret()
m.hook_add(UC_HOOK_CODE,trace)
def call(name,t=1,val=17,num=None,receiver=slot):
    global events,taken,formatted,tag
    tag=t;events=[];taken=[];formatted=[]
    if num is None:num=int(name=='enter')
    if t==3:put(vector,*map(raw,val));val=vector
    if t==4:val=raw(val)
    put(0xa6cf90,var);put(0xa6cef8,num);put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0)
    put(0xa68e68,var+0x400);put(var-8,0,0,val&0xffffffff,t,0,0)
    m.reg_write(UC_X86_REG_FPCW,0x27f);m.reg_write(UC_X86_REG_FPTAG,0xffff);m.reg_write(UC_X86_REG_MXCSR,0x1f80)
    before=state()
    go(info[name],receiver)
    assert get(actor+8)==4 and get(actor+0x20)==0
    result=None
    if not taken and name=='isin':
        top=get(0xa6cf90)
        assert get(top+4)==5 and get(top) in (0,1)
        result=get(top)
    return dict(op=name,tag=t,argc=num,result=result,events=events,refusal=taken,formatted=formatted,
                before=before,after=state(),refs=[u16(pool+8*i) for i in [11,17,18,19]])
import itertools
groups=[]
def group(key,steps,tail=(),disable=0,label=0,live=1):
    reset(tail,disable,label,live)
    results=[call(*step) if isinstance(step,tuple) else call(step) for step in steps]
    groups.append(dict(key=key,tail=list(tail),disabled=disable,initial=label,live=live,calls=results))
    return results
normal=group('ordered',['isin','enter','isin','leave','isin'])
assert [q['result'] for q in normal]==[0,None,1,None,0]
assert normal[1]['events']==['2004E060','2004DF20','2004DF80','2004DEA0','46A550','469EB0','463200','45D5B0']
assert normal[1]['after'][:2]==[2,8] and normal[1]['after'][26:]==[1,4,8,0,0,0,0,1,17]
assert normal[3]['events']==['2004DEA0'] and normal[3]['after'][26:]==[0,4,8,0,0,0,0,0,17]
assert group('duplicate',['enter','enter'])[-1]['refusal']==['duplicate']
assert group('bad-label',[('enter',0,0)])[0]['after'][26:]==[1,4,8,0,0,0,0,1,0]
assert group('disabled',[('enter',0,0),'isin','leave'],disable=1)[0]['events']==[]
assert group('leave-warning',['leave','isin'])[0]['events']==['warning']
assert group('refused-push',['enter','isin','leave'],tail=[11])[0]['after'][26:]==[0,4,11,0,0,0,0,1,17]
assert group('non-top',['isin','leave','isin'],tail=[8,10])[1]['events']==['warning']
assert group('disabled-query',['isin','leave','isin'],tail=[8],disable=1)[0]['result']==1
fallback=group('script-label',[('enter',1,17,0),'isin','leave'])
assert fallback[0]['after'][-1]==18 and '469EB0' not in fallback[0]['events']
assert group('integer',[('enter',5,-32007),'leave'])[0]['formatted']==['-32007']
assert group('float',[('enter',4,1.25),'leave'])[0]['formatted']==['1.25']
assert group('vector',[('enter',3,[1.25,-2,3]),'leave'])[0]['formatted']==['(1.25, -2.00, 3.00)']
assert group('localized',[('enter',2,17)])[0]['refusal']==['label']
assert group('extra',[('enter',1,17,2),('isin',5,1,1),('leave',5,1,1)])[0]['after'][-1]==17
replace=group('replace',['enter','leave','enter'],label=11)
assert replace[0]['refs']==replace[2]['refs']==[9,11,10,10]
assert group('repeat',['enter','leave','isin','enter','isin','leave','isin'])[-1]['result']==0
assert group('negative-disable',['enter','isin','leave'],disable=-1)[1]['result']==1
assert group('nested-duplicate',['enter'],tail=[8,10],label=11)[0]['refusal']==['duplicate']
for op in info:
    assert group('invalid-'+op,[(op,1,17,int(op=='enter'),145)],disable=1)[0]['refusal']==['receiver']
for groupData in groups:
    for callData in groupData['calls']:
        if callData['op']=='isin' or groupData['disabled']>0 or callData['refusal'] in (['duplicate'],['receiver']):
            assert callData['after']==callData['before']
        if callData['op']=='leave':assert callData['before'][-1]==callData['after'][-1]
e=dict(game=sha(game),engine=sha(image),api=sha(api),methods=info,groups=groups,
       count=sum(len(g['calls']) for g in groups),controlled=['entity and allocated Actor','level disable cell','script label and initial string pool','argument tags and values','intern, vector release, diagnostic and terminal error boundaries'])
save('ORIGINAL.json',e)
print(len(groups),e['count'],sum(1 for g in groups for c in g['calls'] if c['refusal']))
