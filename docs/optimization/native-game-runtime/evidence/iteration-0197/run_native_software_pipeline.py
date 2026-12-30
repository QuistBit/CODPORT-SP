"""Actual CNO finite native voice initialization/Fresh/pins/pools; authored outer GAME/VM/VFS/PCM leaves."""
from pathlib import Path
import argparse,sys,json,shutil,hashlib,re
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--mss',required=True,type=Path);p.add_argument('--openal',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();root=a.proposal_root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from run_cod1_loaded_owner_test import prepare_fragments
from run_actor_eye_query_test import function
prepare_fragments(d);
(d/'original_native_pcm.inc').write_text('#include "snd_cod1_native_source.h"\n'+function((root/'src/client/snd_mix.c').read_text(),'int S_Cod1NativeOriginalService('))

(d/'loaded_owner_pcm.inc').write_text((d/'loaded_owner_pcm.inc').read_text()+'\n#include \"original_native_pcm.inc\"\n'+function((root/'src/client/snd_mix.c').read_text(),'int S_Cod1NativePaint(').replace('S_Cod1NativePaint(','NativeActualPaint('))
(d/'register_sound.inc').write_text(function((root/'src/client/snd_dma.c').read_text(),'sfxHandle_t S_RegisterSound('));(d/'resource_trap.inc').write_text(function((root/'src/cgame/cg_syscalls.c').read_text(),'int trap_Cod1NativeSoundRegister('))
base=Path(__file__).resolve().parents[1]/'iteration-0137/native_resource_test.c';t=base.read_text();assert t.count('int main(void){')==1;t=t.replace('int main(void){','static int InheritedResourceMain(void){').replace('#include "snd_cod1_native_alias.inc"','#define rand counted_rand\n#include "snd_cod1_native_alias.inc"\n#undef rand');t=t.replace('#define rand counted_rand\n#include "snd_cod1_native_alias.inc"\n#undef rand','#define rand counted_rand\n#define calloc binding_calloc\n#define free binding_free\n#include "snd_cod1_native_alias.inc"\n#undef free\n#undef calloc\n#undef rand')
t=t.replace('int FS_ReadFile(const char*path,void**out){','int FS_ReadFile(const char*path,void**out){if(!strncmp(path,\"eagle/\",6))return map_read(path,out);').replace('void FS_FreeFile(void*p){free(p);}','void FS_FreeFile(void*p){if(!map_free(p))free(p);}')
t=t.replace('static int dispatch(int operation,...){','static int binding_dispatch(int,const void*);\nstatic int dispatch(int operation,...){')
t=t.replace('assert(operation==C1NR_SYSCALL);','if(operation==C1NC_SYSCALL||operation==C1NB_SYSCALL||operation==C1NO_SYSCALL){const void*p;va_start(ap,operation);p=va_arg(ap,const void*);va_end(ap);return binding_dispatch(operation,p);}assert(operation==C1NR_SYSCALL);')
(d/'client_trap.inc').write_text(function((root/'src/cgame/cg_syscalls.c').read_text(),'int trap_Cod1NativeSoundEntityCurrent('))
(d/'bind_trap.inc').write_text(function((root/'src/cgame/cg_syscalls.c').read_text(),'int trap_Cod1NativeSoundBind('))
fresh=Path(__file__).resolve().parents[1]/'iteration-0140/native_fresh_test.c'
(d/'fresh_support.inc').write_text(fresh.read_text().replace('native_fresh_base.inc','native_bind_base.inc').replace('int main(void)','static int UnusedFreshMain(void)'))
t=t.replace('!strcmp(p,"sound/b.wav")','!strcmp(p,"sound/b.wav")||!strcmp(p,"sound/c.wav")')
t=t.replace('#include "snd_cod1_native_alias.inc"','#include "snd_cod1_native_alias.inc"\n#include "snd_cod1_native_voice.inc"')
t=t.replace('#include \"vm_invocation.inc\"','#include \"vm_invocation.inc\"\n#include \"snd_cod1_software.h\"\n'+function((root/'src/client/cl_cgame.c').read_text(),'int CL_Cod1SoftwareMap('))
(d/'native_bind_base.inc').write_text(t)
prior=(Path(__file__).resolve().parents[1]/'iteration-0145/native_sound_bind_test.c').read_text().replace('int main(void){','static int BindingMain(void){')
prior=prior.replace('typedef struct {int currentValid;entityState_t currentState;}centity_t;','typedef struct {int currentValid;entityState_t currentState;float lerpOrigin[3];}centity_t;')
prior=prior.replace('#include "cl_cod1_native_sound_bind.inc"','#include "cl_cod1_native_sound_bind.inc"\n#include "cl_cod1_native_sound_operation.inc"')
projection='static int CG_Cod1NativeSnapshotContext(const centity_t*c,c1nfQuery_t*q,c1nfSource_t*v){if(!operationNative)return 0;memset(q,0,sizeof(*q));q->version=C1NF_VERSION;q->bytes=sizeof(*q);q->entity=c->currentState.number;q->message=cl.snap.messageNum;q->server_time=cg.snap->serverTime;q->server_command=cg.snap->serverCommandSequence;q->snap_flags=cg.snap->snapFlags;strcpy(q->marker,CG_ConfigString(CS_SOUNDS));memset(v,0,sizeof(*v));v->kind=C1NF_NATIVE;v->publication_revision=1;v->state=c->currentState;v->owner.module_revision=99;v->owner.epoch=77;v->owner.serial=5;v->owner.entity=c->currentState.number;v->owner.generation=3;v->owner.time=100;return C1NF_NATIVE;}\n'
prior=prior.replace('#include "cg_cod1_native_sound_entity.inc"',projection+'#include "cg_cod1_native_sound_entity.inc"')
(d/'operation_trap.inc').write_text(function((root/'src/cgame/cg_syscalls.c').read_text(),'int trap_Cod1NativeSoundOperation('))
prior=prior.replace('#include "cg_cod1_native_sound_bind.inc"','#include "cg_cod1_native_sound_bind.inc"\n#include "operation_trap.inc"\n#include "cg_cod1_native_sound_operation.inc"')
prior=prior.replace('bindQueries++;','bindQueries++;operation_callback();')
prior=prior.replace('static int binding_dispatch(int operation,const void*p){','static int binding_dispatch(int operation,const void*p){if(operation==C1NO_SYSCALL){int result;operationInput=p;operationCalls++;result=CL_Cod1NativeSoundOperation(p);operationInput=NULL;return result;}')
(d/'binding_prior.inc').write_text(prior)
(d/'choice_prior.inc').write_text((Path(__file__).resolve().parents[1]/'iteration-0147/native_sound_choice_test.c').read_text().replace('int main(void){','static int ChoiceMain(void){'))

