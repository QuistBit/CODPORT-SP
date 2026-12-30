from pathlib import Path
import sys,hashlib,json,struct
from unicorn.x86_const import UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('table=vec(')[0])
w=Path('build/native-game-runtime/iteration-0519')
base=0x200ea5d0
mapped=0x201245d0
naddr=0x200ea5c8
def go(pc,*args):
 m.reg_write(SP,stack);put(stack,end,*args)
 try:m.emu_start(pc,end,count=500000)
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

import runpy
module=runpy.run_path(str(Path(__file__).with_name('bank.py')),run_name='verify')
bank=module['load'](Path(sys.argv[3]))
sealed=module['seal'](*bank)
assert sealed==json.loads((w/'BANK.json').read_bytes())
data,names,rows,pools,limits,physical=bank
methods={}
for i,name in enumerate(('givemaxammo','setviewmodel','stopenginesound','setturrettargetent',
          'clearturrettarget','freevehicle','startfiring','stopfiring','shootturret','maketurretunusable')):
    table=[0x2008b230,0x2008b280,0x2008a668,0x2008a698,0x2008a6a0,0x2008a640,0x2008a9a0,0x2008a9a8,0x2008a9b0,0x2008a9e8][i]
    label,pc=vec(table,2)
    assert rd(label,32).split(b'\0')[0].decode('ascii').lower()==name
    methods[name]=[hex(table),hex(pc)]
assert methods['givemaxammo'][1]=='0x20015570' and methods['setviewmodel'][1]=='0x20015c60'
client=heap+0x200000
var=client+0x8000
pool=client+0x9000
put(0x8d8bf8,pool)
fictitious=heap+0x100
put(0x200a4834,fictitious)
tls=heap+0x3000
put(tls+0x64,get(0x2009f0bc))
assert get(get(0x2009f0bc)+20)==0
book=heap+0x300000
put(0x2012564c,48,book)
for i,r in enumerate(rows):
    d=book+4096+i*2048
    put(book+i*4,d)
    put(d+0x78,r['slot'],r['stack']);put(d+0x2fc,r['related'])
    put(d+4,d+1024);m.mem_write(d+1024,names[i].encode()+b'\0')
    put(d+0x1a0,r['ac']);put(d+0x1a8,r['cc'])
    put(d+0x2d4,r['single']);put(d+0x1b8,r['group']&0xffffffff)
for addr,values in zip((0x200a8a20,0x200a8e30,0x200a8c30),limits):put(addr,*values)
def stop(reason):
    errors.append(reason);m.reg_write(PC,end);m.emu_stop()
def trace(uc,pc,size,u):
    if pc==0x20076ccd:return ret(tls)
    if pc==fictitious:
        op=arg(1);calls.append(op)
        if op==47:
            idx=arg(2)-31
            assert 0<idx<=255
            reads.append(idx)
            return ret(strings+idx*96)
        if op==91:return ret(0x60000000)
        if op==45:
            idx=arg(2)-31
            assert 0<idx<=255
            writes.append(idx)
            m.mem_write(strings+idx*96,rd(arg(3),96).split(b'\0')[0]+b'\0')
            return ret()
        raise AssertionError(op)
    if pc in (0x2004ad70,0x440940):return ret(heap+0x400)
    if pc==0x2001e640:
        calls.append('warn');return ret()
    if pc in (0x46a960,0x46aa40,0x46aa90,0x462ec0,0x2001d080,0x42e660,0x52cdbf):return stop(hex(pc))
    if pc==0x2001a940:
        assert arg(3)==0
        adds.append([arg(1),arg(2)])
    calls.append('%X'%pc)
for pc in [get(0x200e994c),0x46a550,0x20076ccd,fictitious,0x2004ad70,0x440940,0x2001e640,0x46a960,0x46aa40,0x46aa90,0x462ec0,0x2001d080,0x42e660,0x52cdbf,
           0x2000af90,0x2001a940,0x2000b000,0x2001a8e0,0x2000b540,0x2000b150,0x20044600]:
    m.hook_add(UC_HOOK_CODE,trace,begin=pc,end=pc)
strings=book+0x80000
def setup(name,argc=1,slot=0,tag=1):
    global errors,reads,writes,calls,adds
    errors=[];reads=[];writes=[];calls=[];adds=[]
    e=0x2012fa80+slot*712
    m.mem_write(e,bytes(712));m.mem_write(client,bytes(0x74e8))
    w16(e+6,slot);put(e+0x104,client if not slot else 0)
    put(0x202db258,17050)
    put(0xa6cf90,var);put(0xa6cef8,argc);put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0)
    put(0xa68e68,var+0x400)
    put(var-16,0,0,0,0,17,tag,0,0)
    w16(pool+17*8,10)
    m.mem_write(pool+17*8+4,name.encode()+b'\0')
    m.reg_write(UC_X86_REG_FPCW,0x27f);m.reg_write(UC_X86_REG_FPTAG,0xffff);m.reg_write(UC_X86_REG_MXCSR,0x1f80)
