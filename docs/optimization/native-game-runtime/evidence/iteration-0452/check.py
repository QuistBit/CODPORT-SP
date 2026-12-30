from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0452').resolve()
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
r=dict(experiment='E0454',parent='a6ea5793bbf684bfc00fd1a501ded84625ac0388',source_set=source['source_hash_set'],inputs={},components={},tools={})
for name in ('game/bg_pmove.c','game/bg_misc.c','game/g_active.c','game/g_client.c','game/g_public.h','game/g_syscalls.c','game/bg_cod1_lean.h','game/bg_cod1_prone_pitch.h','game/bg_cod1_stance_move.h','server/sv_world.c','server/sv_game.c','client/cl_cgame.c','cgame/cg_predict.c','cgame/cg_syscalls.c','cgame/cg_public.h','qcommon/cm_v59.c','qcommon/cm_trace.c','qcommon/v59/v59_load.c','qcommon/v59/v59_query.c'):
    r['inputs'][name]=files['src/'+name]
for f in ('iteration-0441/original.json','iteration-0442/original.py','iteration-0450/provider.py','iteration-0450/BUILD_INPUTS.json'):
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert entry==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]
    r['tools'][f]=entry
model=next(x for x in (s/'src/server').glob('*.inc') if b'static int CS_ModelLaneCurrent(int slot) {' in x.read_bytes())
for p in (model,s/'src/server/sv_cod1_spatial.inc',s/'src/qcommon/cm_local.h',s/'src/qcommon/cm_load.c'):
    k=p.relative_to(s/'src').as_posix()
    r['inputs'][k]=files['src/'+k.lower()]
for name in ["original.py","original.json","world.py","world.json","world.c","world.cmd","run_world.py","observed.json","extract.py","bg_cod1_packed_contact.h","dynamic.c","dynamic.cmd","plain.txt","compare.py"]:
    assert (where/name).read_text(encoding="utf-8-sig")== (w/name).read_text(encoding="utf-8-sig"),name
runpy.run_path(str(where/'extract.py'),run_name='verify')
verified=runpy.run_path(str(where/'compare.py'))
refs=json.loads((ev/'iteration-0450/BUILD_INPUTS.json').read_bytes())
r['original']=refs['original']
r['dispatch']=verified['summary']
r['world']=verified['totals']
for name in ('plain','asan','world'):
    obj=w/name
    local={}
    deps=list((obj/'deps').glob('*.json'))
    assert len(deps)==(7 if name=='world' else 1)
    for info in deps:
        dep=json.loads(info.read_bytes())['Data']
        for k in [dep['Source']]+dep['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                assert entry.is_relative_to(w) or entry.is_relative_to(prev) or entry.is_relative_to(w.parent/'iteration-0450')
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    required=['world.c','world.inc'] if name=='world' else ['dynamic.c','bg_cod1_packed_contact.h','types.inc','raw.inc','legacy.inc','clip.inc','rows.inc']
    assert all('iteration-0452/'+key in local for key in required)
    if name=='world':
        previous=json.loads((w.parent/'iteration-0450/link-plain-inputs.json').read_bytes())
        assert aggregate(previous)==refs['components']['link-plain']['inputs']
        q='iteration-0450/bg_cod1_stance_trace.h'
        assert previous[q]==local[q]
        assert len([p for p in local if '/v59/' in p and p.endswith('.c')])>=6
    log=(obj/'compile.log').read_bytes()
    assert b'C4013' not in log and b'error C' not in log
    obs=(w/('observed.json' if name=='world' else name+'.txt')).read_bytes()
    if name!='world':assert obs==(w/'plain.txt').read_bytes() and b'warning C' not in log
    else:assert log.count(b'warning C4101')==7 and log.count(b'warning C4244')==1
    write(w/(name+'-inputs.json'),local)
    r['components'][name]=dict(binary=pin((obj/'test.exe').read_bytes()),count=len(local),inputs=aggregate(local),log=pin(obs),warnings=log.count(b'warning C'))
assert r['components']['plain']['inputs']==r['components']['asan']['inputs']
for file in ('original.json','world.json','observed.json','dynamic.cmd','world.cmd','extract.py','original.py','world.py','run_world.py','compare.py'):
    r['inputs'][file]=pin((w/file).read_bytes())
write(w/'BUILD_INPUTS.json',r)
print([d['count'] for d in r['components'].values()])
