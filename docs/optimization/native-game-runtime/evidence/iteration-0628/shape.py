from pathlib import Path
import sys,json,hashlib,struct,subprocess
prev=Path('docs/optimization/native-game-runtime/evidence/iteration-0627')
script=(prev/'contact.py').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(script).hexdigest()==json.loads((prev/'MANIFEST.json').read_bytes())['files']['contact.py']['sha256']
program=script.decode('utf-8-sig')
exec(program[:program.index('def game():')])
exec(program[program.index('import subprocess\ndef as32'):program.index('cases=list(buildCases())')])
exec(program[program.index('import os\nvc='):program.index('expected=[oracle')])
w=Path('build/native-game-runtime/iteration-0628')
def fbits(x):return struct.unpack('<I',pack('<f',x))[0]
def observeRadius(c,ip,size,ctx):
    global measured
    assert ip==0x41d568 and measured is None
    s=c.reg_read(SP)
    measured=(engine_contact.word(s+0x64),engine_contact.word(s+0x90),engine_contact.word(s+0x98))
engine_contact.cpu.hook_add(UC_HOOK_CODE,observeRadius,begin=0x41d568,end=0x41d568)
def shaped(pos,r=15,h=72):
    return [as32(as32(p)+d)for p,d in zip(list(pos)*2,(-r,-r,0,r,r,h))]
def widths(v):
    return [as32(v[k+3]-v[k])for k in range(3)]
def mids(v):
    return [as32(.5*(v[k]+v[k+3]))for k in range(3)]
def shapeScenes():
    spots=[(-113.026161,23.4464073,16.6912937),(23.4464073,-113.026161,16.6912937),
           (-128.140335,23.4464073,16.6912937),(-1022.0716,4874.372,-11),(-999.33,4896.32,-8)]
    assert widths(shaped(spots[0]))[:2]==[29.99999237060547,30]
    for r in damages:
        m=int(r['model'][1:]);b=bounds(r)
        assert not model(m)[9]
        center=mids(b)
        for pos in spots:
            v=shaped(pos)
            mid=mids(v)
            origin=[as32(mid[k]-center[k])for k in range(3)]
            yield 'center',(m,*v,*origin,0,0,0)
            for k,sign,delta in product(range(3),(-1,1),(-1,-.0001220703125,0,.0001220703125,1)):
                loc=origin[:]
                loc[k]=as32(v[k+(3 if sign<0 else 0)]-b[k+(3 if sign>0 else 0)]-sign*delta)
                yield 'edge',(m,*v,*loc,0,0,0)
def measure(c):
    global measured
    measured=None
    h=c[0]
    v=c[1:7]
    hit=engine_contact.overlap(h,c[1:4],c[4:7],c[7:10],c[10:13])
    mid=mids(v)
    x,z=as32(v[3]-mid[0]),as32(v[5]-mid[2])
    assert measured==(fbits(min(x,z)),fbits(x),fbits(z)),(measured,x,z)
    return hit
def server(mode,inputs):
    run=subprocess.run([w/mode/'test.exe',w.parent/'iteration-0344/pathfinder.bsp'],input=inputs,env=dep_env,capture_output=True,timeout=240)
    assert run.returncode==0 and not run.stderr,(mode,run.returncode,run.stderr[:300])
    assert len(run.stdout)==4*(len(inputs)//52+4)
    output=run.stdout[:-16]
    return [k[0]for k in struct.iter_unpack('<i',output)],struct.unpack('<4I',run.stdout[-16:])
cases=list(shapeScenes())
inputs=b''.join(pack('<i12f',*c)for kind,c in cases)
retail=[measure(c)for kind,c in cases]
assert len(cases)==7905 and sum(retail)==5048
info=Counter()
for (kind,c),value in zip(cases,retail):
    width=widths(c[1:7])
    lane='equal' if width[0]==width[1] else 'rounded'
    info[lane+('_hit'if value else '_miss')]+=1
assert info==dict(equal_hit=2087,equal_miss=1075,rounded_hit=2961,rounded_miss=1782)
orig=pin(pack('<%di'%len(retail),*retail))
stats={}
for mode in ('shape','shape-asan'):
    port,metrics=server(mode,inputs)
    assert metrics==(3162,4743,0,7905)
    assert port==retail
    stats[mode]=dict(calls=metrics[-1],native=metrics[0],exported_brush=metrics[1],results=orig)
p=w/'ROUNDED.json'
sample=shaped((-113.026161,23.4464073,16.6912937))
note=dict(map=digest,models=len(damages),tested=info,inputs=pin(inputs),server=stats,
          retail_radius_checks=len(retail),actual_width=widths(sample),
          results=orig,retail_scene=pin(raw_shape))
encoded=(json.dumps(note,indent=2,sort_keys=True)+'\n').encode()
if __name__!='verify'and not p.exists():p.write_bytes(encoded)
assert p.read_bytes()==encoded
print('rounded',info,orig)
