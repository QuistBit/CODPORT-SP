from pathlib import Path
import hashlib,json,struct
ev=Path('docs/optimization/native-game-runtime/evidence')
source=ev/'iteration-0463/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('\nresults=[]')[0])
work=Path('build/native-game-runtime/iteration-0527')
from unicorn.x86_const import UC_X86_REG_EDI as DI
from collections import Counter
import random
def num(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def fl(x):return struct.unpack('<f',struct.pack('<I',x))[0]
def run_program(dev):
    code,nodes=seed(b'probe(){x=self GetClosestEnemySqDist();y=isdefined(x);} repeat(){x=self getClosestEnemySqDist(5);y=isdefined(x);}',dev)
    ent,actor=actor_state(0,100)
    for offset in (0x80,0xf8,0x68,0x6c,0x7c):put(0x200e9900+offset,get(0x8d88d0+offset))
    assert get(0x200e9980)==0x46a5a0 and get(0x200e997c)==0x46a580
    ss=actor+0x2000
    put(0x202db238,ss);put(ent+0x10c,ss);put(actor+4,ss)
    put(ss,ent,3)
    for j in range(1,36):put(ss+j*96+92,0xffffffff)
    def step(p):
        fp=m.reg_read(BP);off=get(fp+12)-heap;sp=get(fp+8)
        if code[off]==0x21:
            v,k=vec(sp,2)
            result.append([k,v if k else None])
    def entry(p):
        if p==0x200745f0:assert arg(1)==144 and get(0xa6cef8)==(method=='repeat')
        calls.append('%X'%p)
    hook(0x463887,step)
    for p in (0x200745f0,0x20073d90,0x20073dd0,0x46a5a0,0x20030780,0x46a580):hook(p,entry)
    rows=[]
    other=ent+712
    m.mem_write(other,bytes(712))
    put(other+0x10c,ss+96);put(other+0xe0,num(7),num(10),num(20))
    for method in ('probe','repeat'):
        for team in (0,1,2,3,4):
            for target in (0,1,2):
                result=[];calls=[]
                put(ss+4,team)
                put(ss+96,other,1 if team==2 else 2)
                put(ss+96+92,0 if target else 0xffffffff)
                put(actor+0x810+64,1 if target==2 else 0)
                tid=run(0x4693f0,144,0,nodes[method],0)&65535
                run(0x469560,tid)
                assert not get(0xa6cfc8) and get(0xa6cf90)==0xa68e70 and not get(0xa6cfd4)
                defined=team in (1,2)
                assert calls==['200745F0']+(['20073D90']+['20073DD0']*int(target!=0)+['46A5A0'] if defined else [])+['20030780','46A580'],calls
                expected=num(169 if target==2 else 1e8)
                assert result==[([4,expected] if defined else [0,None]),[5,int(defined)]],result
                rows.append(dict(method=method,team=team,target=target,locals=result,calls=calls))
    print('dev',dev,len(rows),sum(t['locals'][0][0]==0 for t in rows))
    return dict(dev=dev,compiled=sha(code),rows=rows)
sets=[run_program(k)for k in (0,1)]
assert sets[0]['rows']==sets[1]['rows']

def numeric():
    f=ev/'iteration-0526/original.py'
    prevSrc=f.read_bytes().replace(b'\r\n',b'\n')
    assert sha(prevSrc)==json.loads((f.parent/'MANIFEST.json').read_bytes())['files'][f.name]['sha256']
    old=sys.argv
    try:
        sys.argv=[old[0],old[3],old[1]]
        env={}
        exec(prevSrc.decode().split('def native_fields()')[0],env)
    finally:sys.argv=old
    reset=env['reset'];setentity=env['setentity'];clear=env['clearvm'];put=env['put'];body=env['body']
    ent=env['ent'];go=env['go'];get=env['get'];m=env['m'];rng=random.Random(827477)
    reset();put(env['sent'](1)+4,1);put(env['actor']+0x810+128,17)
    cases=[];sseDiff=0;singleDiff=0;storedDiff=0;pcDiff=0
    inputs=[((0,0,0),(0,0,0)),((0,0,0),(0,1e-10,0)),((128,0,0),(10000.0001,0,0)),
       ((-0.125,7,-0.5),(9999.875,7,-0.5)),((0,10,7),(10000000.,10,0)),((0,0,0),(0,8000.,6000.))]
    for j in range(178):
        x=[rng.uniform(-4100,4100) for i in range(6)]
        inputs.append((x[:3],x[3:]))
    def r(x):return fl(num(x))
    for a,b in inputs:
        ab=[num(x) for x in a];bb=[num(x)for x in b]
        put(body+0xe0,*ab);put(ent(145)+0xe0,*bb)
        x,y,z=[fl(t)-fl(s) for s,t in zip(ab,bb)]
        expected=num(min(1e8,(z*z+y*y)+r(x)*r(x)))
        alternate=num(min(1e8,(z*z+y*y)+x*x))
        all32=num(min(1e8,r(r(r(z)*r(z))+r(r(y)*r(y)))+r(r(x)*r(x))))
        allDiff=num(min(1e8,(r(z)*r(z)+r(y)*r(y))+r(x)*r(x)))
        values=[]
        for cw in (0x27f,0x37f):
            clear();m.reg_write(UC_X86_REG_FPCW,cw);go(0x200745f0,144)
            assert get(env['var']+12)==4
            values.append(get(env['var']+8))
        actual=values[0]
        if expected!=actual:print('diff',ab,bb,expected,values)
        assert expected==actual
        pcDiff+=values[0]!=values[1];sseDiff+=alternate!=actual;singleDiff+=all32!=actual;storedDiff+=allDiff!=actual
        cases.append([ab,bb,actual])
    print('numeric',len(cases),pcDiff,sseDiff,singleDiff,storedDiff)
    return dict(cases=cases,fpu_differences=pcDiff,all_double_mismatches=sseDiff,
        single_arithmetic_mismatches=singleDiff,stored_xyz_mismatches=storedDiff)
n=numeric()
data=dict(game=sha(game),engine=sha(image),vm=sets,numeric=n,
 scope='Synthetic program, actual compiler/interpreter and method, controlled entities, observations and time. Numeric witnesses use Unicorn x87 with explicit control word. No real-time hardware or real map controller claim.')
(work/'ORIGINAL.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
