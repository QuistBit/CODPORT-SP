from pathlib import Path
import math,struct,json,hashlib
w=Path('build/native-game-runtime/iteration-0435')
data=(w/'samples.bin').read_bytes()
assert hashlib.sha256(data).hexdigest()==json.loads((w/'WORLD.json').read_bytes())['private_sha256']
def frame(f):
    x,y,z,p,yaw,r=f
    p,yaw,r=map(math.radians,(p,yaw,r))
    cp,cy,cr=map(math.cos,(p,yaw,r))
    sp,sy,sr=map(math.sin,(p,yaw,r))
    return (cp*cy,cp*sy,-sp,sr*sp*cy-cr*sy,sr*sp*sy+cr*cy,sr*cp,cr*sp*cy+sr*sy,cr*sp*sy-sr*cy,cr*cp,x,y,z)
def mul(a,b):
    return tuple(sum(a[i*3+k]*b[k*3+j] for k in range(3))+(b[9+j] if i==3 else 0) for i in range(4) for j in range(3))
def inv(a):
    t=tuple(a[3*j+i] for i in range(3) for j in range(3))+(0,0,0)
    return t[:9]+tuple(-x for x in mul(a,t)[9:])
def err(a,b):
    assert len(a)==len(b)
    return max(abs(x-y) for x,y in zip(a,b))
def split(xs,sizes):
    for k in sizes:
        yield xs[:k]
        xs=xs[k:]
    assert not xs
def wrap(x):
    while x>180:x-=360
    while x< -180:x+=360
    return x
peaks={};reverse={};counts={}
def compare(key,a,b):
    peaks[key]=max(peaks.get(key,0),err(a,b))
for row in struct.iter_unpack('<455f',data):
    for xs in split(row,[107]*4+[27]):
        if len(xs)==27:
            rot=mul(frame((171,-92,90,-17,77,11)),inv(basis))
            compare('rotation_only',xs[:12],rot[:9]+local[9:])
            if record:
                compare('detach_record',xs[12:24],delta)
                compare('detach_vector',xs[24:],tuple(sum(v*delta[3*i+k] for i,v in enumerate((1,2,-3))) for k in range(3)))
            continue
        flags,child,offset,parent,model,inverse,local,basis,delta,normal,prev,accum,coeff,pos,angles,final=split(xs,[5,6,6,6,12,12,12,12,12,6,3,3,3,3,3,3])
        target,implicit,record,i,height=map(float,flags)
        f=frame(parent)
        compare('parent',basis,mul(model,f))
        if not i:
            if record:compare('reference',inverse,inv(basis))
            compare('local',local,mul(frame(child),inv(basis)) if implicit else frame(offset))
        world=mul(local,basis)
        compare('world_position',world[9:],normal[:3])
        compare('world_axes',world[:9],frame(normal)[:9])
        if record:compare('reference_delta',delta,mul(inverse,basis))
        compare('player',pos,tuple(world[9+j]+height*world[6+j]-(height if j==2 else 0) for j in range(3)))
        compare('accum',final,tuple(accum[j]+coeff[j]*wrap(angles[j]-prev[j]) for j in range(3)))
        for key,x,y in [('tag_parent',basis,mul(f,model)),('child_parent',world,mul(basis,local))]:
            if err(x,y)>.01:reverse[key]=reverse.get(key,0)+1
        if err(model[:9],frame((0,)*6)[:9])>.01:counts[int(target)]=counts.get(int(target),0)+1
assert max(peaks.values())<0.0001
assert reverse=={'child_parent':48,'tag_parent':32} and counts=={2:16,7:16}
(w/'REFERENCE.json').write_bytes((json.dumps(dict(peak_absolute=peaks,reversed_mismatches=reverse,nontrivial_axes=counts),indent=2)+'\n').encode())
print(peaks,reverse,counts)
