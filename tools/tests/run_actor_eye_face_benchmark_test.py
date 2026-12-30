"""CPU-quiet actual GetEye/FACE benchmark, preserving the frozen E0030 tools."""
import argparse
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import re
import shutil

import run_actor_eye_face_test as parent
from native_game_eye_face_assets import prepare_assets
from run_native_game_runtime import measure,windows_api,require_x86,git_output,git_bytes

ROOT,HOST=parent.ROOT,parent.HOST
SOURCE=ROOT/'tools/tests/actor_eye_face_benchmark_test.c'
OBSERVERS=r'''
static int BFProductionLookScope(C1ALCall*);
static int BFProductionFaceCurrent(const C1FActorTagCall*);
static int EFProductionFence(C1FActorTagCall*);
int EFProductionFaceMatrix(const GscEntityRef*,const char*,int,float[16],int(*)(void*),void*);
int EFProductionUnmountedMatrix(const GscEntityRef*,const char*,int,float[16],int(*)(void*),void*);
#if EFB_CPU_QUIET
#define BF_Acquire SAOriginalAcquire
#define BF_Scope BFProductionLookScope
#define BF_Current BFProductionFaceCurrent
#define BF_Fence EFProductionFence
#define BF_Buffers Production_ActorGoalBuffers
#define BF_Lease Production_ActorGoalLease
#define BF_Server ActorServerBonesFor
#define BF_Plan C1DObjPlanBone
#define BF_Sample C1AST14_SampleBones
#define BF_Build C1DObjBuildBones
#define BF_DenseSample C1AST14_Sample
#define BF_DenseBuild C1AD14_Build
#define BF_NativeWorld C1DObjWorldTag
#define BF_DenseWorld C1AW584_TagMatrix
#define BF_Face EFProductionFaceMatrix
#define BF_Unmounted EFProductionUnmountedMatrix
#else
static C1ActorXAnim*BF_Acquire(const C1GARecord*r){BFB_COUNT(acquires,1);return SAOriginalAcquire(r);}
static int BF_Scope(C1ALCall*c){BFB_COUNT(lookScopes,1);return BFProductionLookScope(c);}
static int BF_Current(const C1FActorTagCall*c){BFB_COUNT(faceCurrents,1);return BFProductionFaceCurrent(c);}
static int BF_Fence(C1FActorTagCall*c){BFB_COUNT(faceFences,1);return EFProductionFence(c);}
static int BF_Buffers(const void*p,size_t n,void*out,size_t bytes,char*e,size_t cap){BFB_COUNT(goalBuffers,1);return Production_ActorGoalBuffers(p,n,out,bytes,e,cap);}
static int BF_Lease(const GscEntityRef*r,cod1ActorLease_t*l){BFB_COUNT(goalLeases,1);return Production_ActorGoalLease(r,l);}
static c1DObjBones_t*BF_Server(unsigned i,const c1ad14Resource_t*r,const C1ActorBoneKey*k){BFB_COUNT(cacheLookups,1);return ActorServerBonesFor(i,r,k);}
static int BF_Plan(const c1DObjBones_t*b,unsigned n,c1DObjBonePlan_t*p){int ok=C1DObjPlanBone(b,n,p);BFB_COUNT(plans,1);if(ok)BFB_COUNT(plannedRows,p->count);return ok;}
static int BF_Sample(const c1ast14Bank_t*b,const c1ast14Node_t*n,unsigned c,const unsigned char lane[128],unsigned count,c1ab14Accumulator_t*out,unsigned cap){BFB_COUNT(samples,1);BFB_COUNT(sampledRows,count);return C1AST14_SampleBones(b,n,c,lane,count,out,cap);}
static int BF_Build(c1DObjBones_t*b,const c1DObjBonePlan_t*p,const c1ab14Accumulator_t*a){BFB_COUNT(builds,1);return C1DObjBuildBones(b,p,a);}
static int BF_DenseSample(const c1ast14Bank_t*b,const c1ast14Node_t*n,unsigned c,c1ab14Accumulator_t*out,unsigned cap){BFB_COUNT(denseSamples,1);return C1AST14_Sample(b,n,c,out,cap);}
static int BF_DenseBuild(const c1ad14Resource_t*r,const c1ab14Accumulator_t*a,unsigned n,c1aw14Pose_t*p){BFB_COUNT(denseBuilds,1);return C1AD14_Build(r,a,n,p);}
static int BF_NativeWorld(const c1DObjBones_t*b,unsigned n,const float o[3],const float a[3],float out[16]){BFB_COUNT(nativeWorld,1);return C1DObjWorldTag(b,n,o,a,out);}
static int BF_DenseWorld(const c1aw14Pose_t*p,const float o[3],const float a[3],unsigned n,float out[16]){BFB_COUNT(denseWorld,1);return C1AW584_TagMatrix(p,o,a,n,out);}
static int BF_Face(const GscEntityRef*r,const char*n,int t,float out[16],int(*c)(void*),void*x){BFB_COUNT(faceMatrices,1);return EFProductionFaceMatrix(r,n,t,out,c,x);}
static int BF_Unmounted(const GscEntityRef*r,const char*n,int t,float out[16],int(*c)(void*),void*x){BFB_COUNT(unmountedMatrices,1);return EFProductionUnmountedMatrix(r,n,t,out,c,x);}
#endif
#define ActorXAnimAcquire BF_Acquire
#define ActorLookScope BF_Scope
#define ActorFaceTagCurrent BF_Current
#define ActorGoalBuffers BF_Buffers
#define ActorGoalLease BF_Lease
'''


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def edit(s,a,b):return parent.edit(s,a,b)


