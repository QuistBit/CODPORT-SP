from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0548')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
skip={'gsc_fixture','gsc_session','g_cod1_entity_host','g_trigger','g_spawn'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==55
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
# Reuse both unchanged VM objects. Keep the actual original /sourceDependencies
# paths and compare all repository inputs against this physical candidate.
root=w.resolve()
prev=root.parent/'iteration-0546'
archive=Path('docs/optimization/native-game-runtime/evidence')/prev.name
expected=json.loads((archive/'BUILD_INPUTS.json').read_bytes())['components']
reused={}
for mode in ('plain','asan'):
    dst=root/mode
    if __name__!='verify':(dst/'deps').mkdir(parents=True,exist_ok=True)
    src=prev/mode
    inputs={}
    for unit in ('gsc_fixture','gsc_session'):
        dep='deps/'+unit+'.c.json'
        obj=unit+'.obj'
        names=(dep,obj)
        assert pin((src/obj).read_bytes())==expected[mode]['objects'][obj]
        for name in names:put(mode+'/'+name,(src/name).read_bytes())
        d=json.loads((src/dep).read_bytes())['Data']
        for k in [d['Source']]+d['Includes']:
            f=Path(k).resolve()
            if f.is_relative_to(prev):
                rel=f.relative_to(prev)
                assert rel.parts[0]=='candidate-src'
                inputs[rel.as_posix()]=pin(f.read_bytes())
                assert inputs[rel.as_posix()]==pin((root/rel).read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower()
    put(mode+'/vm.log',(src/'vm.log').read_bytes())
    reused[mode]=dict(objects=[expected[mode]['objects'][k+'.obj']for k in ('gsc_fixture','gsc_session')],
        inputs=len(inputs),digest=pin(json.dumps(inputs,sort_keys=True,separators=(',',':')).encode()))
assert reused['plain']['digest']==reused['asan']['digest']
put('reused.json',(json.dumps(reused,indent=2,sort_keys=True)+'\n').encode())

import runpy
engine=runpy.run_path(str(Path(__file__).parent/'geom.py'),run_name='verify')
ref=json.loads((w/'ORIGINAL.json').read_bytes())['records']
assert pin((w/'contacts.bin').read_bytes())==ref
dll=(w/'geometry/geometry.dll').read_bytes()
for mode in ('plain','asan'):put(mode+'/geometry.dll',dll)
