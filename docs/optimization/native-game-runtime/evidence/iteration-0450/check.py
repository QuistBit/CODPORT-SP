from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0450').resolve()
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
r=dict(experiment='E0452',parent='9e8642a20a4938ffd1ba8ba7e8e00f888547b1f3',source_set=source['source_hash_set'],inputs={},components={},tools={})
for name in ('game/bg_pmove.c','game/bg_misc.c','game/g_active.c','game/g_client.c','game/g_public.h','game/g_syscalls.c','game/bg_cod1_lean.h','game/bg_cod1_prone_pitch.h','game/bg_cod1_stance_move.h','server/sv_world.c','server/sv_game.c','client/cl_cgame.c','cgame/cg_predict.c','cgame/cg_syscalls.c','cgame/cg_public.h','qcommon/cm_v59.c','qcommon/cm_trace.c','qcommon/v59/v59_load.c','qcommon/v59/v59_query.c'):
    r['inputs'][name]=files['src/'+name]
for f in ('iteration-0441/original.json','iteration-0442/original.py','iteration-0449/original.json','iteration-0449/turn.py'):
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert entry==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]
    r['tools'][f]=entry
for name in ('provider.json','linked.json','plain.txt','link-plain.txt','baseline.txt','provider.py','linked.py','compare.py','extract.py','test.c','link.c','build.cmd','link.cmd','bg_cod1_stance_trace.h'):
    assert (where/name).read_text(encoding="utf-8-sig")== (w/name).read_text(encoding="utf-8-sig"),name
runpy.run_path(str(where/'extract.py'),run_name='verify')
runpy.run_path(str(where/'compare.py'))
refs=json.loads((w/'provider.json').read_bytes())
r['original']={k:refs[k] for k in ('game','cgame','engine')}
r['stock_paired']=sum(len(y['calls']) for x in refs['stock'] for y in x['steps'])
r['game_override']=sum(len(y['calls']) for y in refs['custom'])
rows=json.loads((w/'linked.json').read_bytes())
r['linked_paired']=sum(len(x['calls']) for x in rows)
r['linked_steps']=sum(x['events'].count('single') for x in rows)
assert [r[k] for k in ('stock_paired','game_override','linked_paired','linked_steps')]==[48,12,28,33]
orig=(w/'baseline.txt').read_text().split('PASS 0 ')[0].splitlines()
after=(w/'link-plain.txt').read_text().splitlines()[:len(orig)]
d=[(a.split()[5],b.split()[5]) for a,b in zip(orig,after) if a!=b]
assert d==[('4.3030777','4.30307817')]*8
r['baseline_lean_Y']=d[0]
for name in ('plain','asan','link-plain','link-asan'):
    obj=w/name
    local={}
    deps=list((obj/'deps').glob('*.json'))
    assert len(deps)==1
    dep=json.loads(deps[0].read_bytes())['Data']
    for k in [dep['Source']]+dep['Includes']:
        entry=Path(k).resolve()
        if entry.is_relative_to(w.parent):
            assert entry.is_relative_to(w) or entry.is_relative_to(prev)
            local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
        else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    required=['geometry.inc','move.inc','pitch.inc','stance.inc','bg_cod1_stance_trace.h','wrappers.inc','dispatch.inc','server.inc','imports.inc']
    required+=['link.c','lean.inc','linkcmd.inc','angle.inc'] if name.startswith('link-') else ['test.c','cases.inc']
    assert all('iteration-0450/'+key in local for key in required)
    log=(obj/'compile.log').read_bytes()
    assert b'warning C' not in log and b'error C' not in log
    obs=(w/(name+'.txt')).read_bytes()
    assert obs==(w/(name.replace('asan','plain')+'.txt')).read_bytes()
    write(w/(name+'-inputs.json'),local)
    r['components'][name]=dict(binary=pin((obj/'test.exe').read_bytes()),count=len(local),inputs=aggregate(local),log=pin(obs),warnings=log.count(b'warning C'))
for group in ('','link-'):assert r['components'][group+'plain']['inputs']==r['components'][group+'asan']['inputs']
for file in ('provider.json','linked.json','build.cmd','link.cmd','extract.py','provider.py','linked.py','compare.py'):
    r['inputs'][file]=pin((w/file).read_bytes())
write(w/'BUILD_INPUTS.json',r)
print('raw local dependencies', [x['count'] for x in r['components'].values()])
