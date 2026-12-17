from original import (Server,Scene,probe,req,target,origin,high,low,zero,MASK,NONE,sha,w,pack,maps)
import struct,json,random,sys,runpy
from collections import Counter
from pathlib import Path

def cases():
    trials=[]
    def test(name,targets,answer=None,visits=None,**kwargs):
        trials.append((name,req(targets,**kwargs),answer,visits))
    test('empty',[],0,[])
    test('block',[target()],-1,[12])
    test('mask_miss',[target(mask=8)],0,[12])
    test('no_pass',[target(slot=0)],-1,[0],passes=(NONE,NONE))
    test('ignore_observer',[target(slot=536)],0,[536])
    test('ignore_player',[target(slot=0)],0,[0])
    test('observer_child',[target(owner=536)],0,[12])
    test('player_child',[target(owner=0)],0,[12])
    test('observer_sibling',[target(owner=8)],0,[12],owners=(8,NONE))
    test('player_sibling',[target(owner=8)],0,[12],owners=(NONE,8))
    test('absent_owner',[target(owner=NONE)],-1,[12])
    test('transformed_none',[target(owner=-1)],0,[12])
    test('owner_self',[target(slot=8)],-1,[8],owners=(8,NONE))
    test('owner_other',[target(owner=8)],-1,[12],owners=(7,9))
    test('old_dynamic',[target()],-1,[12],previous=-1)
    test('old_surface_miss',[target()],1,[],previous=4)
    test('world_first',[target(org=zero)],2,[],start=(0,0,9),end=(0,0,-1))
    test('previous_brush',[target(org=zero)],3,[],start=(0,0,9),end=(0,0,-1),previous=3)
    test('stationary',[target()],-1,[12],start=origin,end=origin)
    test('stationary_player',[target(slot=0)],0,[0],start=origin,end=origin)
    test('translated_capsule',[target(flags=512,mins=(-2,-2,-1),maxs=(2,2,7))],-1,[12])
    test('squat_capsule',[target(flags=512,mins=(-2,-2,-1),maxs=(2,2,1))],0,[12],
         start=(1012,1.5,0),end=(988,1.5,0))
    test('squat_box',[target(mins=(-2,-2,-1),maxs=(2,2,1))],-1,[12],
         start=(1012,1.5,0),end=(988,1.5,0))
    test('order_stop',[target(8,node=1,org=(1006,0,0)),target(9,node=2),target(10)],-1,[8])
    test('order_pass',[target(8,node=1),target(9,node=2),target(10)],-1,[8,9],passes=(8,0))
    test('whole_ray',[target(8,node=1,org=(994,0,0))],-1,[8])
    skip=[target(10+j,node=j,org=(1000,50,0))for j in range(7)]
    test('positive_to_negative',skip,0,[13,11,15,12,10])
    test('negative_to_positive',skip,0,[15,12,13,11,10],start=low,end=high)
    test('both_on_split',skip,0,[13,11,10],start=origin,end=origin)
    test('end_on_split',skip,0,[15,12,10],start=low,end=origin)
    test('start_on_split',skip,0,[15,12,10],start=origin,end=low)
    test('children_then_parent',skip+[target(38)],-1,[13,11,15,12,10,38])
    test('parent_miss',skip,0,[13,11,16,12,10],start=(1012,3,0),end=(988,-3,0))
    for model,mask in [(1,1),(2,16),(2,32),(3,64)]:
        for angles in [zero,(0,90,0),(90,0,0),(60,110,15)]:
            for z in [(9,-1),(-1,9)]:
                test('inline', [target(model=model,mask=mask,angles=angles)],None,[12],
                     start=(1000,0,z[0]),end=(1000,0,z[1]),mask=mask)
    for flags in (0,512):
        for x in (42.99998,43,43.00002):
            test('corner',[target(flags=flags,mins=(-10,-10,-10),maxs=(10,10,10),org=(0,1000,0))],
                 int(x>43)-1,[12],start=(x,1023,0),end=(-7,973,0))
    rng=random.Random(243)
    for i in range(2600):
        a,b=[(1000+rng.uniform(-30,30),rng.uniform(-20,20),rng.uniform(-18,18))for _ in range(2)]
        if i%7==0:a=(1000,a[1],a[2])
        if i%5==0:b=(b[0],0,b[2])
        if i%13==0:b=a
        ts=[]
        for j in range(1+i%9):
            c=[1000+rng.uniform(-16,16),rng.uniform(-12,12),rng.uniform(-6,6)]
            mn,mx=[tuple(sign*rng.uniform(0.1,10)for _ in range(3)) for sign in (-1,1)]
            ts.append(target(10+j,owner=rng.choice([536,0,NONE,NONE,NONE,7,9]),node=rng.randrange(7),
                      flags=512 if (i+j)%2 else 0,mask=(8 if j==3 else MASK),org=c,mins=mn,maxs=mx))
        test('mixed',ts,start=a,end=b,owners=(rng.choice([NONE,7]),rng.choice([NONE,9])))
    return trials

