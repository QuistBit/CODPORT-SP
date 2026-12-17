"""Read the project reference DLL as data. All execution is in the local 32-bit emulator."""
from pathlib import Path
import struct,hashlib,json,sys
ev=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0643')
tools=Path('build/native-game-runtime/iteration-0336/x86-tools')
sys.path.insert(0,str(tools.resolve()))
import unicorn
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_EAX as AX,UC_X86_REG_ECX as CX,UC_X86_REG_EDX as DX,
    UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_EBX as BX,UC_X86_REG_ESP as SP,UC_X86_REG_EIP as IP)
assert __debug__ and unicorn.__version__=='2.1.4'
def h(data):return hashlib.sha256(data).hexdigest()
def prior(name,n=642):
    d=ev/('iteration-%04d'%n)
    data=(d/name).read_bytes().replace(b'\r\n',b'\n')
    m=json.loads((d/'MANIFEST.json').read_bytes())
    assert m.get('files',m)[name]==dict(bytes=len(data),sha256=h(data)),name
    return data
exec((ev/'iteration-0402/audit.py').read_text(encoding="utf-8-sig").split("def row")[0])
assert base==0x20000000 and h(raw)=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
receipt=json.loads(prior('ENTRY.json'))
g=receipt['pathfinder']['observed_goals']
assert [r['node'] for r in g['vm']]==[1007,996]
assert receipt['failed']['clock']==473 and receipt['failed']['tick']==24800
world=g['position']
raw_before=g['previous_raw_goal']
turn1,turn2=g['first'],g['last']
assert g['radius']==512 and len(g['groups'])==5
assert u(image,0x89da0+4*36)==0x20065320 and u(image,0x89da0+9*36)==0x20057640
assert u(image,0x89d94+9*36)==0x20057610 and u(image,0x89d9c+4*36)==0x20065310
def save(p,obj):
    data=(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    if not p.exists() and __name__!='verify':p.write_bytes(data)
    assert p.read_bytes()==data
# Test tokens label logical identities. Neither the VM nor the XAnim player is emulated.
actor,sent,record=0x70020000,0x70050000,0x70053000
stack,stop,stub=0x70010000,0x70012000,0x70013000
nodeBase=0x200ea5d0
table=0x2012fa80
oldsource=0x202dfab8
idle=0x202dfac0
oldhandle,newhandle=0x456,0x76a
imports={0x200e9970:'node_arg',0x200e99e8:'task_alive',0x200e9acc:'free_record',0x200e99d4:'vm_active',
    0x200e9a98:'notify',0x200e9a84:'unref',0x200e9a90:'clear_string',0x200e9ab4:'time',0x200e99e4:'entry'}
points={0x200743f0:'setgoalnode',0x200739a0:'apply',0x20073a7b:'applied',0x20051eb0:'range',
 0x2004e500:'outer',0x2006b3e0:'prepare',0x20073a80:'sentient',0x2004e170:'dispatch',
 0x20057640:'think9',0x200570d0:'selector',0x200571fd:'selector_finish',0x20013590:'update',
 0x2004e0c0:'pop',0x2004e597:'returned',0x2004dc40:'consume',0x20057610:'exit9',
 0x20065310:'resume4',0x20065320:'think4',0x2006aa70:'perception',0x2006ba60:'ranking',
 0x20073ee0:'claim',0x20051f90:'consider_path',0x20052160:'path_request',0x200735d0:'start',
 0x20071240:'nearest',0x20060120:'search_with_avoidance',0x2005ff40:'prepare_search',0x200636e0:'search',0x20065546:'no_path',
 0x2004dd50:'clear_goal_link',0x200572c0:'stationary',0x200548c0:'locomotion',0x20057080:'release_main',
 0x2001eeb0:'step',0x200530c0:'motion',0x2004e2d0:'tail',0x2004d4d0:'alternate'}
def trial(label,goals=(1,2),slot=155,team=1,alive=1,handle=oldhandle,flag=0,
          initial=True,blocked=False,delay=False,stop_after='step',active=1,lookup="none"):
    m=Uc(UC_ARCH_X86,UC_MODE_32)
    m.mem_map(base,len(image));m.mem_write(base,bytes(image));m.mem_map(0x70000000,0x60000)
    ent=table+712*slot
    def put(a,*vs):m.mem_write(a,struct.pack('<%dI'%len(vs),*vs))
    def half(a,v):m.mem_write(a,struct.pack('<H',v))
    def byte(a,v):m.mem_write(a,bytes([v]))
    def get(a):return u(m.mem_read(a,4))
    def b(a):return m.mem_read(a,1)[0]
    def f(a,*vs):m.mem_write(a,struct.pack('<%df'%len(vs),*vs))
    def vec(a):return list(struct.unpack('<fff',m.mem_read(a,12)))
    reg=m.reg_read
    def arg(n):return get(reg(SP)+n*4)
    def ret(result=0,count=0):
        dest=arg(0)
        m.reg_write(AX,result);m.reg_write(SP,reg(SP)+4+4*count);m.reg_write(IP,dest)
    m.mem_write(ent,bytes(712))
    put(0x202db224,table);put(0x202db238,sent,actor)
    put(0x2029492c,1);put(0x202db258,24700,24650)
    put(0x2029804c,0xffffffff);put(0x202dfcf0,0x70055000)
    # No other actors or opposing sentients in the controlled roster.
    for i in range(1,32):put(actor+i*4652+0x11ac,0xffffffff)
    for i in range(1,36):put(sent+i*96+0x5c,0xffffffff)
    byte(ent,11);half(ent+6,slot);put(ent+0x108,actor,sent);put(ent+0x134,0x28000)
    f(ent+0xe0,*world);f(ent+0x20,*world)
    put(actor,ent,sent,4,9);put(actor+0x20,1);put(actor+0xa4,4,9);put(actor+0xbc,1)
    put(actor+0x238,handle,oldsource);put(actor+0x25c,4)
    put(actor+0x35c,0x7ff);f(actor+0x74c,3.,9.)
    byte(actor+0x78e,flag);byte(actor+0x78f,1)
    put(sent,ent,team);f(sent+0xc,*raw_before,512.,512.**2,66.)
    if initial:put(ent+0x29c,record)
    put(0x202e05de,0x139);put(oldsource,0x197);put(idle,0x198)
    put(0x200ea5c8,3)
    for j,dst in enumerate((world,turn1,turn2)):
        node=nodeBase+j*116
        half(0x201245d0+j*2,j)
        m.mem_write(node,bytes(116));put(node,1);f(node+0x38,*dst)
    if blocked:put(actor+0x35c,slot)
    if delay:put(actor+0x770,24800)
    dispatch={}
    for i,(address,name) in enumerate(imports.items()):
        loc=stub+i*16
        put(address,loc);dispatch[loc]=name
    trace=[]
    def snapshot():
        return dict(now=get(0x202db258),top=get(actor+0x20),state=get(actor+8+get(actor+0x20)*4),
            future=get(actor+0xbc),count=get(actor+0xa0),operation=get(actor+0x38) if get(actor+0xa0) else 0,
            record=int(bool(get(ent+0x29c))),handle=get(actor+0x238)&65535,source=get(actor+0x23c),request=get(actor+0x240),
            force=b(actor+0x250),mode=get(actor+0x25c),requested=get(actor+0x260),motion=get(actor+0x264),
            path=get(actor+0x6f4)&65535,range=b(actor+0x78f))
    def hook(m,pc,size,user):
        op=dispatch.get(pc) or points[pc]
        row=dict(op=op,**snapshot())
        if op not in ('returned','selector_finish','no_path'):row['caller_return']=arg(0)
        trace.append(row)
        assert len(trace)<120
        if op=='node_arg':
            assert arg(1)==0 and arg(0)==0x2007442e
            row['node']=choice
            put(arg(2),2);ret(choice)
        elif op=='task_alive':
            assert arg(1)&65535==oldhandle and arg(0)==0x20057696
            row['alive']=alive;ret(alive)
        elif op=='free_record':
            assert arg(1)==get(ent+0x29c)==record and arg(2)==104
            ret()
        elif op=='vm_active':
            assert arg(1)==1
            row['active']=active;ret(active)
        elif op=='notify':
            assert [arg(i) for i in range(1,5)]==[slot,0,0x139,0]
            ret()
        elif op=='unref':
            assert arg(1)==oldhandle
            ret()
        elif op=='clear_string':
            assert arg(1) in (actor+0x11c8,actor+0x11cc) and not get(arg(1)) and arg(2)==0
            ret()
        elif op=='time':
            row['time']=arg(1);ret()
        elif op=='entry':
            assert arg(1)==slot and arg(2)==0 and arg(3)==0x198 and arg(4)==0
            ret(newhandle)
        elif op in ('sentient','prepare'):ret()
        elif op=='dispatch':assert reg(SI)==actor
        elif op in ('think9','think4','resume4','exit9','range'):
            assert reg(CX)==actor
            if op=='range':row.update(flag=reg(AX),target=vec(sent+0xc))
        elif op=='apply':
            assert reg(AX)==sent and reg(CX)==nodeBase+choice*116+0x38
            row.update(target=vec(reg(CX)))
        elif op=='applied':row.update(target=vec(sent+0xc),yaw=get(sent+0x20))
        elif op=='returned':row.update(value=reg(AX))
        elif op=='selector':
            assert reg(DI)==actor
            row['same']=row['source']==row['request']
        elif op=='consider_path':
            assert reg(AX)==actor
            row.update(flags=[arg(1),arg(2),arg(3)])
        elif op=='path_request':
            assert arg(1)==actor and arg(2)==sent+0xc
            row.update(flags=[arg(3),arg(4),reg(AX)],target=vec(arg(2)))
        elif op=='start':assert reg(DI)==sent
        elif op=='nearest':
            position=vec(reg(SI))
            assert arg(2)==0x43400000 and reg(CX)==64 and reg(AX)==0xfffffffe
            assert not arg(5) and arg(6)
            first=arg(0)==0x2007364a
            assert position==(world if first else vec(sent+0xc))
            row.update(position=position,radius=192,cap=reg(CX),kind='start' if first else 'goal')
            if stop_after!=op:
                result=(nodeBase if lookup in ('start','both') else 0) if first else (nodeBase+choice*116 if lookup=='both' else 0)
                row['found']=int(bool(result))
                if result:put(arg(1),result)
                put(arg(6),int(bool(result)));ret(result)
        elif op=='search':
            assert arg(1)==actor+0x374 and arg(2)==team
            assert vec(arg(3))==world and arg(4)==nodeBase and arg(5)==sent+0xc
            row.update(solver_args=[arg(6),arg(7)],destination=get(arg(8)))
            assert row['solver_args']==[1,1] and row['destination']==nodeBase+choice*116,row
            row.update(position=vec(arg(3)),target=vec(arg(5)))
        if op==stop_after or op in ('motion','alternate','tail','step','locomotion','search','search_with_avoidance'):
            m.emu_stop()
    for pc in (*points,*dispatch):m.hook_add(UC_HOOK_CODE,hook,begin=pc,end=pc)
    def run(pc,*args):
        put(stack,stop,*args);m.reg_write(SP,stack)
        m.emu_start(pc,stop,count=30000)
        return reg(IP)
    try:
        for choice in goals:
            assert run(0x200743f0,slot)==stop and reg(SP)==stack+4
        put(0x202db258,24750,24700)
        end=run(0x2004e500,ent)
        assert end in points and trace[-1]['op']==points[end],hex(end)
    except Exception:
        print(label,hex(reg(IP)),hex(reg(SP)),[v['op'] for v in trace],trace[-1:],flush=True)
        raise
    return dict(label=label,slot=slot,team=team,sequence=list(goals),flag=flag,alive=alive,initial=initial,
        delayed=delay,blocked=blocked,lookup=lookup,active=active,trace=trace)
def phases(t):return [r['op']for r in t['trace']]
def hits(t,key):return [r for r in t['trace']if r['op']==key]