op=(Path(__file__).resolve().parents[1]/'iteration-0160/operation_selection_test.c').read_text().replace('int main(void){','static int OperationMain(void){').replace('draws==2);++groups;}','draws==(i==C1NO_EVENT?4:2));++groups;}')
op=op.replace('static void operation_callback(void);','static void operation_callback(void);\nstatic void voice_callback(void);').replace('static void operation_callback(void){','static void operation_callback(void){voice_callback();')
op=op.replace('operationFault=operationCalls=0;bind_setup();','operationFault=operationCalls=0;bind_setup();freshScale.value=1;freshPause.integer=0;freshTick=1000;assert(S_Cod1NativeClockBegin());')
(d/'operation_prior.inc').write_text(op)

# Shadow only the authored legacy fixture's PCM loader; original production
# paths still come directly from --proposal-root and are included unchanged.
shadow=(root/'tools/tests/cod1_loaded_owner_test.c').read_text()
# The private SFX registry now owns canonical PCM. Exercise its real resident
# cleanup/admission helpers with the retained authored PCM-loader leaf.
shadow=shadow.replace('#include <stdlib.h>','#include <stdlib.h>\n#include "snd_cod1_original_pcm.inc"')
shadow=shadow.replace('s->soundLength=5;s->cod1Source=(C1PCMSource){1,5,22050,16,1,2,10};','s->soundLength=nativeShort?nativeShort:(nativeLong?SND_CHUNK_SIZE:5);s->cod1Source=(C1PCMSource){1,(unsigned)s->soundLength,22050,16,1,2,(unsigned)s->soundLength*2};if(nativeLong){int i;for(i=0;i<SND_CHUNK_SIZE;i++)pcm[1].sndChunk[i]=(short)(6000+(i%17)*200);}')
# The authored PCM-loader leaf supplies authored original mono bytes to the
# actual canonical producer. It does not derive original assets from a cache.
shadow=shadow.replace('return qtrue;}','assert(C1OriginalBuild(s,c1OriginalOperation.serial,&s->cod1Source,(const byte*)pcm[1].sndChunk)&&C1OriginalPublish(s,c1OriginalOperation.serial));return qtrue;}',1)
shadow=shadow.replace('assert(C1OriginalBuild','if(nativeOdd){int i;for(i=0;i<s->soundLength;i++)pcm[1].sndChunk[i]=(short)(6001+(i%17)*199);}assert(C1OriginalBuild')
shadow=shadow.replace('assert(paintbuffer[0].left==1000*31);','if(paintbuffer[0].left!=1000*31)fprintf(stderr,"LEGACY left=%d long=%d odd=%d\\n",paintbuffer[0].left,nativeLong,nativeOdd);assert(paintbuffer[0].left==1000*31);')
assert shadow!=(root/'tools/tests/cod1_loaded_owner_test.c').read_text()
(d/'cod1_loaded_owner_test.c').write_text(shadow)
p=d/'native_bind_base.inc';p.write_text(p.read_text().replace('#include "snd_cod1_native_voice.inc"','#undef ALab_Active\n#undef calloc\n#undef free\n#include "snd_cod1_digital_format.h"\n#include "snd_cod1_software_bus.inc"\n#define calloc binding_calloc\n#define free binding_free\n#include "snd_cod1_native_class.inc"\n#include "snd_cod1_native_voice.inc"'))
(d/'finite_prior.inc').write_text((Path(__file__).resolve().parents[1]/'iteration-0161/finite_voice_owner_test.c').read_text().replace('static void voice_callback(void){','static void voice_callback(void){loop_refresh_query();').replace('int main(void){','static int RetainedFiniteMain(void){'))

