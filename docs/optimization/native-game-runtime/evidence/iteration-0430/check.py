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
w=prev.parent/'iteration-0430'
d=Path('docs/optimization/native-game-runtime/evidence')
records={}
for mode in ('plain','asan'):
    folder=w/('rig-'+mode)
    assert (folder/'compile.log').read_bytes().strip()==b'rig.c'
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
    records[mode]=dict(inputs=aggregate(inputs),count=len(inputs),binary=pin((folder/'rig.exe').read_bytes()),result=pin((w/('rig-'+mode+'.json')).read_bytes()))
    write(w/('deps-'+mode+'.json'),inputs)
assert records['plain']['inputs']==records['asan']['inputs']
assert records['plain']['result']==records['asan']['result']
bodies=json.loads((w/'bodies.json').read_bytes())
for name,item in bodies.items():assert item==files['src/'+name]
r=json.loads((w/'rig-plain.json').read_bytes())
before=json.loads((d/'iteration-0429/track-plain.json').read_bytes())
for name,item in before['inputs'].items():assert r['inputs'][name]==item
assert len(r['inputs'])==9
assert r['bind']==dict(bones=48,index=2,required=2,max_abs_error=0)
assert r['original']['lookup']==[2,2,-1] and r['original']['replacement_index']==-1 and r['original']['ready']==5
assert r['original']['controlled_ascii_calls']==45 and r['original']['intern_calls']==4
assert r['original']['first']==r['original']['next_stamp']==[120,124,125,126,132] and r['original']['repeat']==[120,132]
assert r['tree']==dict(rejected_by_find=15,unbound_catalog_before_playback=True,configstring_change_only_rejected_by_eligible=True,callback_fences=2)
assert r['query']==dict(raw_lookup=[-1,2,-1],fenced=12,replacement_index=-1,restored_index=2)
for k,paired,moved,different,tracks in [('player_landing_roll',201,126,201,1),('parachute_landing_roll',481,457,480,1),('parachute_landing_firm',501,0,0,0)]:
    assert r['counts'][k]==dict(tracks=before['counts'][k]['bones'],mapped=1,missing=0,chain_tracks=tracks,tag_tracks=tracks,paired_samples=paired,matrix_bit_changes=moved,different_from_bind=different)
fixtures={key:pin((d/key).read_bytes().replace(b'\r\n',b'\n')) for key in ['iteration-0339/verify_retail_actor_grenade_reference.py','iteration-0341/verify_retail_grenade_engine_paths.py','iteration-0356/verify_retail_dobj_pose_owner.py']}
assert r['original']['fixture']==list(fixtures.values())[-1]['sha256']
result=dict(experiment='E0432',source=source['source_hash_set'],parent='19f7b2745bb53831f17839293fbb38fdb5f8f6ea',component=records,bodies=bodies,fixtures_lf=fixtures,local_inputs=inputs)
write(w/'BUILD_INPUTS.json',result)
if Path(__file__).parent.resolve()!=w:
    for name in ['BUILD_INPUTS.json','rig-plain.json','rig.c','select_body.py','original.py','rig.cmd','rigs.py','check.py']:
        assert (w/name).read_bytes().replace(b'\r\n',b'\n')==(Path(__file__).parent/name).read_bytes().replace(b'\r\n',b'\n'),name
print('PASS',len(inputs),len(bodies),len(fixtures),sum(x['paired_samples'] for x in r['counts'].values()))
