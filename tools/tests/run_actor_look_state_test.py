"""Native-on state-only Look -> production Generic transaction/Core baseline.

Exact ActorLookApply/Binding and whole x86 arithmetic header; original2078 ATR
and actual records/clone/XAnim. E15 controller/current/resource/frame leaves
remain fixtures. Outer LookInvokeCore, VM/Session and pose are not executed.
Names compare2078 logical64-byte cells plus the initialized sorted prefix;
unused physical name tail bytes are unowned and never observed by the oracle.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

import run_actor_setanim_transaction_test as base
from native_game_setanim_assets import prepare_setanim_assets
from run_native_game_runtime import measure,windows_api,require_x86,git_output,git_bytes
ROOT,HOST=base.ROOT,base.HOST


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def observe_dense(before,old,new):
    # A previous-row node command jumps to currentFence. The ordinary
    # mutation first drops command. Count only predicates actually reached.
    early=('  if(!ActorFaceFrameCanMutate(&stage,0,0)||!mutate(&stage,user)||\n'
           '     '+old+'||\n     !ActorGenericActiveAssets(&stage,0,0,map,NULL,epoch,NULL)||')
    late=(' mutationOk=mutate(&stage,user);\n cod1GenericOperation.command=NULL;\n'
          ' if(!mutationOk||'+old+'){')
    if before.count('C1AGT14_Valid')!=2 or 'LookObservedDenseValid' in before:
        raise ValueError('Dense validation inventory changed')
    anchors=('if(lookState&&stage.tick<now&&ActorFaceClockSelected(lease.actorIndex)){\n'
             '  if(!ActorFaceFrameCanMutate(&stage,0,0)||!mutate(&stage,user))goto done;\n  goto currentFence;',
             'if(!ActorPhaseCommandBegin(old,now,&phaseOwner))goto done;',early,
             '(lookNodes&&!ActorLookCommandPreservesNamed(old,&stage)))goto done;\n  goto currentFence;',
             late,'if(!ActorGenericActiveAssets(&stage,faceRequested,haveMG,map,mgBefore,epoch,NULL)){',
             '\ncurrentFence:\n')
    end=0
    for part in anchors:
        if before.count(part)!=1 or before.index(part)<end:
            raise ValueError('Dense validation site or order changed')
        end=before.index(part)+len(part)
    after=before.replace(old,new)
    if after.count(new)!=2 or after.replace(new,old)!=before:
        raise ValueError('Dense validation observer reverse proof failed')
    return after


def build_command(directory,timing=False,asan=False):
    d=Path(directory).resolve();command=base.build_command(d,timing=timing,asan=asan)
    source=ROOT/'tools/tests/actor_look_state_test.c';fixture=ROOT/'tools/tests/actor_setanim_transaction_test.c';raw=fixture.read_text(encoding='utf-8')
    anchor='int main(int argc,char **argv){';renamed='int LookSetanimFixtureMain(int argc,char **argv){'
    if raw.count(anchor)!=1:raise ValueError('E15 fixture main signature changed')
    scaffold=raw.replace(anchor,renamed)
    if scaffold.replace(renamed,anchor)!=raw:raise ValueError('Fixture main-only reverse proof failed')
    relocated=[]
    for relative in re.findall(r'^#include "([^"]+)"',scaffold,re.MULTILINE):
        path=fixture.parent/relative
        if path.is_file():
            old_include='#include "'+relative+'"';new_include='#include "'+str(path.resolve()).replace('\\','/')+'"'
            if old_include not in scaffold:raise ValueError('Fixture include relocation anchor missing')
            scaffold=scaffold.replace(old_include,new_include);relocated.append((old_include,new_include))
    # This transparent observer measures actual full-tree validation requests;
    # rows are requested extents, not a claim about physical memory reads.
    observer='''#ifndef ACTOR_FLOAT_QUERY_TIMING
static int LookObservedDenseValid(const c1agt14Definition_t*d,const c1atl14Node_t*n,unsigned count){LCOUNT(validations,1);LCOUNT(validationRows,count);return C1AGT14_Valid(d,n,count);}
#else
#define LookObservedDenseValid C1AGT14_Valid
#endif
'''
    point='#define ActorGenericTransactionCore SAOriginalCore'
    if scaffold.count(point)!=1:raise ValueError('Core observer declaration anchor changed')
    scaffold=scaffold.replace(point,observer+point)
    if scaffold.count(observer)!=1:raise ValueError('Final scaffold observer not unique')
    stripped_scaffold=scaffold.replace(observer,'',1)
    for old_include,new_include in reversed(relocated):
        if new_include not in stripped_scaffold:raise ValueError('Final scaffold relocated include missing')
        stripped_scaffold=stripped_scaffold.replace(new_include,old_include)
    stripped_scaffold=stripped_scaffold.replace(renamed,anchor)
    if stripped_scaffold!=raw:raise ValueError('Final scaffold reverse proof is not exact E15 fixture')
    (d/'look_setanim_fixture.inc').write_text(scaffold,encoding='utf-8')
    core=d/'setanim_ActorGenericTransactionCore.inc';before=core.read_text(encoding='utf-8');old='!C1AGT14_Valid(cod1GenericDefinitions,stage.nodes,C1GA_COUNT)';new=old.replace('C1AGT14_Valid','LookObservedDenseValid')
    after=observe_dense(before,old,new)
    core.write_text(after,encoding='utf-8')
    path=HOST/'g_cod1_actor_look_host.inc';look=path.read_text(encoding='utf-8')
    binding=base.base.function(look,'static int ActorLookBinding(');apply=base.base.function(look,'static int ActorLookApply(')
    typedef=look[look.index('typedef struct {GscActorLookRequest q;'):look.index('static int ActorLookApply(')]
    (d/'look_functions.inc').write_text(binding+'\n'+typedef+apply,encoding='utf-8')
    emitted=(d/'look_functions.inc').read_text(encoding='utf-8')
    look_proofs={}
    for name,original in (('ActorLookBinding',binding),('ActorLookApply',apply)):
        recovered=base.base.function(emitted,'static int '+name+'(')
        if recovered!=original:raise ValueError('Written Look function body differs: '+name)
        look_proofs[name]={'source_sha256':hashlib.sha256(original.encode()).hexdigest(),'generated_sha256':hashlib.sha256(recovered.encode()).hexdigest(),'exact_match':True}
    command[command.index(str(fixture))]=str(source)
    command[command.index('/sourceDependencies')+1]=str(d/'actor-look-state-includes.json')
    command[command.index('/Fe:'+str(d/'actor-setanim-transaction.exe'))]='/Fe:'+str(d/'actor-look-state.exe')
    parent=json.loads((d/'actor-setanim-source-manifest.json').read_text())
    inputs=[source,fixture,Path(__file__),Path(base.__file__),ROOT/'tools/tests/actor_setanim_profile.h',path,ROOT/'src/game/bg_cod1_actor_look14.h']
    identity={'timing':bool(timing),'asan':bool(asan),'configuration':'cpu-quiet' if timing else 'counted','command':command,'compiler':parent['compiler'],
      'source_head':git_output('rev-parse','HEAD'),'source_tree':git_output('rev-parse','HEAD:src'),
      'tracked_diff_sha256':hashlib.sha256(git_bytes('diff','--binary','HEAD','--','src','tools/tests')).hexdigest(),
      'sources':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)} for p in inputs],
      'fragments':[{'path':p.name,'sha256':sha(p)} for p in sorted(d.glob('*.inc')) if p.name!='look_build.inc'],
      'parent_generator_manifest_sha256':sha(d/'actor-setanim-source-manifest.json'),
      'parent_generator_manifest_role':'intermediate E15 generation before the Look observer; final compiled fragments are hashed above and reverse into that intermediate',
      'body_proof':{'look_functions':look_proofs,'binding_apply_exact_extraction':True,
        'fixture_source_sha256':hashlib.sha256(raw.encode()).hexdigest(),'fixture_generated_sha256':hashlib.sha256(scaffold.encode()).hexdigest(),
        'fixture_stripped_sha256':hashlib.sha256(stripped_scaffold.encode()).hexdigest(),'fixture_final_exact_reverse':True,
        'fixture_main_rename':{'source':anchor,'generated':renamed},'fixture_observer_insertion':observer,
        'fixture_include_relocations':[{'source':old,'generated':new} for old,new in relocated],
        'core_parent_sha256':hashlib.sha256(before.encode()).hexdigest(),'core_stripped_sha256':hashlib.sha256(after.replace(new,old).encode()).hexdigest(),'core_observer_exact_reverse':True,
        'parent_all_body_matches':parent['all_body_matches'],'normalization':'UTF-8 universal-newline text; raw source hashes retained separately'},
      'observation_scope':'operation counters compiled off in CPU-quiet; actual predicate unchanged; requested validation rows are not physical reads',
      'counter_scope':'inherited actual malloc/free/clone/import and interposed explicit memcpy calls in Core/clone/Look/kernel; aggregate assignments and assembly stores excluded; frees are not a leak balance',
      'names_contract':'all2078 logical64-byte cells and exact initialized prefix/full notify; unowned allocation tail excluded'}
    build_id=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
    (d/'look_build.inc').write_text(f'#define LOOK_BUILD_ID "{build_id}"\n#define LOOK_CONFIGURATION "{identity["configuration"]}"\n')
    (d/'actor-look-state-source-manifest.json').write_text(json.dumps({**identity,'build_id':build_id,'scope':__doc__},indent=2)+'\n')
    return command


def one(text,prefix):
    rows=[json.loads(line[len(prefix):]) for line in text.splitlines() if line.startswith(prefix)]
    if len(rows)!=1 or type(rows[0]) is not dict:raise ValueError('Missing/duplicate '+prefix)
    return rows[0]


def common(text):
    r=one(text,'LOOK_STATE_LAYOUT ')
    fields={'actor','entity','generic_header','request','look_state','clone_block','ordinals','name_capacity','native_on'}
    if set(r)!=fields or r['native_on'] is not True or any(type(r[k]) is not int for k in fields-{'native_on'}):raise ValueError('Wrong Look layout schema')
    if tuple(r[k] for k in ('actor','entity','generic_header','request','look_state','clone_block','ordinals','name_capacity'))!=(13376,3128,184,584,64,266008,2078,2078):raise ValueError('Wrong actual Look layout')
    if text.splitlines().count('LOOK_STATE_CLEANUP PASS')!=1:raise ValueError('Missing production cleanup proof')
    return r


def validate_output(text):
    layout=common(text);r=one(text,'LOOK_STATE_RESULT ');cases=[json.loads(l[len('LOOK_STATE_CASE '):]) for l in text.splitlines() if l.startswith('LOOK_STATE_CASE ')]
    fields={'schema','configuration','build_id','cases','actual_core','actual_apply','outer_invoke','semantic_names'}
    if set(r)!=fields or type(r['schema']) is not int or r['schema']!=1 or type(r['cases']) is not int or r['cases']!=24 or type(r['semantic_names']) is not int or r['semantic_names']!=2078 or r['actual_core'] is not True or r['actual_apply'] is not True or r['outer_invoke'] is not False:raise ValueError('Wrong Look result proof')
    if r['configuration'] not in ('counted','cpu-quiet') or type(r['build_id']) is not str or not re.fullmatch('[0-9a-f]{64}',r['build_id']):raise ValueError('Wrong Look build identity')
    names=['literal_zero_blend','literal_power_two_blend','unchanged_limits_keep_all64','nan_refused','negative_zero_refused']+[f'callback{c}_fault{f}' for c in (1,2) for f in range(1,9)]+['explicit_followup_import','all32_owners','direct_kernel_fp_control']
    if len(cases)!=24 or text.splitlines().count('PASS actor Look state')!=1:raise ValueError('Missing finite Look cases')
    for i,c in enumerate(cases):
        accepted=i<3 or i in (9,21,22,23)
        callbacks=0 if i==23 else 1 if i in (3,4,5,6,7,10,11) else 2
        if set(c)!={'case','name','accepted','callbacks','fault_fired'} or type(c['case']) is not int or type(c['accepted']) is not bool or any(type(c[k]) is not int for k in ('callbacks','fault_fired')) or (c['case'],c['name'],c['accepted'])!=(i,names[i],accepted) or c['callbacks']!=callbacks or c['fault_fired']!=(1 if 5<=i<=20 else 0):raise ValueError('Wrong Look case selection/refusal')
    fp=one(text,'LOOK_STATE_FP ')
    if set(fp)!={'cases','rounding_modes','cw_preserved','mxcsr_preserved','raw_output','scope'} or type(fp['cases']) is not int or type(fp['rounding_modes']) is not int or fp['cases']!=4 or fp['rounding_modes']!=4 or any(fp[k] is not True for k in ('cw_preserved','mxcsr_preserved','raw_output')) or fp['scope']!='direct_kernel_only':raise ValueError('Wrong direct-kernel FP control proof')
    return {'result':r,'cases':cases,'layout':layout,'fp':fp}


def validate_benchmark_output(text,n,actors,timing,build_id):
    if type(n) is not int or not 1<=n<=1000000 or type(actors) is not int or actors not in (1,32) or n<actors or type(timing) is not bool or type(build_id) is not str or not re.fullmatch('[0-9a-f]{64}',build_id):raise ValueError('Invalid Look benchmark protocol')
    layout=common(text);r=one(text,'LOOK_STATE_BENCHMARK ');c=one(text,'LOOK_STATE_COUNTERS ');reconcile=one(text,'LOOK_STATE_RECONCILE ')
    checksum=0
    for owner in range(actors):
        turns=n//actors+(owner<n%actors);checksum+=((turns+1)//2*0x41f00000+turns//2*0x42700000)*(owner+1)
    expected={'schema':1,'configuration':'cpu-quiet' if timing else 'counted','build_id':build_id,'queries':n,'actors':actors,'accepted':n,'checksum':checksum%(1<<64),'native':True,'ready':0,'ordinals':2078,'semantic_names':2078}
    if set(r)!=set(expected) or r!=expected or type(r['native']) is not bool or any(type(r[k]) is not int for k in set(r)-{'configuration','build_id','native'}):raise ValueError('Wrong native-on Look workload/result')
    fields={'allocations','allocated_bytes','frees','copy_calls','copy_bytes','clones','clone_bytes','pool_hits','pool_misses','imports','import_rows','dense_validation_calls','dense_validation_rows','callbacks','transactions','accepted','journal_stages','ordinary_commits','specialized_commits'}
    if set(c)!=fields or any(type(v) is not int or v<0 for v in c.values()):raise ValueError('Wrong Look counter schema')
    if timing:
        if any(c.values()):raise ValueError('CPU-quiet hot observation writes')
    else:
        for key,value in {'clones':n,'pool_hits':n,'pool_misses':0,'imports':0,'import_rows':0,'dense_validation_calls':n,'dense_validation_rows':2078*n,'callbacks':2*n,'transactions':n,'accepted':n,'journal_stages':0,'ordinary_commits':0,'specialized_commits':0,'allocations':3*n}.items():
            if c[key]!=value:raise ValueError('Wrong actual dense path counter '+key)
    if set(reconcile)!={'actors','imports','rows','revision_current'} or reconcile['revision_current'] is not True or any(type(reconcile[k]) is not int for k in ('actors','imports','rows')) or (reconcile['actors'],reconcile['imports'],reconcile['rows'])!=(actors,0 if timing else actors,0 if timing else 2078*actors):raise ValueError('Wrong separately measured follow-up import')
    return {'result':r,'counters':c,'reconcile':reconcile,'layout':layout}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--main',type=Path);p.add_argument('--build-dir',type=Path);p.add_argument('--build-only',action='store_true');p.add_argument('--timing',action='store_true');p.add_argument('--asan',action='store_true');a=p.parse_args()
    if os.name!='nt' or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not shutil.which('cl'):p.error('use MSVC x86 developer environment')
    if a.build_only and not a.build_dir:p.error('--build-only requires --build-dir')
    if not a.build_only and not a.main:p.error('functional execution requires --main')
    with tempfile.TemporaryDirectory(prefix='look-state-build-') as temporary:
        d=(a.build_dir or Path(temporary)).resolve()
        if d.exists() and (not d.is_dir() or any(d.iterdir())):p.error('build directory must be new or empty')
        if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src') or d.is_relative_to(ROOT/'.git'):p.error('protected source/Git output path')
        if a.main:
            a.main=a.main.resolve();installation=a.main.parent if a.main.name.lower()=='main' else a.main
            if d==installation or d.is_relative_to(installation):p.error('build output inside original installation')
        d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'resource_inputs':[]}
        try:
            api=windows_api();step=measure(build_command(d,a.timing,a.asan),d,'compile',api);report['steps'].append(step)
            if step['exit_code']:raise RuntimeError('Look component compilation failed')
            exe=d/'actor-look-state.exe';require_x86(exe);report['binary_sha256']=sha(exe)
            dependency=d/'actor-look-state-includes.json';data=json.loads(dependency.read_text(encoding='utf-8-sig'))
            if Path(data['Data']['Source']).resolve()!=ROOT/'tools/tests/actor_look_state_test.c':raise RuntimeError('Wrong actual compiler source')
            includes={Path(path).resolve() for path in data['Data']['Includes']}
            if not {ROOT/'src/game/bg_cod1_actor_look14.h',ROOT/'src/game/g_local.h',d/'look_functions.inc',d/'setanim_ActorGenericTransactionCore.inc'}.issubset(includes):raise RuntimeError('Missing actual Look/Core/layout dependencies')
            report['dependencies']={'path':str(dependency),'sha256':sha(dependency),'data':data}
            if not a.build_only:
                with prepare_setanim_assets(a.main,d,report) as cwd:
                    step=measure([str(exe)],d,'functional',api,cwd=cwd);report['steps'].append(step)
                    if step['exit_code'] or Path(step['stderr']).read_bytes():raise RuntimeError('Look component functional failure; raw logs retained')
                    report['functional']=validate_output(Path(step['stdout']).read_text())
                    manifest=json.loads((d/'actor-look-state-source-manifest.json').read_text())
                    if (report['functional']['result']['build_id'],report['functional']['result']['configuration'])!=(manifest['build_id'],manifest['configuration']):raise RuntimeError('Wrong compiled Look identity')
            report['status']='passed'
        except BaseException as e:report.update(status='failed',error=type(e).__name__+': '+str(e));raise
        finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        print('PASS '+str(d/'report.json'))


if __name__=='__main__':main()
