"""Run the actual CG dispatcher against authored traps, using a built CG object set.

Run in the x86 MSVC developer environment. No original resources are required.
Six relevant production TUs and authored fixtures are ASan-instrumented;
the other production objects are reused. The real engine/frame/device is absent.
"""
from pathlib import Path
import argparse,json,hashlib,shutil,subprocess,importlib.util,os,re

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('--proposal-root',type=Path,required=True);a.add_argument('--objects-root',type=Path,required=True)
 a.add_argument('--build-dir',type=Path,required=True);a.add_argument('--control',action='store_true');a.add_argument('--asan',action='store_true');x=a.parse_args()
 old=Path(__file__).parent.parent/'iteration-0150';p=x.proposal_root.resolve();b=x.build_dir.resolve();b.mkdir(parents=True,exist_ok=False);e=Path(__file__).parent
 spec=importlib.util.spec_from_file_location('buildcg',p/'tools/build_windows.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 target=json.loads((p/'tools/windows-x86.json').read_text())['cgame'];sets=json.loads((p/'tools/windows-headers.json').read_text())
 inputs=b/'inputs';shutil.copytree(p/'src',inputs/'src');(inputs/'main/ui').mkdir(parents=True);shutil.copyfile(p/'main/ui/menudef.h',inputs/'main/ui/menudef.h')
 for header,rev in sets[target['compile'][0]['headers']].items():shutil.copyfile(p/rev,inputs/header)
 flags=target['compile'][0]['flags']+['/I'+str(inputs/'src/cgame'),'/I'+str(inputs/'src'),'/sourceDependencies',str(b/'dependencies')]
 (b/'dependencies').mkdir()
 flags+=['/DC1_EXPLICIT_ARGS=1','/I'+str(old)]
 if not x.control:flags+=['/DC1_OWNED_CURSOR=1']
 if x.asan:flags+=['/fsanitize=address','/Zi']
 wrappers=['event_cursor_probe.c','effects_fixture.c','snapshot_fixture.c']
 for f in wrappers:shutil.copyfile((old/f if f=='effects_fixture.c' else e/f),b/f)
 sources=[str(b/f)for f in wrappers]
 if x.asan:sources.extend(str(inputs/('src/cgame/'+f+'.c'))for f in ['cg_weapons','cg_main'])
 m.run('cl.exe',flags+sources,b,'compile-fixtures')
 if x.asan:
  # cg_servercmds uses the production 722C header group, not the 453A core.
  first=sets[target['compile'][0]['headers']];last=sets[target['compile'][2]['headers']]
  for header in first.keys()|last.keys():
   rev=last.get(header,header)
   if rev!=first.get(header,header):shutil.copyfile(p/rev,inputs/header)
  m.run('cl.exe',flags+[str(inputs/'src/cgame/cg_servercmds.c')],b,'compile-servercmds')
 replaced={'cg_event','cg_effects','cg_snapshot'}|({'cg_weapons','cg_main','cg_servercmds'}if x.asan else set())
 objects=[str(x.objects_root/(Path(n).stem+'.obj'))for n in target['objects']if Path(n).stem not in replaced]
 objects+=[str(b/(Path(n).stem+'.obj'))for n in wrappers]
 if x.asan:objects.extend(str(b/(f+'.obj'))for f in ['cg_weapons','cg_main','cg_servercmds'])
 flags=[]
 for f in target['link']:
  if f=='@objects':flags+=objects
  elif f.startswith('/DEF:'):flags.append('/DEF:'+str(p/f[5:]))
  else:flags.append(f)
 m.run('link.exe',flags+['/DEBUG','/INCREMENTAL:NO','/OUT:'+str(b/'probe.dll')],b,'link-probe')
 f=['/nologo','/MT','/O2','/W3','/TC']+(['/Zi','/fsanitize=address']if x.asan else [])
 m.run('cl.exe',f+[str(old/'probe_main.c'),'/Fe:'+str(b/'probe.exe')],b,'compile-main')
 env=dict(os.environ);env['ASAN_OPTIONS']='detect_leaks=0'
 run=subprocess.run([str(b/'probe.exe'),str(b/'probe.dll')],cwd=b,env=env,capture_output=True,text=True,timeout=60)
 (b/'run.stdout.log').write_text(run.stdout,encoding='utf-8');(b/'run.stderr.log').write_text(run.stderr,encoding='utf-8')
 print(run.stdout,end='');print(run.stderr,end='')
 common=re.search(r'COMMON cases=(\d+) checks=(\d+) digest=([0-9a-f]+)',run.stdout)
 cursor=re.search(r'CURSOR cases=(\d+) checks=(\d+) failures=(\d+)',run.stdout)
 result=re.search(r'RESULT cases=(\d+) checks=(\d+) failures=(\d+)',run.stdout)
 receipt=dict(cursor=dict(cases=int(cursor[1]),checks=int(cursor[2]),failures=int(cursor[3]))if cursor else None,control=x.control,asan=x.asan,exit_code=run.returncode,common=dict(cases=int(common[1]),checks=int(common[2]),digest=common[3])if common else None,result=dict(cases=int(result[1]),checks=int(result[2]),failures=int(result[3]))if result else None,fixtures=[dict(path=str(old/n if n in ['effects_fixture.c','probe_main.c']else e/n),sha256=sha(old/n if n in ['effects_fixture.c','probe_main.c']else e/n))for n in wrappers+['probe_main.c']],module_sha256=sha(b/'probe.dll'),production_inputs=[dict(path=n,sha256=sha(inputs/n))for n in ['src/cgame/cg_event.c','src/cgame/cg_cod1_footsteps.inc','src/cgame/cg_cod1_turret_shot.inc','src/cgame/cg_cod1_impacts.h','src/cgame/cg_weapons.c','src/cgame/cg_local.h','src/cgame/cg_snapshot.c','src/cgame/cg_main.c','src/cgame/cg_servercmds.c']],instrumented='six production TUs + fixtures'if x.asan else 'none',scope='actual production dispatch/effects, authored outer globals/prepared caches/traps; no real frame/ownership cursor/network/audio device/campaign acceptance')
 (b/'report.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
 assert run.returncode==0 and common and result and result[3]=='0' and cursor and cursor[3]=='0'

if __name__=='__main__':main()
