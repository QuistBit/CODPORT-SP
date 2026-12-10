"""Build the real VM archive unit and natural nested wait/resume check."""
from pathlib import Path
import argparse,sys,json,hashlib,shutil,re

from contextlib import contextmanager
import tempfile,zipfile
@contextmanager
def private_catalogs(R,d,report):
 from native_game_setanim_assets import PIN,archive_receipt
 main=Path(r'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main')
 expected={p['name']:p for p in json.loads(PIN.read_text())['original_pk3']};report['resources']=[]
 with tempfile.TemporaryDirectory(prefix='codport-private-root-') as tmp:
  private=Path(tmp);needed={'animtrees/generic_human.atr','animtrees/mg42.atr'}
  for path in sorted(main.glob('*.pk3'),reverse=True):
   if not needed:break
   with zipfile.ZipFile(path) as z:
    found=[n for n in z.namelist()if n.lower()in needed]
    if not found:continue
    pin=archive_receipt(path,expected)
    for name in found:
     data=z.read(name);(private/Path(name).name).write_bytes(data);report['resources'].append(dict(path=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),**pin));needed.remove(name.lower())
  assert not needed;report['commercial_bytes_published']=False
  yield private
 report['temporary_assets_removed']=not private.exists()

p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');p.add_argument('--baseline',action='store_true');p.add_argument('--repetitions',type=int,default=100);a=p.parse_args()
R=a.root.resolve();E=Path(__file__).parent;d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);(d/'dependencies').mkdir();sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
canonical=R/'tools/tests/gsc_stack_compare.c';prefix=canonical.read_text().split('static void relay(')[0]
prefix=re.sub(r'#include "([^"]+)"',lambda m:'#include "'+(canonical.parent/m[1]).resolve().as_posix()+'"',prefix)
names=['require','prepare_profile','prepare','frame','finish','expect','lookup','record','validate','fog','owner','sink']
prefix='\n'.join('#define '+x+' archive_trial_'+x for x in names)+'\n'+prefix+'\n'+'\n'.join('#undef '+x for x in names)+'\n'
prefix=prefix.replace('vfprintf(stderr, format, args);','vfprintf(stdout, format, args);')
(d/'archive_trial.inc').write_text(prefix)
signature=(R/'src/game/cod1_gsc/gsc_session.h').read_text().split('GscSession *gsc_session_create_with_dynamic_randomfloat(',1)[1].split(');',1)[0].split(',');assert len(signature)==33
args=['host','entities','access','controls']+['NULL']*27+['error','cap'];args[10]='console'
factory='#include "'+(R/'src/game/cod1_gsc/gsc_session.c').as_posix()+'"\nGscSession*session_factory(const GscSessionHost*host,const GscEntityHost*entities,const GscEntityAccessHost*access,const GscEntityControlHost*controls,const GscSessionConsoleHost*console,char*error,size_t cap){return gsc_session_create_with_dynamic_randomfloat('+','.join(args)+');}\nGscRuntime*session_vm(GscSession*s){return s->runtime;}\nconst char*session_root_name(unsigned n){return n<GSC_GLOBAL_SCRIPT_ROOT_COUNT?gsc_global_script_names[n]:NULL;}\n'
(d/'session_bridge.c').write_text(factory)
cc=Path(shutil.which('cl.exe'));steps=[]
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmd=[str(cc),'/nologo','/std:c11','/O2','/Gy','/MT','/fp:precise','/D_CRT_SECURE_NO_WARNINGS','/I'+str(R/'src/game/cod1_gsc'),'/I'+str(d),'/Fo'+str(d)+'/',*(['/fsanitize=address','/Zi']if a.asan else[]),*(['/DTEST_OWNED_EVENT_ARCHIVE']if not a.baseline else[]),str(E/'archive_cost_test.c'),str(R/'src/game/cod1_gsc/gsc_native_imports.c'),str(d/'session_bridge.c'),'/sourceDependencies',str(d/'dependencies')+'/', '/Fe:'+str(d/'archive.exe'),'/link','/OPT:REF','/STACK:8388608']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'archive_cost_test.c'),canonical_harness_sha256=sha(canonical),generated_trial_sha256=sha(d/'archive_trial.inc'),factory_sha256=sha(d/'session_bridge.c'),steps=steps)
try:
 for name,c in [('build',cmd)]:
  x=w.measure(c,d,name,w.windows_api(),180);steps.append(x);assert not x['exit_code'] and not x['timed_out'] and x['owned_child_reaped'] and not Path(x['stderr']).read_bytes(),x
 with private_catalogs(R,d,r) as private:
  r['results']=[]
  order=[0,1,1,0,1,0,0,1]if not a.asan else[0,1]
  for depth in (2,4,8,14):
   for trial,profile in enumerate(order):
    x=w.measure([str(d/'archive.exe'),str(profile),str(depth),str(a.repetitions)],private,'run-'+str(depth)+'-'+str(trial),w.windows_api(),120)
    for key in ['stdout','stderr']:
     target=d/Path(x[key]).name;shutil.copyfile(x[key],target);x[key]=str(target)
    steps.append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
    result=json.loads(Path(x['stdout']).read_text());assert result['status']=='PASS'and result['profile']==profile and result['depth']==depth;r['results'].append(dict(trial=trial,**result))
 r.update(status='PASS',exe_sha256=sha(d/'archive.exe'),dependencies=[dict(path=str(p),sha256=sha(p))for p in(d/'dependencies').glob('*.json')])
 print(json.dumps(dict(status='PASS',trials=len(r['results']),Sessions=sum(z['repetitions']+z['warmup_Sessions']for z in r['results']),asan=a.asan)))
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
