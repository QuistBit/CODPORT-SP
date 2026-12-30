from pathlib import Path
w448=Path('build/native-game-runtime/iteration-0448')
previous=Path('docs/optimization/native-game-runtime/evidence/iteration-0442/coupled.py')
prefix=previous.read_text(encoding="utf-8-sig").split('for fixed,mode,prior_ms in')[0]
exec(prefix)
fields=(0x350,0x354,0x358,0x3bc,0x3c0,0x3c4)
cpu.mem_write(GAME,bytes(PS_SIZE))
for j,field in enumerate(fields):floats(GAME+field,j+13.25)
transfer(1050,False)
marker_bits=messages[-1]
markers=[vec(IN+field)[0] for field in fields]
assert markers==[13.25,14.25,15.25,0.,0.,0.]
cpu.mem_write(GAME,bytes(PS_SIZE))
for j,field in enumerate(fields[3:]):floats(GAME+field,j+16.25)
transfer(1050,False)
bits=messages[-1]
cpu.mem_write(GAME,bytes(PS_SIZE))
transfer(1050,False)
assert bits==messages[-1]
patched=script442[script442.index('def snapshot('):script442.index('assert get(A,10)')]
assert 'put(GAME+0xc8,60)' in patched
exec(patched.replace('put(GAME+0xc8,60)',"""put(GAME+0xc8,11)
    put(GAME+12,1)
    floats(GAME+0x350,body if dest==B else -body,0,0)
    floats(GAME+0x30c,-15,-15,0,15,15,72)
    for i,k in enumerate([11,40,60,8]):put(GAME+0x324+i*4,k)
    put(GAME+0xbc,11);floats(GAME+0xc0,11)"""))
def watch(_,ip,size,unused):
    if ip==0x3001ec30:
        sp=cpu.reg_read(SP)
        assert word(sp) in (0x3000280e,0x300028e1),hex(word(sp))
        p=word(sp+4)
        cpu.mem_write(p,bytes(48))
        floats(p,1)
        samples.append([vec(word(sp+8)),vec(word(sp+20))])
        cpu.reg_write(IP,word(sp));cpu.reg_write(SP,sp+4)
    else:
        entries.append([hex(ip),word(PS+12)&3,vec(PS+0x350)[0],vec(PS+0x40)[0],vec(0x300d0524)[0],len(samples)])
for ip in (0x30006710,0x30006470,0x300079b9,0x3001ec30):
    cpu.hook_add(UC_HOOK_CODE,watch,begin=ip,end=ip)
put(0x300d05ac,45)
put(0x300d0b4c,400);put(0x300d0fcc,400)
records=[]
for fixed,prior_ms,body in ((0,37,0),(1,37,0),(1,0,0),(1,8,0),(1,37,25)):
    entries=[];samples=[];angle_times=[]
    put(0x301e6dcc,fixed);put(0x300d0528,prior_ms)
    floats(0x300d0524,prior_ms*.001)
    draw('prone',1,1025)
    print(fixed,prior_ms,len(samples),angle_times,entries[0],measured[-1]['before_view'])
    records.append(dict(fixed=fixed,body=body,prior=prior_ms,intervals=angle_times,entries=entries,samples=samples,result=measured[-1]))
(w448/'coupled.json').write_bytes((json.dumps(dict(engine=reference['ENGINE_SHA256'],cgame=CG_SHA,markers=markers,marker_bits=marker_bits,baseline_bits=bits,rows=records),separators=(',',':'))+'\n').encode())
