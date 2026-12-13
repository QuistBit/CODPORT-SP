from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0429').resolve()
s=w/'candidate-src'
prev=w
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
source=json.loads((w/'source.json').read_bytes())
files={p.relative_to(s).as_posix().lower():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1912
assert aggregate({p.relative_to(s).as_posix():files[p.relative_to(s).as_posix().lower()] for p in (s/'src').rglob('*') if p.is_file()})==source['source_hash_set']
assert len(source['changed'])==4 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='7d5b51400ad33eb4f3d46acd6e8586486573faf4e48969489a3c5cb8cb8e00aa'
w=prev.parent/'iteration-0431'
d=Path('docs/optimization/native-game-runtime/evidence')
records={}
for mode in ('plain','asan'):
    folder=w/('rig-'+mode)
    log=(folder/'compile.log').read_bytes()
    assert log.count(b'warning')==1 and b'cod1_actor_clock_ranges46.h(22): warning C4090' in log and b'error' not in log
    deps=json.loads((folder/'deps.json').read_text(encoding="utf-8-sig"))['Data']
    inputs={}
    for path in [deps['Source']]+deps['Includes']:
        p=Path(path).resolve()
        if p.is_relative_to(s):
            name=p.relative_to(s).as_posix().lower()
            assert pin(p.read_bytes())==files[name]
            inputs['candidate/'+name]=files[name]
        elif p.is_relative_to(w):
            assert p.name in ['rig.c','query.inc']
            inputs[p.name]=pin(p.read_bytes())
        else:
            assert 'microsoft visual studio' in p.as_posix().lower() or 'windows kits' in p.as_posix().lower(),p
    assert 'rig.c' in inputs and 'query.inc' in inputs and 'candidate/src/qcommon/cod1_actor_dobj_pose14.h' in inputs
    records[mode]=dict(prior_C4090=1,inputs=aggregate(inputs),count=len(inputs),binary=pin((folder/'rig.exe').read_bytes()),result=pin((w/('rig-'+mode+'.json')).read_bytes()))
    write(w/('deps-'+mode+'.json'),inputs)
assert records['plain']['inputs']==records['asan']['inputs']
assert records['plain']['result']==records['asan']['result']
bodies=json.loads((w/'bodies.json').read_bytes())
for name,item in bodies.items():assert item==files['src/'+name]
r=json.loads((w/'rig-plain.json').read_bytes())
assert all('candidate/src/server/'+inc in inputs for inc in ('sv_cod1_script_playback.inc','sv_cod1_play_api.inc'))
result=r['compared']
for name,steps,events,partial,past,moved in [('uninterrupted',137,3,2,0,0),('stop',136,1,1,36,0),('early',135,0,0,124,76)]:
    z=r['original'][name]
    assert z['matrix_changes']==86 and z['changes_after_boundary']==moved
    assert z['trace_sha256']==('d32a045e2798e98e295f46024604d5038d7a32c37d394c695e4b576ca507d550' if name=='early' else json.loads((d/'iteration-0412'/(name+'.json')).read_bytes())['trace_sha256'])
    assert result[name]==dict(prepares=134,samples=steps,events=events,partial=partial,matrix_changes=86,post_stop=past,post_stop_nonbind=past,post_stop_changes=moved,post_stop_phase_changes=past,peak_axis_error=0,peak_position_error=0)
st=json.loads((w/'STAMP.json').read_bytes())
assert st['matched_live']==8 and st['trace_unchanged'] and st['warm_step_preserves_prior'] and st['warm_start_same_as_previous'] and st['warm_stop_same_as_previous']
assert len(st['calls'])==12
for k,seq in st['calls'].items():
    assert seq==([120,132] if k.startswith('warm_') else [120,124,125,126,132])
fixtures={key:pin((d/key).read_bytes().replace(b'\r\n',b'\n')) for key in ['iteration-0339/verify_retail_actor_grenade_reference.py','iteration-0341/verify_retail_grenade_engine_paths.py','iteration-0356/verify_retail_dobj_pose_owner.py','iteration-0402/audit.py','iteration-0404/exchange.py','iteration-0407/original.py','iteration-0411/original.py','iteration-0412/original.py','iteration-0412/clock.py','iteration-0430/original.py']}
before=json.loads((d/'iteration-0430/rig-plain.json').read_bytes())
resources={key:before['inputs'][key] for key in ['xmodel/parachute_animrig','xmodelparts/parachute_animrig1','xanim/player_landing_roll','maps/pathfinder.gsc','animtrees/animation_rig_parachute.atr']}
result=dict(experiment='E0433',source=source['source_hash_set'],parent='6bf427754059a26de94351be555276e7cc339808',component=records,bodies=bodies,fixtures_lf=fixtures,local_inputs=inputs,resources=resources,reference={k:v for k,v in before['original'].items() if k.startswith('original_')})
write(w/'BUILD_INPUTS.json',result)
if Path(__file__).parent.resolve()!=w:
    for name in ['BUILD_INPUTS.json','rig-plain.json','STAMP.json','rig.c','select_body.py','animated.py','rig.cmd','measure.py','early.py','stamp.py','check.py']:
        source_bytes=(w/name).read_bytes().replace(b'\r\n',b'\n')
        if name=='rig.c':
            assert source_bytes.splitlines()[103]==b' '
            source_bytes=source_bytes.replace(b'\n \n',b'\n')
        assert source_bytes==(Path(__file__).parent/name).read_bytes().replace(b'\r\n',b'\n'),name
print('PASS',len(inputs),len(bodies),len(fixtures),sum(x['samples'] for x in r['compared'].values()))
