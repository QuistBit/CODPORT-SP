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

p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args()
R=a.root.resolve();E=Path(__file__).parent;d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);(d/'dependencies').mkdir();sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
canonical=R/'tools/tests/gsc_stack_compare.c';prefix=canonical.read_text().split('static void relay(')[0]
prefix=re.sub(r'#include "([^"]+)"',lambda m:'#include "'+(canonical.parent/m[1]).resolve().as_posix()+'"',prefix)
names=['require','prepare_profile','prepare','frame','finish','expect','lookup','record','validate','fog','owner','sink']
prefix='\n'.join('#define '+x+' archive_trial_'+x for x in names)+'\n'+prefix+'\n'+'\n'.join('#undef '+x for x in names)+'\n'
(d/'archive_trial.inc').write_text(prefix)
signature=(R/'src/game/cod1_gsc/gsc_fixture.h').read_text().split('GscRuntime *gsc_runtime_new_with_dynamic_randomfloat(',1)[1].split(');',1)[0].split(',');assert len(signature)==35
args=['t->program','archive_trial_fog','NULL','&entities','&access','&controls']+['NULL']*(len(signature)-8)+['t->why','sizeof(t->why)']
factory='static GscRuntime*root_factory(Trial*t){GscEntityHost entities={t,archive_trial_lookup,archive_trial_record,archive_trial_validate};GscEntityAccessHost access={0};GscEntityControlHost controls={0};controls.user=t;controls.setorigin=archive_trial_record;return gsc_runtime_new_with_dynamic_randomfloat('+','.join(args)+');}\n'
(d/'root_factory.inc').write_text(factory)
cc=Path(shutil.which('cl.exe'));steps=[]
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmd=[str(cc),'/nologo','/std:c11','/O2','/Gy','/MT','/fp:precise','/D_CRT_SECURE_NO_WARNINGS','/I'+str(R/'src/game/cod1_gsc'),'/I'+str(d),'/Fo'+str(d)+'/',*(['/fsanitize=address','/Zi']if a.asan else[]),str(E/'physical_root_test.c'),str(R/'src/game/cod1_gsc/gsc_native_imports.c'),str(R/'src/game/cod1_gsc/gsc_session.c'),'/sourceDependencies',str(d/'dependencies')+'/', '/Fe:'+str(d/'archive.exe'),'/link','/OPT:REF','/STACK:8388608']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'physical_root_test.c'),canonical_harness_sha256=sha(canonical),generated_trial_sha256=sha(d/'archive_trial.inc'),factory_sha256=sha(d/'root_factory.inc'),steps=steps)
try:
 for name,c in [('build',cmd)]:
  x=w.measure(c,d,name,w.windows_api(),180);steps.append(x);assert not x['exit_code'] and not x['timed_out'] and x['owned_child_reaped'] and not Path(x['stderr']).read_bytes(),x
 with private_catalogs(R,d,r) as private:
  x=w.measure([str(d/'archive.exe')],private,'run',w.windows_api(),180)
  for key in ['stdout','stderr']:
   target=d/Path(x[key]).name;shutil.copyfile(x[key],target);x[key]=str(target)
  steps.append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 r.update(status='PASS',result=Path(steps[-1]['stdout']).read_text(),exe_sha256=sha(d/'archive.exe'),dependencies=[dict(path=str(p),sha256=sha(p))for p in (d/'dependencies').glob('*.json')])
 assert 'PASS physical_root public_factories=5' in r['result'];print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
