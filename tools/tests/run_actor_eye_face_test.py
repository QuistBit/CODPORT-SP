"""Bounded actual GetEye/FACE original-resource composition, proof only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct

import run_actor_look_candidate_test as parent
from native_game_eye_face_assets import prepare_assets
from run_native_game_runtime import measure, windows_api, require_x86, git_output, git_bytes

ROOT, HOST = parent.ROOT, parent.HOST
SOURCE = ROOT / 'tools/tests/actor_eye_face_test.c'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def digest(text):return hashlib.sha256(text.encode()).hexdigest()
def edit(text,a,b):return parent.edit(text,a,b)
def function(text,signature):return parent.state.base.base.function(text,signature)
def relocate(text,path):return parent.state.base.base.base.includes(text,path)


def build_command(directory,timing=False,asan=False):
    d=Path(directory).resolve();command=parent.build_command(d,candidate=True,timing=timing,asan=asan,setanim=True)
    p=d/'look_candidate_body.inc';original=p.read_text();t=original
    edits=[('static int ActorScriptedClockSelected(unsigned i){return i<COD1_ACTOR_CAPACITY;}','static int EFFixtureScriptedClockSelected(unsigned i){return i<COD1_ACTOR_CAPACITY;}'),
           ('static int ActorFaceClockSelected(unsigned i){(void)i;return 0;}','static int EFFixtureFaceClockSelected(unsigned i){(void)i;return 0;}'),
           ('static int ActorFacePrivate(const void *p,size_t n){(void)p;(void)n;return 0;}','static int ActorFacePrivate(const void *p,size_t n){return EFStoragePrivate(p,n);}'),
           ('void *p=malloc(n);if(p){','void *p=EFTryAlloc()?malloc(n):NULL;EFNew(p,n);if(p){'),
           ('void *p=calloc(n,width);if(p){','void *p=EFTryAlloc()?calloc(n,width):NULL;EFNew(p,n*width);if(p){'),
           ('void *p=realloc(old,n);SACOUNT','void *p=realloc(old,n);EFRealloc(old,p,n);SACOUNT'),
           ('static void SAFree(void *p){if(p)SACOUNT(frees,1);free(p);}','static void SAFree(void *p){if(p){EFDrop(p);SACOUNT(frees,1);}free(p);}'),
           ('result=SAOriginalAcquire(r);if(result&&imported){','result=SAOriginalAcquire(r);EFObserveAcquire(r,result,imported);if(result&&imported){')]
    for a,b in edits:t=edit(t,a,b)
    (d/'eye_face_setanim.inc').write_text(t)
    look_path=HOST/'g_cod1_actor_look_host.inc';face_path=HOST/'g_cod1_actor_face_tags.inc';resource_path=HOST/'g_cod1_actor_face_host.inc';frame_path=HOST/'g_cod1_actor_face_frame.inc';generic_path=HOST/'g_cod1_actor_generic_host.inc'
    look=look_path.read_text();face=face_path.read_text();resource=resource_path.read_text();frame=frame_path.read_text();generic=generic_path.read_text()
    fragments={};proofs=[]
    def bodies(path,text,names):
        out=''
        for signature in names:
            body=function(text,signature);out+=body;proofs.append({'source':str(path.relative_to(ROOT)),'signature':signature,'body':body,'normalized_sha256':digest(body)})
        return out
    start=frame.index('typedef struct {\n int selected,open,done,tick,poisoned,scripted,gameFrame;')
    end=frame.index('static int ActorLocomotionFrameAdvance(',start)
    fragments['eye_face_frame.inc']=('#include "'+str(ROOT/'src/game/g_cod1_actor_face_frame.h').replace('\\','/')+'"\n#include "'+str(ROOT/'src/qcommon/cod1_actor_named_clock14.h').replace('\\','/')+'"\n#include "'+str(ROOT/'src/qcommon/cod1_actor_scripted_bank14.h').replace('\\','/')+'"\n'+frame[start:end]+'static C1FaceFrame cod1FaceFrames[COD1_ACTOR_CAPACITY];\n'+bodies(frame_path,frame,('static int ActorFaceClockSelected(','static int ActorScriptedClockSelected(')))
    start=look.index('typedef struct {cod1ActorRecord_t actor;gentity_t body;} C1ALEyeSnapshot;')
    fragments['eye_face_look_layout.inc']=relocate(look[:look.index('static int ActorLookScope(')],look_path)+look[start:look.index('static int ActorEyeSnapshots(',start)]
    fragments['eye_face_face_layout.inc']=relocate(face[:face.index('static int ActorFaceTagResourcePrivate(')],face_path)
    fragments['eye_face_resources_layout.inc']=relocate(resource[:resource.index('static int ActorFaceDataPrivate(')],resource_path)
    fragments['eye_face_bank.inc']=bodies(resource_path,resource,('static int ActorFaceReady(','static int ActorFaceSamplerBank('))
    fragments['eye_face_generic.inc']=bodies(generic_path,generic,('static int ActorGenericReadOwnerCurrent(','int G_Cod1ActorGenericPresent('))
    fragments['eye_face_sample.inc']=bodies(resource_path,resource,('int G_Cod1ActorFaceUnmountedSample(',))
    fragments['eye_face_fence.inc']=bodies(face_path,face,('static int ActorFaceTagFence(',))
    fragments['eye_face_face_functions.inc']=bodies(face_path,face,('static int ActorFaceTagResourcePrivate(','static int ActorFaceTagPrivate(','static void ActorFaceTagReset(','static int ActorFaceTagUninterrupted(','static int ActorJumperSourceTagSelected(','static int ActorFaceTagJumperCurrent(','static int ActorFaceTagCurrent(','static void *ActorFaceTagRead(','static C1FActorTagResource *ActorFaceTagResource(','static const c1ast14Bank_t *ActorFaceTagBank(','static int ActorFaceQueryBones(','int G_Cod1ActorFaceTagMatrix(','int G_Cod1ActorFaceTagWorld('))
    unmounted=HOST/'g_cod1_actor_unmounted_tags.inc';fragments['eye_face_unmounted.inc']=relocate(unmounted.read_text(),unmounted)
    fragments['eye_face_eye.inc']=bodies(look_path,look,tuple('static int '+n+'(' for n in ('ActorLookScope','ActorLookFence','ActorLookPreparePose','ActorLookPrepareQuery','ActorLookTagWorld','ActorLookTagMatrix','ActorLookBegin','ActorEyeSnapshots','ActorEyeMatrixOrigin','ActorEyeInvoke')))
    witness_path=ROOT/'tools/tests/dobj_bone_query_test.c';witness=witness_path.read_text();start=witness.index('typedef struct {\n    unsigned magic,tick,slot,generation,kind,models,bone,bones;');end=witness.index('} WitnessPrefix;',start)+len('} WitnessPrefix;');fragments['eye_face_witness.inc']=witness[start:end]+'\n'
    for r in proofs:
        matched=[name for name,text in fragments.items()if text.count(r['body'])==1]
        if len(matched)!=1:raise ValueError('Actual body must have one declared final fragment')
        r['fragment']=matched[0]
    for name,text in fragments.items():(d/name).write_text(text)
    command[command.index(str(ROOT/'tools/tests/actor_look_candidate_test.c'))]=str(SOURCE)
    command[command.index('/sourceDependencies')+1]=str(d/'actor-eye-face-includes.json')
    command[command.index('/Fe:'+str(d/'actor-look-candidate.exe'))]='/Fe:'+str(d/'actor-eye-face.exe')
    parent_manifest=d/'actor-look-candidate-manifest.json';ancestor=json.loads(parent_manifest.read_text())
    paths={SOURCE,Path(__file__).resolve(),look_path,face_path,resource_path,frame_path,generic_path,unmounted,witness_path,ROOT/'tools/tests/native_game_eye_face_assets.py'}
    identity={'schema':1,'timing':bool(timing),'asan':bool(asan),'configuration':'semantic-quiet'if timing else'counted','source_mode':'actual-production','production_overlay_applied':False,'production_changed':False,'performance_claim':False,
              'source_head':git_output('rev-parse','HEAD'),'source_head_src_tree':git_output('rev-parse','HEAD:src'),'production_diff_sha256':hashlib.sha256(git_bytes('diff','--binary','HEAD','--','src')).hexdigest(),
              'command':command,'compiler':ancestor['compiler'],'sources':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)}for p in sorted(paths)],
              'parent_manifest':parent_manifest.name,'parent_manifest_sha256':sha(parent_manifest),'parent_role':'intermediate E26 actual-source adaptation of E15 SET fixture; no E27/E28 metadata proposal/spy',
              'setanim_fixture':{'before_normalized_sha256':digest(original),'edits':edits,'source_fragment':'look_candidate_body.inc','final_fragment':'eye_face_setanim.inc'},
              'actual_bodies':proofs,'whole_unmounted_source':{'path':str(unmounted.relative_to(ROOT)),'raw_sha256':sha(unmounted),'relocated_normalized_sha256':digest(fragments['eye_face_unmounted.inc'])},
              'fragments':[{'path':p.name,'sha256':sha(p)}for p in sorted(d.glob('*.inc'))if p.name!='eye_face_build.inc'],
              'scope':'non-scripted preselected face-frame accessor; actual GetEye→Unmounted delegation→Face Matrix/Current/Read/Resource/Bank/Sample/Acquire/native bone cache and dense oracle; ENGINE clock/storage/map/FS authority leaves explicit; no VM/Session/sourcePose/MG/fulltick/timing claim'}
    build_id=digest(json.dumps(identity,sort_keys=True));(d/'eye_face_build.inc').write_text(f'#define EF_BUILD_ID "{build_id}"\n#define EF_CONFIGURATION "{identity["configuration"]}"\n')
    (d/'actor-eye-face-manifest.json').write_text(json.dumps({**identity,'build_id':build_id},indent=2)+'\n');return command


def verify_inputs(directory,check_current_sources=True):
    d=Path(directory).resolve();path=d/'actor-eye-face-manifest.json';m=json.loads(path.read_text())
    if digest(json.dumps({k:v for k,v in m.items()if k!='build_id'},sort_keys=True))!=m['build_id']:raise ValueError('EyeFACE build identity')
    for r in m['sources']:
        if check_current_sources and sha(ROOT/r['path'])!=r['sha256']:raise ValueError('EyeFACE source changed')
    for r in m['fragments']:
        if sha(d/r['path'])!=r['sha256']:raise ValueError('EyeFACE compiler fragment changed')
    f=m['setanim_fixture'];t=(d/f['final_fragment']).read_text()
    for a,b in reversed(f['edits']):t=edit(t,b,a)
    if digest(t)!=f['before_normalized_sha256']or t!=(d/f['source_fragment']).read_text():raise ValueError('EyeFACE fixture reverse')
    for r in m['actual_bodies']:
        if digest(r['body'])!=r['normalized_sha256']or(d/r['fragment']).read_text().count(r['body'])!=1:raise ValueError('Missing actual EyeFACE body')
        if check_current_sources and function((ROOT/r['source']).read_text(),r['signature'])!=r['body']:raise ValueError('Actual EyeFACE body changed')
    if (d/'eye_face_build.inc').read_text()!=f'#define EF_BUILD_ID "{m["build_id"]}"\n#define EF_CONFIGURATION "{m["configuration"]}"\n':raise ValueError('EyeFACE compiled ID')
    if sha(d/m['parent_manifest'])!=m['parent_manifest_sha256']:raise ValueError('EyeFACE parent changed')
    whole=m['whole_unmounted_source'];whole_source=ROOT/whole['path'];whole_written=(d/'eye_face_unmounted.inc').read_text()
    if digest(whole_written)!=whole['relocated_normalized_sha256']or whole_written!=relocate(whole_source.read_text(),whole_source):raise ValueError('Whole actual Unmounted source readback')
    dep=d/'actor-eye-face-includes.json';data=json.loads(dep.read_text(encoding='utf-8-sig'))
    if Path(data['Data']['Source']).resolve()!=SOURCE:raise ValueError('Wrong EyeFACE compiler source')
    paths=[Path(data['Data']['Source']),*[Path(p)for p in data['Data']['Includes']]]
    required={ROOT/'src/game/g_local.h',ROOT/'src/qcommon/cod1_exact_bytes_r242.h',ROOT/'src/qcommon/cod1_xanim_instance.h',ROOT/'src/game/gsc_host/g_cod1_actor_dobj_bones.h',*[d/p for p in('eye_face_build.inc','eye_face_setanim.inc','eye_face_face_functions.inc','eye_face_eye.inc','eye_face_unmounted.inc','eye_face_sample.inc')]}
    required.update(d/r['fragment']for r in m['actual_bodies'])
    required.update(d/p for p in('eye_face_frame.inc','eye_face_look_layout.inc','eye_face_face_layout.inc','eye_face_resources_layout.inc','eye_face_generic.inc','eye_face_bank.inc','eye_face_fence.inc','eye_face_witness.inc'))
    if not required.issubset({p.resolve()for p in paths}):raise ValueError('Missing actual EyeFACE compiler dependency')
    return {'manifest':m,'manifest_sha256':sha(path),'dependency':data,'dependency_sha256':sha(dep),'compiler_inputs':[{'path':str(p),'sha256':sha(p)}for p in paths]}


def validate_output(text,manifest=None):
    def one(prefix):
        rows=[json.loads(l[len(prefix):])for l in text.splitlines()if l.startswith(prefix)]
        if len(rows)!=1 or type(rows[0])is not dict:raise ValueError('Missing/duplicate '+prefix)
        return rows[0]
    source=one('EYE_FACE_SOURCE ');result=one('EYE_FACE_RESULT ');layout=one('EYE_FACE_LAYOUT ');domain=one('EYE_FACE_POSE_DOMAIN ');animation=one('EYE_FACE_ANIMATION ')
    cases=[json.loads(l[len('EYE_FACE_CASE '):])for l in text.splitlines()if l.startswith('EYE_FACE_CASE ')]
    counters=[json.loads(l[len('EYE_FACE_COUNTERS '):])for l in text.splitlines()if l.startswith('EYE_FACE_COUNTERS ')]
    if set(source)!={'schema','build_id','configuration','source_mode','overlay_applied'}or type(source['schema'])is not int or source['schema']!=1 or type(source['build_id'])is not str or not re.fullmatch('[0-9a-f]{64}',source['build_id'])or source['configuration']not in('counted','semantic-quiet')or source['source_mode']!='actual-production'or source['overlay_applied']is not False:raise ValueError('EyeFACE source schema')
    if manifest and(source['build_id'],source['configuration'])!=(manifest['build_id'],manifest['configuration']):raise ValueError('EyeFACE source ID mismatch')
    expected_result={'schema':1,'cases':21,'native_dense_matches':52,'generic_owned_fingerprint_checks':52,'same_world_retry_matches':3,'owners':32,'ordinals':2078,'models':4,'bones':104,'tag':77,'tracked_live':0,'source_pose':False,'scripted':False,'performance_claim':False}
    if result!=expected_result or any(type(result[k])is not type(v)for k,v in expected_result.items())or text.splitlines().count('EYE_FACE_CLEANUP PASS')!=1:raise ValueError('EyeFACE finite result')
    expected_layout={'actor':13376,'entity':3128,'generic':184,'eye_snapshot':16504,'frame':66072,'face_call':17688,'face_resource':64344,'xanim':136,'ordinals':2078,'owners':32,'models':4,'bones':104,'tag':77}
    if layout!=expected_layout or any(type(v)is not int for v in layout.values()):raise ValueError('EyeFACE actual ABI layout')
    if set(domain)!={'scope','pose_revision','zero_pose_in_this_setup','defensive_zero_pose_tested'}or domain['scope']!='fresh-valid-acquire'or type(domain['pose_revision'])is not int or not 1<=domain['pose_revision']<=((1<<64)-1)or domain['zero_pose_in_this_setup']is not False or domain['defensive_zero_pose_tested']is not False:raise ValueError('EyeFACE supported pose domain')
    names=['cold_native_dense','warm_native_dense','world_transform','pose_change','cold_owner','owners32','animated_head_look','reset_open','reset_read','reset_close','actor_mutation','generic_revision','null_notify','generation_change','current_refusal','warm_current_refusal','warm_resource_reset','public_face_reentry','public_eye_reentry','eye_allocation_refusal','face_allocation_refusal']
    integer={'case','callbacks','fault_fired','delegations','face_calls','acquires','imports','import_rows','plans','planned_rows','samples','sampled_rows','builds','cache_resets'}
    fields=integer|{'name','accepted','matrix_hash','reply_hash','vector_bits'}
    callbacks=[39,53,53,53,39,473,4,5,6,44,44,44,44,1,44,44,39,4,0,3]
    if len(cases)!=21 or len(counters)!=21:raise ValueError('EyeFACE finite receipt count')
    for i,c in enumerate(cases):
        j=i if i<6 else 3 if i==6 else i-1
        if type(c)is not dict or set(c)!=fields or any(type(c[k])is not int or c[k]<0 for k in integer)or type(c['accepted'])is not bool or c['case']!=i or c['name']!=names[i]or c['callbacks']!=callbacks[j]or c['fault_fired']!=int(6<=j<=15):raise ValueError('EyeFACE typed finite order/callbacks')
        if any(type(c[k])is not str or not re.fullmatch('[0-9a-f]{16}',c[k])for k in('matrix_hash','reply_hash'))or type(c['vector_bits'])is not list or len(c['vector_bits'])!=3 or any(type(v)is not int or not 0<=v<=0xffffffff for v in c['vector_bits']):raise ValueError('EyeFACE matrix/reply encoding')
        accepted=j<6 or j==16
        matrix='4435a47ec384f9ee'if i==6 else'881e55f10b34fa88'if j==2 else'2edc063cb8b65f3c'if j==5 else'2fb7aba098f6e72a'if accepted else'0000000000000000'
        reply='7575dde0ebf2c0ca'if i==6 else'1517c06893511f87'if j==2 else'b761e929db2e0543'if j==5 else'0111af0dc958782d'if accepted else'e4decea55852f721'
        bits=([1119615803,3252733800,1116773586]if i==6 else[1123733656 if j==2 else 1124427852 if j==5 else 1120719000,3254789199,1116920784])if accepted else[0x6d6d6d6d]*3
        path={'delegations':int(j not in(13,18)),'face_calls':2 if j==16 else int(j not in(13,18)),'acquires':int(accepted),'imports':int(j==4),'import_rows':2078 if j==4 else 0,'plans':int(accepted),'planned_rows':0 if j in(1,2)or not accepted else 9,'samples':int(accepted and j not in(1,2)),'sampled_rows':0 if j in(1,2)or not accepted else 9,'builds':int(accepted and j not in(1,2)),'cache_resets':int(accepted and j not in(1,2))}
        if c['accepted']is not accepted or(c['matrix_hash'],c['reply_hash'],c['vector_bits'])!=(matrix,reply,bits)or any(c[k]!=v for k,v in path.items()):raise ValueError('EyeFACE semantic/cached-path mismatch: '+names[i])
    counter_keys=['eye','delegations','face','current','fences','opens','reads','closes','acquires','imports','rows','plans','planned','samples','sampled','builds','resets']
    counter_values=[[2,2,2,39,31,8,8,8,1,0,0,1,9,1,9,1,1],[4,4,4,53,37,8,8,8,2,0,0,2,9,1,9,1,1],[4,4,4,53,37,8,8,8,2,0,0,2,9,1,9,1,1],[4,4,4,53,37,8,8,8,5,0,0,2,18,2,18,2,2],[2,2,2,39,31,8,8,8,1,1,2078,1,9,1,9,1,1],[64,64,64,473,217,8,8,8,32,0,0,32,288,32,288,32,32],[1,1,1,4,3,1,0,1,0,0,0,0,0,0,0,0,0],[1,1,1,5,4,1,1,1,0,0,0,0,0,0,0,0,0],[1,1,1,6,4,1,1,1,0,0,0,0,0,0,0,0,0],[3,3,3,44,33,8,8,8,1,0,0,1,9,1,9,1,1],[3,3,3,44,33,8,8,8,1,0,0,1,9,1,9,1,1],[3,3,3,44,33,8,8,8,1,0,0,1,9,1,9,1,1],[3,3,3,44,33,8,8,8,1,0,0,1,9,1,9,1,1],[1,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0],[3,3,3,44,33,8,8,8,1,0,0,1,9,1,9,1,1],[3,3,3,44,33,8,8,8,1,0,0,1,9,1,9,1,1],[2,2,3,39,31,8,8,8,1,0,0,1,9,1,9,1,1],[1,1,1,4,1,0,0,0,0,0,0,0,0,0,0,0,0],[1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],[1,1,1,3,0,0,0,0,0,0,0,0,0,0,0,0,0]]
    counter_values.insert(6,counter_values[3])
    for i,c in enumerate(counters):
        expected={'case':i,**dict(zip(counter_keys,[0]*17 if source['configuration']=='semantic-quiet'else counter_values[i]))}
        if c!=expected or any(type(v)is not int for v in c.values()):raise ValueError('EyeFACE counted/quiet observation mismatch')
    def eye_hash(bits):
        h=14695981039346656037
        for b in struct.pack('<3I',*bits):h=((h^b)*1099511628211)&((1<<64)-1)
        return f'{h:016x}'
    expected_animation={'ordinal':2041,'clip':'stand_aim_look_left_90','matrix_changed':True,'translation_changed':True,'before_matrix_hash':cases[0]['matrix_hash'],'after_matrix_hash':cases[6]['matrix_hash'],'before_eye_hash':eye_hash(cases[0]['vector_bits']),'after_eye_hash':eye_hash(cases[6]['vector_bits']),'transform_changed':False}
    if animation!=expected_animation or any(type(animation[k])is not type(v)for k,v in expected_animation.items())or animation['before_matrix_hash']==animation['after_matrix_hash']or animation['before_eye_hash']==animation['after_eye_hash']:raise ValueError('EyeFACE actual animation sensitivity receipt')
    return {'source':source,'layout':layout,'result':result,'pose_domain':domain,'animation':animation,'cases':cases,'counters':counters}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--main',type=Path);p.add_argument('--timing',action='store_true');p.add_argument('--asan',action='store_true');p.add_argument('--build-only',action='store_true');a=p.parse_args()
    if os.name!='nt'or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl'):p.error('Use MSVC x86 environment')
    if not a.build_only and not a.main:p.error('--main required')
    d=a.build_dir.resolve()
    if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or a.main and d.is_relative_to(a.main.resolve().parent):p.error('Protected output')
    if d.exists()and(not d.is_dir()or any(d.iterdir())):p.error('Build directory must be new or empty')
    d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'resource_inputs':[]}
    try:
        api=windows_api();command=build_command(d,a.timing,a.asan);step=measure(command,d,'compile',api);step['phase']='compile';report['steps'].append(step)
        if step['exit_code']:raise RuntimeError('EyeFACE compilation failed')
        exe=d/'actor-eye-face.exe';require_x86(exe);report['binary_sha256']=sha(exe);report['inputs']=verify_inputs(d)
        if not a.build_only:
            with prepare_assets(a.main,d,report)as cwd:
                step=measure([str(exe)],d,'functional',api,cwd=cwd);step['phase']='functional';report['steps'].append(step)
                if step['exit_code']or Path(step['stderr']).read_bytes():raise RuntimeError('EyeFACE functional failure')
                report['validation']=validate_output(Path(step['stdout']).read_text(),report['inputs']['manifest'])
        report['status']='passed'
    except BaseException as e:report.update(status='failed',error=type(e).__name__+': '+str(e));raise
    finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS '+str(d/'report.json'))


if __name__=='__main__':main()

