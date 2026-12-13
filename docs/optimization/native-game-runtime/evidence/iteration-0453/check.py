from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0453').resolve()
prev=w.parent/'iteration-0449'
s=prev/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
source=json.loads((prev/'source.json').read_bytes())
files={p.relative_to(s).as_posix().lower():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1912
assert aggregate({p.relative_to(s).as_posix():files[p.relative_to(s).as_posix().lower()] for p in (s/'src').rglob('*') if p.is_file()})==source['source_hash_set']
assert len(source['changed'])==5 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='65fdb79c0c2fdd8db765c861ece69101b3a7be3957d454ce6fd6062e22c3657e'
import runpy
where=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
for k,digest in source['revision_headers'].items():
    assert pin((s/k).read_bytes())==digest==files['src/game/q_shared.h']
assert source==json.loads((ev/'iteration-0449/BUILD_INPUTS.json').read_bytes())['source']
r=dict(experiment='E0455',parent='434ce0fa3aafb6fef4f162405430abd65ec99bcc',source_set=source['source_hash_set'],inputs={},components={},tools={})
for name in ('game/g_cod1_actor.h','game/gsc_host/g_cod1_placed_actor_intake.inc','game/gsc_host/g_cod1_actor_registry.inc','game/gsc_host/g_cod1_actor_motion.inc','game/gsc_host/g_cod1_actor_spatial.inc','game/gsc_host/g_cod1_actor_unmounted_publisher.inc','server/sv_world.c','server/sv_cod1_spatial.inc','server/sv_cod1_actor_model_apply.inc','server/sv_cod1_dobj_pool.h','server/sv_snapshot.c','client/cl_parse.c','client/cl_cgame.c','cgame/cg_predict.c','cgame/cg_snapshot.c','qcommon/msg.c'):
    r['inputs'][name]=files['src/'+name]
for f in ('iteration-0441/original.json','iteration-0442/original.py','iteration-0450/provider.py','iteration-0452/bg_cod1_packed_contact.h','iteration-0452/BUILD_INPUTS.json'):
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert entry==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]
    r['tools'][f]=entry
for name in ["QUESTION.txt","original.py","original.json","extract.py","bg_cod1_contact_row.h","owner.c","net.c","list.c","test.cmd","plain.txt","check.py"]:
    assert (where/name).read_text(encoding="utf-8-sig")== (w/name).read_text(encoding="utf-8-sig"),name
runpy.run_path(str(where/'extract.py'),run_name='verify')
refs=json.loads((ev/'iteration-0452/BUILD_INPUTS.json').read_bytes())
r['original']=refs['original']
original=json.loads((w/'original.json').read_bytes())
assert all(original[k]==v for k,v in r['original'].items())
assert original['initial']==2048 and len(original['frames'])==10
assert all(x==(0x68010f if m&0x200c001 else 0) for m,x in original['packing'])
lines=(w/'plain.txt').read_text().splitlines()
assert len(lines)==12 and lines[-1]=='PASS messages=23 bits=2731 selected=10 reset_calls=4'
summary=dict(initial=2048,frames=10,port=11,transfers=23,bits=2731,solid_list=[],trigger_list=[],shape=[],actor_matches=0,actor_rows=0)
for fr,line in zip(original['frames'],lines):
    head,rest=line.split(' items ')
    before,selection=rest.split(' chosen')
    def nums(x):return [int(k) for k in x.split(':')]
    label,count,*rows=head.split()
    assert label==fr['name']
    rows=list(map(nums,rows))
    items=[int(k) for k in before.split()]
    assert len(rows)==int(count) and items[0]==len(items)-1
    if [v[0] for v in rows]!=[v[0] for v in fr['solid']]:summary['solid_list'].append(label)
    elif [v[2] for v in rows]!=[v[2] for v in fr['solid']]:summary['shape'].append(label)
    if items[1:]!=[v[0] for v in fr['items']]:summary['trigger_list'].append(label)
    actors=[[v[0],v[2]] for v in fr['solid'] if v[1]==11]
    assert list(map(nums,selection.split()))==actors
    summary['actor_matches']+=1
    summary['actor_rows']+=len(actors)
assert summary['solid_list']==summary['trigger_list']==['reuse_item','reuse_actor']
assert summary['shape']==['membership','new_generation']
assert lines[-2]=='new_epoch 1 7:4:3670287:1 items 0 chosen 7:6816015'
r['comparison']=summary
print(summary)
for name in ('plain','asan'):
    obj=w/name
    local={}
    deps=list((obj/'deps').glob('*.json'))
    assert len(deps)==4
    for info in deps:
        dep=json.loads(info.read_bytes())['Data']
        for k in [dep['Source']]+dep['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                assert entry.is_relative_to(w) or entry.is_relative_to(prev) or entry.is_relative_to(w.parent/'iteration-0452')
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    required=['owner.c','list.c','net.c','codec.inc','packing.inc','types.inc','transition.inc','server.inc','birth.inc','publish.inc','client.inc','bg_cod1_contact_row.h']
    assert all('iteration-0453/'+key in local for key in required)
    previous=json.loads((w.parent/'iteration-0452/plain-inputs.json').read_bytes())
    assert aggregate(previous)==refs['components']['plain']['inputs']
    q='iteration-0452/bg_cod1_packed_contact.h'
    assert previous[q]==local[q]
    log=(obj/'compile.log').read_bytes()
    assert b'C4013' not in log and b'error C' not in log and b'warning C' not in log
    obs=(w/(name+'.txt')).read_bytes()
    assert obs==(w/'plain.txt').read_bytes()
    write(w/(name+'-inputs.json'),local)
    r['components'][name]=dict(binary=pin((obj/'test.exe').read_bytes()),count=len(local),inputs=aggregate(local),log=pin(obs),warnings=log.count(b'warning C'))
assert r['components']['plain']['inputs']==r['components']['asan']['inputs']
for file in ('original.json','test.cmd','extract.py','original.py'):
    r['inputs'][file]=pin((w/file).read_bytes())
write(w/'BUILD_INPUTS.json',r)
print([d['count'] for d in r['components'].values()])