def own(i):
    a=client+0x2f4+4*(i//32);put(a,get(a)|(1<<(i%32)))
def state(i):
    r=rows[i]
    return [get(client+0xf4+r['ac']*4),get(client+0x1f4+r['cc']*4),int(bool(get(client+0x2f4+4*(i//32))&(1<<(i%32))))]
def stock(i,held,a,c,peer=0,count=0,argc=1,alias=False,slot=0,name=None,occupied=False):
    k=names[i] if name is None else name
    setup(k.upper() if alias else k,argc,slot)
    if held:
        own(i)
        if rows[i]['related']:own(rows[i]['related'])
    put(client+0xf4+rows[i]['ac']*4,a);put(client+0x1f4+rows[i]['cc']*4,c)
    if peer:
        own(peer);put(client+0x1f4+rows[peer]['cc']*4,count)
    kind=rows[i]['slot']
    if occupied:m.mem_write(client+0x2fc+kind,bytes([i]))
    before=state(i);snapshot=bytes(rd(client,0x74e8))
    go(0x20015570,slot)
    after=state(i);final=bytes(rd(client,0x74e8))
    diff=[j for j in range(0,len(snapshot),4) if snapshot[j:j+4]!=final[j:j+4]]
    assert not peer or state(peer)==[0,count,1]
    if i and 0x2000b150 not in [int(k,16) for k in calls if isinstance(k,str) and k!='warn']:
        assert set(diff)<={0xf4+rows[i]['ac']*4,0x1f4+rows[i]['cc']*4},(i,diff)
    return dict(id=i,before=before,after=after,peer=peer,count=count,argc=argc,upper=int(alias),slot=slot,occupied=int(occupied),newslot=rd(client+0x2fc+kind,1)[0] if kind else 0,
                calls=calls,errors=errors,adds=adds,changed=diff)
stock_cases=[]
for i in range(1,len(rows)):
    r=rows[i];x=r['max'];y=r['size']
    def push(*params,**kwargs):stock_cases.append(stock(i,*params,**kwargs))
    push(False,0,0)
    if i not in physical:continue
    for a,c,upper in [(0,0,True),(0,y,False),(0,y//2,False),(x,0,False),(x+1,0,False)]:
        push(True,a,c,alias=upper)
    push(True,0,0,argc=2)
    if not r['single']:push(True,0,y+1)
    if r['group']>=0:
        peer=next(j for j in sorted(physical) if j!=i and rows[j]['group']==r['group'])
        for count in (1,max(0,r['limit']-1),r['limit']):
            for occupied in (False,True):
                push(True,0,0,peer,count,occupied=occupied)
errors_control=[stock(4,True,0,2,slot=144),stock(4,True,0,2,argc=0),
                stock(0,False,0,0,name='unknown_item'),stock(0,False,0,0,name='')]
def model(name,ordinal,open_table,argc=1,slot=0,exact=False):
    setup(name,argc,slot)
    m.mem_write(strings,bytes(96*256))
    for j in range(1,ordinal+1):
        m.mem_write(strings+96*j,((name if exact else name.swapcase()) if j==ordinal else 'sample_'+str(j)).encode()+b'\0')
    put(client+0xac,71);put(0x202db248,open_table,0)
    before=bytes(rd(client,0x74e8))
    go(0x20015c60,slot)
    after=bytes(rd(client,0x74e8))
    assert before[:0xac]==after[:0xac] and before[0xb0:]==after[0xb0:]
    return dict(name=sha(name.encode()),ordinal=ordinal,loading=open_table,argc=argc,slot=slot,verbatim=exact,
                value=get(client+0xac),scans=len(reads),calls=[x for x in calls if x!=47],errors=errors,writes=writes,dirty=get(0x202db24c))
import re,zipfile
for p in sorted(Path(sys.argv[3]).glob('pak*.pk3')):
    with zipfile.ZipFile(p) as z:
        if 'maps/_loadout.gsc' in z.namelist():raw=z.read('maps/_loadout.gsc')
hands=re.findall(r'(?im)^\s*level\.player\s+setviewmodel\s*\(\s*"([^"]+)"',raw.decode('cp1252'))
assert len(set(hands))==4
models=[]
for v in hands:
    for idx in (1,3,7,255):
        models.append(model(v,idx,0))
        models.append(model(v,idx,1,argc=2,exact=True))
    models+= [model(v,0,1),model(v,0,0),model(v,1,0,slot=144),model(v,1,0,argc=0)]
models.append(model('',0,0))
summary=dict(calls=len(stock_cases),changes=sum(q['before']!=q['after'] for q in stock_cases),
     adds=sum(len(q['adds']) for q in stock_cases),groups=sum('2000B540' in q['calls'] for q in stock_cases),
     retired=sum('2000B150' in q['calls'] for q in stock_cases),moved=sum(q['newslot']==q['peer'] and q['peer']!=0 for q in stock_cases),
     models=len(models))
assert all(not q['errors'] for q in stock_cases)
save('ORIGINAL.json',dict(game=sha(game),engine=sha(image),api=sha(api),bank=sealed['metadata'],methods=methods,
    profile=sha(raw),summary=summary,stock=stock_cases,controls=errors_control,views=models))
print(summary)
print('outside',[(q['errors'],q['calls']) for q in errors_control])
print('hands',[(q['ordinal'],q['value'],q['scans'],q['errors'],q['writes']) for q in models[:12]+models[-1:]])
