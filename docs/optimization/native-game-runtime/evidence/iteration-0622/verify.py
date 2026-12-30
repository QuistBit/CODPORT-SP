"""Replay complete integer world sight in the original ENGINE and both builds."""
import sys
sys.dont_write_bytecode=True
from world_model import Layout, Retail, probe, row, sha, MASK, maps, mapper, w, pack
from collections import Counter
import struct,json,random

def fixtures():
    yields=[]
    def test(label,v,mask,a,b,expected):
        yields.append((label,row(v,mask,a,b),expected))
    down=((0,0,9),(0,0,-1))
    across=((6,6,9),(6,6,-1))
    for k in (0,-1,-2147483648,7,2147483647):
        for m,v in [(0,0),(1,2),(4,1),(8,3),(16,4),(32,5),(64,6)]:
            test('cold',k,m,*down,v)
    for v in (1,2,3):
        test('cached_brush',v,0,*down,v)
    for v in (4,5,6):
        test('surface_hit_rescan',v,0,*down,0)
        test('surface_hit_new_brush',v,1,*down,2)
        test('surface_miss',v,0,*across,1)
        test('bounds_miss',v,0,(10,0,9),(10,0,-1),1)
        test('separating_axis',v,0,(18,0,9),(0,17,-1),1)
    test('brush_miss_rescan',2,8,(-17,0,1),(-16,0,1),3)
    test('tilt_positive',0,8,(3,4,0),(3,4,0),0)
    test('tilt_negative',0,8,(-3,-4,0),(-3,-4,0),3)
    test('brush_end',0,4,(20,0,0),(10,0,0),0)
    test('brush_start',0,4,(10,0,0),(0,0,0),1)
    test('before_corner',0,4,(42.99998,23,0),(-7,-27,0),1)
    test('corner_entry_precision',0,4,(43,23,0),(-7,-27,0),1)
    test('after_corner',0,4,(43.00002,23,0),(-7,-27,0),0)
    test('curve_back',0,16,(0,0,-1),(0,0,1),0)
    test('terrain_front',0,64,*down,6)
    test('terrain_reverse',0,64,(0,0,-3),(0,0,-1),6)
    test('end_on_mesh',0,64,(0,0,3),(0,0,0),0)
    test('start_on_mesh',0,64,(0,0,0),(0,0,-1),0)
    test('bary_inside',0,64,(-2.0079,1,1),(-2.0079,1,-1),6)
    test('bary_outside',0,64,(-2.0081,1,1),(-2.0081,1,-1),0)
    test('curve_edge',0,16,(2,0,1),(2,0,-1),4)
    for x in (-10,-8,-6,-2.008,-2.0,-1.99999988,0,1.99999988,2,2.008,6,8,10):
        for y in (-2,0,2):
            for mask in (1,4,8,16,32,64):
                for a,b in [(8,-8),(-8,8),(0,0),(0.124999,0.12),(0.125001,-1)]:
                    test('edges',0,mask,(x,y,a),(x,y,b),None)
    rng=random.Random(243)
    for i in range(2600):
        m=[1,4,8,16,32,64,127,0][i%8]
        a,b=[tuple(rng.uniform(-15,15) for _ in range(3)) for _ in range(2)]
        test('oblique',rng.choice([0,0,0,-1,1,2,3,4,5,6,7]),m,a,b,None)
    return yields

