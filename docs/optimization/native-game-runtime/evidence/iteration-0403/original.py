"""Execute the user's local x86 GAME methods. VM, engine and final record builder are controlled boundaries."""
from pathlib import Path
import sys,struct,hashlib,json,zipfile,re
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX as AX, UC_X86_REG_ESP as SP, UC_X86_REG_EIP as IP
ev=Path('docs/optimization/native-game-runtime/evidence')
work=Path('build/native-game-runtime/iteration-0403')
exec((ev/'iteration-0402/audit.py').read_text(encoding='utf8').split('ev=Path(')[0])
methods={word:int(row(a)[2],16) for a,word in zip(
 [0x20089540,0x2008a888,0x2008a890,0x2008aa80,0x2008aa88],
 ['startscriptedanim','animscripted','stopanimscripted','useanimtree','stopuseanimtree']) if row(a)[1]==word}
assert len(methods)==5
stack,stop,ent,actor,rec=0x70008000,0x70009000,0x2012fa80+7*712,0x70002000,0x70001000
tree,other,definition,clip,root=0x2100,0x2200,0x2400,0x140007,0x140003
def run(label,method,ai=False,old=0,count=4,size=32,prev=0,depth=0,prior=9,health=100,mode=50,current_def=definition,err=None,missing=False,slot=7):
    m=Uc(UC_ARCH_X86,UC_MODE_32)
    m.mem_map(base,len(image));m.mem_write(base,bytes(image))
    m.mem_map(0x70000000,0x10000)
    def put(p,*a):m.mem_write(p,struct.pack('<%dI'%len(a),*a))
    def get(p):return u(m.mem_read(p,4))
    put(ent,11 if ai else 0);put(ent+6,7)
    put(ent+0x108,actor if ai else 0);put(ent+0x10c,actor+0x700)
    put(ent+0x1d8,health);put(ent+0x29c,rec if prev else 0);put(ent+0x2c0,old)
    put(0x202db23c,actor);put(0x202dfcf0,0 if missing else tree)
    put(actor+0xa4,4,prior);put(actor+0xbc,depth);put(actor+0x2a4,1);put(rec+72,prev)
    put(0x202e05fa,50);put(0x202e0598,51);put(0x202dfa24,456)
    put(0x202dd5cc,0)
    calls=[];errors=[];hooks={}
    def hook(ip,fn):
        hooks[ip]=fn
    def bridge(offset,fn):
        addr=0x7000a000+offset
        put(0x200e9900+offset,addr)
        hook(addr,fn)
    def emit(tag,*a):
        calls.append([tag,*a])
    def fail(name):
        errors.append(name);m.emu_stop()
    def enter(cpu,ip,n,_):
        p=cpu.reg_read(SP)
        value=hooks[ip](lambda i:get(p+4+i*4))
        if value is not None:cpu.reg_write(AX,value)
        cpu.reg_write(IP,get(p));cpu.reg_write(SP,p+4)
    def syscall(a):
        code=a(0)
        if code==145:
            assert a(1)==definition
            emit('size',size);return size
        if code==95:
            assert a(1)==tree
            emit('definition',current_def);return current_def
        if code==89:
            assert a(1)==definition
            emit('allocate');return other
        assert code==109 and a(1)==tree and a(2)==(prev&65535)
        assert [a(j) for j in range(3,8)]==[0x3f800000,0x3e4ccccd,0x3f800000,0,0]
        emit('109',a(2))
    def getter(a):
        assert a(1)==tree and a(0) in (3,5)
        emit('animation',a(0));return clip if a(0)==3 else root
    def getter_vector(a):
        assert a(0) in (1,2)
        emit('vector',a(0));put(a(1),a(0),0,0)
    def build(a):
        assert a(0)==ent and get(m.reg_read(AX))==1 and get(a(1))==2
        assert a(2)==clip and a(3)==(root if count==6 else 0x140000) and a(4)==42
        assert a(5)==int(count>=5 and mode==51)
        emit('construct',a(3)&65535,a(5))
    def free(a):
        assert a(0)==rec==get(ent+0x29c) and a(1)==104
        emit('free',a(1),get(actor+0xbc))
    def release(a):
        assert a(0)==234
        emit('release')
    def start(a):
        assert [a(i) for i in range(4)]==[7,0,456,6]
        emit('init',get(actor+0xbc));return 234
    def addvec(a):emit('pushVector',get(a(0)))
    def strval(a):
        assert a(0) in (0,4)
        emit('string',a(0));return 42 if not a(0) else mode
    def refresh(a):
        assert m.reg_read(AX)==ent and not get(0x202dd5cc)
        emit('refresh',get(ent+0x2c0))
    def tree_arg(a):
        assert a(0)==0
        emit('tree');return definition
    put(0x200a4834,0x7000b000);hook(0x7000b000,syscall)
    hook(0x200448f0,refresh);hook(0x20012d50,build);hook(0x2004ad70,lambda a:1)
    bridge(0x74,lambda a:count);bridge(0x44,tree_arg);bridge(0x40,getter)
    bridge(0x50,strval);bridge(0x60,getter_vector);bridge(0x1c0,lambda a:20)
    bridge(0x84,lambda a:emit('pushAnimation',a(0)&65535))
    bridge(0x88,lambda a:emit('undefined'));bridge(0x9c,lambda a:emit('pushString',a(0)))
    bridge(0xa0,addvec);bridge(0xe4,start);bridge(0x184,release);bridge(0x1cc,free)
    bridge(0x1a0,lambda a:1);bridge(0xf8,lambda a:fail('object'))
    bridge(0xec,lambda a:fail('script'));bridge(0xf4,lambda a:fail('parameter'))
    for addr in hooks:m.hook_add(UC_HOOK_CODE,enter,begin=addr,end=addr)
    put(stack,stop,slot);m.reg_write(SP,stack)
    m.emu_start(methods[method],stop,count=4000)
    assert errors==([err] if err else []),(label,errors,calls)
    if not err:assert m.reg_read(IP)==stop and m.reg_read(SP)==stack+4,label
    n=get(actor+0xa0);assert n<=2
    commands=[[get(actor+56+8*i),get(actor+60+8*i)] for i in range(n)]
    retired=[get(0x202dd5d0+4*i) for i in range(get(0x202dd5cc))]
    result=dict(case=label,method=method,events=calls,error=err,queued=commands,pending_depth=get(actor+0xbc),
                record_remaining=bool(get(ent+0x29c)),field=get(ent+0x2c0),retired=retired)
    return result
