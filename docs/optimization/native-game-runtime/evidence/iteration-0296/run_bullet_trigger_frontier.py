"""Compile actual producer inclusion, comparing contact damage to its parent."""
from pathlib import Path
import argparse,subprocess,os,sys,json,shutil,hashlib
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');p.add_argument('--control-ref');a=p.parse_args();r=a.root.resolve();b=a.build_dir.resolve();b.mkdir(parents=True,exist_ok=False)
 control=subprocess.check_output(['git','show',a.control_ref+':src/game/g_cod1_trigger_damage.inc'],cwd=r)if a.control_ref else None
 dev=Path('C:/Program Files/Microsoft Visual Studio/18/Community/Common7/Tools/VsDevCmd.bat')
 q=subprocess.run('cmd.exe /d /u /v:off /s /c "call "%CODPORT_VSDEVCMD%" -arch=x86 -host_arch=x86 >nul && set"',env=dict(os.environ,CODPORT_VSDEVCMD=str(dev)),capture_output=True,check=True)
 for line in q.stdout.decode('utf-16-le').splitlines():
  if '='in line and not line.startswith('='):k,v=line.split('=',1);os.environ[k]=v
 sys.path.insert(0,str(r/'tools/tests'));import run_gsc_float32_randomfloat_test as w
 cl=shutil.which('cl.exe');cmd=[cl,'/nologo','/std:c11','/O2','/MT','/W3','/D_CRT_SECURE_NO_WARNINGS','/I'+str(r/'src'),str(Path(__file__).with_name('bullet_trigger_frontier.c')),'/Fe:'+str(b/'frontier.exe'),'/Fo:'+str(b/'frontier.obj')]
 expected=1
 if a.control_ref:
  expected=0;q=b/'include/game/g_cod1_trigger_damage.inc';q.parent.mkdir(parents=True);q.write_bytes(control);cmd.insert(1,'/I'+str(b/'include'))
 cmd.insert(1,'/DEXPECT_DAMAGE='+str(expected))
 if a.asan:cmd.insert(1,'/fsanitize=address')
 steps=[w.measure(cmd,b,'compile',w.windows_api(),120)];assert steps[-1]['exit_code']==0,steps[-1]
 steps.append(w.measure([str(b/'frontier.exe')],b,'run',w.windows_api(),30));assert steps[-1]['exit_code']==0,steps[-1]
 cases=23 if expected else 15
 text=Path(steps[-1]['stdout']).read_text();assert 'cases='+str(cases)in text and 'expected_damage='+str(expected)in text
 producer=q if a.control_ref else r/'src/game/g_cod1_trigger_damage.inc'
 j=dict(status='PASS_BOUNDED_DAMAGE_TRANSACTION'if expected else 'PASS_CONTROL_MISSING_DAMAGE_REPRODUCED',cases=cases,asan=a.asan,source_ref=a.control_ref,producer_sha256=hashlib.sha256(producer.read_bytes()).hexdigest(),original_native_execution=False,whole_GAME=False,service_fixtures_only=True,steps=steps,stdout=text)
 (b/'receipt.json').write_text(json.dumps(j,indent=2)+'\n');print(json.dumps(dict(status=j['status'],cases=cases,asan=a.asan)))
if __name__=='__main__':main()
