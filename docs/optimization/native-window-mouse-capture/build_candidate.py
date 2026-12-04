"""Private opt-in input TU derivative; all other accepted inputs remain read-only."""
import datetime, hashlib, json, os, shutil, struct, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
SERVER=Path('C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
ACCEPTED=SERVER/'build/native-game-runtime/iteration-0048/windows-x86'
TOOLS=Path('C:/Program Files/Microsoft Visual Studio/18/Community/VC/Tools/MSVC/14.52.37025')
CL=TOOLS/'bin/Hostx86/x86/cl.exe'
LINK=TOOLS/'bin/Hostx86/x86/link.exe'
VCVARS=Path('C:/Program Files/Microsoft Visual Studio/18/Community/VC/Auxiliary/Build/vcvars32.bat')
LIBDIRS=[TOOLS/'lib/x86',Path('C:/Program Files (x86)/Windows Kits/10/Lib/10.0.26100.0/ucrt/x86'),Path('C:/Program Files (x86)/Windows Kits/10/Lib/10.0.26100.0/um/x86')]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p).resolve();return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def pins(ps):return [pin(p) for p in sorted(set(map(Path,ps)))]
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT,text=True).strip()
def rsp(p,args):p.write_bytes(b'\xff\xfe'+subprocess.list2cmdline(args).encode('utf-16le'))
def main():
 assert git('rev-parse','HEAD')=='ae049ddaeda25079b37085de655cd2eaf5af64fd'
 assert git('rev-parse','HEAD:src')=='0fe962e5eb7495f8727f177ddc42b0a228895658'
 assert git('branch','--show-current')=='test/native-window-mouse-capture'
 assert git('diff','--name-only','--','src')=='src/win32/win_input.c'
 assert sha(ACCEPTED/'bin/WolfSP.exe')=='385d5d348a9c6f8f0016e124f9959a35cd4450bea67568ed52a02777c8964abd'
 assert sha(LINK)=='59a0445cad5fbc30ba8aff10c05be84774fd332147c8aa2d0ca7781b542bfcae'
 assert not (OUT/'inputs').exists()
 source=ROOT/'src/win32/win_input.c'
 base_bytes=subprocess.check_output(['git','show','HEAD:src/win32/win_input.c'],cwd=ROOT)
 assert source.read_bytes().count(b'\r\n')==source.read_bytes().count(b'\n')
 patch=OUT/'source.patch';patch.write_bytes(subprocess.check_output(['git','diff','--no-color','--binary','--','src/win32/win_input.c'],cwd=ROOT))
 original_compile=ACCEPTED/'obj/wolf/compile-2.rsp'
 ca=original_compile.read_text(encoding='utf-16').split()
 first=next(i for i,a in enumerate(ca) if a.lower().endswith('.c'))
 ca=ca[:first]
 dep=ca.index('/sourceDependencies')
 ca[dep+1]=str(OUT/'dependencies')
 (OUT/'dependencies').mkdir();(OUT/'obj').mkdir();(OUT/'temp').mkdir()
 shutil.copytree(ACCEPTED/'obj/inputs',OUT/'inputs')
 private_source=OUT/'inputs/src/win32/win_input.c'
 assert private_source.read_bytes()==base_bytes or private_source.read_bytes().replace(b'\r\n',b'\n')==base_bytes.replace(b'\r\n',b'\n')
 private_source.write_bytes(source.read_bytes())
 obj=OUT/'obj/win_input.obj'
 ca+=['/DCODPORT_TEST_MOUSE_CAPTURE=1','/Fo'+str(obj),str(private_source)]
 compile_rsp=OUT/'compile.private.rsp';rsp(compile_rsp,ca)
 original_link=ACCEPTED/'obj/wolf/link.rsp'
 la=original_link.read_text(encoding='utf-16').split()
 accepted_obj=ACCEPTED/'obj/wolf/win_input.obj'
 assert sum(Path(a)==accepted_obj for a in la if not a.startswith('/'))==1
 la=[str(obj) if a==str(accepted_obj) else a for a in la]
 assert str(obj) in la
 candidate=OUT/'WolfSP.exe';mapfile=OUT/'WolfSP.map'
 la=[a for a in la if not a.upper().startswith('/OUT:')]
 la+=['/OUT:'+str(candidate),'/MAP:'+str(mapfile),'/IMPLIB:'+str(OUT/'WolfSP.lib'),'/PDB:'+str(OUT/'WolfSP.pdb'),'/ILK:'+str(OUT/'WolfSP.ilk'),'/MANIFESTFILE:'+str(OUT/'WolfSP.manifest')]
 link_rsp=OUT/'link.private.rsp';rsp(link_rsp,la)
 accepted_inputs=[original_compile,original_link,ACCEPTED/'bin/WolfSP.exe',ACCEPTED/'bin/uix86.dll',CL,LINK]
 accepted_inputs += list((ACCEPTED/'obj/inputs').rglob('*'))
 accepted_inputs=[p for p in accepted_inputs if p.is_file()]
 for a in original_link.read_text(encoding='utf-16').split():
  if not a.startswith('/') and Path(a).is_absolute():accepted_inputs.append(Path(a))
 accepted_inputs += [p for d in LIBDIRS for p in d.glob('*.lib')]
 before=pins(accepted_inputs)
 driver=OUT/'build.cmd'
 driver.write_text('@echo off\ncall "'+str(VCVARS)+'" >vcvars.log 2>&1\nif errorlevel 1 exit /b 1\nset "LIB='+';'.join(map(str,LIBDIRS))+'"\nset "LINK="\nset "_LINK_="\n"'+str(CL)+'" @"'+str(compile_rsp)+'" >compile.log 2>&1\nif errorlevel 1 exit /b 2\n"'+str(LINK)+'" @"'+str(link_rsp)+'" >link.log 2>&1\nif errorlevel 1 exit /b 3\nexit /b 0\n',encoding='ascii')
 env=os.environ.copy();env['TMP']=env['TEMP']=str(OUT/'temp')
 rc=subprocess.run(['cmd.exe','/d','/c',str(driver)],cwd=OUT,env=env).returncode
 after=pins(accepted_inputs)
 report={'schema':1,'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'passed' if rc==0 else 'failed','diagnostic_derivative':True,'production_acceptance':False,'worktree':str(ROOT),'branch':git('branch','--show-current'),'base_head':git('rev-parse','HEAD'),'base_src_tree':git('rev-parse','HEAD:src'),'compile_macro':'CODPORT_TEST_MOUSE_CAPTURE','explicit_opt_in':'+set in_testWindowCapture 1','default_cvar':0,'changed_source':pin(source),'source_patch':pin(patch),'base_source_sha256':hashlib.sha256(base_bytes).hexdigest(),'compile_response':pin(compile_rsp),'compile_command':[str(CL),'@'+str(compile_rsp)],'compile_flags':ca,'link_response':pin(link_rsp),'link_command':[str(LINK),'@'+str(link_rsp)],'link_returncode':0 if rc==0 else None,'build_returncode':rc,'existing_inputs_unchanged':before==after,'inputs_before':before,'inputs_after':after,'script':pin(__file__),'driver':pin(driver),'source_diff_paths':git('diff','--name-only','--','src').splitlines(),'game_launches':False,'gui_launches':False,'native_focus_tests':'Not run here per no-GUI instruction; root owns actual fixture/game trials.','reasons':{'1':'healthy','2':'repair','3':'foreground/inactive/gate','4':'geometry','5':'capture','6':'clip','7':'recenter','8':'poll','9':'disabled','10':'release'}}
 if rc==0:
  report['candidate']=pin(candidate);report['map']=pin(mapfile)
  data=candidate.read_bytes();off=struct.unpack_from('<I',data,60)[0]
  report['pe_machine']=struct.unpack_from('<H',data,off+4)[0]
  assert report['pe_machine']==332
 (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
 assert rc==0, f'Build failed rc={rc}; inspect private logs'
 assert before==after,'Accepted inputs changed'
 print(json.dumps({k:report[k] for k in ['status','candidate','map','changed_source','source_patch','existing_inputs_unchanged']},indent=2),flush=True)
if __name__=='__main__':main()
