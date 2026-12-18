"""Static C/Python fragment check. Does not invoke any build, game or asset tool."""
from pathlib import Path
import ast, difflib, hashlib, json, re, subprocess, sys
from types import SimpleNamespace
if not __debug__: raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
repo,ordinary,out=map(lambda x:Path(x).resolve(),sys.argv[1:4])
assert out.parent==Path('build/worker/x61').resolve()
base='3783b4f67fa11f67f9269726a6442b6203378b70'
control='72b13af9163c6af0d185fc701dbb8521fbe27cb4'
hist='docs/optimization/native-game-runtime/evidence/iteration-0331/'
test='tools/tests/'
C=test+'actor_setanim_transaction_test.c'
P=test+'run_actor_look_phase_test.py'
B=test+'run_actor_eye_face_benchmark_test.py'
H='src/game/gsc_host/'
G=H+'g_cod1_actor_generic_host.inc'
L=H+'g_cod1_actor_look_host.inc'
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
pins={}
def git(*args):return subprocess.check_output(['git','-C',str(repo),*args]).decode().replace('\r\n','\n')
def read(path,ref=base):
 s=git('show',ref+':'+path)
 pins[ref[:8]+':'+path]=digest(s)
 return s
def one(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
def between(s,a,b):return s[s.index(a):s.index(b,s.index(a))]
def function_of(s,n):
 return ast.get_source_segment(s,next(a for a in ast.parse(s).body if isinstance(a,ast.FunctionDef) and a.name==n))
out.mkdir()
# Both the historical transform and its published unified patch must agree.
src=read(hist+'build_prone_command.py')
env={'ROOT':ordinary,'Path':Path}
exec(between(src,'HOST="src/game/gsc_host/"','def main():'),env)
after=env['all_sources']()
class Tree:
 def __truediv__(self,path):return SimpleNamespace(read_text=lambda **kw:read(path))
env['ROOT']=Tree()
original=env['all_sources']()
assert set(original)==set(after)
patch=''
for k,s in sorted(original.items()):
 prior=read(k);live=(ordinary/k).read_text(encoding='utf-8')
 if k==env['AIM']:
  assert digest(live)=='40f8a150f74025120f51dcc4bd5c93cf11ea0ff466238422275cdf9b06597111'
  assert after[k].splitlines()[8:]==s.splitlines()[2:]
 else:assert prior==live and after[k]==s
 pins['ordinary:'+k]=digest(live)
 patch+=''.join(difflib.unified_diff(prior.splitlines(True),s.splitlines(True),'a/'+k,'b/'+k))
assert patch==read(hist+'prone-command.patch')
print('E0333 exact',digest(patch))
tests=git('grep','-l','-E','ActorGenericTransactionCore|SAOriginalCore',base,'--','tools/tests/*.c','tools/tests/*.py').splitlines()
refs={k.split(':',1)[1]:read(k.split(':',1)[1]) for k in tests}
assert [k for k,s in refs.items() if 'SAOriginalCore(' in s]==[C]
assert all('animationCommand' not in s for s in refs.values())
# Reuse E0333's two edits on the source fixture instead of its generated copy.
raw=refs[C]; env={'text':raw}
snippet=between(read(hist+'run_prone_test.py'),"a='int(*mutate)",'prone=candidate')
exec(snippet.replace('p.write_text(','adapted=(').replace(',encoding="utf-8")',')'),env)
new=env['adapted']
assert new.count('vmAnimationCommand')==2
assert new.replace(',int vmAnimationCommand','').replace(',vmAnimationCommand','')==raw
# Preserve the old Core body verbatim. Change the fixture call only if the
# full historical declaration is exactly the current one minus the new flag.
old=refs[P]
part=between(old," if control_ref:\n","  functions='\\n'.join")
change=part+"""  prototype=body.split('{',1)[0]
  live=base.base.function((HOST/'g_cod1_actor_generic_host.inc').read_text(),'static int ActorGenericTransactionCore(').split('{',1)[0]
  if live.count(',int vmAnimationCommand')!=1:raise ValueError('Current Core declaration changed')
  if prototype==live.replace(',int vmAnimationCommand',''):
   replace('ok=SAOriginalCore(ref,runtime,catalog,now,borrowed,bytes,error,cap,current,ctx,mutate,user,vmAnimationCommand);',
           '(void)vmAnimationCommand;ok=SAOriginalCore(ref,runtime,catalog,now,borrowed,bytes,error,cap,current,ctx,mutate,user);')
  elif prototype!=live:raise ValueError('Unsupported historical Core declaration')
"""
phase=one(one(old,part,' if control_ref:\n'),' reverse=s\n',change+' reverse=s\n')
ast.parse(phase)
delta=''.join(''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),'a/'+k,'b/'+k))for k,a,b in [(C,raw,new),(P,old,phase)])
target=here/'tests.patch'
if sys.argv[4]=='record':target.write_bytes(delta.encode())
assert target.read_text()==delta
print('test diff',digest(delta))
# Only the lexical fragment producers. No compiler, executable probe or asset access.
from textwrap import dedent
def snippet(code,head,end):return dedent(between(code,head,end))
n={'re':re}
exec(function_of(read(test+'run_actor_eye_query_test.py'),'function'),n)
fn=n['function']
parser=SimpleNamespace(function=fn)
gen=refs[test+'run_actor_setanim_transaction_test.py']
bench=refs[B]
loco=read(H+'g_cod1_actor_locomotion_resources.inc')
assert one(new,'SAOriginalCore(ref,','bad(ref,').count('SAOriginalCore(')==0
for detail in (False,True):
 d=out/str(detail);d.mkdir()
 f=dict(fragments={},base=parser,generic=after[G],loco=loco,detail=detail)
 exec('def fragments_from_source():\n'+between(gen,'    generic_functions =','    for name, body in fragments.items():\n        with')+'    return locals()\n',f)
 f.update(f['fragments_from_source']())
 assert f['stripped']==f['original_core']
 names=f['fragments']
 for name,body in names.items():(d/name).write_bytes(body.encode())
 a=[dict(source=m,generated=z,matches=count)for m,z,count in f['replacements']]
 manifest=dict(core_body_proof=dict(anchors=a,source_sha256=digest(f['original_core']),generated_sha256=digest(f['instrumented']),stripped_sha256=digest(f['stripped'])),body_proofs={})
 for key,y in f['original_functions'].items():
  manifest['body_proofs'][key]=dict(source_sha256=digest(y),generated_sha256=digest(names[key]),stripped_sha256=digest(y),exact_match=True)
 def require(ok,label):
  if not ok:raise ValueError(label)
 def check_bench():
  h=dict(d=d,digest=digest,parent=parser,generic=after[G],loco=loco,e=manifest,read=lambda p:p.read_text(),compiled={k.resolve() for k in d.glob('*.inc')},require=require,core=(d/f['core_name']).read_text())
  exec(snippet(bench,"    require(digest(core)==e['core_body_proof']", "    xp=HOST/"),h)
  exec(snippet(bench,"    generic_names={'ActorGenericDt'", "    look=read(HOST/").replace("loco=read(HOST/'g_cod1_actor_locomotion_resources.inc')",""),h)
 check_bench()
 for path in [d/f['core_name'],d/'setanim_ActorGenericTransaction.inc']:
  data=path.read_bytes();path.write_bytes(data+b' ')
  try:check_bench()
  except ValueError:pass
  else:raise AssertionError(path.name)
  path.write_bytes(data)
 print('detail',detail,'bodies',len(names),'reverse',len(a),'reject 2')
