from pathlib import Path
from unicorn.x86_const import UC_X86_REG_ECX as CX
w=Path("build/native-game-runtime/iteration-0450")
ev=Path('docs/optimization/native-game-runtime/evidence')
driver=(ev/'iteration-0442/original.py').read_text(encoding="utf-8-sig").split("for both,expected")[0]
exec(driver.replace("for a in (G+0x42b00,END+128):","for a in ():").replace("put(E+0x13c,0x200c011)","put(E+0x13c,mask)"))
engine="4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02"
load(sys.argv[3],0x400000,engine)
from unicorn.x86_const import UC_X86_REG_EDX as DX
TRAP=END+256
AFTER=END+272
put(0x200a4834,TRAP);put(0x300657e8,TRAP)
put(0x30074814,0)
put(0x152bc58,E);put(0x152bc5c,0x400);put(E+0x400*7+0xf8,2047)
for va in (0x2012766c,0x20127aec,0x300d0b4c,0x300d0fcc):put(va,400)
assert [word(0x403e10+j*4) for j in (39,41)]==[0x402164,0x4021be]
assert [word(0x44b310+j*4) for j in (50,51)]==[0x44a6af,0x44a6e1]
def event(_,ip,size,unused):
    sp=cpu.reg_read(SP)
    def arg(k):return word(sp+4*k)
    def ret():
        cpu.reg_write(IP,arg(0));cpu.reg_write(SP,sp+4)
    if ip==TRAP:
        assert arg(1)==(51 if base==G else 41),arg(1)
        flow.append(arg(1))
        put(sp-8,AFTER);put(sp-4,sp+4)
        cpu.reg_write(SP,sp-8)
        cpu.reg_write(IP,0x44a2f0 if base==G else 0x401a50)
    elif ip==AFTER:
        cpu.reg_write(IP,arg(1));cpu.reg_write(SP,sp+8)
    elif ip==0x44e6c0:
        assert arg(5)==7 and [arg(k) for k in range(7,11)]==[1,0,0,0]
        flow.append("server")
    elif ip==0x41d380:
        assert cpu.reg_read(CX)==1 and arg(5)==0
        flow.append("client")
    elif ip==0x41cd60:
        assert cpu.reg_read(AX)==0 and arg(4)==0 and arg(5)==0x537e54 and arg(7)==1
        p=arg(1)
        start,lo,hi,end=map(vec,(arg(2),cpu.reg_read(DX),cpu.reg_read(CX),arg(3)))
        calls.append([start,lo,hi,end,arg(6)])
        flow.append("world")
        cpu.mem_write(p,bytes(48))
        dz=end[2]-start[2]
        f=ground if dz==-.25 else lift if dz==10 else back if -11<dz<-.25 else 1
        if dz==-.25:cpu.mem_write(p+47,bytes([solid]))
        floats(p,f)
        floats(p+4,*[a+f*(b-a) for a,b in zip(start,end)])
        floats(p+16,*normal)
        ret()
    elif ip==0x3001e960:
        assert arg(5)==7 and arg(6)==calls[-1][-1] and arg(7)==1
        assert [vec(arg(k)) for k in range(1,5)]==calls[-1][:4]
        flow.append("clip")
    elif ip in (0x41fe80,0x420390):
        flow.append("clip")
        ret()
for a in (TRAP,AFTER,0x44e6c0,0x41d380,0x41cd60,0x3001e960,0x41fe80,0x420390):
    cpu.hook_add(u.UC_HOOK_CODE,event,begin=a,end=a)
