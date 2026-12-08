"""Check real save-admission/restart callers with the unchanged native owner.

FS, VM execution and outer world/client services are explicit recording leaves.
The saved-prefix fixtures are not claims of complete playable campaign saves.
"""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__)
for name in ['root','candidate','build-dir']:p.add_argument('--'+name,required=True,type=Path)
p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();P=a.candidate.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent;oldE=E.parent/'iteration-0206'
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from run_actor_eye_query_test import function
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
generator=(oldE/'run_transport.py').read_text();scope=dict(P=P,function=function);exec(generator[generator.index("sv=(P/"):generator.index("source=(E/")],scope);bodies=scope['bodies'].replace('#include "sv_cod1_localized_map.inc"','')
base=(oldE/'transport_test.c').read_text();base=base.replace(function(base,'void SV_ShutdownGameProgs(').rstrip(),'void SV_ShutdownGameProgs(void);');base=base.replace(function(base,'void Cvar_Set(').rstrip(),'void Cvar_Set(const char*name,const char*value){assert(name&&value);observed_cvar(name,value);sys_calls++;}')
context=(E/'persistence_context.c').read_text();where=context.index('static int QDECL config_syscall');prelude=context[:where];leaves=context[where:]
base=base.replace('static cvar_t maxcv,gamecv,runcv,clcv,dedcv;',prelude+'\nstatic cvar_t maxcv,gamecv,runcv,clcv,dedcv;')
game=scope['game'];commands=(P/'src/server/sv_ccmds.c').read_text(encoding='latin1');save=(P/'src/game/g_save.c').read_text(encoding='latin1');traps=(P/'src/game/g_syscalls.c').read_text(encoding='latin1')
actual='\n'.join([*[function(game,x)for x in ['static void SV_ClearGameEntityReferences(','void SV_ShutdownGameProgs(','static void SV_InitGameVM(','void SV_RestartGameProgs(']],*[function(commands,x)for x in ['static qboolean SV_ReadSaveGameHeader(','static qboolean SV_MapAvailable(','static qboolean SV_CopyCurrentSave(','static void SV_RestartAccepted(','void    SV_LoadGame_f(']],function(save,'static qboolean G_ReadBoundedInfoString('),function(traps,'void trap_SetConfigstring('),function(traps,'void trap_GetConfigstring(')])
source=base.replace('/* ACTUAL_FUNCTIONS */','#include "sv_cod1_localized_map.inc"\n'+leaves+'\n'+bodies+'\n'+actual);source=source.replace(function(source,'int main(void)').rstrip(),(E/'persistence_cases.c').read_text());(d/'test.c').write_text(source)
cc=Path(shutil.which('cl.exe'));sources=[d/'test.c',P/'src/qcommon/msg.c',P/'src/qcommon/huffman.c',P/'src/game/q_shared.c']
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmd=[str(cc),'/nologo','/W3','/we4013','/wd4505','/O2','/MT','/Gy','/Oy-','/fp:strict','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(P/'src/server'),*(['/fsanitize=address','/Zi']if a.asan else[]),*[str(x)for x in sources],'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF']
inputs=['src/server/sv_ccmds.c','src/server/sv_game.c','src/server/sv_init.c','src/server/sv_cod1_config_owner.inc','src/server/sv_cod1_localized_map.inc','src/server/sv_cod1_localized_queue.inc','src/server/server.h','src/qcommon/qcommon.h','src/qcommon/vm_local.h','src/qcommon/cod1_native_string_pool.h','src/qcommon/msg.c','src/qcommon/huffman.c','src/game/q_shared.c','src/game/q_shared.h','src/game/g_save.c','src/game/g_syscalls.c']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'persistence_context.c'),cases_sha256=sha(E/'persistence_cases.c'),base_fixture_sha256=sha(oldE/'transport_test.c'),generated_source_sha256=sha(d/'test.c'),production_inputs=[dict(path=x,sha256=sha(P/x))for x in inputs],steps=[],scope='Actual save header/copy/load/restart/module wrapper/InitGameVM, bounded fog reader and two configstring traps plus unchanged native owner/queue/codec. Opaque VM/FS/world/client leaves authored; no full entity/GSC/game save restore.')
try:
 for label,args in [('compile',cmd),('run',[str(d/'test.exe')])]:
  x=w.measure(args,d,label,w.windows_api(),120);r['steps'].append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS PERSISTENCE_CALLERS groups=12 save_version=25'in r['result'];r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