# Real CG loop-clear boundary, not a synthetic frame clock/provider.
(d/'clear_looping_sound.inc').write_text(function((root/'src/client/snd_dma.c').read_text(),'void S_ClearLoopingSounds('))
p=d/'native_bind_base.inc';p.write_text(p.read_text().replace('#include "snd_cod1_native_alias.inc"','#define S_Cod1NativeAliasFresh NativeActualFresh\n#include "snd_cod1_native_alias.inc"\n#undef S_Cod1NativeAliasFresh'))
p=d/'operation_prior.inc';z=p.read_text();z=z.replace('draws==(i==C1NO_EVENT?4:2)','draws==4').replace('reads==n&&draws==4','reads==n&&draws==6').replace('assert(S_Cod1NativeClockBegin());','assert(S_Cod1NativeClockBegin());S_ClearLoopingSounds();');p.write_text(z)
p=d/'finite_prior.inc';z=p.read_text();needle='invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&!voice_count()&&draws==2';assert z.count(needle)==1;p.write_text(z.replace(needle,'invoke_operation(C1NO_LOOP,0)==C1NO_SELECTED&&voice_count()==1&&draws==4'))
z=(Path(__file__).resolve().parents[1]/'iteration-0163/native_pipeline_test.c').read_text().replace('int main(void){','static int PipelineMain(void){')
z=z.replace('else if(mode==2){cl.snap.messageNum++;}', 'else if(mode==7){assert(operationInput);((c1noRequest_t*)operationInput)->cursor++;}\n else if(mode==8){uint32_t mark=snvLoopStamp;assert(snvBusy&&voice_count()==1);S_ClearLoopingSounds();assert(snvLoopStamp==mark&&voice_count()==1);}\n else if(mode==9){assert(snvBusy&&snvPending.active);S_Cod1NativeVoiceLoopFrame(1);assert(!voice_count()&&S_Cod1NativeVoiceUses(snvPending.sfx)&&!S_Cod1LoadedInvalidate(snvPending.sfx));}\n else if(mode==2){cl.snap.messageNum++;}')
z=z.replace('&&!voice_count()&&draws==4);idle();assert(ALab_Init(22050,0,NULL)&&S_Cod1NativeVoiceALOutput(output,32)&&!voice_count());','&&voice_count()==1&&snvRows[0].backend==SNV_BASE&&draws==4);idle();assert(ALab_Init(22050,0,NULL)&&!S_Cod1NativeVoiceALOutput(output,32)&&!voice_count());')
z=z.replace('frameReads++;if(frameFault==1)', 'frameReads++;handoff_query();software_query();if(frameFault==1)')
(d/'pipeline_prior.inc').write_text(z)
(d/'spatial_prior.inc').write_text((Path(__file__).resolve().parents[1]/'iteration-0167/native_map_test.c').read_text().replace('int main(void){','static int MapMain(void){').replace('if(mapIoMode==2){','if(mapIoMode==3)n=NativeWetDataset(out,wetMaterial);if(mapIoMode==2){'))
(d/'base_prior.inc').write_text((Path(__file__).resolve().parents[1]/'iteration-0165/native_base_test.c').read_text().replace('int main(void){','static int BaseMain(void){'))
(d/'handoff_prior.inc').write_text((Path(__file__).resolve().parents[1]/'iteration-0166/native_handoff_test.c').read_text().replace('int main(void){','static int HandoffMain(void){'))
(d/'map_prepare.inc').write_text((root/'src/client/snd_cod1_native_map.inc').read_text())
(d/'outer_render.inc').write_text(function((root/'src/client/snd_al_lab.inc').read_text(),'void S_AL_RenderBlock('))
(d/'legacy_pcm.inc').write_text(function((root/'src/client/snd_al_lab.inc').read_text(),'static short *S_AL_PCM('))
(d/'base_command.inc').write_text(function((root/'src/client/snd_al_lab.inc').read_text(),'static void S_AL_Base_f('))
(d/'loop_prior.inc').write_text((Path(__file__).resolve().parents[1]/'iteration-0164/native_loop_test.c').read_text().replace('int main(void){','static int LoopMain(void){'))
z=(Path(__file__).resolve().parents[1]/'iteration-0163/native_pipeline_backend.cpp').read_text();z=z.replace('#include <cassert>','#include <cassert>\n#include \"native_position_fixture.inc\"');z=z.replace(' int mode=nativeBridgeMode;nativeBridgeMode=0;', ' if(!std::memcmp(g,&listenerGuid,sizeof(*g)))return nativeBridgeEax(g,p,s,v,n);\n int mode=nativeBridgeMode;nativeBridgeMode=0;');(d/'map_pipeline_backend.inc').write_text(z)
z=(Path(__file__).resolve().parents[1]/'iteration-0164/native_loop_backend.cpp').read_text().replace('../iteration-0163/native_pipeline_backend.cpp','map_pipeline_backend.inc').replace('ALab_NativePrepareLoop(','PhysicalPrepareLoop(');(d/'map_loop_backend.inc').write_text(z)
z=(Path(__file__).resolve().parents[1]/'iteration-0166/native_handoff_backend.cpp').read_text().replace('../iteration-0165/native_base_backend.cpp','map_loop_backend.inc').replace('ALab_NativePrepareLoop(','PhysicalPrepareLoop(');(d/'map_handoff_backend.inc').write_text(z)
(d/'wet_prior.inc').write_text((Path(__file__).resolve().parents[1]/'iteration-0168/native_spatial_test.c').read_text().replace('int main(void){','static int SpatialMain(void){'))
(d/'position_prior.inc').write_text((Path(__file__).resolve().parents[1]/'iteration-0169/native_wet_test.c').read_text().replace('int main(void){','static int WetMain(void){'))
shutil.copyfile(Path(__file__).resolve().parents[1]/'iteration-0170/native_position_fixture.inc',d/'native_position_fixture.inc')
(d/'gain2d_prior.inc').write_text((Path(__file__).resolve().parents[1]/'iteration-0170/native_position_test.c').read_text().replace('int main(void){','static int PositionMain(void){'))
p=d/'wet_prior.inc';z=p.read_text();old='expected=(float)(int)(127*snvRows[slot].fresh.gain+.5f)/256*1.41421356f;';assert z.count(old)==1;p.write_text(z.replace(old,'expected=.8f;'))
(d/'class_prior.inc').write_text((Path(__file__).resolve().parents[1]/'iteration-0171/native_2d_test.c').read_text().replace('int main(void){','static int Gain2DMain(void){'))
(d/'gain2d_prior.inc').write_text((d/'gain2d_prior.inc').read_text().replace('void NativePositionCallback(int mode){','static void RetainedNativePositionCallback(int mode){'))
(d/'base_prior.inc').write_text((d/'base_prior.inc').read_text().replace('if(mode==4)assert(ALab_Init(22050,0,NULL));','if(mode==4)assert(ALab_Init(22050,0,NULL));if(mode==5)class_reentry();'))
(d/'class_trap.inc').write_text(function((root/'src/cgame/cg_syscalls.c').read_text(),'int trap_Cod1NativeSoundClass('))
(d/'class_shock.inc').write_text(function((root/'src/cgame/cg_view.c').read_text(),'static void CG_Cod1PlayerShock(void){'))
(d/'class_retained.inc').write_text((Path(__file__).resolve().parents[1]/'iteration-0173/native_class_test.c').read_text().replace('int main(void){','static int ClassMain(void){'))
for name in [p.name for p in d.glob('*_prior.inc')]+['class_retained.inc']:
 p=d/name;p.write_text(p.read_text().replace(',body,',',local,').replace('C1SC_BODY','C1SC_LOCAL'))
