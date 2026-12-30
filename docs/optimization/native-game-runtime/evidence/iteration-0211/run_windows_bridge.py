"""Execute original Windows startup owner with recording leaves, without OS I/O."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__)
for name in ['root','candidate','image','build-dir']:p.add_argument('--'+name,required=True,type=Path)
p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();P=a.candidate.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'
from run_actor_eye_query_test import function
common=(P/'src/qcommon/common.c').read_text(encoding='latin1');win=(P/'src/win32/win_cod1_startup_owner.inc').read_text();actual='\n'.join(['static qboolean com_startupSafeMode;','static int com_numConsoleLines;static char *com_consoleLines[32];static const char*current_token;','static void Cmd_TokenizeString(const char*s){current_token=s;}static char*Cmd_Argv(int i){if(i)abort();return(char*)current_token;}','#define Q_stricmp _stricmp',*[function(common[common.rindex(n):],n)for n in ['void Com_SetStartupSafeMode(','qboolean Com_SafeMode(']],'#define GetCurrentProcessId pid_leaf\n#define CreateFileA open_leaf\n#define CloseHandle close_leaf\n#define ReadFile read_leaf\n#define WriteFile write_leaf\n#define MessageBoxA dialog_leaf\n#define GetModuleFileNameA module_name_leaf\n#define OpenProcess process_leaf\n#define CreateToolhelp32Snapshot snapshot_leaf\n#define Module32First first_leaf\n#define Module32Next next_leaf\n#define DeleteFileA delete_leaf\n#define exit exit_leaf',win,'#undef exit'])
f=d/'test.c';f.write_text((E/'windows_bridge_test.c').read_text().replace('/* ACTUAL_PORT_FUNCTIONS */',actual));cc=Path(shutil.which('cl.exe'))
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmd=[str(cc),'/nologo','/W4','/WX','/O2','/MT','/Gy','/Oy-','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*(['/fsanitize=address','/Zi']if a.asan else[]),str(f),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'windows_bridge_test.c'),generated_source_sha256=sha(f),original_ENGINE_sha256=sha(a.image),production_inputs=[dict(path=x,sha256=sha(P/x))for x in ['src/qcommon/common.c','src/qcommon/cod1_startup_safe_mode.h','src/win32/win_cod1_startup_owner.inc','src/win32/win_main.c']],steps=[],scope='Complete native452c10 startup controller and452b80 basename builder,451f62 clean-delete window. Authored OS/dialog/other-process/localization/CRT/security-cookie leaves; no actual Windows marker/dialog/process enumeration or full shutdown. Actual complete Windows C owner/provider/basename/cleanup and common latch/safe functions included. Original instructions not ASan instrumented; authored observers and actual C proposal are. No whole WinMain/error loop, original process matcher execution or native localization acceptance.')
try:
 for label,args in [('compile',cmd),('run',[str(d/'test.exe'),str(a.image.resolve())])]:
  x=w.measure(args,d,label,w.windows_api(),120);r['steps'].append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS WINDOWS_BRIDGE'in r['result'];r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
