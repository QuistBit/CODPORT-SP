from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0428').resolve()
s=w.parent/'iteration-0427/clock/candidate-src'
e=Path(__file__).resolve().parent
def read(name):return json.loads((w/name).read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def digest(o):return pin(json.dumps(o,separators=(',',':'),sort_keys=True).encode())
prior=read('../iteration-0427/clock/BUILD_INPUTS.json')
source={p.relative_to(s).as_posix():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert digest(source)==prior['source']['source_hash_set']
assert digest(source)['sha256']=='d439d5f3276416e035054b14d9e4566e9cf831fc3e8ad02b9149d720b98deb00'
for script in ('extract.py','make_frame.py'):
    path=e/script
    exec(path.read_text(encoding="utf-8-sig"),{'__file__':str(path),'__name__':'verify'})
original=read('ORIGINAL.json')
first=read('SCHEDULE.json')
last=read('PLACEMENT.json')
assert original['game']==first['game']==last['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert len(original['cases'])==36 and len(first['cases'])==8 and len(last['cases'])==6
report=dict(experiment='E0430',parent='af94e7961ffb378eefdc2f1f9331f3c09ed6006c',source=digest(source),
  original_sha256=original['game'],components={},local_inputs={},binary={},measurements={},inputs={})
for file in ['g_main.c','g_utils.c','g_active.c','bg_public.h','gsc_host/g_cod1_entity_host.c','gsc_host/g_cod1_actor_registry.inc','gsc_host/g_cod1_entity_links.inc','gsc_host/g_cod1_training_turret_host.inc','gsc_host/g_cod1_entity_playback.inc']:
    report['inputs'][file]=source['src/game/'+file]
for name in ['probe','frame']:
    assert (w/(name+'-plain.txt')).read_bytes()==(w/(name+'-asan.txt')).read_bytes()
    report['inputs'][name+'.cmd']=pin((w/(name+'.cmd')).read_bytes())
    for flavour in ['plain','asan']:
        key=name+'-'+flavour
        dest=w/key
        data=json.loads((dest/'deps.json').read_bytes())['Data']
        log=(dest/'compile.log').read_bytes()
        assert b'error C' not in log and b'warning C' not in log
        inputs={}
        for entry in [data['Source'],*data['Includes']]:
            p=Path(entry)
            if p.is_relative_to(w):k=p.relative_to(w).as_posix().lower()
            elif p.is_relative_to(s):k=p.relative_to(s).as_posix().lower()
            else:continue
            inputs[k]=pin(p.read_bytes())
        assert all(k in inputs for k in (name+'.c','support.inc','src/game/gsc_host/g_cod1_entity_links.inc','src/game/bg_cod1_entity_link_math.h'))
        if name=='frame':assert 'frame.inc' in inputs
        if name in report['local_inputs']:assert report['local_inputs'][name]==inputs
        report['local_inputs'][name]=inputs
        report['components'][key]=dict(local_inputs=len(inputs),digest=digest(inputs),warnings=0)
        report['binary'][key]=pin((dest/(name+'.exe')).read_bytes())
    print(name,len(inputs),digest(inputs))
assert [float(v) for v in (w/'probe-plain.txt').read_text().splitlines()[0].split()[1:]]==original['cases']['relative_False']['position']
for line in (w/'frame-plain.txt').read_text().splitlines():
    mode,partial,pauses,*rest=map(int,line.split())
    key=['higher','lower','chain'][mode]+('_sliced' if partial else '_whole')
    retail=last['cases'][key]
    assert all(retail[k]==first['cases'][key][k] for k in ('attempts','bodies','think_visits','callbacks','returns'))
    assert rest[:6]==[144,145,146]*2 and pauses==partial*2
    assert len(retail['attempts'])==10 and len(retail['callbacks'])==6
    gold=[{slot:x for _,slot,x in retail['published'][k:k+2]} for k in [0,2]]
    actual=[dict(zip(rest[k:k+4:2],rest[k+1:k+4:2])) for k in [6,10]]
    assert [set(t) for t in actual]==[set(t) for t in gold]
    mismatches=sum(x!=gold[i][slot] for i,d in enumerate(actual) for slot,x in d.items())
    assert mismatches==[4,0,1][mode],(actual,gold)
    report['measurements'][key]=dict(original_X=gold,port_X=actual,different=mismatches,port_due=rest[:6],paused_after_144=pauses)
assert len(report['measurements'])==6
space=read('space.json')
report['compressed']=dict(directories=len(space),files=sum(o['count'] for o in space.values()),saved=sum(o['before']-o['after'] for o in space.values()))
assert report['compressed']==dict(directories=32,files=65286,saved=759389200)
for name,inputs in report['local_inputs'].items():
    (w/(name+'-inputs.json')).write_bytes((json.dumps(inputs,sort_keys=True,indent=2)+'\n').encode())
del report['local_inputs']
(w/'COMPARISON.json').write_bytes((json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
print('PASS',report['compressed'])
