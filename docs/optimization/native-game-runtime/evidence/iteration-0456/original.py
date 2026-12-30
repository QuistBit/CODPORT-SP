from pathlib import Path
w=Path('build/native-game-runtime/iteration-0456')
ev=Path('docs/optimization/native-game-runtime/evidence')
src=(ev/'iteration-0442/original.py').read_text(encoding="utf-8-sig")
exec(src.split('def step(')[0])
def cvars():
    result={}
    for module,base,addresses in [('game',G,[0x201270cc,0x20126a8c,0x20294c8c,0x202bd46c,0x20293bac]),('cgame',C,[0x300d05ac,0x300cff6c])]:
        data=bytes(cpu.mem_read(base,0xc0000 if module=='game' else 0x70000))
        def string(addr):
            assert base<addr<base+len(data)
            return data[addr-base:addr-base+100].split(b'\0')[0].decode('ascii')
        for address in addresses:
            key=struct.pack('<I',address-12)
            for i in range(0,len(data)-12,4):
                if data[i:i+4]==key:
                    a=base+i
                    result[hex(address)]=[hex(a),string(word(a+4)),string(word(a+8)),word(a+12)]
    return result
metadata=cvars()
assert len(metadata)==7
assert metadata['0x20293bac'][1:]==['g_playerTrailTime','500',512]
put(0x20293bac,500)
from unicorn.x86_const import UC_X86_REG_ECX as CX
T=0x2012560c
def readtrail():
    return [word(T),word(T+4),vec(T+8),vec(T+20),word(T+32),word(T+36)]
def history(_,ip,size,unused):
    if ip==0x20073f80:
        assert word(cpu.reg_read(SP)+4)==P
        order.append('trail')
    else:
        assert cpu.reg_read(AX)==U+0x400
        order.append('eye')
for a in (0x20073f80,0x200732f0):cpu.hook_add(u.UC_HOOK_CODE,history,begin=a,end=a)
def reset():
    cpu.mem_write(T,b'\xa5'*40)
    cpu.reg_write(SP,STACK)
    cpu.emu_start(0x200740c0,0x200740cf,count=32)
    assert bytes(cpu.mem_read(T,40))==bytes(40)
def previous():
    put(STACK,END)
    for r,val in ((AX,U+0x400),(CX,U+128),(DI,U+144),(SP,STACK)):cpu.reg_write(r,val)
    cpu.emu_start(0x20074060,END,count=128)
    assert cpu.reg_read(IP)==END
    return [vec(U+128),word(U+144)]
for v in [0x201270cc,0x20126a8c,0x300d05ac,0x300cff6c]:
    put(v,int(metadata[hex(v)][2]))
assert [word(k) for k in (0x201270cc,0x20126a8c,0x300d05ac,0x300cff6c)]==[85,1,85,1]
services={0x20001a10:'pack',0x20012070:'events',END+256:'link',0x20011e10:'area',0x20011c10:'touch',0x20011b00:'impact',0x200122f0:'timerEnd'}
put(0x200a4834,END+256)
def adjacent(_,ip,size,unused):
    sp=cpu.reg_read(SP)
    if ip==0x20008580:
        m=cpu.reg_read(SI)
        assert word(m)==P and cpu.mem_read(m+4,88)==cpu.mem_read(P+0x73e4,88)
        assert vec(P+0x746c)==vec(P+20)
        assert [word(m+x) for x in (0x110,0x114,0x118,0x11c)]==[0x20042b00]*3+[0x20042c70]
        entry.extend([word(P),word(m+4),word(m+48),word(P+4),word(m+0x5c),word(m+0x108),word(m+0x10c),word(P+12)])
        return
    order.append(services[ip])
    if ip==0x20001a10:
        assert cpu.reg_read(AX)==E and word(sp+4)==word(P) and word(sp+8)==1
        floats(E+32,*[float(int(x)) for x in vec(P+20)])
    if ip==END+256:
        assert word(sp+4)==66 and word(sp+8)==E
        assert vec(E+0xe0)==vec(E+32)
        bounds.extend([*vec(E+0xac),*vec(E+0xb8)])
    if ip==0x20011b00:
        assert vec(E+0xe0)==vec(P+20) and vec(E+0xec)==[0,vec(P+0xb0)[1],0]
        assert word(sp+4)==0
    cpu.reg_write(IP,word(sp));cpu.reg_write(SP,sp+4)