def build_command(directory,timing=False,asan=False):
    d=Path(directory).resolve();command=parent.build_command(d,timing=timing,asan=asan)
    transforms=[]
    def derived(before,after,changes):
        original=(d/before).read_text();text=original
        for a,b in changes:text=edit(text,a,b)
        (d/after).write_text(text,encoding='utf-8',newline='\n')
        transforms.append({'parent':before,'final':after,'parent_normalized_sha256':digest(original),'edits':changes})
    s=(d/'eye_face_setanim.inc').read_text();changes=[]
    for signature,name,target in(('static void *SAMalloc(','SAMalloc','BFBMalloc'),('static void *SACalloc(','SACalloc','BFBCalloc'),('static void *SARealloc(','SARealloc','BFBRealloc'),('static void SAFree(','SAFree','BFBFree'),('static void *SACopy(','SACopy','BFBCopy')):
        changes.append((parent.function(s,signature),'#define '+name+' '+target+'\n'))
    signature='static int ActorGoalBuffers(';body=parent.function(s,signature);changes.append((body,'__forceinline static int ActorGoalBuffers(const void*p,size_t n,void*out,size_t bytes,char*e,size_t cap){return Production_ActorGoalBuffers(p,n,out,bytes,e,cap);}\n'))
    signature='static int ActorGenericPrivate(const void *p,size_t n){int ok;';body=parent.function(s,signature);changes.append((body,'__forceinline static int ActorGenericPrivate(const void*p,size_t n){return SAOriginalPrivate(p,n);}\n'))
    changes.append(('#include "setanim_xanim.inc"','#include "eye_face_benchmark_xanim.inc"'))
    derived('eye_face_setanim.inc','eye_face_benchmark_setanim.inc',changes)
    derived('setanim_xanim.inc','eye_face_benchmark_xanim.inc',[
        ('if (owner->importChecked && owner->importedRevision == record->revision) return owner;','if (owner->importChecked && owner->importedRevision == record->revision) return owner;\n    BFB_COUNT(imports,1);'),
        ('for (i=0;i<C1GA_COUNT;i++) {','for (i=0;i<C1GA_COUNT;i++) {\n        BFB_COUNT(importRows,1);')])
    derived('eye_face_eye.inc','eye_face_benchmark_eye.inc',[('static int ActorLookScope(','static int BFProductionLookScope(')])
    derived('eye_face_face_functions.inc','eye_face_benchmark_face.inc',[('static int ActorFaceTagCurrent(','static int BFProductionFaceCurrent(')])
    source=parent.SOURCE;text=source.read_text();changes=[
        ('int main(int argc,char**argv){','int EFBParentMain(int argc,char**argv){'),
        ('#include "eye_face_setanim.inc"','#include "eye_face_benchmark_setanim.inc"'),
        ('#include "eye_face_resources_layout.inc"','#include "eye_face_resources_layout.inc"\n#include "eye_face_benchmark_observers.inc"'),
        ('#define ActorFaceTagFence ActorFaceTagFence','#define ActorFaceTagFence BF_Fence'),
        ('#define ActorServerBonesFor EFServerBones','#define ActorServerBonesFor BF_Server'),
        ('#define C1DObjPlanBone EFPlan','#define C1DObjPlanBone BF_Plan'),
        ('#define C1AST14_SampleBones EFSample','#define C1AST14_SampleBones BF_Sample'),
        ('#define C1DObjBuildBones EFBuild','#define C1DObjBuildBones BF_Build'),
        ('#define C1AD14_Build EFDenseBuild','#define C1AD14_Build BF_DenseBuild\n#define C1AST14_Sample BF_DenseSample\n#define C1DObjWorldTag BF_NativeWorld\n#define C1AW584_TagMatrix BF_DenseWorld'),
        ('#include "eye_face_face_functions.inc"','#include "eye_face_benchmark_face.inc"'),
        ('#undef C1AD14_Build','#undef C1AD14_Build\n#undef C1AST14_Sample\n#undef C1DObjWorldTag\n#undef C1AW584_TagMatrix'),
        ('#include "../../src/game/gsc_host/g_cod1_actor_group_bones.inc"','#define G_Cod1ActorFaceTagMatrix BF_Face\n#include "../../src/game/gsc_host/g_cod1_actor_group_bones.inc"'),
        ('#include "eye_face_eye.inc"','#define G_Cod1ActorUnmountedTagMatrix BF_Unmounted\n#include "eye_face_benchmark_eye.inc"')]
    for a,b in changes:text=edit(text,a,b)
    relocations=[]
    for include in re.findall(r'^#include "([^"]+)"',text,re.MULTILINE):
        p=source.parent/include
        if p.is_file():
            a='#include "'+include+'"';b='#include "'+str(p.resolve()).replace('\\','/')+'"';text=edit(text,a,b);relocations.append((a,b))
    (d/'eye_face_benchmark_parent.inc').write_text(text,encoding='utf-8',newline='\n')
    (d/'eye_face_benchmark_observers.inc').write_text(OBSERVERS,encoding='utf-8',newline='\n')
    command[command.index(str(parent.SOURCE))]=str(SOURCE)
    command[command.index('/sourceDependencies')+1]=str(d/'actor-eye-face-benchmark-includes.json')
    command[command.index('/Fe:'+str(d/'actor-eye-face.exe'))]='/Fe:'+str(d/'actor-eye-face-benchmark.exe')
    command.insert(command.index('/link'),'/DEFB_CPU_QUIET='+str(int(timing)))
    ancestor=d/'actor-eye-face-manifest.json';old=json.loads(ancestor.read_text())
    identity={'schema':1,'timing':bool(timing),'asan':bool(asan),'configuration':'cpu-quiet'if timing else'counted','source_head':git_output('rev-parse','HEAD'),'source_head_src_tree':git_output('rev-parse','HEAD:src'),'source_mode':'actual-production','production_changed':False,'production_overlay_applied':False,'performance_claim':False,'compiler':old['compiler'],'command':command,
              'sources':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)}for p in(SOURCE,Path(__file__).resolve(),parent.SOURCE,Path(parent.__file__),ROOT/'tools/tests/native_game_eye_face_assets.py')],
              'parent_manifest':ancestor.name,'parent_manifest_sha256':sha(ancestor),'parent_role':'intermediate E30 exact source generation; original E30 functionality/proof reused without running its spy-based main',
              'fixture':{'source':str(source.relative_to(ROOT)),'edits':changes,'relocations':relocations,'source_normalized_sha256':digest(source.read_text())},'transforms':transforms,'observers':OBSERVERS,
              'fragments':[{'path':p.name,'sha256':sha(p)}for p in sorted(d.glob('*.inc'))if p.name!='eye_face_benchmark_build.inc'],
              'hot_boundary':'prebuilt1/32 request/reply slots; fixed backend including prime; actual Invoke and Current volatile pointer loads; pure Current volatile gate1; accepted count and3word checksum only; setup/prime/direct production dense oracle/full fingerprint/teardown outside loop inside measured child; private extraction outside child',
              'quiet_boundary':'CRT allocator/copy aliases in all earlier-parsed headers; raw actual guarded providers; no EF ledger/faults/facts/captures or BF counters/branches reachable in hot path; controlled broad storage/map/clock leaves retained',
              'scope':'same bounded original56resource E30 Face clock0/sourcePose0 authority; no VM/Session/fulltick/speed claim'}
    build_id=digest(json.dumps(identity,sort_keys=True));(d/'eye_face_benchmark_build.inc').write_text(f'#define BFB_BUILD_ID "{build_id}"\n#define BFB_CONFIGURATION "{identity["configuration"]}"\n',encoding='utf-8',newline='\n')
    (d/'actor-eye-face-benchmark-manifest.json').write_text(json.dumps({**identity,'build_id':build_id},indent=2)+'\n',encoding='utf-8',newline='\n');return command