use,detach,anim,start,stopanim='useanimtree','stopuseanimtree','animscripted','startscriptedanim','stopanimscripted'
cases=[]
def check(label,method,tags,**kwargs):
    r=run(label,method,**kwargs);cases.append(r)
    assert [a[0] for a in r['events']]==tags.split(),r
    return r
a=check('first',use,'tree size allocate refresh')
b=check('same',use,'tree size definition',old=tree)
c=check('replace',use,'tree size definition allocate refresh',old=tree,current_def=0x2500,size=1)
d=check('detach',detach,'refresh',old=tree)
e=check('empty detach',detach,'')
assert [(x['field'],x['retired']) for x in (a,b,c,d,e)]==[(other,[]),(tree,[]),(other,[tree]),(0,[tree]),(0,[])]
assert c['events'][-1][1]==other and d['events'][-1][1]==0
check('too large even if same',use,'tree size',old=tree,size=33,err='parameter')
check('actor bank',use,'tree',ai=True,err='script')
check('actor bank detach',detach,'',ai=True,err='script')
check('invalid slot',stopanim,'',slot=2048,err='object')
for name,ai,depth,prev,tags in [
 ('empty',False,0,0,''),('record',False,0,clip,'109 free'),('zero ordinal',False,0,0x140000,'free'),
 ('state only',True,1,0,''),('both',True,1,clip,'109 free'),('unrelated state',True,0,clip,'109 free')]:
    r=check(name,stopanim,tags,ai=ai,depth=depth,prev=prev,old=0 if ai else tree)
    assert r['queued']==([[3,0]] if depth else []) and not r['pending_depth'] and not r['record_remaining']
    if prev:assert r['events'][-1]==['free',104,0]
