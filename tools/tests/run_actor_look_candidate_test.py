"""Actual-source Look64 candidate fixture and benchmark adapter.

Control is built from accepted dense sources before the production change.
Candidate is built after it from real production bodies. No Core/layout/private
overlay is applied. Parent manifests describe intermediate fixture generation;
this manifest pins the final compiler command, fragments and actual sources.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil

import run_actor_look_state_test as state
import run_actor_look_proposal_test as proof
from native_game_setanim_assets import prepare_setanim_assets
from run_native_game_runtime import measure,windows_api,require_x86,git_output,git_bytes

ROOT,HOST=state.ROOT,state.HOST
PROTOTYPE=proof.PROTOTYPE


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def digest(text):return hashlib.sha256(text.encode()).hexdigest()


def edit(text,old,new):
    if text.count(old)!=1:raise ValueError('Nonunique candidate observer anchor: '+old)
    result=text.replace(old,new)
    if result.replace(new,old)!=text:raise ValueError('Candidate observer reverse failed')
    return result


def relocate(text,source):
    changes=[]
    for relative in re.findall(r'^#include "([^"]+)"',text,re.MULTILINE):
        path=source.parent/relative
        if path.is_file():
            old='#include "'+relative+'"';new='#include "'+str(path.resolve()).replace('\\','/')+'"'
            text=text.replace(old,new);changes.append((old,new))
    return text,changes


def fixture_proof(path,source,changes,relocations):
    final=Path(path).read_text();reverse=final
    for old,new in reversed(relocations):reverse=reverse.replace(new,old)
    for old,new in reversed(changes):reverse=reverse.replace(new,old)
    original=Path(source).read_text()
    if reverse!=original:raise ValueError('Final fixture exact reverse failed')
    return {'fragment':Path(path).name,'source':str(Path(source).relative_to(ROOT)),
            'source_raw_sha256':sha(source),'source_normalized_sha256':digest(original),
            'final_raw_sha256':sha(path),'reversed_normalized_sha256':digest(reverse),
            'exact_reverse':True,'observer_edits':changes,'include_relocations':relocations}


def build_command(directory,candidate=False,timing=False,asan=False,benchmark=False,setanim=False):
    if benchmark and setanim:raise ValueError('Choose one fixture mode')
    d=Path(directory).resolve();mode='setanim' if setanim else 'benchmark' if benchmark else 'proof'
    generic_path=HOST/'g_cod1_actor_generic_host.inc';look_path=HOST/'g_cod1_actor_look_host.inc'
    generic=generic_path.read_text(encoding='utf-8');look=look_path.read_text(encoding='utf-8')
    actual_candidate=PROTOTYPE.strip() in generic and 'void *proposalStage;size_t proposalBytes;' in generic
    if actual_candidate!=bool(candidate):raise ValueError('Requested side does not match actual production source')
    helper=state.base.base.function(look,'static int ActorLookStateOnlyProposal(') if candidate else ''
    if candidate and helper.strip()!=proof.HELPER.strip():raise ValueError('Actual classifier differs from admitted E0025 helper')
    if setanim:
        command=state.base.build_command(d,timing=timing,asan=asan)
        inherited_source=ROOT/'tools/tests/actor_setanim_transaction_test.c'
        parent_manifest=d/'actor-setanim-source-manifest.json'
        before_exe='actor-setanim-transaction.exe'
    else:
        command=state.build_command(d,timing=timing,asan=asan)
        inherited_source=ROOT/'tools/tests/actor_look_state_test.c'
        parent_manifest=d/'actor-look-state-source-manifest.json'
        before_exe='actor-look-state.exe'
    inherited=json.loads(parent_manifest.read_text())
    # Actual helper/Apply bodies are needed even by non-Look E0015 callers of
    # the shared Core. Their semantics are not replaced with a constant leaf.
    binding=state.base.base.function(look,'static int ActorLookBinding(')
    apply=state.base.base.function(look,'static int ActorLookApply(')
    typedef=look[look.index('typedef struct {GscActorLookRequest q;'):look.index('static int ActorLookApply(')]
    functions=binding+'\n'+typedef+apply+('\n'+helper if helper else '')
    (d/'look_functions.inc').write_text(functions,encoding='utf-8')
    written=(d/'look_functions.inc').read_text()
    for name,original in (('ActorLookBinding',binding),('ActorLookApply',apply)):
        if state.base.base.function(written,'static int '+name+'(')!=original:raise ValueError('Actual Look extraction failed')
    if candidate and state.base.base.function(written,'static int ActorLookStateOnlyProposal(')!=helper:raise ValueError('Actual helper extraction failed')
    observations=[];relocations=[];scaffold_edit=None;fixture_proofs=[]
    marker='#define ActorGenericTransactionCore SAOriginalCore'
    if setanim:
        raw=inherited_source.read_text();body=raw
        changes=[('int main(int argc,char **argv){','int LCCaseMain(int argc,char **argv){')]
        if candidate:changes.append((marker,PROTOTYPE+marker))
        for old,new in changes:body=edit(body,old,new)
        body,relocations=relocate(body,inherited_source);observations=changes
    else:
        if candidate:
            scaffold=d/'look_setanim_fixture.inc';before=scaffold.read_text();after=edit(before,marker,PROTOTYPE+marker);scaffold.write_text(after,encoding='utf-8')
            scaffold_edit={'source':marker,'generated':PROTOTYPE+marker,'before_normalized_sha256':digest(before),'after_raw_sha256':sha(scaffold),'exact_reverse':True}
        raw=inherited_source.read_text();body=raw
        if not benchmark:
            observations=[
                ('if(lookCallback==lookInject){lookFired=1;','LPFence(actor,lookCallback);if(lookCallback==lookInject){lookFired=1;'),
                ('if(lookCallback==2){CHECK(','if(lookCallback==2&&!lpFallback){CHECK('),
                ('cod1GenericOperation.stage!=cod1GenericActors[actor].nodes','(LP_PROPOSED?cod1GenericOperation.stage==cod1GenericActors[actor].nodes:cod1GenericOperation.stage!=cod1GenericActors[actor].nodes)'),
                ('int main(int argc,char**argv){','int LPInheritedMain(int argc,char**argv){')]
        else:
            observations=[('cod1GenericOperation.stage!=cod1GenericActors[actor].nodes','(LC_CANDIDATE?cod1GenericOperation.stage==cod1GenericActors[actor].nodes:cod1GenericOperation.stage!=cod1GenericActors[actor].nodes)'),('int main(int argc,char**argv){','int LCCaseMain(int argc,char**argv){')]
        for old,new in observations:body=edit(body,old,new)
        body,relocations=relocate(body,inherited_source)
        if not benchmark:
            (d/'look_proposal_parent.inc').write_text(body,encoding='utf-8')
            fixture_proofs.append(fixture_proof(d/'look_proposal_parent.inc',inherited_source,observations,relocations))
            retire=state.base.base.function(generic,'static void ActorGenericRetire(')
            (d/'proposal_retire.inc').write_text(retire,encoding='utf-8')
            (d/'proposal_helper.inc').write_text('',encoding='utf-8')
            inherited_source=ROOT/'tools/tests/actor_look_proposal_test.c';raw=inherited_source.read_text();body=raw
            extra=[('int main(int argc,char**argv){','int LCCaseMain(int argc,char**argv){'),('LOOK_PROPOSAL_RESULT ','LOOK_CANDIDATE_CASE_RESULT '),('\\"production_changed\\":false','\\"overlay_applied\\":false')]
            for old,new in extra:body=edit(body,old,new)
            body,outer_relocations=relocate(body,inherited_source)
            proof_observations=extra;proof_relocations=outer_relocations
    (d/'look_candidate_body.inc').write_text(body,encoding='utf-8')
    fixture_proofs.append(fixture_proof(d/'look_candidate_body.inc',inherited_source,
                         proof_observations if mode=='proof' else observations,
                         proof_relocations if mode=='proof' else relocations))
    source=ROOT/'tools/tests/actor_look_candidate_test.c'
    old_primary=ROOT/'tools/tests/actor_setanim_transaction_test.c' if setanim else ROOT/'tools/tests/actor_look_state_test.c'
    command[command.index(str(old_primary))]=str(source)
    command[command.index('/sourceDependencies')+1]=str(d/'actor-look-candidate-includes.json')
    command[command.index('/Fe:'+str(d/before_exe))]='/Fe:'+str(d/'actor-look-candidate.exe')
    command.insert(command.index('/link'),'/DLP_PROPOSED='+str(int(candidate)))
    inputs=[source,Path(__file__),ROOT/'tools/tests/actor_look_state_test.c',ROOT/'tools/tests/actor_look_proposal_test.c',ROOT/'tools/tests/actor_setanim_transaction_test.c',Path(state.__file__),Path(proof.__file__),generic_path,look_path,ROOT/'src/game/bg_cod1_actor_look14.h']
    identity={'schema':1,'candidate':bool(candidate),'mode':mode,'timing':bool(timing),'asan':bool(asan),'configuration':'cpu-quiet' if timing else 'counted',
        'command':command,'compiler':inherited['compiler'],'source_head':git_output('rev-parse','HEAD'),'source_tree':git_output('rev-parse','HEAD:src'),
        'production_diff_sha256':hashlib.sha256(git_bytes('diff','--binary','HEAD','--','src')).hexdigest(),
        'source_mode':'actual-production','production_overlay_applied':False,
        'sources':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)}for p in inputs],
        'parent_manifest':parent_manifest.name,'parent_manifest_sha256':sha(parent_manifest),'parent_manifest_role':'intermediate fixture generation from actual source; final compiler fragments and command are below',
        'fragments':[{'path':p.name,'sha256':sha(p)}for p in sorted(d.glob('*.inc')) if p.name not in ('look_candidate_build.inc','look_build.inc','proposal_build.inc')],
        'actual_helper':helper,'helper_normalized_sha256':digest(helper),'actual_look_functions':{'binding':digest(binding),'apply':digest(apply)},
        'scaffold_prototype_observer':scaffold_edit,'parent_observer_edits':observations,'parent_include_relocations':relocations,
        'proof_body_observer_edits':proof_observations if mode=='proof' else [],'proof_body_include_relocations':proof_relocations if mode=='proof' else [],
        'fixture_proofs':fixture_proofs,
        'normalization':'UTF-8 universal-newline body proofs; raw source and fragment hashes retained',
        'scope':'same bounded E15/E24/E25 authority leaves; actual production classifier/Core/layout/private; no full outer LookInvoke, VM/Session, campaign or fulltick'}
    build_id=digest(json.dumps(identity,sort_keys=True));configuration=identity['configuration']
    (d/'look_candidate_build.inc').write_text(f'#define LC_BUILD_ID "{build_id}"\n#define LC_CANDIDATE {int(candidate)}\n#define LC_CONFIGURATION "{configuration}"\n#define LC_MODE "{mode}"\n#define LC_SETANIM {int(setanim)}\n')
    if not setanim:(d/'look_build.inc').write_text(f'#define LOOK_BUILD_ID "{build_id}"\n#define LOOK_CONFIGURATION "{configuration}"\n')
    if mode=='proof':(d/'proposal_build.inc').write_text(f'#define LP_BUILD_ID "{build_id}"\n')
    (d/'actor-look-candidate-manifest.json').write_text(json.dumps({**identity,'build_id':build_id},indent=2)+'\n')
    return command


def source_receipt(text,mode=None,candidate=None,timing=None,build_id=None):
    r=state.one(text,'LOOK_CANDIDATE_SOURCE ')
    if set(r)!={'schema','candidate','configuration','mode','build_id','source_mode','overlay_applied'} or type(r['schema'])is not int or r['schema']!=1 or type(r['candidate'])is not bool or r['configuration']not in ('counted','cpu-quiet')or r['mode']not in ('proof','benchmark','setanim')or type(r['build_id'])is not str or not re.fullmatch('[0-9a-f]{64}',r['build_id'])or r['source_mode']!='actual-production'or r['overlay_applied']is not False:raise ValueError('Wrong actual-source receipt')
    if mode is not None and r['mode']!=mode or candidate is not None and r['candidate']is not candidate or timing is not None and r['configuration']!=('cpu-quiet'if timing else 'counted')or build_id is not None and r['build_id']!=build_id:raise ValueError('Wrong compiled actual-source selection')
    return r


def verify_inputs(directory,check_current_sources=True):
    d=Path(directory).resolve();path=d/'actor-look-candidate-manifest.json';m=json.loads(path.read_text())
    if digest(json.dumps({k:v for k,v in m.items()if k!='build_id'},sort_keys=True))!=m['build_id']:raise ValueError('Candidate manifest identity mismatch')
    if check_current_sources:
        for r in m['sources']:
            if sha(ROOT/r['path'])!=r['sha256']:raise ValueError('Actual source changed: '+r['path'])
    for r in m['fragments']:
        if sha(d/r['path'])!=r['sha256']:raise ValueError('Final compiler fragment changed: '+r['path'])
    for row in m['fixture_proofs']:
        proof=fixture_proof(d/row['fragment'],ROOT/row['source'],row['observer_edits'],row['include_relocations'])
        if proof!=row:raise ValueError('Final fixture readback proof mismatch')
    expected=f'#define LC_BUILD_ID "{m["build_id"]}"\n#define LC_CANDIDATE {int(m["candidate"])}\n#define LC_CONFIGURATION "{m["configuration"]}"\n#define LC_MODE "{m["mode"]}"\n#define LC_SETANIM {int(m["mode"]=="setanim")}\n'
    if (d/'look_candidate_build.inc').read_text()!=expected:raise ValueError('Compiled source identity header changed')
    if m['mode']!='setanim'and(d/'look_build.inc').read_text()!=f'#define LOOK_BUILD_ID "{m["build_id"]}"\n#define LOOK_CONFIGURATION "{m["configuration"]}"\n':raise ValueError('Look identity header changed')
    if m['mode']=='proof'and(d/'proposal_build.inc').read_text()!=f'#define LP_BUILD_ID "{m["build_id"]}"\n':raise ValueError('Proof identity header changed')
    dep=d/'actor-look-candidate-includes.json';data=json.loads(dep.read_text(encoding='utf-8-sig'))
    if Path(data['Data']['Source']).resolve()!=ROOT/'tools/tests/actor_look_candidate_test.c':raise ValueError('Wrong actual compiler primary source')
    inputs=[Path(data['Data']['Source']),*[Path(p)for p in data['Data']['Includes']]]
    required={ROOT/'src/game/g_local.h',ROOT/'src/game/bg_cod1_actor_look14.h',*[d/p for p in ('look_candidate_build.inc','look_candidate_body.inc','look_functions.inc','setanim_layout.inc','setanim_ActorGenericTransactionCore.inc','setanim_ActorGenericPrivate.inc')]}
    if not required.issubset({p.resolve()for p in inputs}):raise ValueError('Missing actual candidate compiler inputs')
    return {'manifest':m,'manifest_sha256':sha(path),'dependency':data,'dependency_sha256':sha(dep),'compiler_inputs':[{'path':str(p),'sha256':sha(p)}for p in inputs]}


def validate_output(text):
    source=source_receipt(text,'proof');result=state.one(text,'LOOK_CANDIDATE_CASE_RESULT ')
    if result.get('overlay_applied')is not False:raise ValueError('An overlay is not production evidence')
    legacy={k:v for k,v in result.items() if k!='overlay_applied'};legacy['production_changed']=False
    line=next(l for l in text.splitlines()if l.startswith('LOOK_CANDIDATE_CASE_RESULT '))
    normalized=text.replace(line,'LOOK_PROPOSAL_RESULT '+json.dumps(legacy))
    checked=proof.validate_output(normalized)
    if (result['proposed'],result['configuration'],result['build_id'])!=(source['candidate'],source['configuration'],source['build_id']):raise ValueError('Proof/source identity mismatch')
    return {'source':source,'inherited':checked['inherited'],'result':result,'cases':checked['cases']}


def validate_benchmark_output(text,n,actors,timing,build_id,candidate):
    source=source_receipt(text,'benchmark',candidate,timing,build_id);layout=state.common(text)
    if type(n)is not int or not 1<=n<=1000000 or type(actors)is not int or actors not in (1,32)or n<actors or type(timing)is not bool or type(candidate)is not bool:raise ValueError('Wrong benchmark parameters')
    r=state.one(text,'LOOK_STATE_BENCHMARK ');c=state.one(text,'LOOK_STATE_COUNTERS ');reconcile=state.one(text,'LOOK_STATE_RECONCILE ')
    checksum=0
    for owner in range(actors):
        turns=n//actors+(owner<n%actors);checksum+=((turns+1)//2*0x41f00000+turns//2*0x42700000)*(owner+1)
    expected={'schema':1,'configuration':'cpu-quiet'if timing else 'counted','build_id':build_id,'queries':n,'actors':actors,'accepted':n,'checksum':checksum%(1<<64),'native':True,'ready':0,'ordinals':2078,'semantic_names':2078}
    if set(r)!=set(expected)or r!=expected or type(r['native'])is not bool or any(type(r[k])is not int for k in set(r)-{'configuration','build_id','native'}):raise ValueError('Wrong actual Look workload')
    unit={'allocations':3,'allocated_bytes':17088,'frees':3,'copy_calls':23 if candidate else 25,'copy_bytes':17808 if candidate else 142584,'clones':0 if candidate else 1,'clone_bytes':0 if candidate else 124840,'pool_hits':0 if candidate else 1,'pool_misses':0,'imports':0,'import_rows':0,'dense_validation_calls':1,'dense_validation_rows':2078,'callbacks':2,'transactions':1,'accepted':1,'journal_stages':0,'ordinary_commits':0,'specialized_commits':0}
    if set(c)!=set(unit)or any(type(v)is not int or v<0 for v in c.values())or any(c[k]!=(0 if timing else v*n)for k,v in unit.items()):raise ValueError('Wrong actual Look path/counters')
    if set(reconcile)!={'actors','imports','rows','revision_current'}or reconcile['revision_current']is not True or any(type(reconcile[k])is not int for k in ('actors','imports','rows'))or(reconcile['actors'],reconcile['imports'],reconcile['rows'])!=(actors,0 if timing else actors,0 if timing else 2078*actors):raise ValueError('Wrong follow-up reconciliation')
    return {'source':source,'result':r,'counters':c,'reconcile':reconcile,'layout':layout}


def validate_setanim_output(text):
    source=source_receipt(text,'setanim')
    for marker in ('PASS actor setanim transaction cases=193','SETANIM_PROFILE_TESTS PASS cases=5 original_cases=193','SETANIM_DETAIL_TESTS PASS cases=3'):
        if text.splitlines().count(marker)!=1:raise ValueError('Missing/duplicate SETANIM finite proof: '+marker)
    layout=state.one(text,'SETANIM_LAYOUT ')
    expected={'actor':13376,'entity':3128,'generic_header':184,'request':992,'clone_block':266008,'actor_capacity':32,'ordinals':2078}
    if layout!=expected or any(type(v)is not int for v in layout.values()):raise ValueError('Wrong actual SETANIM layout')
    return {'source':source,'cases':193,'profile_cases':5,'detail_cases':3,'layout':layout}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--main',type=Path);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--build-only',action='store_true');p.add_argument('--candidate',action='store_true');p.add_argument('--timing',action='store_true');p.add_argument('--asan',action='store_true');p.add_argument('--benchmark',action='store_true');p.add_argument('--setanim',action='store_true');a=p.parse_args()
    if os.name!='nt'or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl'):p.error('Use MSVC x86 environment')
    if not a.build_only and not a.main:p.error('--main required for functional run')
    d=a.build_dir.resolve()
    if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or a.main and d.is_relative_to(a.main.resolve().parent):p.error('Protected output')
    if d.exists()and(not d.is_dir()or any(d.iterdir())):p.error('Build directory must be new or empty')
    d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'resource_inputs':[]}
    try:
        api=windows_api();command=build_command(d,a.candidate,a.timing,a.asan,a.benchmark,a.setanim);step=measure(command,d,'compile',api);report['steps'].append(step)
        if step['exit_code']:raise RuntimeError('Actual-source build failed; retained logs')
        exe=d/'actor-look-candidate.exe';require_x86(exe);report['binary_sha256']=sha(exe)
        report['inputs']=verify_inputs(d)
        if not a.build_only:
            with prepare_setanim_assets(a.main,d,report)as cwd:
                args=[str(exe),*(['benchmark','128','1']if a.benchmark else [])];step=measure(args,d,'functional',api,cwd=cwd);report['steps'].append(step)
                if step['exit_code']or Path(step['stderr']).read_bytes():raise RuntimeError('Actual-source functional failure')
                text=Path(step['stdout']).read_text();m=json.loads((d/'actor-look-candidate-manifest.json').read_text())
                source_receipt(text,m['mode'],m['candidate'],m['timing'],m['build_id'])
                report['functional']=validate_benchmark_output(text,128,1,a.timing,m['build_id'],a.candidate)if a.benchmark else validate_setanim_output(text)if a.setanim else validate_output(text)
        report['status']='passed'
    except BaseException as e:report.update(status='failed',error=type(e).__name__+': '+str(e));raise
    finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS '+str(d/'report.json'))


if __name__=='__main__':main()
