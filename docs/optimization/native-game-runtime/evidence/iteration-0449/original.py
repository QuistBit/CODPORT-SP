from pathlib import Path
w=Path('build/native-game-runtime/iteration-0449')
driver=Path('docs/optimization/native-game-runtime/evidence/iteration-0442/original.py')
exec(driver.read_text(encoding="utf-8-sig").split('for both,expected')[0])
fraction=1
for va in (0x2012766c,0x20127aec,0x300d0b4c,0x300d0fcc):put(va,400)
def run(base,lift=1,back=1,ground=.5,solid=0):
    init(1)
    put(M+0x114,END+128)
    floats(P+0x30c,-15,-15,0,15,15,72)
    for i,k in enumerate([11,40,60,8]):put(P+0x324+i*4,k)
    step(base,1050)
    put(P+4,0);put(P+12,0);put(P+0x54,8);put(P+60,800);floats(P+0x3bc,9,10,11)
    cpu.mem_write(M+24,bytes(3))
    floats(P+0x350,102,103,104)
    put(M+0x5c,0x200c011)
    def cb(_,ip,size,unused):
        sp=cpu.reg_read(SP)-4
        p=word(sp+4)
        start,lo,hi,end=[vec(word(sp+k)) for k in (8,12,16,20)]
        calls.append([hex(word(sp)),start,lo,hi,end,word(sp+28)])
        cpu.mem_write(p,bytes(48))
        dz=end[2]-start[2]
        f=ground if dz==-.25 else lift if dz==10 else back if -11<dz<-.25 else 1
        if dz==-.25:cpu.mem_write(p+47,bytes([solid]))
        floats(p,f)
        floats(p+4,*[a+f*(b-a) for a,b in zip(start,end)])
        floats(p+16,*normal)
    hooks=[]
    for addr in [G+0x42b00,END+128]:
        hooks.append(cpu.hook_add(u.UC_HOOK_CODE,cb,begin=addr,end=addr))
    rows=[]
    for j,(want,yaw,pitch,normal) in enumerate([(2,0,0,(.6,0,.8)),(2,90,0,(.6,0,.8)),(1,90,0,(.6,0,.8)),(0,90,0,(.6,0,.8)),(2,-90,64,(0,.6,.8))]):
        calls=[]
        floats(P+0xb0,pitch,yaw,0)
        put(M+8,[0,0x8000,0x4000][want]);put(M+4,1100+j*50)
        put(STACK,END);cpu.reg_write(SP,STACK)
        try:cpu.emu_start(base+locations['bounds'][int(base==C)],END,count=12000)
        except Exception:
            print(hex(cpu.reg_read(IP)),calls)
            raise
        assert cpu.reg_read(IP)==END
        before=vec(P+0x350)
        # Invoke actual post-ground operation after the stance entry query.
        addresses=(0x20127050,0x20127064,0x20127044,0x200076b0) if base==G else (0x300d0530,0x300d0544,0x300d0524,0x30006d60)
        put(addresses[0],int(j!=4));floats(addresses[1],*normal);floats(addresses[2],.05)
        put(STACK,END);cpu.reg_write(SP,STACK)
        cpu.emu_start(addresses[3],END,count=12000)
        assert cpu.reg_read(IP)==END
        rows.append(dict(want=want,yaw=yaw,pitch=pitch,normal=normal,flags=word(P+12),position=vec(P+20),local=vec(P+0x3bc),before=before,after=vec(P+0x350),calls=[x[1:] for x in calls]))
    for h in hooks:cpu.hook_del(h)
    return rows
result=[]
for params in [(1,1,.5,0),(.5,.75,.5,0),(1,1,1,0),(1,1,.5,1)]:
    a=run(G,*params)
    b=run(C,*params)
    assert a==b,[(u['before'],u['after'],v['before'],v['after']) for u,v in zip(a,b) if u!=v]
    result.append(dict(params=params,steps=a))
    print(params,[row['local'] for row in a])
(w/'original.json').write_bytes((json.dumps(result,separators=(',',':'))+'\n').encode())
