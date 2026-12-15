from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0548')
prev=w/'game-fields/obj/wolf'
def pin(b):return {'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def put(name,b):
    if __name__=='verify':assert (w/name).read_bytes()==b,name
    else:(w/name).write_bytes(b)
parts={}
blocks=[]
for unit,key in [('sv_world','clipHandle_t SV_ClipHandleForEntity('),('sv_game','qboolean    SV_EntityContact(')]:
    path='src/server/'+unit+'.c'
    code=(w/'candidate-src'/path).read_bytes()
    assert code==(w.parent/'iteration-0520/candidate-src'/path).read_bytes()
    parts[path]=pin(code)
    text=code.decode().replace('\r\n','\n')
    p=text.index(key)
    blocks.append(text[p:text.index('\n}',p)+2])
put('real.inc',('\n'.join(blocks)+'\n').encode())
names=["cm_load","cm_patch","cm_polylib","cm_test","cm_trace","cm_v59","cod1_bsp","md4","q_math","q_shared","v59_curve_build","v59_load","v59_math","v59_narrow","v59_polylib","v59_query","cod1_collision"]
objects={}
for name in names:
    p=prev/(name+'.obj');data=p.read_bytes()
    obj=pin(data)
    dependencies=list((prev/'dependencies').glob(name+'.c.json'))
    assert len(dependencies)==1,name
    dep=dependencies[0]
    assert Path(json.loads(dep.read_bytes())['Data']['Source']).stem.lower()==name
    objects[name]=dict(obj=obj,deps=pin(dep.read_bytes()))
put('geometry.rsp','\n'.join('"game-fields\\obj\\wolf\\'+x+'.obj"'for x in names).encode())
put('engine-inputs.json',(json.dumps(dict(objects=objects,units=parts,glue=pin((w/'real.inc').read_bytes())),indent=1,sort_keys=True)+'\n').encode())
