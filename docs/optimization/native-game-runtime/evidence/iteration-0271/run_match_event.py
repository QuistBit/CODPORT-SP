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
  private=Path(tmp);needed={'animtrees/generic_human.atr','animtrees/mg42.atr','maps/training.bsp'}
  for path in sorted(main.glob('*.pk3'),reverse=True):
   if not needed:break
   with zipfile.ZipFile(path) as z:
    found=[n for n in z.namelist()if n.lower()in needed]
    if not found:continue
    pin=archive_receipt(path,expected)
    for name in found:
     data=z.open(name).read(8)if name.lower().endswith('.bsp')else z.read(name);(private/Path(name).name).write_bytes(data);report['resources'].append(dict(path=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),**pin));needed.remove(name.lower())
  assert not needed;report['commercial_bytes_published']=False
  yield private
 report['temporary_assets_removed']=not private.exists()

p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');p.add_argument('--baseline',action='store_true');p.add_argument('--game-build',type=Path,required=True);a=p.parse_args()
R=a.root.resolve();E=Path(__file__).parent;d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);(d/'dependencies').mkdir();sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
canonical=R/'tools/tests/gsc_stack_compare.c';prefix=canonical.read_text().split('static void relay(')[0]
prefix=re.sub(r'#include "([^"]+)"',lambda m:'#include "'+(canonical.parent/m[1]).resolve().as_posix()+'"',prefix)
names=['require','prepare_profile','prepare','frame','finish','expect','lookup','record','validate','fog','owner','sink']
prefix='\n'.join('#define '+x+' archive_trial_'+x for x in names)+'\n'+prefix+'\n'+'\n'.join('#undef '+x for x in names)+'\n'
prefix=prefix.replace('vfprintf(stderr, format, args);','vfprintf(stdout, format, args);')
prefix=prefix.replace('G_Printf(', 'node_fixture_printf(')
(d/'archive_trial.inc').write_text(prefix)
signature=(R/'src/game/cod1_gsc/gsc_session.h').read_text().split('GscSession *gsc_session_create_with_dynamic_randomfloat(',1)[1].split(');',1)[0].split(',');assert len(signature)==33
args=['host','entities','access','controls']+['NULL']*27+['error','cap'];args[10]='console';# no GAME entity-collection override is needed by readonly node queries
factory='#include "'+(R/'src/game/cod1_gsc/gsc_session.c').as_posix()+'"\nextern const GscEntityCollectionHost*game_child_collection(void);\nGscSession*session_factory(const GscSessionHost*host,const GscEntityHost*entities,const GscEntityAccessHost*access,const GscEntityControlHost*controls,const GscSessionConsoleHost*console,char*error,size_t cap){return gsc_session_create_with_dynamic_randomfloat('+','.join(args)+');}\nGscRuntime*session_vm(GscSession*s){return s->runtime;}\nconst char*session_root_name(unsigned n){return n<GSC_GLOBAL_SCRIPT_ROOT_COUNT?gsc_global_script_names[n]:NULL;}\n'
(d/'session_bridge.c').write_text(factory)
cc=Path(shutil.which('cl.exe'));steps=[];game=json.loads(a.game_build.read_text());assert game['status']=='PASS';game_inputs=Path(game['input_root']);game_obj=Path(game['object_dir'])
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
# Reuse the addressed original GAME bootstrap/adapter. Recompile only its
# bridge against this candidate ABI, then link actual GAME production owners.
game_sources={'g_spawn':(E/'game_event_bridge.in.c').read_text().replace('@SPAWN@',(game_inputs/'src/game/g_spawn.c').as_posix()),'game_event_adapter':None}
for name,text in game_sources.items():
 source=E/'game_event_adapter.c'if text is None else d/(name+'_bridge.c')
 if text is not None:source.write_text(text)
 oldcmd=game['steps'][2 if name=='g_spawn'else 0]['command'];flags=[];i=1
 while i<len(oldcmd):
  x=oldcmd[i]
  if x.endswith('.c'):break
  if x=='/sourceDependencies':i+=2;continue
  if x.startswith(('/Fo','/MP')):i+=1;continue
  flags.append(x);i+=1
 c=[str(cc),*flags,'/I'+str(R/'src/game'),'/Fo'+str(d/(name+'.obj')),'/sourceDependencies',str(d/'dependencies'),str(source)]
 st=w.measure(c,d,'compile-'+name,w.windows_api(),180);steps.append(st);assert not st['exit_code']and not st['timed_out']and st['owned_child_reaped'],st
game_objects=[x for x in game['steps'][-1]['command']if x.endswith('.obj')and Path(x).stem not in {'gsc_fixture','gsc_session','gsc_native_imports','g_spawn'}]+[str(d/'g_spawn.obj'),str(d/'game_event_adapter.obj')]
cmd=[str(cc),'/nologo','/std:c11','/O2','/Gy','/MT','/fp:precise','/D_CRT_SECURE_NO_WARNINGS','/I'+str(R/'src/game/cod1_gsc'),'/I'+str(d),'/Fo'+str(d)+'/',*(['/fsanitize=address','/Zi']if a.asan else[]),*(['/DTEST_MATCH_EVENT_ARCHIVE']if not a.baseline else[]),str(E/'match_event_test.c'),str(R/'src/game/cod1_gsc/gsc_native_imports.c'),str(d/'session_bridge.c'),*game_objects,'/sourceDependencies',str(d/'dependencies')+'/', '/Fe:'+str(d/'archive.exe'),'/link','/LTCG','winmm.lib','/OPT:REF','/STACK:8388608']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'match_event_test.c'),canonical_harness_sha256=sha(canonical),generated_trial_sha256=sha(d/'archive_trial.inc'),factory_sha256=sha(d/'session_bridge.c'),steps=steps)
try:
 for name,c in [('build',cmd)]:
  x=w.measure(c,d,name,w.windows_api(),180);steps.append(x);assert not x['exit_code'] and not x['timed_out'] and x['owned_child_reaped'] and not Path(x['stderr']).read_bytes(),x
 with private_catalogs(R,d,r) as private:
  r['results']=[]
  for selected,scenario in ([(0,0),(1,0),(1,1),(1,7),(1,8),(1,9),(1,12),(1,13)]if a.baseline else[(0,0),(1,0),(-1,0),(1,1),(1,2),(1,3),(1,4),(1,5),(1,6),(1,7),(1,8),(1,9),(1,10),(1,11),(1,12),(1,13)]):
   x=w.measure([str(d/'archive.exe'),str(selected),str(scenario)],private,'run-'+str(selected)+'-'+str(scenario),w.windows_api(),60)
   for key in ['stdout','stderr']:
    target=d/Path(x[key]).name;shutil.copyfile(x[key],target);x[key]=str(target)
   steps.append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
   output=Path(x['stdout']).read_text();assert 'PASS match_event'in output;r['results'].append(dict(selected=selected,scenario=scenario,output=output))
 r.update(status='PASS',exe_sha256=sha(d/'archive.exe'),dependencies=[dict(path=str(p),sha256=sha(p))for p in(d/'dependencies').glob('*.json')],game_build_sha256=sha(a.game_build),game_source_src_tree=game['source_src_tree'],GAME_IR_instrumented=False)
 print(json.dumps(dict(status='PASS',cases=len(r['results']),asan=a.asan,actual_GAME=True)))

finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