def verify_inputs(directory,check_current_sources=True):
    d=Path(directory).resolve();p=d/'actor-eye-face-benchmark-manifest.json';m=json.loads(p.read_text())
    if digest(json.dumps({k:v for k,v in m.items()if k!='build_id'},sort_keys=True))!=m['build_id']:raise ValueError('Benchmark identity')
    if type(m['timing'])is not bool or type(m['asan'])is not bool or m['configuration']!=('cpu-quiet'if m['timing']else'counted')or m['source_mode']!='actual-production'or any(m[k]is not False for k in('production_changed','production_overlay_applied','performance_claim')):raise ValueError('Benchmark manifest configuration/scope')
    for r in m['sources']:
        if check_current_sources and sha(ROOT/r['path'])!=r['sha256']:raise ValueError('Benchmark source changed')
    for r in m['fragments']:
        if sha(d/r['path'])!=r['sha256']:raise ValueError('Benchmark compiler fragment changed')
    for r in m['transforms']:
        text=(d/r['final']).read_text()
        for a,b in reversed(r['edits']):text=edit(text,b,a)
        if digest(text)!=r['parent_normalized_sha256']or text!=(d/r['parent']).read_text():raise ValueError('Benchmark observer reverse')
    f=m['fixture'];text=(d/'eye_face_benchmark_parent.inc').read_text()
    for a,b in reversed(f['relocations']):text=edit(text,b,a)
    for a,b in reversed(f['edits']):text=edit(text,b,a)
    if digest(text)!=f['source_normalized_sha256']or text!=(ROOT/f['source']).read_text():raise ValueError('Frozen E30 fixture reverse')
    if(d/'eye_face_benchmark_observers.inc').read_text()!=m['observers']or sha(d/m['parent_manifest'])!=m['parent_manifest_sha256']:raise ValueError('Observer/parent identity')
    if(d/'eye_face_benchmark_build.inc').read_text()!=f'#define BFB_BUILD_ID "{m["build_id"]}"\n#define BFB_CONFIGURATION "{m["configuration"]}"\n':raise ValueError('Compiled benchmark ID')
    dep=d/'actor-eye-face-benchmark-includes.json';data=json.loads(dep.read_text(encoding='utf-8-sig'))
    if Path(data['Data']['Source']).resolve()!=SOURCE:raise ValueError('Wrong benchmark compiler Source')
    paths=[Path(data['Data']['Source']),*[Path(q)for q in data['Data']['Includes']]]
    compiled={p.resolve()for p in paths}
    required={ROOT/'src/game/g_local.h',ROOT/'src/qcommon/cod1_exact_bytes_r242.h',ROOT/'src/qcommon/cod1_xanim_instance.h',ROOT/'src/game/gsc_host/g_cod1_actor_dobj_bones.h',*[d/q for q in('eye_face_benchmark_build.inc','eye_face_benchmark_parent.inc','eye_face_benchmark_setanim.inc','eye_face_benchmark_xanim.inc','eye_face_benchmark_eye.inc','eye_face_benchmark_face.inc','eye_face_benchmark_observers.inc','eye_face_sample.inc','eye_face_unmounted.inc','eye_face_frame.inc','eye_face_look_layout.inc','eye_face_face_layout.inc','eye_face_resources_layout.inc','eye_face_generic.inc','eye_face_bank.inc','eye_face_fence.inc','eye_face_witness.inc','look_functions.inc','setanim_layout.inc','setanim_ActorGenericTransactionCore.inc')]}
    if not required.issubset(compiled):raise ValueError('Missing actual benchmark compiler input')
    chain=verify_source_chain(d,compiled,check_current_sources)
    return {'manifest':m,'manifest_sha256':sha(p),'dependency':data,'dependency_sha256':sha(dep),'compiler_inputs':[{'path':str(p),'sha256':sha(p)}for p in paths],'source_chain':chain}


