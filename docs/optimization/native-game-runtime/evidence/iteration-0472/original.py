"""E0474. State 6 ground support with controlled spatial replies."""
from pathlib import Path
import json,sys,hashlib
from unicorn.x86_const import UC_X86_REG_ECX as CX
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
ev=Path('docs/optimization/native-game-runtime/evidence')
out=Path('build/native-game-runtime/iteration-0472')
def pinned(n,f):
    p=ev/('iteration-%04d'%n)/f
    d=p.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(d).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return d
exec(pinned(470,'original.py').decode().split('def tick(')[0])
out=Path('build/native-game-runtime/iteration-0472')
from unicorn.x86_const import UC_X86_REG_EDI as DI
def vf(ptr):return list(struct.unpack('<3f',rd(ptr,12)))
def bits(f):return int.from_bytes(struct.pack('<f',f),'little')
def fl(ptr):return struct.unpack('<f',rd(ptr,4))[0]
def dbl(ptr):return struct.unpack('<d',rd(ptr,8))[0]
def actor():
    amount=150;wait=b'wait 2;';base=2;mode=0
    code,nodes=seed(b'died(){self.dmark=6;'+wait+b'} pained(){self.pmark=7;'+wait+b'} watch(){self waittill("damage");} gone(){self waittill("death");} label(){self waittill("head");} hurt(){self waittill("pain");} fire(){self dodamage('+str(amount).encode()+b',(4,6,8));}',0)
    def token(key):
        start=nodes[key]+2
        return int.from_bytes(code[start:start+2],'little')
    ent,a=actor_state(token('watch'),100)
    for pc,slot,key in [(0x2002fec6,0x202dfa88,b'death'),(0x2002fef3,0x202dfaa0,b'pain')]:
        assert get(pc+1)==slot and rd(get(pc+6),8).split(b'\0')[0]==key and pc+15+get(pc+11)-2**32==0x2002fdb0
    sent=a+0x28000
    put(sent,ent,2);put(a+4,sent);put(ent+0x10c,sent)
    put(0x202db23c,a)
    for i in range(1,32):put(a+0x122c*i+0x11ac,0xffffffff)
    for k,target in [('gone',0x202e0596),('hurt',0x202e05fe),('label',0x200a935c)]:put(target,token(k))
    for offset in (0x9c,0xa0,0x1b4,0xe4,0xe8,0xd4,0x184):put(0x200e9900+offset,get(0x8d88d0+offset))
    put(a+8,base);put(a+0xa4,base);put(a+0x25c,mode)
    run(0x469560,run(0x4693f0,144,0,nodes['fire'],0)&65535)
    run(0x4695b0)
    put(0x202dfa88,nodes['died'])
    put(0x202dfaa0,nodes['pained'])
    put(0x202db25c,16950)
    put(ent+0x13c,0x0281c011)
    put(ent+0xf0,bits(0.))
    from unicorn.x86_const import UC_X86_REG_FPCW
    m.reg_write(UC_X86_REG_FPCW,0x027f)
    assert m.reg_read(UC_X86_REG_FPCW)==0x027f
    return ent,a
