"""Verify E0394 production compiler files, coupled component output and field spans."""
from pathlib import Path
import ast,json,hashlib
w=Path('build/native-game-runtime/iteration-0392')
e=Path('docs/optimization/native-game-runtime/evidence')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(name,obj):
    (w/name).write_bytes((json.dumps(obj,indent=2,ensure_ascii=False)+'\n').encode())
source=json.loads((w/'source.json').read_bytes())
stage=w/'candidate-src'
files={p.relative_to(stage).as_posix():pin(p.read_bytes()) for p in (stage/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1907
assert aggregate(files)==source['source_hash_set']
assert len(source['changed'])==8
assert source['source_hash_set']['sha256']=='8284da517af6c931685ef30f23128a8321ff2a2911259c56e07160fc82453772'
game=w/'game-checked'
root=(game/'obj/inputs').resolve()
inputs=set()
deps=list((game/'obj/game/dependencies').glob('*.json'))
assert len(deps)==60
for p in deps:
    data=json.loads(p.read_bytes())['Data']
    inputs.update(Path(k) for k in [data['Source'],*data['Includes']] if Path(k).is_relative_to(root))
used={p.relative_to(root).as_posix():pin(p.read_bytes()) for p in inputs}
assert all(used[k]==v==files[k] for k,v in source['changed'].items())
logs=list((game/'obj/game').glob('*.log'))
lines=[line for p in logs for line in p.read_bytes().splitlines() if b'warning C' in line]
assert not any(b'C4013' in line for line in lines)
plain=(w/'PLAIN.txt').read_bytes()
assert plain==(w/'ASAN.txt').read_bytes() and plain.count(b'origin_checks_per_clock=1')==6
assert plain.count(b'suspended_with_reserve=1 callbacks=2')==6 and b'PASS physical' in plain
assert b'PASS configured GAME ABI=78' in (w/'ABI_CHECKED.txt').read_bytes()
assert b'PASS fields=382 groups=7 distinct_mirrors=1' in plain and b'PASS category cases=6' in plain
assert len(json.loads((w/'ORIGINAL.json').read_bytes())['cases'])==6
assert not any(b'currentCategory' in p.read_bytes() for p in (stage/'src/game').rglob('*') if p.is_file())
source.update({"parent":"3cfe4123d4bdc669cb623b511b9e31178588cd12","translation_units":len(deps),"compiler_input_count":len(used),"compiler_input_hash_set":aggregate(used),
            "compiler_warnings":len(lines),"C4013":0,
            "logs":{p.name:pin(p.read_bytes()) for p in sorted(logs)},
            "artifacts":{k:pin((w/k).read_bytes()) for k in ['game-checked/bin/qagamex86.dll','plain/frame.exe',
                       'asan/frame.exe','frame_bodies.inc','frame_probe.c','session_probe.c','../iteration-0386/location_abi_probe.exe']}})
write('BUILD_INPUTS.json',source)
print('GAME',len(used),len(lines),source['artifacts']['game-checked/bin/qagamex86.dll'])
fields=next(ast.literal_eval(n.value) for n in ast.parse((e/'iteration-0389/verify_retail_prediction.py').read_bytes()).body
            if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='FIELDS')
parts=[
    (0x25c,4,'defaults.allocation.cell025c','teleport'),
    (0x260,4,'scriptedController.requestedCategory260','57230 / 57550 / 57580 -> 570D0'),
    (0x264,4,'nativeMode264','animation_motion'),
    (0x268,1,'scriptedController.nativeClass268','locomotion_select'),
    (0x269,1,'scriptedController.requestedClass269','57230 / 57550 / 57580 -> 570D0'),
    (0x26c,264,'defaults.lifeWords[66]','registry / animation_motion'),
    (0x134,4,'defaults.allocation.cell0134','immediate_host'),
    (0x138,12,'orientAngles138 and C1AIRecord angle projection','immediate_host'),
    (0x144,4,'C1AIRecord.cell0144','immediate_host'),
    (0x120,4,'defaults.allocation.cell0120','orientation'),
    (0x124,8,'nativeData.orientation.pitch and yaw','orientation / bg_cod1_actor_orientation14'),
    (0x12c,4,'nativeData.orientation.yawCopy','orientation / desired_angle'),
    (0x130,4,'orientWord130','opaque word, preserved by 54A60 and 54AA0'),
    (0x148,4,'desiredAngle148 and associated availability','desired_angle'),
    (0xe0,24,'r.currentOrigin and currentAngles plus nativeData.entity origin and angles','registry / animation_motion'),
    (0xfc,36,'nativeData.orientation lookforward, lookright and lookup','orientation')]
coverage={}
for kind,start,dest,size in fields:
    for i in range(size):
        assert start+i not in coverage
        coverage[start+i]=(kind,dest+i)
seen=set()
entries=[]
for start,size,target,anchor in parts:
    kind,dest=coverage[start]
    for i in range(size):
        assert start+i not in seen and coverage[start+i]==(kind,dest+i)
        seen.add(start+i)
    entries.append(dict(source=kind,offset=hex(start),backup=hex(dest),bytes=size,candidate=target,anchor=anchor))
assert seen==coverage.keys() and len(seen)==382
missing=sum(x['bytes'] for x in entries if not x['candidate'])
assert missing==0
write('FIELD_MAP.json',dict(scope='Component transfer including opaque +130. Its meaning and full method semantics are open.',
    original_transfer_bytes=len(seen),unmapped_bytes=missing,opaque_bytes=4,fields=entries))
print('Field map',len(seen),missing)
