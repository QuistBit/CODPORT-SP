from pathlib import Path
w=Path('build/native-game-runtime/iteration-0448')
driver=Path('docs/optimization/native-game-runtime/evidence/iteration-0442/original.py')
source=driver.read_text(encoding="utf-8-sig").split('for both,expected')[0]
assert source.count('bytes([80,41,20])')==1
exec(source.replace('bytes([80,41,20])','bytes(axes)'))
for va in (0x2012766c,0x20127aec,0x300d0b4c,0x300d0fcc):put(va,400)
for va in (0x30059d20,0x30059eb4,0x30059eb0,0x30059cc0,0x30059eac,0x30059ea8,0x30059f20,0x30059fd8,0x30059fdc,0x30059fe0):print(hex(va),vec(va)[0])
for va in (0x201270cc,0x300d05ac):put(va,45)
def trace(_,ip,size,unused):
    sp=cpu.reg_read(SP)-4
    start,end=vec(word(sp+8)),vec(word(sp+20))
    p=word(sp+4)
    assert vec(word(sp+12))==[-6]*3 and vec(word(sp+16))==[6]*3
    assert word(sp+28)==0x810011 and word(sp+24)==0
    assert route[-1][0]=='angles'
    f,solid=profile[len(calls)%2]
    floats(p,f)
    cpu.mem_write(p+4,bytes(0x2c))
    f=vec(p)[0] # both components construct endpos from the same materialized fraction
    floats(p+4,*[a+f*(b-a) for a,b in zip(start,end)])
    cpu.mem_write(p+46,bytes([solid&1,solid>>1]))
    calls.append([start,end])
def query(_,ip,size,unused):
    sp=cpu.reg_read(SP)
    events.append(['query',word(P),vec(sp+12),vec(P+0x350)[0]])
def entry(_,ip,size,unused):
    events.append([sites[ip],word(P),vec(P+0x350)[0],vec(P+0x3bc),vec(P+0xb0),word(P+0x4c),vec(P+0x40)[0],word(P+16)])
for va in (G+0x42b00,END+128):cpu.hook_add(u.UC_HOOK_CODE,trace,begin=va,end=va)
for va in (G+0x2b60,C+0x26c0):cpu.hook_add(u.UC_HOOK_CODE,query,begin=va,end=va)
for va,name in sites.items():
    if name in ('angles','lean','bound','timer','adjacent'):
        cpu.hook_add(u.UC_HOOK_CODE,entry,begin=va,end=va)
fraction=1
def run(base,yaw=0,moving=1,first=.5,second=.5,solid=0,held=0,mode=1,fixed=0,span=50,body=0,auto=0,ground=8,limit=45):
    global calls,events,profile,axes
    for va in (0x201270cc,0x300d05ac):put(va,limit)
    axes=[80,41,20] if moving else [0,0,20]
    profile=[(first,solid&3),(second,solid>>2)]
    calls=[];events=[]
    init(mode)
    for va in (0x20126a8c,0x300cff6c):put(va,auto)
    put(M+0x114,END+128)
    floats(P+0x30c,-15,-15,0,15,15,72)
    for i,k in enumerate([11,40,60,8]):put(P+0x324+i*4,k)
    floats(P+0xc0,11);put(P+0xbc,11);put(P+0xc8,11)
    floats(P+0x350,body,0,0)
    floats(P+0x3bc,9,10,11)
    put(P+0x54,ground)
    out,seen=step(base,1000+span,angles=(8192,(yaw-512)&65535,0),flags=1|(0x4000 if held else 0),buttons=0x1000,fixed=fixed)
    return dict(calls=calls,events=events,order=[k for k,v in seen],final=[out['view'],out['delta'],out['lean'],out['flags'],vec(P+0x350),vec(P+0x3bc)])
cases=[dict(yaw=16384,**opts) for opts in ({},{'first':1,'second':1},{'first':0,'second':0},{'first':.75,'second':.125},{'first':.125,'second':.75},{'first':.25,'second':.375},{'solid':1},{'solid':2},{'solid':4},{'solid':8},{'solid':15},{'moving':0},{'held':1},{'mode':5},{'fixed':8},{'span':100},{'ground':2047},{'moving':0,'auto':1})]
cases += [dict(yaw=y,moving=m,body=b,auto=t) for y,m,b,t in [(0,1,0,0),(32768,1,0,0),(49152,1,0,0),(128,1,0,0),(0,1,179,0),(32768,1,-179,0),(32768,1,179,0),(8192,0,0,0),(8192,0,0,1),(7190,0,0,1),(7200,0,0,1),(7282,0,0,1),(8200,0,0,0),(16384,1,24.5,0),(0,1,-100,0)]]
cases+=[dict(yaw=49152,limit=30,span=17,body=-25,first=.58,second=.72),
        dict(yaw=15515,limit=70,body=24,span=25,first=.33,second=.66),
        dict(yaw=35421,limit=60,auto=1,held=1,fixed=8,span=24),
        dict(yaw=32767,limit=60,body=170,first=.9,second=.275,span=66),
        dict(yaw=32768,body=179,auto=1,fixed=8,span=24),
        dict(yaw=62000,limit=30,first=.125,second=.275,span=33)]
rows=[]
for j,case in enumerate(cases):
    a=run(G,**case);b=run(C,**case)
    if a!=b:print('DIFF',j,a['final'],b['final'],a['calls']==b['calls'])
    assert a==b
    if j>=33:print(j,len(a['calls']),a['final'][0][1],a['final'][1][1],a['final'][-2][0],a['final'][-1],a['final'][2])
    rows.append([case,a])
(w/'original.json').write_bytes((json.dumps(rows,separators=(',',':'))+'\n').encode())