for method in (anim,start):check(method+' oversize',method,'',ai=True,count=7,err='script')
check('not an Actor',start,'',old=tree,err='object')
basic='animation vector vector string'
for n in (4,5,6):
    gets=('', 'string ', 'string animation ')[n-4]+basic
    for method,ai in ((anim,False),(start,True)):
        check('direct '+str(n),method,gets+(' definition' if n<6 else '')+' construct',ai=ai,count=n,old=0 if ai else tree,mode=51 if n==5 else 50)
    for dep in (0,1):
        r=check('prefix '+str(n)+' depth '+str(dep),anim,gets+' 109 '+('undefined' if n<6 else 'pushAnimation')+
                (' undefined' if n==4 else ' pushString')+' pushAnimation pushVector pushVector pushString init release',
                ai=True,count=n,depth=dep,prev=clip)
        assert r['queued']==([[1,9]] if dep else [[2,9]]) and r['pending_depth']==1 and r['record_remaining'],r
        assert r['events'][-8:]==[(['undefined'] if n<6 else ['pushAnimation',3]),(['undefined'] if n==4 else ['pushString',50]),['pushAnimation',7],['pushVector',2],['pushVector',1],['pushString',42],['init',1],['release']]
check('dead',anim,basic,ai=True,health=0,err='script')
check('bad mode',anim,'string',ai=True,count=5,mode=53,err='script')
r=check('queue admission zero',anim,basic+' undefined undefined pushAnimation pushVector pushVector pushString init release',ai=True,depth=1,prior=0)
assert not r['queued'] and r['pending_depth']==1
resources={}
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
for pak in (4,5):
    with zipfile.ZipFile(game.parent/f'main/pak{pak}.pk3') as zf:
        for path in zf.namelist():
            if path.lower() in ('maps/pathfinder.gsc','animscripts/scripted.gsc'):
                data=zf.read(path)
                sites=[]
                for no,line in enumerate(data.splitlines(),1):
                    hit=re.search(rb'(?i)\b(startscriptedanim|animscripted|stopanimscripted|useanimtree|stopuseanimtree)\s*\(',line.split(b'//')[0])
                    if hit:sites.append([no,hit[1].decode().lower()])
                resources[path]=dict(pak=pak,**pin(data),calls=sites)
            if path in [f'animtrees/{name}.atr' for name in ('animation_rig_gear_trainingjump','animation_rig_wire_trainingjump','mg42','animation_rig_parachute','animation_rig_chessgame','c47')]:
                data=zf.read(path)
                rows=[l.split(b'//')[0].strip() for l in data.splitlines()]
                rows=[l for l in rows if l]
                assert all(re.fullmatch(rb'[A-Za-z0-9_]+',l) for l in rows),path
                resources[path]=dict(pak=pak,**pin(data),flat_rows=len(rows))
assert len(resources)==8
assert resources['maps/pathfinder.gsc']['calls']==[[646,'useanimtree'],[846,'animscripted'],[1105,'useanimtree'],[1170,'useanimtree'],[1407,'useanimtree'],[1718,'stopanimscripted']]
assert resources['animscripts/scripted.gsc']['calls']==[[14,'startscriptedanim']]
obj=dict(game=pin(raw),methods={k:hex(v) for k,v in methods.items()},resources=resources,
         controlled='VM and ENGINE returns, receiver fields, tree lookup data, record builder, refresh and free. Actual GAME method, queue reduction, VM argument order, calls and pending retirements.',cases=cases)
(work/'ORIGINAL.json').write_bytes((json.dumps(obj,indent=2)+'\n').encode())
print(len(cases),'original GAME cases',[(n,r['flat_rows']) for n,r in resources.items() if 'flat_rows' in r])