def verify_source_chain(d,compiled,check_current_sources):
    """Generation ancestors have no compiler claims; bind final emitted bodies."""
    def require(ok,message):
        if not ok:raise ValueError(message)
    def read(path):return Path(path).read_text()
    def ancestor(name,keys=None):
        path=d/name;m=json.loads(read(path))
        identity={k:m[k]for k in keys}if keys else{k:v for k,v in m.items()if k!='build_id'}
        require(digest(json.dumps(identity,sort_keys=True))==m['build_id'],'Ancestor build identity: '+name)
        for r in m['sources']:
            if check_current_sources:require(sha(ROOT/r['path'])==r['sha256'],'Ancestor current raw source: '+r['path'])
        for r in m['fragments']:require(sha(d/r['path'])==r['sha256'],'Ancestor raw fragment: '+r['path'])
        return m
    m=ancestor('actor-eye-face-manifest.json')
    require(len(m['actual_bodies'])==30 and m['production_overlay_applied']is False,'E30 actual-source scope')
    bindings=[]
    for r in m['actual_bodies']:
        body=r['body'];require(digest(body)==r['normalized_sha256'],'Actual body digest')
        if check_current_sources:require(parent.function(read(ROOT/r['source']),r['signature'])==body,'Actual current body: '+r['signature'])
        final={'eye_face_eye.inc':'eye_face_benchmark_eye.inc','eye_face_face_functions.inc':'eye_face_benchmark_face.inc'}.get(r['fragment'],r['fragment'])
        if r['signature']=='static int ActorLookScope(':body=edit(body,'static int ActorLookScope(','static int BFProductionLookScope(')
        if r['signature']=='static int ActorFaceTagCurrent(':body=edit(body,'static int ActorFaceTagCurrent(','static int BFProductionFaceCurrent(')
        require((d/final).resolve()in compiled and read(d/final).count(body)==1,'Body not bound to actual final compiler fragment')
        bindings.append({'source':r['source'],'signature':r['signature'],'fragment':final,'actual_normalized_sha256':r['normalized_sha256'],'compiled_fragment_sha256':sha(d/final)})
    f=m['setanim_fixture'];text=read(d/f['final_fragment'])
    for a,b in reversed(f['edits']):text=edit(text,b,a)
    require(text==read(d/f['source_fragment'])and digest(text)==f['before_normalized_sha256'],'E30 SET observer reverse')
    require(sha(d/m['parent_manifest'])==m['parent_manifest_sha256'],'E30 parent raw link')
    q=ancestor(m['parent_manifest'])
    require(q['candidate']is True and q['mode']=='setanim'and q['production_overlay_applied']is False,'Actual-source SET ancestor scope')
    for r in q['fixture_proofs']:
        require(parent.parent.fixture_proof(d/r['fragment'],ROOT/r['source'],r['observer_edits'],r['include_relocations'])==r,'Whole frozen E15 fixture reverse')
    require(sha(d/q['parent_manifest'])==q['parent_manifest_sha256'],'E15 parent raw link')
    e=ancestor(q['parent_manifest'],('configuration','sources','fragments','command','compiler','target_arch','asan','detail','source_tree','tracked_diff_sha256'))
    require(e['all_body_matches']is True,'E15 body proof negative')
    generic=read(HOST/'g_cod1_actor_generic_host.inc');core=read(d/'setanim_ActorGenericTransactionCore.inc')
    require(digest(core)==e['core_body_proof']['generated_sha256'],'Core generated digest')
    for a in reversed(e['core_body_proof']['anchors']):
        require(core.count(a['generated'])==a['matches'],'Core profile observer anchor')
        core=core.replace(a['generated'],a['source'])
    require(core==parent.function(generic,'static int ActorGenericTransactionCore(')and digest(core)==e['core_body_proof']['source_sha256']==e['core_body_proof']['stripped_sha256'],'Whole actual Core reverse')
    xp=HOST/'g_cod1_actor_xanim.inc';xanim=read(xp)
    expected=edit(xanim,'static C1ActorXAnim *ActorXAnimAcquire(','static C1ActorXAnim *SAOriginalAcquire(')
    expected=edit(expected,'static void ActorXAnimRetire(','static C1ActorXAnim *ActorXAnimAcquire(const C1GARecord *);\nstatic void ActorXAnimRetire(')
    expected=parent.relocate(expected,xp)
    proof=e['body_proofs']['setanim_xanim.inc']
    require(expected==read(d/'setanim_xanim.inc')and digest(xanim)==proof['source_sha256']==proof['stripped_sha256']and digest(expected)==proof['generated_sha256'],'Whole actual XAnim alias/include reverse')
    generic_names={'ActorGenericDt','ActorGenericBuild','ActorGenericFresh','ActorGenericOrdinal','ActorGenericShuffleIndex','ActorGenericMGMap','ActorDismountTrees','ActorGenericPrivate','ActorGenericActiveAssets','ActorXAnimFinishSpecialized','ActorGenericTransactionCore','ActorGenericTransaction','ActorGenericBinding','ActorIndependentIdleLook','ActorIndependentNamedKnob','ActorIndependentNamedSet','ActorGenericMutate','ActorGenericInvoke','ActorGenericReset'}
    loco=read(HOST/'g_cod1_actor_locomotion_resources.inc')
    for name,p in e['body_proofs'].items():
        require(p['exact_match']is True,'Negative E15 body proof')
        if name in('setanim_xanim.inc','setanim_ActorGenericTransactionCore.inc'):continue
        fn=name[len('setanim_'):-len('.inc')];signature=('static unsigned 'if fn=='ActorGenericOrdinal'else'static void 'if fn=='ActorGenericReset'else'static int ')+fn+'('
        if fn=='ActorGenericMutate':signature+='C1GARecord *stage,void *user)'
        actual=parent.function(generic if fn in generic_names else loco,signature)
        require(actual==read(d/name)and digest(actual)==p['source_sha256']==p['generated_sha256']==p['stripped_sha256']and(d/name).resolve()in compiled,'Actual compiled SET body: '+fn)
    look=read(HOST/'g_cod1_actor_look_host.inc');look_functions=parent.function(look,'static int ActorLookBinding(')+'\n'
    look_functions+=look[look.index('typedef struct {GscActorLookRequest q;'):look.index('static int ActorLookApply(')]
    look_functions+=parent.function(look,'static int ActorLookApply(')+'\n'+parent.function(look,'static int ActorLookStateOnlyProposal(')
    require(read(d/'look_functions.inc')==look_functions,'Whole retained Look exact source')
    whole=m['whole_unmounted_source'];wp=ROOT/whole['path']
    require(sha(wp)==whole['raw_sha256']and read(d/'eye_face_unmounted.inc')==parent.relocate(read(wp),wp)and digest(read(d/'eye_face_unmounted.inc'))==whole['relocated_normalized_sha256'],'Whole actual Unmounted source')
    frame=read(HOST/'g_cod1_actor_face_frame.inc');start=frame.index('typedef struct {\n int selected,open,done,tick,poisoned,scripted,gameFrame;');end=frame.index('static int ActorLocomotionFrameAdvance(',start)
    frame_expected=''.join('#include "'+str(ROOT/p).replace('\\','/')+'"\n'for p in('src/game/g_cod1_actor_face_frame.h','src/qcommon/cod1_actor_named_clock14.h','src/qcommon/cod1_actor_scripted_bank14.h'))+frame[start:end]+'static C1FaceFrame cod1FaceFrames[COD1_ACTOR_CAPACITY];\n'+parent.function(frame,'static int ActorFaceClockSelected(')+parent.function(frame,'static int ActorScriptedClockSelected(')
    start=look.index('typedef struct {cod1ActorRecord_t actor;gentity_t body;} C1ALEyeSnapshot;')
    layouts={'eye_face_frame.inc':frame_expected,'eye_face_look_layout.inc':parent.relocate(look[:look.index('static int ActorLookScope(')],HOST/'g_cod1_actor_look_host.inc')+look[start:look.index('static int ActorEyeSnapshots(',start)]}
    for name,source,marker in(('eye_face_face_layout.inc','g_cod1_actor_face_tags.inc','static int ActorFaceTagResourcePrivate('),('eye_face_resources_layout.inc','g_cod1_actor_face_host.inc','static int ActorFaceDataPrivate(')):
        path=HOST/source;text=read(path);layouts[name]=parent.relocate(text[:text.index(marker)],path)
    for name,text in layouts.items():require(read(d/name)==text and(d/name).resolve()in compiled,'Actual typed layout: '+name)
    require(m['source_head_src_tree']==q['source_tree']==e['source_tree'],'Ancestor source tree disagreement')
    return {'status':'passed','actual_body_bindings':bindings,'actual_body_count':len(bindings),'typed_layouts':[{'fragment':n,'normalized_sha256':digest(t)}for n,t in layouts.items()],'actual_core_normalized_sha256':digest(core),'actual_xanim_normalized_sha256':digest(xanim),'whole_xanim_alias_reverse':True,'set_fixture_reverse':True,'whole_unmounted_exact':True,'retained_look_exact':True,'ancestor_role':'generation only; only final sourceDependencies supplies actual compiler inputs'}