# Actual historical and current phase transforms, stopping before command preparation.
for k,v in [(C,new),(G,after[G]),(L,read(L)),(H+'g_cod1_actor_face_frame.inc',read(H+'g_cod1_actor_face_frame.inc'))]:
 (out/k).parent.mkdir(exist_ok=True,parents=True);(out/k).write_bytes(v.encode())
def test_phase(ref,label):
 d=out/label;d.mkdir()
 def show(args,cwd):
  assert args[:2]==['git','show'] and cwd==out
  r,p=args[2].split(':')
  return (after[p] if p in after else read(p)).encode() if r==control and label in ('current','wrong') else read(p,r).encode()
 def response(args,cwd):
  data=show(args,cwd)
  return data.replace(b',int vmAnimationCommand)',b',unsigned other)') if label=='wrong' else data
 body=between(phase,'fixture=ROOT/',' source=ROOT/')
 body='def adapt():\n '+body+' return control,replacements\n'
 u=dict(base=SimpleNamespace(base=parser),HOST=out/H,ROOT=out,d=d,control_ref=ref,hashlib=hashlib,re=re,subprocess=SimpleNamespace(check_output=response))
 exec(body,u); meta,edits=u['adapt']()
 fixture=(d/'phase_fixture.inc').read_text()
 assert ('(void)vmAnimationCommand;ok=SAOriginalCore(' in fixture)==(label=='legacy')
 assert ('ctx,mutate,user,vmAnimationCommand);' in fixture)==(label!='legacy')
 if ref:
  core=(d/'setanim_ActorGenericTransactionCore.inc').read_text()
  assert meta['core_body_sha256']==digest(core)
  assert (',int vmAnimationCommand)' in core)==(label=='current')
 print(label,'reverse',len(edits))
test_phase(None,'candidate')
test_phase(control,'legacy')
test_phase(control,'current')
for r,label in [(control,'wrong'),(control[:9],'short')]:
 try:test_phase(r,label)
 except ValueError as ex:print('rejected',label,str(ex))
 else:raise AssertionError(label)
print('direct consumers',len(refs))
dense='!C1AGT14_Valid(cod1GenericDefinitions,stage.nodes,C1GA_COUNT)'
for text in (read(G),after[G]):
 assert fn(text,'static int ActorGenericTransactionCore(').count(dense)==2
assert 'if before.count(old)!=1:' in refs[test+'run_actor_look_state_test.py']
assert 'candidate=True,timing=timing,asan=asan,setanim=True' in read(test+'run_actor_eye_face_test.py')
assert 'if setanim:\n        command=state.base.build_command(' in refs[test+'run_actor_look_candidate_test.py']
print('Legacy dense anchor count 2 before and after. SET path bypasses state.build_command.')
receipt=json.dumps(dict(inputs=pins,delta=digest(delta),result={C:digest(new),P:digest(phase)},ordinary={k:digest(v) for k,v in after.items()}),sort_keys=True,indent=2)+'\n'
target=here/'receipt.json'
if sys.argv[4]=='record':target.write_bytes(receipt.encode())
assert target.read_text()==receipt
