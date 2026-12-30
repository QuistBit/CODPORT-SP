"""Bounded native hardware/profile execution with private original instructions."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib,struct
p=argparse.ArgumentParser(description=__doc__)
for name in ['root','image','descriptor','build-dir','resources']:p.add_argument('--'+name,required=True,type=Path)
p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'
desc=json.loads(a.descriptor.read_text());raw=a.image.read_bytes();loader=['static void load_original(const char*path){FILE*f;unsigned i;unsigned char*ptrs[21];const unsigned lengths[21]={'+','.join(str(x['bytes'])for x in desc['functions'])+'};','image=malloc(21393408);f=fopen(path,"rb");CHECK(f&&image&&fread(image,1,21393408,f)==21393408&&!fclose(f));']
starts={x['address']:x['name']for x in desc['functions']}
for i,fn in enumerate(desc['functions']):
 va=int(fn['address'],16);assert hashlib.sha256(raw[va-0x400000:va-0x400000+fn['bytes']]).hexdigest()==fn['source_sha256'];n=fn['name'];loader.append(f'native_{n}=ptrs[{i}]=VirtualAlloc(NULL,{fn["bytes"]},MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);CHECK(native_{n});memcpy(native_{n},image+{va-0x400000},{fn["bytes"]});')
for i,fn in enumerate(desc['functions']):
 if fn['name']=='startup':loader.append(f'ptrs[{i}][{fn["bytes"]}]=0xc3;')
 for x in fn['absolute_operands']:
  off=x['offset'];val=int(x['expected'],16);dest='native_'+starts[hex(val)]if hex(val)in starts else f'(image+{val-0x400000})';loader.append(f'CHECK(get32(ptrs[{i}]+{off})=={val}u);put32(ptrs[{i}]+{off},(uintptr_t){dest});')
 for x in fn['direct_calls']:
  off=x['offset'];target=x['target'];dest='(uintptr_t)native_'+starts[target]if target in starts else'external('+target+'u)';loader.append(f'put32(ptrs[{i}]+{off+1},{dest}-(uintptr_t)(ptrs[{i}]+{off+5}));')
loader+=['CHECK(FlushInstructionCache(GetCurrentProcess(),NULL,0));','for(i=0;i<21;i++){char name[32];snprintf(name,sizeof(name),"function-%u.private.bin",i);f=fopen(name,"wb");CHECK(f&&fwrite(ptrs[i],1,lengths[i],f)==lengths[i]&&!fclose(f));}}']
P=R/'build/native-game-runtime/iteration-0216/proposal';sys.path.insert(0,str(R/'tools/tests'));from run_actor_eye_query_test import function
common=(P/'src/qcommon/common.c').read_text(encoding='latin1');cvar=(P/'src/qcommon/cvar.c').read_text(encoding='latin1')
writers='\n'.join(function(common[common.rindex(n):],n)for n in ['void Com_WriteConfigToFile(','void Com_WriteConfiguration('])
startup='int com_numConsoleLines;char*com_consoleLines[32];\n#define MAX_CONSOLE_LINES 32\nstatic qboolean com_startupSafeMode;\n'+'\n'.join(function(common[common.rindex(n):],n)for n in ['void Com_ParseCommandLine(','qboolean Com_SafeMode(','void Com_StartupVariable('])+'\n'+(P/'src/qcommon/cod1_user_config_owner.h').read_text()
setter=function(cvar[cvar.rindex('void Cvar_Set_f('):],'void Cvar_Set_f(');seta=function(cvar[cvar.rindex('void Cvar_SetA_f('):],'void Cvar_SetA_f(')
native_commands='#define Cvar_Set2 set_native\n#define Cvar_Set_f NativeSetCommand\n#define Cvar_SetA_f NativeSetACommand\n#define Cvar_FindVar find_native\n'+setter+'\n'+seta+'\n#undef Cvar_Set2\n#undef Cvar_Set_f\n#undef Cvar_SetA_f\n#undef Cvar_FindVar\n'
override=function(common[common.rindex('void Com_StartupVariable('):],'void Com_StartupVariable(').replace('Com_StartupVariable','NativeStartupVariable');override='#define Cvar_Set native_forced\n#define Cvar_Get get_native\n'+override+'\n#undef Cvar_Set\n#undef Cvar_Get\n'
fullinit=function(common[common.rindex('void Com_Init('):],'void Com_Init(');start=fullinit.index('Cbuf_AddText( "exec default.cfg');end=fullinit.index('// get dedicated here for proper hunk megs initialization');block=fullinit[start:end];queue='static void PortQueue(void){\n'+block+'\n}\n';nativeblock=block[:block.index('Cbuf_Execute();')+len('Cbuf_Execute();')];queue+='static void NativeQueue(void){\n'+nativeblock+'\ncall_startup();\n}\n'
consumer=(P/'src/qcommon/cod1_recommended_config.inc').read_text(encoding='utf-8-sig').replace('#include "cod1_recommended_hardware.h"','')
keys=(P/'src/client/cl_keys.c').read_text(encoding='latin1');tables=keys[keys.index('typedef struct {'):keys.index('};',keys.index('keyname_t keynames_i[]'))+2];bindings='qkey_t keys[MAX_KEYS];\n'+tables+'\n'+'\n'.join(function(keys[keys.rindex(n):],n)for n in ['int Key_StringToKeynum(','char *Key_KeynumToString(','void Key_SetBinding(','char *Key_GetBinding(','void Key_Unbind_f(','void Key_Unbindall_f(','void Key_Bind_f(','void Key_WriteBindings(','void Key_Bindlist_f(','void CL_InitKeyCommands('])
text=(E/'startup_test.c').read_text(encoding='utf-8-sig').replace('/* GENERATED_ACTUAL_BINDINGS */',bindings)
for marker,body in [('GENERATED_NATIVE_LOADER','\n'.join(loader)),('GENERATED_ACTUAL_WRITERS',writers),('GENERATED_ACTUAL_STARTUP',startup),('GENERATED_PRIVATE_HEADER',(P/'src/qcommon/cod1_recommended_hardware.h').read_text()),('GENERATED_ACTUAL_RECOMMENDATION',consumer),('GENERATED_NATIVE_COMMANDS',native_commands),('GENERATED_NATIVE_OVERRIDES',override),('GENERATED_QUEUE_BLOCKS',queue)]:text=text.replace('/* '+marker+' */',body)
f=d/'test.c';f.write_text(text);cc=Path(shutil.which('cl.exe'))
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cvar_object=R/'build/native-game-runtime/iteration-0216/engine-windows-x86/obj/wolf/cvar.obj'
cvar_compile=None
if a.asan:
 cvar_object=d/'cvar-asan.obj';cvar_source=R/'build/native-game-runtime/iteration-0216/engine-windows-x86/inputs/src/qcommon/cvar.c';cvar_compile=[str(cc),'/nologo','/W4','/WX','/O2','/MT','/Gy','/Oy-','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/fsanitize=address','/Zi','/c',str(cvar_source),'/Fo:'+str(cvar_object)]
cmd=[str(cc),'/nologo','/W4','/WX','/O2','/MT','/Gy','/Oy-','/std:c11','/DWIN32','/DDEDICATED','/I'+str(P/'src'),'/D_CRT_SECURE_NO_WARNINGS',*(['/fsanitize=address','/Zi']if a.asan else[]),str(f),str(cvar_object),str(R/'build/native-game-runtime/iteration-0215/engine-v2-windows-x86/obj/wolf/cmd.obj'),str(R/'build/native-game-runtime/iteration-0215/engine-v2-windows-x86/obj/wolf/q_shared.obj'),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'startup_test.c'),generated_source_sha256=sha(f),descriptor_sha256=sha(a.descriptor),original_ENGINE_sha256=sha(a.image),production_cvar_source_sha256=sha(P/'src/qcommon/cvar.c'),resource_inputs=[dict(name=n,bytes=(a.resources/n).stat().st_size,sha256=sha(a.resources/n))for n in ['configure.csv.private','configure.cfg.private','localized_english_pak0.pk3-default.cfg.private']],steps=[],runs=[],scope='Actual connected common recommendation/config queue/overrides and complete command/Cvar objects plus ten exact production binding functions/five keyname tables compared with native recommendation/checksum/profile/Cvar/writer instructions. Private original default/configure resources and owned user/legacy files; scoped FS backend, not whole VFS, original native key ABI or full game/startup.')
try:
 for label,args in ([('compile-cvar-asan',cvar_compile)]if cvar_compile else[])+[('compile',cmd)]:
  x=w.measure(args,d,label,w.windows_api(),120);r['steps'].append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 for mode in ['first','second','third','override','legacy']:
  for backend in [1,0]:
   name=('native'if backend else'port')+('-legacy.private.cfg'if mode=='legacy'else'-config.private.cfg')
   if mode=='legacy':(d/('legacy-'+name)).write_text('seta r_picmip "4"\nseta com_recommendedSet "1"\n');legacy_sha=sha(d/('legacy-'+name))
   label=mode+('-native'if backend else'-port');x=w.measure([str(d/'test.exe'),str(a.image.resolve()),str(a.resources.resolve()),name,str(backend),mode],d,label,w.windows_api(),120);r['steps'].append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x;result=(d/(label+'.stdout.log')).read_text();assert 'PASS STARTUP'in result
   if mode=='legacy':assert sha(d/('legacy-'+name))==legacy_sha
   snapshot=d/(label+'.private.cfg');shutil.copyfile(d/name,snapshot);lines=snapshot.read_text().splitlines();canonical=sorted(x for x in lines if x.startswith(('seta ','bind ')));r['runs'].append(dict(mode=mode,backend=backend,result=result,archive_sha256=sha(snapshot),canonical_sha256=hashlib.sha256(('\n'.join(canonical)+'\n').encode()).hexdigest(),archive_count=sum(x.startswith('seta ')for x in canonical),binding_count=sum(x.startswith('bind ')for x in canonical)));print(result.strip())
  assert r['runs'][-1]['canonical_sha256']==r['runs'][-2]['canonical_sha256'],r['runs'][-2:]
 for backend in ['native','port']:
  def archive(mode):return {s.split(' ',2)[1]:s.split(' ',2)[2]for s in (d/(mode+'-'+backend+'.private.cfg')).read_text().splitlines()if s.startswith('seta ')}
  first,second,third,override,legacy=[archive(m)for m in ['first','second','third','override','legacy']]
  assert all(x['com_recommendedSet']=='\"1\"'and x['sys_cpuMHz']=='\"1000\"'and x['sys_sysMB']=='\"256\"'and x['sys_vidMB']=='\"64\"'for x in [first,second,third,override,legacy])
  assert 'sys_configSum'not in first and second['sys_configSum']=='\"239067564\"'and second==third and override['r_picmip']=='\"3\"'and legacy['r_picmip']=='\"4\"'and legacy['sys_configSum']=='\"0\"'
 r['status']='passed'
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