results=[]
def trial(label,profile='plane',yaw=0.,start=0,duration=0,disabled=0,mode=0,attached=0,tail=(),mask=0x0281c011):
    ent,a=actor()
    assert get(a+0x38)==1 and get(a+0x3c)==6
    assert [fl(0x20090000+p) for p in (0xa3f8,0xa370,0xa3b0,0xa4e4,0xa2dc)]==[10.899999618530273,30.,0.3333333432674408,0.6000000238418579,6.]
    assert dbl(0x2009a500)==fl(0x2009a4e4) and dbl(0x2009a508)==6.
    assert rd(0x20042b23,2)==b'\x6a\x33' and get(0x2006d4be)==0x20042b00
    put(a+0x18c,disabled,start,duration&0xffffffff,bits(1.5),bits(9),bits(-9))
    put(a+0x25c,mode);put(ent+0x294,attached);put(ent+0xf0,bits(yaw));put(ent+0x13c,mask)
    put(ent+0xc4,0x2000000)
    def snap():
        return dict(cells=vec(a+0x18c,6),clock=[get(a+k) for k in (0x24,0x28,0x2c,0x34)],contents=get(ent+0xc4))
    def service(_):
        if arg(1)==122:
            assert arg(2)==144 and arg(3)==bits(.05) and arg(4)==1
            ret(0);return
        if arg(1)==66:
            assert arg(2)==ent and get(ent+0xc4)==0x4000000
            calls.append('link');ret(0);return
        if arg(1)==131:
            assert arg(2)==144
            calls.append('tag');m.emu_stop();return
        assert arg(1)==51 and arg(7)==144 and arg(8)==mask&0xfdff3fff
        tr=arg(2)
        q=[vec(arg(i),3) for i in [3,4,5,6]]
        p=vf(arg(3));dest=vf(arg(6));index=len(traces)
        blocked=0;fraction=1.;point=dest[:]
        if index in [1,3,5,7]:
            if profile=='short' and index in [1,7]:
                fraction=.25
                point=[x+fraction*(y-x) for x,y in zip(p,dest)]
        elif index==9:
            if profile!='drop':
                fraction=.25;point[2]=p[2]-.25
        elif profile!='miss':
            z={'flat':8.,'drop':4.,'below':4.,'above':11.,'rise':23.}.get(profile,5.+p[0]*.2-p[1]*.08)
            if profile=='edges' and index in (2,4):blocked=1
            if profile=='edges' and index==8:z=dest[2]
            if profile=='center' and index==0:blocked=1
            if profile=='rise' and index==2:z=-12.
            if profile=='rise' and index==4:z=35.
            fraction=(p[2]-z)/(p[2]-dest[2]);point[2]=z
        assert 0<=fraction<=1
        response=[bits(fraction),*[bits(x) for x in point],blocked]
        traces.append(dict(pc=hex(arg(0)),q=q,mask=arg(8),response=response))
        m.mem_write(tr,bytes(48));put(tr,*response[:4]);m.mem_write(tr+47,bytes([blocked]))
        ret(0)
    hook(source+0x100000,service);put(0x200a4834,source+0x100000)
    def observe(pc):
        if pc==0x200530c0:m.emu_stop()
        elif pc==0x2004d310:
            calls.append('refresh' if arg(1) else 'initial')
        elif pc==0x200595b0:calls.append('think6')
        elif pc==0x20059450:calls.append('enter6')
    for pc in (0x200530c0,0x2004d310,0x200595b0,0x20059450):hook(pc,observe)
    for index,(delta,profile) in enumerate([(0,profile),*tail]):
        calls=[];traces=[]
        before=snap()
        put(0x202db258,17000+delta)
        if index==0:
            m.reg_write(SI,a);m.reg_write(SP,stack);put(stack,end)
            m.emu_start(0x2004e170,end,count=1000000)
            assert m.reg_read(PC)==0x200530c0 and get(a+8)==6 and get(a+0xa0)==0
        else:
            m.reg_write(DI,a);m.reg_write(SP,stack);put(stack,0,end)
            m.emu_start(0x2005967d,end,count=100000)
            assert m.reg_read(PC)==end and m.reg_read(AX)==0
        after=snap()
        m.reg_write(SP,stack);put(stack,end,ent)
        m.emu_start(0x20051a30,end,count=10000)
        assert m.reg_read(PC) in [end,source+0x100000]
        controller=snap()
        if label!='attached_active':assert controller==after
        else:assert after['cells'][2]==100 and controller['cells']==[0,16200,0,*after['cells'][3:]]
        print(label,delta,len(traces),calls,vec(a+0x18c,3),vf(a+0x198))
        results.append(dict(label=label,profile=profile,entry=not index,delta=delta,mode=mode,attached=attached,
            mask=mask,origin=vec(ent+0xe0,3),yaw=get(ent+0xf0),before=before,after=after,controller=controller,calls=calls,traces=traces))
trial('slope',yaw=33.,tail=[(0,'rise'),(50,'above'),(450,'flat'),(500,'flat'),(550,'flat')])
trial('miss','miss',yaw=-90.)
trial('drop','drop')
trial('below','below')
trial('above','above')
trial('center','center')
trial('short','short',yaw=156.5,mask=0x0282c011)
trial('edges','edges')
trial('reenter',start=16100,duration=700,disabled=1)
trial('mode8',mode=8,tail=[(500,'flat')])
trial('attached',attached=1)
trial('exiting',start=16500,duration=-500)
trial('expired',start=16499,duration=-500)
trial('entering',start=16500,duration=500)
trial('settled',start=16499,duration=500)
trial('active',start=16500)

trial('held',mode=8,disabled=1,start=16500,duration=500,tail=[(0,'rise'),(499,'below'),(500,'short')])
trial('attached_active',attached=1,start=16200,duration=100)
trial('flat',profile='flat',yaw=-121.625,tail=[(0,'below'),(50,'below'),(100,'flat')])
receipt=dict(game=sha(game),fixed_engine=sha(image),prior_engine=sha(prior),cases=results)
(out/'REFERENCE.json').write_bytes((json.dumps(receipt,indent=1)+'\n').encode())