def setup(module,mode,custom=None):
    global mask,base,normal,ground,lift,back,solid,calls,flow
    base=module
    calls=[];flow=[]
    normal=(0,0,1)
    ground=lift=back=1
    solid=0
    init(mode)
    cpu.reg_write(BX,E)
    cpu.emu_start(0x200149bd,0x200149c7,count=2)
    mask=word(E+0x13c)
    assert mask==0x281c011
    if custom is not None:mask=custom
    floats(P+0x30c,-15,-15,0,15,15,72)
    for i,k in enumerate([11,40,60,8]):put(P+0x324+i*4,k)
    put(P+0x9c,7)
    if base==C:
        cpu.reg_write(CX,mode);cpu.reg_write(SP,STACK)
        cpu.emu_start(0x3001efec,0x3001f02e,count=64)
        assert cpu.reg_read(IP)==0x3001f02e
        cpu.mem_write(M+0x110,bytes(cpu.mem_read(0x30076928,16)))
        put(M+0x5c,word(0x30076874))
    step(base,1050)
    assert not calls and word(P+4)==mode
    assert [word(M+0x110+j*4) for j in range(3)]==[0x20042b00 if base==G else 0x3001ec30]*3
    assert word(M+0x5c)==(mask if mode==1 else 0x810011)
    assert word(P+0x9c)==7
    return word(M+0x5c)
for mode in (1,5):
    assert setup(G,mode)==setup(C,mode)
def run(module,params,custom=None):
    global calls,flow,lift,back,ground,solid,normal
    initial=setup(module,1,custom)
    lift,back,ground,solid=params
    put(P+4,0);put(P+12,0);put(P+0x54,8);put(P+60,800);floats(P+0x3bc,9,10,11)
    cpu.mem_write(M+24,bytes(3));floats(P+0x350,102,103,104)
    rows=[]
    for j,(want,yaw,pitch,normal) in enumerate([(2,0,0,(.6,0,.8)),(2,90,0,(.6,0,.8)),(1,90,0,(.6,0,.8)),(0,90,0,(.6,0,.8)),(2,-90,64,(0,.6,.8))]):
        calls=[];flow=[]
        floats(P+0xb0,pitch,yaw,0)
        put(M+8,[0,0x8000,0x4000][want]);put(M+4,1100+j*50)
        put(STACK,END);cpu.reg_write(SP,STACK)
        try:cpu.emu_start(base+locations['bounds'][int(base==C)],END,count=24000)
        except Exception:
            print(hex(cpu.reg_read(IP)),calls,flow)
            raise
        assert cpu.reg_read(IP)==END
        assert flow==([51,"server","world","clip"] if base==G else [41,"client","world","clip"])*len(calls),flow
        assert [x[-1] for x in calls]==[[0x810011]*2+[initial&~0xc000]*3,[],[initial&~0xc000],[initial&~0xc000],[0x810011]*2+[initial&~0xc000]*3][j],calls
        rows.append(dict(want=want,flags=word(P+12),position=vec(P+20),local=vec(P+0x3bc),before=vec(P+0x350),calls=calls))
        # Invoke actual post-ground operation after the stance entry query.
        addresses=(0x20127050,0x20127064,0x20127044,0x200076b0) if base==G else (0x300d0530,0x300d0544,0x300d0524,0x30006d60)
        put(addresses[0],int(j!=4));floats(addresses[1],*normal);floats(addresses[2],.05)
        put(STACK,END);cpu.reg_write(SP,STACK)
        cpu.emu_start(addresses[3],END,count=12000)
        assert cpu.reg_read(IP)==END
        rows[-1]["after"]=vec(P+0x350)
    return rows
result=[]
for group in json.loads((ev/'iteration-0449/original.json').read_bytes()):
    a=run(G,group['params'])
    b=run(C,group['params'])
    assert a==b
    for row,old in zip(a,group['steps']):
        for k in row:
            if k=='calls':assert [x[:4] for x in row[k]]==[x[:4] for x in old[k]]
            else:assert row[k]==old[k],(k,row[k],old[k])
    result.append(dict(params=group['params'],steps=a))
extra=run(G,result[0]['params'],0x203c011)
assert extra[0]['calls'][2][-1]==0x2030011
(w/'provider.json').write_bytes((json.dumps(dict(game=pins['game'],cgame=pins['cgame'],engine=engine,stock=result,custom=extra),separators=(',',':'))+'\n').encode())
print("PASS paired 48+48, custom 12, live/dead providers")
