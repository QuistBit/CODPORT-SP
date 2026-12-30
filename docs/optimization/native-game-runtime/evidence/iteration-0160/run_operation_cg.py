"""Actual CG bank/native0xAC ring/loop callers and legacy fallback; authored ENGINE operation leaves."""
from pathlib import Path
import argparse,json,hashlib,shutil,subprocess,importlib.util,os,re
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--proposal-root',type=Path,required=True);a.add_argument('--objects-root',type=Path,required=True);a.add_argument('--build-dir',type=Path,required=True);a.add_argument('--asan',action='store_true');x=a.parse_args()
 e=Path(__file__).parent;prior=e.parent/'iteration-0151';old=e.parent/'iteration-0150';p=x.proposal_root.resolve();b=x.build_dir.resolve();b.mkdir(parents=True,exist_ok=False)
 spec=importlib.util.spec_from_file_location('buildcg',p/'tools/build_windows.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);target=json.loads((p/'tools/windows-x86.json').read_text())['cgame'];sets=json.loads((p/'tools/windows-headers.json').read_text())
 inputs=b/'inputs';shutil.copytree(p/'src',inputs/'src');(inputs/'main/ui').mkdir(parents=True);shutil.copyfile(p/'main/ui/menudef.h',inputs/'main/ui/menudef.h');(b/'dependencies').mkdir()
 for h,v in sets[target['compile'][0]['headers']].items():shutil.copyfile(p/v,inputs/h)
 flags=target['compile'][0]['flags']+['/I'+str(inputs/'src/cgame'),'/I'+str(inputs/'src'),'/I'+str(old),'/sourceDependencies',str(b/'dependencies'),'/DC1_EXPLICIT_ARGS=1','/DC1_OWNED_CURSOR=1']+(['/fsanitize=address','/Zi']if x.asan else[])
 files=[e/'operation_cg_probe.c',old/'effects_fixture.c',e.parent/'iteration-0158/snapshot_apply_fixture.c',e/'operation_ents_fixture.c']
 for f in files:shutil.copyfile(f,b/f.name)
 prior=(e.parent/'iteration-0158/snapshot_apply_probe.c').read_text().replace('__declspec(dllexport)int C1EventProbe(void)','static int RetainedApplyProbe(void)');prior=prior.replace('}else if(code==C1NC_SYSCALL)', '}else if(code==C1NO_SYSCALL){const c1noRequest_t*q=va_arg(ap,const c1noRequest_t*);++operationTraps;check(C1NO_Valid(q),"actual native operation packet");if(operationFault==1)CG_CheckEvents(cg_entities+MAX_CLIENTS);if(operationFault==2)C1SnapshotResetFixture(cg_entities+MAX_CLIENTS);if(operationFault==3){operationFault=0;r=0;}else if(current_request(&q->binding.entity)){++operationSelections;r=C1NO_SELECTED;}}else if(code==CG_S_ADDLOOPINGSOUND){++legacyLoops;}else if(code==C1NC_SYSCALL)');(b/'retained_apply.inc').write_text(prior)
 sources=[str(b/f.name)for f in files]+([str(inputs/'src/cgame/cg_main.c')]if x.asan else[])
 m.run('cl.exe',flags+sources,b,'compile-fixtures')
 replaced={'cg_event','cg_effects','cg_snapshot','cg_ents'}|({'cg_main'}if x.asan else set())
 objects=[str(x.objects_root/(Path(n).stem+'.obj'))for n in target['objects']if Path(n).stem not in replaced]+[str(b/(f.stem+'.obj'))for f in files]+([str(b/'cg_main.obj')]if x.asan else[])
 link=[]
 for f in target['link']:
  if f=='@objects':link+=objects
  elif f.startswith('/DEF:'):link.append('/DEF:'+str(p/f[5:]))
  else:link.append(f)
 m.run('link.exe',link+['/DEBUG','/INCREMENTAL:NO','/OUT:'+str(b/'probe.dll')],b,'link-probe')
 m.run('cl.exe',['/nologo','/MT','/O2','/W3','/TC',*(['/Zi','/fsanitize=address']if x.asan else[]),str(old/'probe_main.c'),'/Fe:'+str(b/'probe.exe')],b,'compile-main')
 env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0');run=subprocess.run([str(b/'probe.exe'),str(b/'probe.dll')],cwd=b,env=env,capture_output=True,text=True,timeout=30)
 (b/'run.stdout.log').write_text(run.stdout);(b/'run.stderr.log').write_text(run.stderr);print(run.stdout,end='');print(run.stderr,end='');r=re.search(r'OPERATION_CG groups=(\d+) failures=(\d+)',run.stdout)
 report=dict(exit_code=run.returncode,asan=x.asan,result=dict(groups=int(r[1]),failures=int(r[2]))if r else None,production_inputs=[dict(path=n,sha256=sha(p/n))for n in ['src/cgame/cg_event.c','src/cgame/cg_local.h','src/cgame/cg_main.c','src/cgame/cg_cod1_native_sound_entity.inc','src/cgame/cg_syscalls.c','src/cgame/cg_snapshot.c','src/cgame/cg_cod1_native_snapshot.inc','src/cgame/cg_ents.c','src/cgame/cg_cod1_native_sound_operation.inc','src/game/bg_cod1_native_sound_operation.h']],fixtures=[dict(path=str(f),sha256=sha(f))for f in [*files,e.parent/'iteration-0158/snapshot_apply_probe.c',old/'event_dispatch_probe.c',old/'probe_main.c']],module_sha256=sha(b/'probe.dll'),executable_sha256=sha(b/'probe.exe'),instrumented='event/snapshot/effects/main complete TUs plus fixtures'if x.asan else'none',scope='Actual complete CG reader, initial/next installation, snapshot/entity transition, current/bind request producers, native/legacy event routing; authored ENGINE snapshot/source/current/bind/config/resource services. No actual GAME/backend/full-world acceptance.')
 (b/'report.json').write_text(json.dumps(report,indent=2)+'\n');assert run.returncode==0 and r and r[2]=='0'
if __name__=='__main__':main()