def one(text,prefix):
    rows=[json.loads(l[len(prefix):])for l in text.splitlines()if l.startswith(prefix)]
    if len(rows)!=1 or type(rows[0])is not dict:raise ValueError('Missing/duplicate '+prefix)
    return rows[0]


@lru_cache(maxsize=32)
def checksum(n,owners):
    h=0
    for i in range(n):
        a=i&(owners-1);h=((h*16777619)^(1119615803+131072*a)^3252733800^1116773586^a)&((1<<64)-1)
    return h


def common(text,manifest=None):
    source=one(text,'EYE_FACE_BENCH_SOURCE ');layout=one(text,'EYE_FACE_BENCH_LAYOUT ')
    expected={'actor':13376,'entity':3128,'generic':184,'eye_snapshot':16504,'face_call':17688,'owners_max':32,'ordinals':2078,'bones':104,'requested_tag':77}
    if layout!=expected or any(type(v)is not int for v in layout.values()):raise ValueError('Benchmark layout')
    if set(source)!={'schema','build_id','configuration','source_mode','production_overlay_applied'}or type(source['schema'])is not int or source['schema']!=1 or type(source['build_id'])is not str or not re.fullmatch('[0-9a-f]{64}',source['build_id'])or source['configuration']not in('counted','cpu-quiet')or source['source_mode']!='actual-production'or source['production_overlay_applied']is not False:raise ValueError('Benchmark source schema')
    if manifest and(source['build_id'],source['configuration'])!=(manifest['build_id'],manifest['configuration']):raise ValueError('Benchmark source/manifest mismatch')
    if text.splitlines().count('EYE_FACE_BENCH_CLEANUP PASS')!=1:raise ValueError('Benchmark cleanup')
    return source,layout


