"""Compile actual reliable transport/codec/error cleanup with native server ownership."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__)
for name in ['root','candidate','build-dir']:p.add_argument('--'+name,required=True,type=Path)
p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();P=a.candidate.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from run_actor_eye_query_test import function
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sv=(P/'src/server/sv_init.c').read_text(encoding='latin1');main=(P/'src/server/sv_main.c').read_text(encoding='latin1');common=(P/'src/qcommon/common.c').read_text(encoding='latin1');game=(P/'src/server/sv_game.c').read_text(encoding='latin1')
bodies='\n'.join([*[function(game,x)for x in ['sharedEntity_t *SV_GentityNum(','playerState_t *SV_GameClientNum(']],'#include "sv_cod1_localized_map.inc"','#include "sv_cod1_hud_marker.inc"',*[function(sv,x)for x in ['char *SV_GetReliableCommand(','qboolean SV_AddReliableCommand(','void SV_SetConfigstring(','void SV_GetConfigstring(','void SV_ClearServer(','void SV_Shutdown(']],*[function(main,x)for x in ['void SV_AddServerCommand(','static qboolean SV_Cod1QueueChecked(','qboolean SV_Cod1TrySendServerCommand(','char    *SV_ExpandNewlines(','void QDECL SV_SendServerCommand(']],'#include "sv_cod1_localized_queue.inc"',function(common,'void QDECL Com_Error(')])
source=(E/'transport_test.c').read_text().replace('/* ACTUAL_FUNCTIONS */',bodies);(d/'test.c').write_text(source)
cc=Path(shutil.which('cl.exe'));sources=[d/'test.c',P/'src/qcommon/msg.c',P/'src/qcommon/huffman.c',P/'src/game/q_shared.c']
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmd=[str(cc),'/nologo','/W3','/we4013','/wd4505','/O2','/MT','/Gy','/Oy-','/fp:strict','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(P/'src/server'),*(['/fsanitize=address','/Zi']if a.asan else[]),*[str(x)for x in sources],'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF']
inputs=['src/server/sv_init.c','src/server/sv_main.c','src/server/sv_game.c','src/server/server.h','src/server/sv_cod1_config_owner.inc','src/server/sv_cod1_localized_map.inc','src/server/sv_cod1_hud_marker.inc','src/server/sv_cod1_localized_queue.inc','src/qcommon/common.c','src/qcommon/cod1_native_string_pool.h','src/qcommon/msg.c','src/qcommon/huffman.c','src/game/q_shared.c']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'transport_test.c'),generated_source_sha256=sha(d/'test.c'),production_inputs=[dict(path=x,sha256=sha(P/x))for x in inputs],steps=[],scope='Actual queue/allocator/encoder/decoder/publication/Com_Error/SV_Shutdown; outer VM drop callback and OS/FS/Cvar/client/module leaves authored. No full VM/save/load/campaign acceptance.')
try:
 for label,args in [('compile',cmd),('run',[str(d/'test.exe')])]:
  x=w.measure(args,d,label,w.windows_api(),120);r['steps'].append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS CONNECTED_TRANSPORT groups=17'in r['result']
 template=(E.parent/'iteration-0205/server_test.c').read_text();old='assert(!C1ConfigCommit(10,&stage)&&!strcmp(C1NS_Text(&c1ConfigPool,old),"pending"));';assert template.count(old)==1;template=template.replace(old,'assert(!C1ConfigCommit(10,&stage)); /* Map clear revoked this private lease. */')
 q=(P/'src/game/q_shared.c').read_text(encoding='latin1');loc=(P/'src/server/sv_cod1_localized_map.inc').read_text();actual='\n'.join([function(q,'void Q_strncpyz('),*[function(sv,x)for x in ['void SV_SetConfigstring(','void SV_GetConfigstring(','void SV_ClearServer(']],function(loc,'static int C1LocalizedCommit('),'#include "sv_cod1_hud_marker.inc"']);reg=template.replace('/* GENERATED_ACTUAL_FUNCTIONS */',actual);f=d/'owner_regression.c';f.write_text(reg);r['regression_source_sha256']=sha(f)
 args=[str(cc),'/nologo','/W4','/we4013','/wd4505','/O2','/MT','/Gy','/Oy-','/fp:strict','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(P/'src/server'),*(['/fsanitize=address','/Zi']if a.asan else[]),str(f),'/Fe:'+str(d/'owner_regression.exe'),'/Fo:'+str(d/'owner_regression.obj'),'/link','/OPT:REF']
 for label,args in [('regression-compile',args),('regression-run',[str(d/'owner_regression.exe')])]:
  x=w.measure(args,d,label,w.windows_api(),120);r['steps'].append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 r['regression_result']=(d/'regression-run.stdout.log').read_text();assert 'groups=22'in r['regression_result'];r['status']='passed';print(r['result']+r['regression_result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