def embedded(d):
    from math import sin,cos,radians
    far=(100000,100000,50000)
    def rotate(p,angles):
        a,b,c=map(radians,angles)
        x,y,z=p
        u,v=y*cos(c)-z*sin(c),y*sin(c)+z*cos(c)
        r=x*cos(a)+v*sin(a)
        return (far[0]+r*cos(b)-u*sin(b),far[1]+r*sin(b)+u*cos(b),far[2]+v*cos(a)-x*sin(a))
    stack=[]
    for i,m in enumerate(d.models[1:],1):
        category='brush' if m[11] else 'surface'
        assert (not m[9])!= (not m[11])
        p=[(m[j]+m[j+3])*.5 for j in range(3)]
        for angles in [zero,(0,90,0),(90,0,0),(-34,78,13)]:
            for axis in range(3):
                a=p[:]
                b=p[:]
                a[axis]=m[axis]-12
                b[axis]=m[axis+3]+12
                for mask in (MASK,0xffffffff):
                    label=category+('_straight' if angles==zero else '_rotated')+('_view' if mask==MASK else '_all')
                    x=req([target(model=i,mask=0xffffffff,org=far,angles=angles)],
                          start=rotate(a,angles),end=rotate(b,angles),mask=mask,split=far[0])
                    stack.append((label,x,None,[12]))
    return stack

def run(k):
    raw=probe('plain',k,'geometry')
    assert raw==probe('asan',k,'geometry')
    scene=Scene(raw)
    server=Server(scene)
    tests=cases() if k=='fixture' else embedded(scene)
    print('start',k,len(tests),flush=True)
    inputs=b''.join(t[1] for t in tests)
    answers=probe('plain',k,'point',inputs)
    assert len(answers)==72*len(tests) and answers==probe('asan',k,'point',inputs)
    count=Counter()
    outcome=Counter()
    blocked=Counter()
    observed=bytearray()
    differences=[]
    fixed=0
    visited=0
    for i,(category,x,expected,order) in enumerate(tests):
        v,steps,change=server.execute(x)
        if expected is not None:
            assert v==expected,(k,i,category,v,expected)
            fixed+=1
        if order is not None:
            assert steps==order,(k,i,category,steps,order)
            visited+=1
        if k!='fixture':assert change['inline']==1
        count[category]+=1
        if v==-1:blocked[category]+=1
        outcome['entity' if v==-1 else 'world' if v>0 else 'clear']+=1
        assert v>=-1
        b=pack('<18i',v,len(steps),*steps,*([0]*(16-len(steps))))
        observed+=b
        if b!=answers[i*72:(i+1)*72]:
            c=struct.unpack_from('<18i',answers,i*72)
            differences.append([i,category,v,steps,c[:c[1]+2]])
            if len(differences)<=5:print('DIFFERENCE',differences[-1],flush=True)
        if i and i%5000==0:print('progress',k,i,flush=True)
    print('end',k,len(differences),outcome,flush=True)
    assert not differences and observed==answers
    assert server.count['candidate']==sum(struct.unpack_from('<i',observed,i*72+4)[0]for i in range(len(tests)))
    return dict(map_sha256=maps[k],geometry=sha(raw),models=len(scene.models)-1,queries=len(tests),
                fixed_results=fixed,fixed_sequences=visited,visits=server.count,cases=count,hits=blocked,
                outcomes=outcome,input=sha(inputs),original=sha(observed),candidate=sha(answers))

def replay(k):
    # All E0624 inputs take the SERVER route here. The expected bytes
    # are the pinned E0624 retail and volume transcripts.
    d=Path('docs/optimization/native-game-runtime/evidence/iteration-0622')
    pinned=json.loads((d/'MANIFEST.json').read_bytes())['files']
    for name in ['verify.py','WORLD.json','world_model.py']:
        assert sha((d/name).read_bytes().replace(b'\r\n',b'\n'))==pinned[name]['sha256']
    prev=json.loads((d/'WORLD.json').read_bytes())['world'][k]
    v=runpy.run_path(str(d/'verify.py'))
    if k=='fixture':
        inputs,reg=v['fixtures'](),[]
    else:inputs,reg=v['authored'](Scene(probe('plain',k,'geometry')))
    b=b''.join(data for label,data,control in inputs)
    assert sha(b)==prev['input']
    query=b''.join(data+pack('<4ifi',536,0,NONE,NONE,0,0)for label,data,control in inputs)
    for mode in ('plain','asan'):
        results=probe(mode,k,'point',query)
        assert len(results)==72*len(inputs)
        assert all(results[p+4:p+72]==bytes(68) for p in range(0,len(results),72))
        assert sha(b''.join(results[p:p+4] for p in range(0,len(results),72)))==prev['original']
        if reg:
            b=b''.join(reg)
            assert sha(b)==prev['regression']['input']
            assert sha(probe(mode,k,'regression',b))==prev['regression']['output']
    print('world',k,len(inputs),len(reg),flush=True)
    return dict(cases=len(inputs),results=prev['original'],regression=prev['regression'])
if __name__=='__main__':
    old={k:replay(k) for k in maps}
    new={k:run(k) for k in maps}
    b=(json.dumps({'server':new,'world':old},sort_keys=True,indent=2)+'\n').encode()
    report=w/'SERVER.json'
    if report.exists():assert b==report.read_bytes()
    else:report.write_bytes(b)
    print('PASS',sha(b))
