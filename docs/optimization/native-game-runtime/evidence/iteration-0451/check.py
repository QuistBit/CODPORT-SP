from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0451').resolve()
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
r=dict(experiment='E0453',parent='fe150b4b3267457c77beb23bd77bbf5c0d7c11f1',source_set=source['source_hash_set'],inputs={},components={},tools={})
for name in ('game/bg_pmove.c','game/bg_misc.c','game/g_active.c','game/g_client.c','game/g_public.h','game/g_syscalls.c','game/bg_cod1_lean.h','game/bg_cod1_prone_pitch.h','game/bg_cod1_stance_move.h','server/sv_world.c','server/sv_game.c','client/cl_cgame.c','cgame/cg_predict.c','cgame/cg_syscalls.c','cgame/cg_public.h','qcommon/cm_v59.c','qcommon/cm_trace.c','qcommon/v59/v59_load.c','qcommon/v59/v59_query.c'):
    r['inputs'][name]=files['src/'+name]
for f in ('iteration-0441/original.json','iteration-0442/original.py','iteration-0448/coupled.json','iteration-0449/turn.py','iteration-0450/provider.py','iteration-0450/link.c','iteration-0450/extract.py','iteration-0450/BUILD_INPUTS.json'):
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert entry==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]
    r['tools'][f]=entry
for name in ('original.py','original.json','compare.py','extract.py','sample.c','build.cmd','bg_cod1_link_dispatch.h','initial.txt','plain.txt'):
    assert (where/name).read_text(encoding="utf-8-sig")== (w/name).read_text(encoding="utf-8-sig"),name
runpy.run_path(str(where/'extract.py'),run_name='verify')
runpy.run_path(str(where/'compare.py'))
refs=json.loads((ev/'iteration-0450/BUILD_INPUTS.json').read_bytes())
r['original']=refs['original']
rows=json.loads((w/'original.json').read_bytes())
paired=[x for row in rows for x in row['slices']]
assert len(rows)==19 and len(paired)==88
assert sum(s['writes']==[['ps','0xa8',4,0]] for s in paired)==62
assert sum(s['writes']==[['ps','0xa0',4,0]] for s in paired)==26
assert [s['adjacent'] for s in paired if s['adjacent']]==[[['ps','0xa8',1,0]]]
assert all(d[0]=='ps' and d[1] in ('0x10','0xc') for s in paired for d in s['timed'])
assert sum(s['events']>0 for s in paired)==10
assert all(s['events']<=1 for s in paired)
assert rows[3]['slices'][-1]['eye'][3]==40
def at(name):
    return next(s for s in (w/name).read_text().splitlines() if s.startswith('R 12 1182 ')).split()
assert at('initial.txt')[11:14]==['27.2399979','0','8']
assert at('plain.txt')[12:15]==['27.2399998','0','60']
r['main']={'commands':19,'live':62,'dead':26,'corrections':2,'adjacent_writes':88,'adjacent_net_changes':1}
r['prediction']={'cases':5,'pre_angles':8,'steps':13,'support':26}
r['controls_per_side']={'refused':3,'interrupted':6}
for name in ('plain','asan'):
    obj=w/name
    local={}
    deps=list((obj/'deps').glob('*.json'))
    assert len(deps)==1
    dep=json.loads(deps[0].read_bytes())['Data']
    for k in [dep['Source']]+dep['Includes']:
        entry=Path(k).resolve()
        if entry.is_relative_to(w.parent):
            assert entry.is_relative_to(w) or entry.is_relative_to(prev) or entry.is_relative_to(w.parent/'iteration-0450')
            local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
        else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    required=['sample.c','bg_cod1_link_dispatch.h','fixture.inc','posture.inc','held.inc','motion.inc','direction.inc','timer.inc','clock.inc','split.inc','cases.inc','read.inc','filter.inc','round.inc']
    assert all('iteration-0451/'+key in local for key in required)
    assert all('iteration-0450/'+key in local for key in ('angle.inc','linkcmd.inc','geometry.inc','lean.inc','wrappers.inc','dispatch.inc','server.inc'))
    previous=json.loads((w.parent/'iteration-0450/link-plain-inputs.json').read_bytes())
    assert aggregate(previous)==refs['components']['link-plain']['inputs']
    assert all(previous.get(path)==value for path,value in local.items() if not path.startswith('iteration-0451/'))
    log=(obj/'compile.log').read_bytes()
    assert b'warning C' not in log and b'error C' not in log
    obs=(w/(name+'.txt')).read_bytes()
    assert obs==(w/'plain.txt').read_bytes()
    write(w/(name+'-inputs.json'),local)
    r['components'][name]=dict(binary=pin((obj/'test.exe').read_bytes()),count=len(local),inputs=aggregate(local),log=pin(obs),warnings=log.count(b'warning C'))
assert r['components']['plain']['inputs']==r['components']['asan']['inputs']
for file in ('original.json','build.cmd','extract.py','original.py','compare.py'):
    r['inputs'][file]=pin((w/file).read_bytes())
write(w/'BUILD_INPUTS.json',r)
print(r['main'],r['components']['plain']['count'])