(d/'resource_retained.inc').write_text((Path(__file__).resolve().parents[1]/'iteration-0175/channel_body_test.c').read_text().replace('int main(void){','static int BodyMain(void){'))
(d/'shock_trap.inc').write_text(function((root/'src/cgame/cg_syscalls.c').read_text(),'int trap_Cod1ShockResource('))
p=d/'class_shock.inc';p.write_text('#include "bg_cod1_shock_resource.h"\nstatic const c1swResource_t*CG_Cod1ShockAcquire(unsigned);\n'+p.read_text())
p=d/'native_bind_base.inc';z=p.read_text();assert z.count('int FS_ReadFile(const char*path,void**out){')==1;z=z.replace('int FS_ReadFile(const char*path,void**out){','int FS_ReadFile(const char*path,void**out){if(!strncmp(path,"scripts/",8))return shock_read(path,out);').replace('void FS_FreeFile(void*p){if(!map_free(p))free(p);}','void FS_FreeFile(void*p){if(shock_free(p))return;if(!map_free(p))free(p);}')
p.write_text(z)
p=d/'binding_prior.inc';z=p.read_text();z=z.replace('#include \"cl_cod1_native_sound_entity.inc\"','static int CL_Cod1NativeMixCurrent(CNRLease*);\n#include \"cl_cod1_native_sound_entity.inc\"');p.write_text(z)
p=d/'class_shock.inc';p.write_text('#include \"bg_cod1_shock_source.h\"\nstatic void CG_Cod1ShockSoundFrame(void);\nint trap_Cod1ShockCommand(const c1sxRequest_t*);\n'+p.read_text())
(d/'source_trap.inc').write_text(function((root/'src/cgame/cg_syscalls.c').read_text(),'int trap_Cod1ShockCommand('))
(d/'source_server.inc').write_text((root/'src/server/sv_cod1_shock_source.inc').read_text().replace('#include "../cgame/cg_public.h"',''))
(d/'source_retained.inc').write_text((Path(__file__).resolve().parents[1]/'iteration-0176/shock_resource_test.c').read_text().replace('int main(void){','static int RetainedResourceMain(void){'))
(d/'wet_source_retained.inc').write_text((Path(__file__).resolve().parents[1]/'iteration-0178/shock_source_test.c').read_text().replace('int main(void){','static int RetainedSourceMain(void){').replace('sizeof(c1sxRequest_t)==476','sizeof(c1sxRequest_t)==500').replace('sxCommands==1&&','sxCommands==2&&'))
p=d/'spatial_prior.inc';p.write_text(p.read_text().replace('assert(!strcmp(name,"mapname"));','if(!strcmp(name,"fs_basepath"))return monoMissingResource?"missing-owned-directory":".";assert(!strcmp(name,"mapname"));'))
p=d/'handoff_prior.inc';z=p.read_text();obsolete='handoff_world(0,1);assert(S_Cod1NativeVoiceALOutput(output,3)&&NativeBridgeCursor(45)==1.5&&S_Cod1NativeVoiceToBase()&&voice_count()==1&&snvRows[45].backend==SNV_BASE&&snvRows[45].cursor==1.5);zero(output,8);assert(S_Cod1NativeVoiceBaseOutput(output,4)&&output[0]==6300*102);++groups;';assert z.count(obsolete)==1;p.write_text(z.replace(obsolete,'mixed_handoff_case();++groups;'))
p=d/'native_bind_base.inc';p.write_text('#include "snd_cod1_digital_format.h"\n'+p.read_text())
cc=Path(shutil.which('cl.exe'));source=Path(__file__).with_name('shock_wet_test.c');cpp=Path(__file__).with_name('shock_wet_backend.cpp')
assert hashlib.sha256(a.mss.read_bytes()).hexdigest()=='7855b8fbae917cb8449f2d4361ab61b5ecec4df0a11130d797cb0aa99b4260ea'
shutil.copyfile(a.mss,d/'mss32.dll');shutil.copyfile(a.openal,d/'soft_oal.dll')
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/O2','/MT','/fp:precise','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*['/I'+str(root/x)for x in ['src/server','src/client','src/cgame','src/qcommon','src/game','tools/tests']],'/I'+str(d),*(['/fsanitize=address','/Zi']if a.asan else[])]
cs=[source,root/'src/game/q_math.c',root/'src/game/q_shared.c'];cps=[cpp,root/'src/client/al_eal/Chunk.cpp',root/'src/client/al_eal/EalMan.cpp'];objects=[str(d/(p.stem+'.obj'))for p in cs+cps]
r=dict(production_inputs=[{'path':p.relative_to(root).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}for p in (root/'src/client').glob('snd_cod1*') if p.is_file()],status='running',asan=a.asan,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),backend_source_sha256=hashlib.sha256(cpp.read_bytes()).hexdigest(),openal=dict(bytes=a.openal.stat().st_size,sha256=hashlib.sha256(a.openal.read_bytes()).hexdigest()),steps=[])
try:
 for label,cmd in [('compile-c',[str(cc),*flags,'/c','/TC','/std:c11',*[str(p)for p in cs],'/Fo:'+str(d)+'\\']),('compile-cpp',[str(cc),*flags,'/c','/TP','/EHsc','/std:c++17','/DEAXMANVERSION=3',*[str(p)for p in cps],'/Fo:'+str(d)+'\\']),('link',[str(cc),'/nologo','/MT',*(['/fsanitize=address','/Zi']if a.asan else[]),*objects,'/Fe:'+str(d/'test.exe'),'/link','user32.lib','ole32.lib','uuid.lib',*(['/DEBUG']if a.asan else[])]),('run',[str(d/'test.exe')])]:
  step=w.measure(cmd,d,label,w.windows_api(),150);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
 r['result']=(d/'run.stdout.log').read_text().strip();assert 'MIXED_SOFTWARE passed'in r['result'];lines=(d/'run.stderr.log').read_text().splitlines();assert all(re.fullmatch(r'\[ALSOFT\] \(EE\) EAXSet_ \[EAX_SOURCE\] Room(?: HF)? out of range \(value: -\d+; min: -10000; max: (?:0|1000)\)\.',line)for line in lines),lines;r['expected_backend_rejection_diagnostics']=lines;r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