for ip in (*services,0x20008580):
    cpu.hook_add(u.UC_HOOK_CODE,adjacent,begin=ip,end=ip)
def execute(label,mode=1,now=17000,cmd=17000,prior=16950,fixed=0,pers=0,held=0,connected=2,crouch=0,clear=True,shift=0):
    global route,entry,order,bounds
    route=[];entry=[];order=[];bounds=[]
    if clear:reset()
    init(mode)
    cpu.reg_write(BX,E)
    cpu.emu_start(0x200149bd,0x200149c7,count=2)
    assert word(E+0x13c)==0x281c011
    floats(P+0x30c,-15,-15,0,15,15,72)
    for i,k in enumerate([11,40,60,8]):put(P+0x324+i*4,k)
    put(E+0x10c,U+0x400);put(U+0x400,E);put(0x2012fb8c,U+0x400)
    floats(E+0xe0,80+shift,100,126)
    put(E+0x104,P);put(E+0x294,E+0x400)
    put(0x202db258,now);put(0x20294c8c,8);put(0x202bd46c,fixed)
    put(P+0x73e0,connected);put(P+0x73e4,cmd);put(P+0x7410,prior)
    put(P+0x743c,pers);put(P+0x744c,held);put(P+0x74a0,20000)
    put(P,prior);put(P+16,20);put(P+12,0x200|(2 if crouch else 0)|(0 if held else 0x4000))
    floats(P+20,80.25,100.75,174.5);floats(P+32,0,0,0)
    floats(P+0x48,0,0,0);floats(P+0xb0,0,0,0);floats(P+0x364,0,0,0)
    height=8 if mode==5 else 40 if crouch else 60
    put(P+0xbc,height);floats(P+0xc0,51 if mode==5 else height);put(P+0xc8,height)
    put(STACK,END)
    for r,val in ((SP,STACK),(AX,E),(CW,0x27f),(TAG,0xffff)):cpu.reg_write(r,val)
    try:cpu.emu_start(0x20012430,END,count=300000)
    except Exception:
        print(label,hex(cpu.reg_read(IP)),order,entry,[n for n,_ in route][-10:])
        raise
    assert cpu.reg_read(IP)==END and cpu.reg_read(SP)==STACK+4
    steps=[s['time'] for n,s in route if n=='adjacent']
    assert bool(entry)==bool(steps)
    if entry:
        assert entry[3]==mode and entry[4]==(0x281c011 if mode==1 else 0x810011)
        assert bool(entry[-1]&0x4000)==bool(held)
        assert order==['trail']+(['eye'] if 'eye' in order else [])+['pack','events','link']+(['area','touch'] if mode==1 else [])+['impact']+(['timerEnd'] if mode==1 else [])
    result=dict(trail=readtrail(),previous=previous(),case=label,entry=entry,times=steps,order=order,bounds=bounds,final=word(P),eye=vec(P+0xc0)[0],timer=word(P+16))
    print(label,steps[-3:],order,result['previous'])
    return result
rows=[execute('live',fixed=1),execute('dead',5,fixed=1),execute('rise',fixed=1,crouch=1),
      execute('equal',cmd=16950),execute('minus100',cmd=16850),execute('minus101',cmd=16849),
      execute('future',cmd=17444),execute('past',cmd=14000),execute('clientFixed',pers=1,cmd=16999),
      execute('held',held=1),execute('unconnected',connected=1)]
series=[]
last=0
for k,tick in enumerate((500,501,502,1001,1002,1002,1503)):
    cmd=tick+(1 if k==5 else 0)
    part=execute('history'+str(k),now=tick,cmd=cmd,prior=last,fixed=0,clear=not k,shift=10*k)
    last=cmd
    series.append(part)
assert [s['trail'][0] for s in series]==[0,501,501,501,1002,1002,1503]
assert [s['previous'][1] for s in series]==[0,0,0,0,501,501,1002]
assert series[4]['previous']==[[90.,100.,186.],501] and series[-1]['previous']==[[120.,100.,186.],1002]
(w/'original.json').write_bytes((json.dumps(dict(game=pins['game'],cgame=pins['cgame'],metadata=metadata,rows=rows,series=series),indent=2)+'\n').encode())