def validate_benchmark_output(text,N,owners,backend,manifest):
    source,layout=common(text,manifest);r=one(text,'EYE_FACE_BENCHMARK ');c=one(text,'EYE_FACE_BENCH_COUNTERS ')
    validate_cell(source,r,c,N,owners,backend,True)
    if any(l.startswith(('EYE_FACE_BENCH_CASE ','EYE_FACE_BENCH_RESULT '))for l in text.splitlines()):raise ValueError('Functional output in benchmark-only child')
    return {'source':source,'layout':layout,'benchmark':r,'counters':c}


def validate_cell(source,r,c,N,owners,backend,fixed):
    if type(N)is not int or not 1<=N<=10000000 or N%32 or type(owners)is not int or owners not in(1,32)or backend not in('native','dense'):raise ValueError('Benchmark request')
    native=backend=='native'
    expected={'schema':1,'queries':N,'owners':owners,'backend':backend,'accepted':N,'checksum':checksum(N,owners),'native_anim':True,'fixed_pose_ordinal':2041,'resource_cache_warm':True,'native_cache_warm':native,'dense_native_cache_cold':not native,'fixed_backend_whole_child':fixed,'post_oracle_owners':owners,'generic_unchanged':True,'native_pose_unchanged':True}
    if type(r)is not dict or r!=expected or any(type(r[k])is not type(v)for k,v in expected.items()):raise ValueError('Benchmark workload/checksum')
    unit={'allocations':4,'allocationBytes':50696,'frees':4,'reallocations':0,'reallocationBytes':0,'copies':60 if native else 257,'copyBytes':34676 if native else 51088,'currents':7,'lookScopes':17,'goalBuffers':40,'goalLeases':24,'faceFences':3,'faceCurrents':6,'acquires':int(native),'imports':0,'importRows':0,'cacheLookups':int(native),'plans':int(native),'plannedRows':0,'samples':0,'sampledRows':0,'builds':0,'denseSamples':int(not native),'denseBuilds':int(not native),'nativeWorld':int(native),'denseWorld':int(not native),'faceMatrices':1,'unmountedMatrices':1}
    if type(c)is not dict or set(c)!=set(unit)or any(type(v)is not int or v<0 for v in c.values())or any(c[k]!=(0 if source['configuration']=='cpu-quiet'else n*N)for k,n in unit.items()):raise ValueError('Counted/quiet exact warm path')


