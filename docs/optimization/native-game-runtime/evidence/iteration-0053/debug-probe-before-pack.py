import ctypes,hashlib,importlib.util,json,os,subprocess,sys,time
from pathlib import Path
R=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime');E=R/'docs/optimization/native-game-runtime/evidence/iteration-0053';B=R/'build/native-campaign-runtime/e0055-debug-probe-v3';B.mkdir(parents=True,exist_ok=False)
spec=importlib.util.spec_from_file_location('ncd',R/'tools/automation/native_campaign_debug.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
ref=json.loads((R/'build/native-game-runtime/iteration-0033/final/plain/actor-engine-observer-manifest.json').read_bytes())['identity'];env=os.environ.copy();compiler=ref['compiler']['path'];env['PATH']=str(Path(compiler).parent)+os.pathsep+env['PATH']
vc=Path(compiler).parents[3];sdk=Path(r'C:/Program Files (x86)/Windows Kits/10');ver='10.0.26100.0'
env['INCLUDE']=';'.join(str(x)for x in [vc/'include',sdk/'Include'/ver/'ucrt',sdk/'Include'/ver/'shared',sdk/'Include'/ver/'um',sdk/'Include'/ver/'winrt'])
env['LIB']=';'.join(str(x)for x in [vc/'lib/x86',sdk/'lib'/ver/'ucrt/x86',sdk/'lib'/ver/'um/x86'])
src=E/'debug-crash-fixture.cpp';binary=B/'fixture.exe';cmd=[compiler,'/nologo','/W4','/WX','/Od','/Oy-','/EHsc','/MT',str(src),'/Fo:'+str(B/'fixture.obj'),'/Fe:'+str(binary),'/link','/MACHINE:X86','/INCREMENTAL:NO','/PDB:'+str(B/'fixture.pdb')]
build=subprocess.run(cmd,cwd=B,env=env,capture_output=True);(B/'build.stdout').write_bytes(build.stdout);(B/'build.stderr').write_bytes(build.stderr)
if build.returncode:raise RuntimeError(build.stdout.decode('utf-8','replace')+build.stderr.decode('utf-8','replace'))
reports=[]
for name,args,deadline in [('unhandled',[],15),('handled',['h'],10),('timeout',['s'],.3)]:
 out=B/name;out.mkdir();child=subprocess.Popen([str(binary),*args],creationflags=2,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);session=m.OwnDebugSession(child,out);start=time.monotonic();killed=False
 try:
  while child.poll() is None or not session.receipt['exit_event_seen']:
   session.pump(10)
   if time.monotonic()-start>deadline and child.poll() is None:
    child.terminate();killed=True
   if time.monotonic()-start>deadline+10:raise RuntimeError('Probe lifecycle deadline')
  code=child.wait(timeout=1)
 finally:
  if child.poll() is None:
   child.terminate()
   end=time.monotonic()+10
   while child.poll() is None and time.monotonic()<end:session.pump(10)
   child.wait(timeout=1)
  session.close()
 row={'case':name,'exit_code':code,'killed':killed,'wall_seconds':time.monotonic()-start,'receipt':session.snapshot()};reports.append(row);print(json.dumps({'case':name,'exit':code,'second_chance':len(row['receipt']['second_chance']),'errors':row['receipt']['errors']}),flush=True)
 if name=='unhandled':
  assert row['receipt']['second_chance'],row
  c=row['receipt']['second_chance'][0];assert c['code']==0xe06d7363 and c['dump_exception_context_validated'] or c['dump_thread_context_validated'],c
 elif name=='handled':assert code==0 and not row['receipt']['second_chance'] and any(x['code']==0xe0420055 for x in row['receipt']['application_first_chance'])
 else:assert killed and not row['receipt']['second_chance']
def pin(p):p=Path(p);return {'path':str(p.resolve()),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
report={'status':'passed','source':pin(R/'tools/automation/native_campaign_debug.py'),'fixture_source':pin(src),'fixture':pin(binary),'compile_command':cmd,'compiler':ref['compiler'],'scopes':'Actual x86 authored unhandled C++ throw, handled SEH preservation and timeout own-child cleanup, not GAME acceptance','cases':reports}
(E/'debug-validation.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print('PASS',flush=True)