def authored(layout):
    nb=len(layout.brushes)
    inputs=[]
    reg=[]
    for i,(cont,b,kind) in enumerate(layout.faces):
        xy=[(b[l]+b[l+3])*0.5 for l in range(2)]
        a,z=(*xy,b[5]+16),(*xy,b[2]-16)
        for start,end in [(a,z),(z,a)]:
            if cont&0x0280e091:reg.append(row(0,0,start,end))
            if cont&MASK:
                for old in [0,nb+i+1]:
                    name=('terrain' if kind else 'curve')+('_previous' if old else '_cold')
                    inputs.append((name,row(old,MASK,start,end),None))
    rng=random.Random(243)
    centers=[]
    for i,(cont,b) in enumerate(layout.brushes):
        if not cont&MASK:continue
        axis=i%3
        a=[(b[l]+b[l+3])*0.5 for l in range(3)]
        centers.append(a[:])
        z=a[:]
        a[axis]=b[axis]-8
        z[axis]=b[axis+3]+8
        inputs.append(('brush_cold',row(0,MASK,a,z),None))
        inputs.append(('brush_previous',row(i+1,MASK,a,z),None))
    for i in range(384):
        a,b=rng.sample(centers,2)
        s,z=[[x+rng.uniform(-128,128) for x in p] for p in (a,b)]
        inputs.append(('oblique',row(0,MASK,s,z),None))
        reg.append(row(0,0,s,z))
    return inputs,reg

def run(key):
    raw=probe('old',key,'geometry')
    for mode in ('plain','asan'):assert raw==probe(mode,key,'geometry')
    d=Layout(raw)
    inputs,reg=(fixtures(),[]) if key=='fixture' else authored(d)
    prior={}
    if reg:
        b=b''.join(reg)
        results=probe('old',key,'regression',b)
        assert len(results)==8*len(reg)
        for mode in ('plain','asan'):assert results==probe(mode,key,'regression',b)
        prior={'pairs':len(reg),'input':sha(b),'output':sha(results)}
    print('start',key,len(inputs),len(reg),flush=True)
    b=b''.join(data for label,data,control in inputs)
    fresh=probe('plain',key,'point',b)
    assert fresh==probe('asan',key,'point',b) and len(fresh)==len(inputs)*4
    retail=Retail(d)
    count=Counter()
    hits=Counter()
    checked=Counter()
    old=bytearray()
    differences=[]
    for i,(label,data,control) in enumerate(inputs):
        result,visits=retail.query(data)
        old+=pack('<I',result)
        count[label]+=1
        if not result:kind='clear'
        elif result<=len(d.brushes):kind='brush'
        else:kind='terrain' if d.faces[result-1-len(d.brushes)][2] else 'curve'
        hits[kind]+=1
        if key=='burnville' and i in (4590,5762):
            assert label=='curve_cold'
            control={4590:2167,5762:3396}[i]
        if control is not None:
            checked[label]+=1
            assert result==control,(key,i,label,result,control,visits)
            if label in {'cached_brush','surface_miss','bounds_miss','separating_axis'}:
                assert visits['bsp']==0
            else:assert visits['bsp']==1
            if label in {'bounds_miss','separating_axis'}:
                assert visits['bounds']==1 and visits['mesh']+visits['curve']==0
            if label=='surface_miss':assert visits['mesh']+visits['curve']==1
        candidate=struct.unpack_from('<I',fresh,4*i)[0]
        if candidate!=result:
            differences.append([i,label,result,candidate,visits])
            if len(differences)<=5:print('DIFFERENCE',key,differences[-1],flush=True)
        if i and i%5000==0:print('progress',key,i,flush=True)
    print('end',key,len(differences),hits,flush=True)
    assert not differences and old==fresh
    assert min(hits[k] for k in ('clear','brush','terrain','curve'))>0
    return dict(map_sha256=maps[key],geometry_counts=d.counts,geometry=sha(raw),
                queries=len(inputs),cases=count,controls=checked,visits=retail.count,
                input=sha(b),original=sha(old),candidate=sha(fresh),outcomes=hits,regression=prior)
if __name__=='__main__':
    results={k:run(k) for k in maps}
    data=(json.dumps({'engine':mapper.ENGINE_SHA256,'world':results},indent=2,sort_keys=True)+'\n').encode()
    report=w/'WORLD.json'
    if report.exists():assert report.read_bytes()==data
    else:report.write_bytes(data)
    print('PASS',sha(data))
