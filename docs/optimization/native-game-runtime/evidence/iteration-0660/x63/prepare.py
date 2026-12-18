"""Materialize only SETANIM consumer sources and ordinary GAME texts in an empty worker directory."""
import ast,hashlib,json,sys,runpy,subprocess,re
from pathlib import Path
here=Path(__file__).resolve().parent
repo,ordinary,out=map(lambda x:Path(x).resolve(),sys.argv[1:4])
assert __debug__ and out.parent==Path('build/worker/x63').resolve()
base='3783b4f67fa11f67f9269726a6442b6203378b70'
prior=json.loads((here.parent/'x61/receipt.json').read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def get(k):return subprocess.check_output(['git','-C',str(repo),'show',base+':'+k])
before={}
def put(k,b):
 p=out/k;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 before[k]=sha(b)
out.mkdir()
for p in (ordinary/'src').rglob('*'):
 if p.is_file() and p.suffix in ('.inc','.h','.c','.def','.txt'):
  put(p.relative_to(ordinary).as_posix(),p.read_bytes())
module='docs/optimization/native-game-runtime/evidence/iteration-0331/build_prone_command.py'
ns={'ROOT':out,'Path':Path}
source=get(module).decode()
exec(source[source.index('HOST="src/game/gsc_host/"'):source.index('def main():')],ns)
changes=ns['all_sources']()
assert {k:sha(s.encode()) for k,s in changes.items()}==prior['ordinary']
for k,s in changes.items():(out/k).write_bytes(s.encode())
put('src/game/q_math.c',get('src/game/q_math.c'))
for extra in ('src/game/gsc_host/g_cod1_ai_array_host.inc','src/game/cod1_gsc/gsc_animation_catalog.inc'):put(extra,get(extra))
pin='docs/optimization/native-game-runtime/evidence/iteration-0009/input-manifest.json'
put(pin,get(pin))
files=set(subprocess.check_output(['git','-C',str(repo),'ls-tree','-r','--name-only',base,'tools/tests']).decode().splitlines())
todo=['tools/tests/'+s for s in ['run_actor_setanim_transaction_test.py','actor_setanim_transaction_test.c','actor_eye_query_test.c','actor_float_query_test.c','actor_setanim_profile.h','run_actor_look_phase_test.py']]
while todo:
 k=todo.pop()
 if k in before or k not in files:continue
 b=get(k);put(k,b)
 if k.endswith('.py'):
  for node in ast.walk(ast.parse(b)):
   if isinstance(node,ast.ImportFrom) and node.module:todo.append('tools/tests/'+node.module+'.py')
   if isinstance(node,ast.Import):todo.extend('tools/tests/'+n.name+'.py' for n in node.names)
 else:todo.extend('tools/tests/'+n for n in re.findall(r'#include\s+"([^"/]+)"',b.decode()))
patch=here.parent/'x61/tests.patch'
assert sha(patch.read_text().encode())==prior['delta']
subprocess.run(['git','apply','--directory='+out.relative_to(Path.cwd()).as_posix(),str(patch)],check=True)
assert all(sha((out/k).read_text().encode())==v for k,v in prior['result'].items())
subprocess.run(['git','apply','--directory='+out.relative_to(Path.cwd()).as_posix(),str(here/'standalone.patch')],check=True)
(out.parent/(out.name+'-inputs.json')).write_bytes(json.dumps(before,indent=2,sort_keys=True).encode())
print('Text inputs',len(before),'published E0333 over E0661 Aim and X61 verified')
