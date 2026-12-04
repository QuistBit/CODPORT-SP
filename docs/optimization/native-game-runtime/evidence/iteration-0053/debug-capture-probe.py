import ctypes,hashlib,importlib.util,json,os,subprocess,sys,time
from pathlib import Path
R=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime');E=R/'docs/optimization/native-game-runtime/evidence/iteration-0053';B=R/'build/native-campaign-runtime/e0055-debug-probe-v5';B.mkdir(parents=True,exist_ok=False)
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
  c=row['receipt']['second_chance'][0];assert c['code']==0xe06d7363 and c['dump_exception_context_validated'],c
 elif name=='handled':assert code==0 and not row['receipt']['second_chance'] and any(x['code']==0xe0420055 for x in row['receipt']['application_first_chance'])
 else:assert killed and not row['receipt']['second_chance']
def pin(p):p=Path(p);return {'path':str(p.resolve()),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
layout_source=E/'debug-layout-fixture.c';layout_binary=B/'sdk-layout.exe';env64=env.copy();compiler64=Path(compiler).parents[1]/'x64/cl.exe';env64['PATH']=str(compiler64.parent)+os.pathsep+env64['PATH'];env64['LIB']=';'.join(str(x)for x in [vc/'lib/x64',sdk/'lib'/ver/'ucrt/x64',sdk/'lib'/ver/'um/x64'])
layout_cmd=[str(compiler64),'/nologo','/W4','/WX','/MT',str(layout_source),'/Fo:'+str(B/'layout.obj'),'/Fe:'+str(layout_binary),'/link','/MACHINE:X64']
l=subprocess.run(layout_cmd,cwd=B,env=env64,capture_output=True);assert l.returncode==0,(l.stdout,l.stderr)
layout=json.loads(subprocess.check_output([str(layout_binary)],cwd=B));assert layout=={'debug_event':176,'exception_record':152,'dump_exception':16,'dump_pointer_offset':4,'exception_pointers':16,'wow64_context':716},layout
emergency_dir=B/'constructor-failure';(emergency_dir/'debug').mkdir(parents=True);child=subprocess.Popen([str(binary),'s'],creationflags=2,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:m.OwnDebugSession(child,emergency_dir)
except FileExistsError:emergency=m.emergency_reap_owned(child)
else:raise AssertionError('Expected existing-debugdir constructor refusal')
assert child.poll() is not None and emergency['owned_child_reaped'] and emergency['exit_event_seen']
failed_dir=R/'build/native-campaign-runtime/e0055-debug-probe-v3/unhandled/debug';failed=json.loads((failed_dir/'exception-001.json').read_bytes())
report={'status':'passed','source':pin(R/'tools/automation/native_campaign_debug.py'),'fixture_source':pin(src),'fixture':pin(binary),'compile_command':cmd,'compiler':ref['compiler'],'scopes':'Actual x86 authored unhandled C++ throw, handled SEH preservation and timeout own-child cleanup, not GAME acceptance','cases':reports,'SDK_layout':{'source':pin(layout_source),'binary':pin(layout_binary),'compile_command':layout_cmd,'actual':layout},'constructor_failure_cleanup':emergency,'prior_prepack_failure':{'source':pin(E/'debug-capture-before-pack.py'),'receipt':pin(failed_dir/'exception-001.json'),'native_writer_error':failed['exception_pointer_dump_attempt']['writer_error'],'cause':'MINIDUMP_EXCEPTION_INFORMATION needs SDK pack4; previous native ctypes default aligned pointer at8 rather than4. Corrected before game launch; failedsource and private receipts retained.','fallback_full_dump':failed['private_dump'],'exception_stream_absent':not failed['dump_inspection']['exception_stream']}}
(E/'debug-validation.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print('PASS',flush=True)


