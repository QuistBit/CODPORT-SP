"""Actual-source E0032 private sampling adapter; frozen E30/E31 remain intact."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import shutil

import run_actor_eye_face_benchmark_test as old
from native_game_eye_face_assets import prepare_assets
from run_native_game_runtime import measure,windows_api,require_x86,git_output,git_bytes

ROOT,HOST=old.ROOT,old.HOST
SOURCE=ROOT/'tools/tests/actor_face_sampling_test.c'
SAMPLE=HOST/'g_cod1_actor_face_host.inc'
FACE=HOST/'g_cod1_actor_face_tags.inc'
PROJECTION='static int ActorFaceUnmountedProjection('
PRIVATE='static int ActorFaceTagSampleUnmounted('


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def edit(s,a,b):return old.edit(s,a,b)


def function_source(name):
    text=Path(old.__file__).read_text();node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name==name)
    return ast.get_source_segment(text,node)


def chain_verifier():
    source=function_source('verify_source_chain')
    anchor="{'eye_face_eye.inc':'eye_face_benchmark_eye.inc','eye_face_face_functions.inc':'eye_face_benchmark_face.inc'}"
    changed="{'eye_face_eye.inc':'eye_face_benchmark_eye.inc','eye_face_face_functions.inc':'face_sampling_face.inc','eye_face_sample.inc':'face_sampling_sample.inc'}"
    source=edit(source,anchor,changed);scope=dict(old.__dict__);exec(compile(source,'<E0032 final compiled body mapping>','exec'),scope)
    return scope['verify_source_chain'],{'parent_function':'verify_source_chain','parent_normalized_sha256':digest(function_source('verify_source_chain')),'edits':[[anchor,changed]],'derived_normalized_sha256':digest(source)}


def build_command(directory,candidate=False,timing=False,asan=False):
    if any(type(x)is not bool for x in(candidate,timing,asan)):raise ValueError('Typed configuration required')
    d=Path(directory).resolve();command=old.build_command(d,timing,asan)
    sample=SAMPLE.read_text();face=FACE.read_text();actual=PROJECTION in sample and PRIVATE in face
    if actual is not candidate:raise ValueError('Candidate side must match actual production helper closure')
    helpers=[];transforms=[]
    def derive(before,after,changes,prefix=''):
        text=(d/before).read_text();original=text
        for a,b in changes:text=edit(text,a,b)
        (d/after).write_text(prefix+text,encoding='utf-8',newline='\n')
        transforms.append({'parent':before,'final':after,'parent_normalized_sha256':digest(original),'edits':changes,'prefix':prefix})
    projection=old.parent.function(sample,PROJECTION)if candidate else''
    private=old.parent.function(face,PRIVATE)if candidate else''
    for path,signature,body,fragment in((SAMPLE,PROJECTION,projection,'face_sampling_sample.inc'),(FACE,PRIVATE,private,'face_sampling_face.inc')):
        if body:helpers.append({'path':str(path.relative_to(ROOT)),'signature':signature,'body':body,'normalized_sha256':digest(body),'fragment':fragment})
    derive('eye_face_sample.inc','face_sampling_sample.inc',[],projection+'\n'if projection else'')
    derive('eye_face_sample.inc','face_sampling_alloc_public.inc',[('int G_Cod1ActorFaceUnmountedSample(','static int FSAllocationPublicSample(')])
    derive('eye_face_benchmark_face.inc','face_sampling_face.inc',[],private+'\n'if private else'')
    derive('eye_face_benchmark_parent.inc','face_sampling_parent.inc',[
        ('#include "eye_face_sample.inc"','#include "face_sampling_sample.inc"'),
        ('#include "eye_face_benchmark_face.inc"','#include "face_sampling_face.inc"')])
    primary=old.SOURCE.read_text();changes=[
        ('#include "eye_face_benchmark_parent.inc"','#include "face_sampling_parent.inc"'),
        ('#include "eye_face_benchmark_build.inc"','#include "face_sampling_build.inc"'),
        ('if(argc==1)BFBFunctional();else{','if(argc==1){BFBFunctional();FSFunctional();}else{'),
        ('bfbBenchmarkChild=argc!=1;EFAssets();','bfbBenchmarkChild=argc!=1;EFAssets();printf("FACE_SAMPLING_SOURCE {\\"schema\\":1,\\"candidate\\":%s,\\"build_id\\":\\"%s\\"}\\n",FSB_CANDIDATE?"true":"false",BFB_BUILD_ID);')]
    if candidate:changes.append(('\\"production_changed\\":false','\\"production_changed\\":true'))
    text=primary
    for a,b in changes:text=edit(text,a,b)
    (d/'face_sampling_primary.inc').write_text(text,encoding='utf-8',newline='\n')
    command[command.index(str(old.SOURCE))]=str(SOURCE)
    command[command.index('/sourceDependencies')+1]=str(d/'actor-face-sampling-includes.json')
    command[command.index('/Fe:'+str(d/'actor-eye-face-benchmark.exe'))]='/Fe:'+str(d/'actor-face-sampling.exe')
    parent=d/'actor-eye-face-benchmark-manifest.json';ancestor=json.loads(parent.read_text());_,chain=chain_verifier()
    identity={'schema':1,'candidate':candidate,'timing':timing,'asan':asan,'configuration':'cpu-quiet'if timing else'counted','source_head':git_output('rev-parse','HEAD'),'source_head_src_tree':git_output('rev-parse','HEAD:src'),'source_mode':'actual-production','production_overlay_applied':False,'production_changed':candidate,'production_speed_claim':False,'compiler':ancestor['compiler'],'command':command,
              'production_diff_sha256':hashlib.sha256(git_bytes('diff','--binary','HEAD','--','src')).hexdigest(),
              'production_files':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p),'head_git_blob':git_output('rev-parse','HEAD:'+p.relative_to(ROOT).as_posix())}for p in(SAMPLE,FACE)],
              'sources':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)}for p in(SOURCE,Path(__file__).resolve(),old.SOURCE,Path(old.__file__),SAMPLE,FACE)],
              'parent_manifest':parent.name,'parent_manifest_sha256':sha(parent),'parent_role':'intermediate E31 actual-source generation; only final sourceDependencies supplies actual compiled inputs','helpers':helpers,'transforms':transforms,'primary':{'source':str(old.SOURCE.relative_to(ROOT)),'normalized_sha256':digest(primary),'edits':changes},'chain_adapter':chain,
              'fragments':[{'path':p.name,'sha256':sha(p)}for p in sorted(d.glob('*.inc'))if p.name!='face_sampling_build.inc'],
              'scope':'same E31 actual GetEye/FACE workload/quiet closure, additional external-public sampler callbacks/mutations/staged-output recovery proof; actual proposed private helper closure only on candidate side; no VM/Session/fulltick claim'}
    build_id=digest(json.dumps(identity,sort_keys=True));(d/'face_sampling_build.inc').write_text(f'#define BFB_BUILD_ID "{build_id}"\n#define BFB_CONFIGURATION "{identity["configuration"]}"\n#define FSB_CANDIDATE {int(candidate)}\n',encoding='utf-8',newline='\n')
    (d/'actor-face-sampling-manifest.json').write_text(json.dumps({**identity,'build_id':build_id},indent=2)+'\n',encoding='utf-8',newline='\n');return command


def verify_inputs(directory,check_current_sources=True):
    d=Path(directory).resolve();path=d/'actor-face-sampling-manifest.json';m=json.loads(path.read_text())
    if digest(json.dumps({k:v for k,v in m.items()if k!='build_id'},sort_keys=True))!=m['build_id']:raise ValueError('Sampling manifest identity')
    if any(type(m[k])is not bool for k in('candidate','timing','asan'))or m['production_changed']is not m['candidate']or m['source_mode']!='actual-production'or m['production_overlay_applied']is not False or m['production_speed_claim']is not False or m['configuration']!=('cpu-quiet'if m['timing']else'counted'):raise ValueError('Sampling side/configuration/scope')
    if check_current_sources:
        for r in m['sources']:
            if sha(ROOT/r['path'])!=r['sha256']:raise ValueError('Sampling actual source changed')
    for r in m['fragments']:
        if sha(d/r['path'])!=r['sha256']:raise ValueError('Sampling compiler fragment changed')
    for r in m['transforms']:
        text=(d/r['final']).read_text()
        if not text.startswith(r['prefix']):raise ValueError('Sampling actual helper prefix')
        text=text[len(r['prefix']):]
        for a,b in reversed(r['edits']):text=edit(text,b,a)
        if text!=(d/r['parent']).read_text()or digest(text)!=r['parent_normalized_sha256']:raise ValueError('Sampling observer exact reverse')
    text=(d/'face_sampling_primary.inc').read_text()
    for a,b in reversed(m['primary']['edits']):text=edit(text,b,a)
    if text!=old.SOURCE.read_text()or digest(text)!=m['primary']['normalized_sha256']:raise ValueError('Frozen E31 primary reverse')
    if sha(d/m['parent_manifest'])!=m['parent_manifest_sha256']:raise ValueError('Sampling parent raw link')
    parent=json.loads((d/m['parent_manifest']).read_text())
    if digest(json.dumps({k:v for k,v in parent.items()if k!='build_id'},sort_keys=True))!=parent['build_id']:raise ValueError('E31 generation identity')
    for r in parent['sources']:
        if check_current_sources and sha(ROOT/r['path'])!=r['sha256']:raise ValueError('E31 current source changed')
    for r in parent['fragments']:
        if sha(d/r['path'])!=r['sha256']:raise ValueError('E31 intermediate fragment changed')
    if parent['observers']!=old.OBSERVERS or(d/'eye_face_benchmark_observers.inc').read_text()!=old.OBSERVERS:raise ValueError('Frozen quiet observer definitions')
    for r in parent['transforms']:
        text=(d/r['final']).read_text()
        for a,b in reversed(r['edits']):text=edit(text,b,a)
        if text!=(d/r['parent']).read_text()or digest(text)!=r['parent_normalized_sha256']:raise ValueError('E31 intermediate observer reverse')
    f=parent['fixture'];text=(d/'eye_face_benchmark_parent.inc').read_text()
    for a,b in reversed(f['relocations']):text=edit(text,b,a)
    for a,b in reversed(f['edits']):text=edit(text,b,a)
    if text!=(ROOT/f['source']).read_text()or digest(text)!=f['source_normalized_sha256']:raise ValueError('Frozen E30 primary reverse')
    for name,expected in(('face_sampling_build.inc',f'#define BFB_BUILD_ID "{m["build_id"]}"\n#define BFB_CONFIGURATION "{m["configuration"]}"\n#define FSB_CANDIDATE {int(m["candidate"])}\n'),('eye_face_benchmark_build.inc',f'#define BFB_BUILD_ID "{parent["build_id"]}"\n#define BFB_CONFIGURATION "{parent["configuration"]}"\n')):
        if(d/name).read_text()!=expected:raise ValueError('Compiled sampling/generator ID')
    dependency=d/'actor-face-sampling-includes.json';data=json.loads(dependency.read_text(encoding='utf-8-sig'))
    if Path(data['Data']['Source']).resolve()!=SOURCE:raise ValueError('Wrong sampling primary Source')
    paths=[Path(data['Data']['Source']),*[Path(p)for p in data['Data']['Includes']]];compiled={p.resolve()for p in paths}
    required={ROOT/'src/game/g_local.h',ROOT/'src/qcommon/cod1_exact_bytes_r242.h',ROOT/'src/qcommon/cod1_xanim_instance.h',ROOT/'src/game/gsc_host/g_cod1_actor_dobj_bones.h',*[d/p for p in('face_sampling_build.inc','face_sampling_primary.inc','face_sampling_parent.inc','face_sampling_sample.inc','face_sampling_alloc_public.inc','face_sampling_face.inc','eye_face_benchmark_setanim.inc','eye_face_benchmark_xanim.inc','eye_face_benchmark_eye.inc','eye_face_benchmark_observers.inc','eye_face_unmounted.inc','eye_face_fence.inc','eye_face_witness.inc','look_functions.inc','setanim_layout.inc','setanim_ActorGenericTransactionCore.inc')]}
    if not required.issubset(compiled):raise ValueError('Missing actual sampling compiler dependency')
    for r in m['helpers']:
        if digest(r['body'])!=r['normalized_sha256']or(d/r['fragment']).resolve()not in compiled or(d/r['fragment']).read_text().count(r['body'])!=1:raise ValueError('Private helper not bound to actual compiled fragment')
        if check_current_sources and old.parent.function((ROOT/r['path']).read_text(),r['signature'])!=r['body']:raise ValueError('Private helper is not actual source')
    if len(m['helpers'])!=(2 if m['candidate']else 0):raise ValueError('Sampling helper side closure')
    verify,adapter=chain_verifier()
    if adapter!=m['chain_adapter']:raise ValueError('Final actual-body mapping adapter')
    chain=verify(d,compiled,check_current_sources)
    return {'manifest':m,'manifest_sha256':sha(path),'dependency':data,'dependency_sha256':sha(dependency),'compiler_inputs':[{'path':str(p),'sha256':sha(p)}for p in paths],'source_chain':chain}


def validators(candidate):
    source=function_source('validate_cell')
    if candidate:
        for a,b in(("'allocations':4","'allocations':2"),("'allocationBytes':50696","'allocationBytes':34192"),("'frees':4","'frees':2"),("'copies':60 if native else 257","'copies':56 if native else 253"),("'copyBytes':34676 if native else 51088","'copyBytes':17612 if native else 34024"),("'goalBuffers':40","'goalBuffers':38")):source=edit(source,a,b)
    scope=dict(old.__dict__);exec(compile(source,'<E0032 strict actual side ledger>','exec'),scope)
    for name in('validate_output','validate_benchmark_output'):
        text=function_source(name)
        if candidate and name=='validate_output':text=edit(text,"'production_changed':False","'production_changed':True")
        exec(compile(text,'<E0032 inherited strict receipts>','exec'),scope)
    return scope


def source_receipt(text,manifest):
    s=old.one(text,'FACE_SAMPLING_SOURCE ')
    expected={'schema':1,'candidate':manifest['candidate'],'build_id':manifest['build_id']}
    if s!=expected or any(type(s[k])is not type(v)for k,v in expected.items()):raise ValueError('Sampling source side/build ID')
    return s


def validate_benchmark_output(text,N,owners,backend,manifest):
    source=source_receipt(text,manifest);checked=validators(manifest['candidate'])['validate_benchmark_output'](text,N,owners,backend,manifest)
    if any(l.startswith(('FACE_SAMPLING_CASE ','FACE_SAMPLING_RESULT '))for l in text.splitlines()):raise ValueError('Public diagnostic output in benchmark-only child')
    return {**checked,'sampling_source':source}


def validate_output(text,manifest):
    source=source_receipt(text,manifest);checked=validators(manifest['candidate'])['validate_output'](text,manifest)
    result=old.one(text,'FACE_SAMPLING_RESULT ');expected={'schema':1,'cases':30,'same_world_recoveries':29,'fresh_world_recoveries':1,'public_callbacks_preserved':True,'whole_game_acceptance':False}
    if result!=expected or any(type(result[k])is not type(v)for k,v in expected.items()):raise ValueError('Public sampler finite result')
    cases=[json.loads(l[len('FACE_SAMPLING_CASE '):])for l in text.splitlines()if l.startswith('FACE_SAMPLING_CASE ')]
    names=['public_owner1','public_owner32','refuse_first','refuse_second','actor_first','actor_second','entity_first','entity_second','revision_first','revision_second','notify_first','generation_first','epoch_first','cancel_first','ready_first','uncovered_weighted_leaf','native_off_projection','name_fault','parent_fault','busy_refusal','input_first','identity_first','time_first','tick_mismatch','alias_outputs','malloc_first','malloc_second','null_input','lease_admission','owner_payload_teardown_fresh_world']
    if len(cases)!=30:raise ValueError('Public sampler finite case count')
    for i,c in enumerate(cases):
        accepted=i<2 or i==16;owners=32 if i==1 else 1;callbacks=0 if i==19 or 23<=i<=28 else 2*owners if accepted else 2 if i in(3,5,7,9,11,14)else 1
        expected={'case':i,'name':names[i],'accepted':accepted,'owners':owners,'projected':owners if accepted else 0,'callbacks':callbacks,'fault_fired':int(2<=i<=14 or 20<=i<=22 or i==29),'owner0_full_owned_state_restored':i!=29,'owner0_payload_cleared_world_rebuilt':i==29,'recovery':True,
                  'weights_hash':('6f1b87288c15e180'if owners==32 else'5bde584f290a5678')if accepted else'c0c793210a87527d','phases_hash':('6431a483bb800f00'if owners==32 else'35da762063936645')if accepted else'ab2336053adc1edd'}
        if type(c)is not dict or set(c)!=set(expected)or any(c[k]!=v or type(c[k])is not type(v)for k,v in expected.items()):raise ValueError('Public sampler typed case/order/state/callback/full-output oracle')
    return {**checked,'sampling_source':source,'public_result':result,'public_cases':cases}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--main',type=Path);p.add_argument('--candidate',action='store_true');p.add_argument('--timing',action='store_true');p.add_argument('--asan',action='store_true');p.add_argument('--build-only',action='store_true');a=p.parse_args()
    if os.name!='nt'or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl'):p.error('Use MSVC x86 environment')
    if not a.build_only and not a.main:p.error('--main required')
    d=a.build_dir.resolve()
    if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or a.main and d.is_relative_to(a.main.resolve().parent):p.error('Protected output')
    if d.exists()and(not d.is_dir()or any(d.iterdir())):p.error('Build directory must be new or empty')
    d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'resource_inputs':[]}
    try:
        api=windows_api();command=build_command(d,a.candidate,a.timing,a.asan);s=measure(command,d,'compile',api);s['phase']='compile';report['steps'].append(s)
        if s['exit_code']:raise RuntimeError('Sampling compilation failed')
        exe=d/'actor-face-sampling.exe';require_x86(exe);report['binary_sha256']=sha(exe);report['inputs']=verify_inputs(d)
        if not a.build_only:
            with prepare_assets(a.main,d,report)as cwd:
                s=measure([str(exe)],d,'functional',api,cwd=cwd);s['phase']='functional';report['steps'].append(s)
                if s['exit_code']or Path(s['stderr']).read_bytes():raise RuntimeError('Sampling functional failure')
                report['validation']=validate_output(Path(s['stdout']).read_text(),report['inputs']['manifest'])
        report['status']='passed'
    except BaseException as e:report.update(status='failed',error=type(e).__name__+': '+str(e));raise
    finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('PASS '+str(d/'report.json'))


if __name__=='__main__':main()
