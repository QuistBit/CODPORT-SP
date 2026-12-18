from pathlib import Path
import ast,hashlib,json,re,sys

if not __debug__:raise SystemExit('assertions required')
here=Path(__file__).resolve().parent
tree,b=map(lambda p:Path(p).resolve(),sys.argv[1:3])
def sha(raw):return hashlib.sha256(raw).hexdigest()
def norm(p):return sha(p.read_bytes().replace(b'\r\n',b'\n'))
def data(p):return json.loads(p.read_bytes())
def closure(d):return {p.relative_to(d).as_posix():norm(p) for p in d.rglob('*') if p.is_file()}
report=data(b/'report.json')
compiler,run=report['steps']
assert report['status']=='passed' and compiler['exit_code']==run['exit_code']==0
assert '/DSETANIM_STANDALONE_LOOK=1' in compiler['command']
m=data(b/'actor-setanim-source-manifest.json')
assert m['all_body_matches'] and m['configuration']=='counted' and m['target_arch']=='x86'
assert all(rec['exact_match'] for rec in m['body_proofs'].values())
for a in m['sources']:assert sha((tree/a['path']).read_bytes())==a['sha256']
for a in m['fragments']:assert sha((b/a['path']).read_bytes())==a['sha256']
proof=m['core_body_proof']
core=(b/'setanim_ActorGenericTransactionCore.inc').read_text()
for a in reversed(proof['anchors']):
 assert core.count(a['generated'])==a['matches']
 core=core.replace(a['generated'],a['source'])
assert sha(core.encode())==proof['source_sha256']==proof['stripped_sha256']
source=(tree/'tools/tests/run_actor_eye_query_test.py').read_text()
env={'re':re}
exec(ast.get_source_segment(source,next(i for i in ast.parse(source).body if getattr(i,'name','')=='function')),env)
fn=env['function']
host=tree/'src/game/gsc_host'
assert core==fn((host/'g_cod1_actor_generic_host.inc').read_text(),'static int ActorGenericTransactionCore(')
assert 'int vmAnimationCommand)' in core
look=(host/'g_cod1_actor_look_host.inc').read_text()
bundle=(b/'setanim_look.inc').read_text()
for n in ('ActorLookBinding','ActorLookApply','ActorLookStateOnlyProposal','ActorLookNodeCommandProposal','ActorLookCommandPreservesNamed'):
 key='static int '+n+'('
 assert fn(bundle,key)==fn(look,key)
dep=b/'actor-setanim-includes.json'
assert sha(dep.read_bytes())==report['dependencies_sha256']
includes={Path(s) for s in data(dep)['Data']['Includes']}
required={tree/'src/game/bg_cod1_actor_look14.h',b/'setanim_look.inc',b/'setanim_ActorGenericTransactionCore.inc',b/'setanim_ActorGenericTransaction.inc'}
assert required<=includes
r=report['resource_inputs'][0]
assert len(r['resources'])==6 and r['temporary_assets_removed'] and not r['commercial_bytes_in_build_directory']
stdout=Path(run['stdout']).read_text()
assert 'PASS actor setanim transaction cases=193' in stdout
assert 'original_ordinals=2078 target=1691 branch=1614 callbacks_per_operation=2' in stdout
assert data(here.parent/'x61/receipt.json')['ordinary'].items()<=closure(tree).items()
if len(sys.argv)>3:assert closure(tree)==closure(Path(sys.argv[3]))
summary=dict(sources=sha(json.dumps(closure(tree),sort_keys=True).encode()),patch=norm(here/'standalone.patch'),
             core=proof['source_sha256'],look=norm(b/'setanim_look.inc'),inputs=len(r['resources']),
             expected_cases=193,actual_configuration=m['configuration'],stage_exit=[compiler['exit_code'],run['exit_code']])
print(json.dumps(summary,indent=2))
if '--record' in sys.argv:(here/'receipt.json').write_bytes((json.dumps(summary,indent=2)+'\n').encode())
else:assert summary==data(here/'receipt.json')