def validate_output(text,manifest=None):
    source,layout=common(text,manifest);r=one(text,'EYE_FACE_BENCH_RESULT ')
    cases=[json.loads(l[len('EYE_FACE_BENCH_CASE '):])for l in text.splitlines()if l.startswith('EYE_FACE_BENCH_CASE ')]
    expected={'schema':1,'cases':12,'warm_cells':4,'diagnostic_refusals':8,'production_changed':False,'performance_claim':False}
    if r!=expected or any(type(r[k])is not type(v)for k,v in expected.items())or len(cases)!=12:raise ValueError('Benchmark functional matrix')
    cells=[json.loads(l[len('EYE_FACE_BENCHMARK '):])for l in text.splitlines()if l.startswith('EYE_FACE_BENCHMARK ')]
    counters=[json.loads(l[len('EYE_FACE_BENCH_COUNTERS '):])for l in text.splitlines()if l.startswith('EYE_FACE_BENCH_COUNTERS ')]
    if len(cells)!=4 or len(counters)!=4:raise ValueError('Four functional warm cells required')
    fields={'case','kind','owners','backend','accepted','reply_hash'}
    kinds=['warm-loop']*4+['early_current','late_current','warm_reset','generation_fault']*2
    for i,c in enumerate(cases):
        owners=1 if i<2 or 4<=i<8 else 32;backend='dense'if i in(0,2)else'native';accepted=i<4
        expected={'case':i,'kind':kinds[i],'owners':owners,'backend':backend,'accepted':accepted,'reply_hash':('7575dde0ebf2c0ca'if owners==1 else'dba56bb383c8a1a5')if accepted else'e4decea55852f721'}
        if type(c)is not dict or set(c)!=fields or c!=expected or any(type(c[k])is not type(v)for k,v in expected.items()):raise ValueError('Functional typed case/order/refusal')
        if i<4:validate_cell(source,cells[i],counters[i],128,owners,backend,False)
    return {'source':source,'layout':layout,'result':r,'cases':cases,'warm_cells':cells,'counters':counters}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--main',type=Path);p.add_argument('--timing',action='store_true');p.add_argument('--asan',action='store_true');p.add_argument('--build-only',action='store_true');a=p.parse_args()
    if os.name!='nt'or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl'):p.error('Use MSVC x86 environment')
    if not a.build_only and not a.main:p.error('--main required')
    d=a.build_dir.resolve()
    if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or a.main and d.is_relative_to(a.main.resolve().parent):p.error('Protected output')
    if d.exists()and(not d.is_dir()or any(d.iterdir())):p.error('Build directory must be new or empty')
    d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'resource_inputs':[]}
    try:
        api=windows_api();command=build_command(d,a.timing,a.asan);s=measure(command,d,'compile',api);s['phase']='compile';report['steps'].append(s)
        if s['exit_code']:raise RuntimeError('Benchmark compilation failed')
        exe=d/'actor-eye-face-benchmark.exe';require_x86(exe);report['binary_sha256']=sha(exe);report['inputs']=verify_inputs(d)
        if not a.build_only:
            with prepare_assets(a.main,d,report)as cwd:
                s=measure([str(exe)],d,'functional',api,cwd=cwd);s['phase']='functional';report['steps'].append(s)
                if s['exit_code']or Path(s['stderr']).read_bytes():raise RuntimeError('Benchmark functional failure')
                report['validation']=validate_output(Path(s['stdout']).read_text(),report['inputs']['manifest'])
        report['status']='passed'
    except BaseException as e:report.update(status='failed',error=type(e).__name__+': '+str(e));raise
    finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('PASS '+str(d/'report.json'))


if __name__=='__main__':main()
