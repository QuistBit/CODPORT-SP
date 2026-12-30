"""Differential private Look64 proposal proof; production sources stay unchanged.

Builds exact E0024 dense component and a reversible experimental Core overlay.
Only owner-thread guarded API behavior is compared; raw private writes are an
explicit counterexample, not an equivalence or production acceptance claim.
"""
import argparse
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import shutil

import run_actor_look_state_test as parent
from native_game_setanim_assets import prepare_setanim_assets
from run_native_game_runtime import measure, windows_api, require_x86, git_output

ROOT, HOST = parent.ROOT, parent.HOST
HELPER = '''static int ActorLookStateOnlyProposal(int(*mutate)(C1GARecord*,void*),void*user){
 const C1ALMutation*m=user;return mutate==ActorLookApply&&m&&!m->frame&&m->q.method==GSC_ACTOR_LOOK_YAW_LIMITS;
}
'''
PROTOTYPE = 'static int ActorLookStateOnlyProposal(int(*)(C1GARecord*,void*),void*);\n'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def core_edits():
    clone = ' if(old->used){if(!ActorGenericClone(&stage,old))'
    admit = ''' if(cod1NativeAnimEnabled&&old->used&&old->tick==now&&!gun&&!old->detachedMG&&ActorLookStateOnlyProposal(mutate,user)){if(!old->nodes||!old->notify||!old->names||old->notify->nameCount>C1GA_COUNT){if(error&&cap)snprintf(error,cap,"generic core line=%d",__LINE__);goto done;}stage=*old;lookState=1;}else if(old->used){if(!ActorGenericClone(&stage,old))'''
    commit = ' stage.revision++;ActorGenericFreeOwned(old);*old=stage;stage.nodes=NULL;stage.notify=NULL;stage.names=NULL;ok=1;'
    return [
        ('void *copy=NULL;uint64_t revision=0,epoch;int ok=0;', 'void *copy=NULL;uint64_t revision=0,epoch;int ok=0,lookState=0;'),
        (clone, admit),
        ('cod1GenericOperation.nameBytes=C1GA_COUNT*sizeof(*stage.names);', 'cod1GenericOperation.nameBytes=C1GA_COUNT*sizeof(*stage.names);if(lookState){cod1GenericOperation.proposalStage=&stage;cod1GenericOperation.proposalBytes=sizeof(stage);}'),
        (commit, ' if(lookState){memcpy(old->lookCells,stage.lookCells,64);++old->revision;ok=1;}else{'+commit.strip()+'}'),
        ('C1XAnimDiscard(&command.tx);ActorGenericFreeOwned(&stage);', 'C1XAnimDiscard(&command.tx);if(lookState){stage.nodes=NULL;stage.notify=NULL;stage.names=NULL;}ActorGenericFreeOwned(&stage);'),
        ('cod1GenericOperation.nameBytes=0;cod1GenericOperation.busy=0;return ok;', 'cod1GenericOperation.nameBytes=0;cod1GenericOperation.proposalStage=NULL;cod1GenericOperation.proposalBytes=0;cod1GenericOperation.busy=0;return ok;'),
    ]


def replace_exact(text, edits):
    before = text
    for old, new in edits:
        if text.count(old) != 1:
            raise ValueError('Overlay anchor is not unique: '+old)
        text = text.replace(old, new)
    reverse = text
    for old, new in reversed(edits):
        if reverse.count(new) != 1:
            raise ValueError('Reverse anchor is not unique')
        reverse = reverse.replace(new, old)
    if reverse != before:
        raise ValueError('Overlay reverse mismatch')
    return text


LAYOUT_EDIT = ('struct C1ActorXAnimCommand *command,*commandGuard;}', 'struct C1ActorXAnimCommand *command,*commandGuard;void *proposalStage;size_t proposalBytes;}')
PRIVATE_EDIT = ('unsigned i;if(ActorXAnimCommandPrivate', 'unsigned i;if(ActorOverlap(p,n,cod1GenericOperation.proposalStage,cod1GenericOperation.proposalBytes)||ActorXAnimCommandPrivate')


def build_command(directory, proposed=False, timing=False, asan=False):
    d = Path(directory).resolve()
    command = parent.build_command(d, timing=timing, asan=asan)
    old_source = ROOT/'tools/tests/actor_look_state_test.c'
    source = ROOT/'tools/tests/actor_look_proposal_test.c'
    parent_manifest = d/'actor-look-state-source-manifest.json'
    inherited = json.loads(parent_manifest.read_text())
    generic_source = (HOST/'g_cod1_actor_generic_host.inc').read_text(encoding='utf-8')
    retire = parent.base.base.function(generic_source, 'static void ActorGenericRetire(')
    (d/'proposal_retire.inc').write_text(retire, encoding='utf-8')
    if (d/'proposal_retire.inc').read_text(encoding='utf-8') != retire:
        raise ValueError('Retire exact extraction failed')
    edits = {}
    if proposed:
        for name, changes in (('setanim_layout.inc', [LAYOUT_EDIT]),
                              ('setanim_ActorGenericPrivate.inc', [PRIVATE_EDIT]),
                              ('setanim_ActorGenericTransactionCore.inc', core_edits())):
            path = d/name
            before_raw_sha = sha(path)
            original = path.read_text(encoding='utf-8')
            updated = replace_exact(original, changes)
            path.write_text(updated, encoding='utf-8')
            edits[name] = {'changes':changes, 'before_normalized_sha256':hashlib.sha256(original.encode()).hexdigest(),
                          'before_raw_sha256':before_raw_sha,'after_raw_sha256':sha(path), 'exact_reverse':True,
                          'line_count_preserved':updated.count('\n')==original.count('\n')}
    scaffold = d/'look_setanim_fixture.inc'
    text = scaffold.read_text(encoding='utf-8')
    marker = '#define ActorGenericTransactionCore SAOriginalCore'
    if proposed:
        scaffold.write_text(replace_exact(text, [(marker, PROTOTYPE+marker)]), encoding='utf-8')
        edits[scaffold.name] = {'changes':[(marker, PROTOTYPE+marker)], 'before_normalized_sha256':hashlib.sha256(text.encode()).hexdigest(), 'after_raw_sha256':sha(scaffold), 'exact_reverse':True}
    # E0024 assertions are adapted only to the explicitly different ownership
    # shape. The actual current callback body and every fault stay present.
    text = old_source.read_text(encoding='utf-8')
    observed = [
        ('if(lookCallback==lookInject){lookFired=1;', 'LPFence(actor,lookCallback);if(lookCallback==lookInject){lookFired=1;'),
        ('if(lookCallback==2){CHECK(', 'if(lookCallback==2&&!lpFallback){CHECK('),
        ('cod1GenericOperation.stage!=cod1GenericActors[actor].nodes', '(LP_PROPOSED?cod1GenericOperation.stage==cod1GenericActors[actor].nodes:cod1GenericOperation.stage!=cod1GenericActors[actor].nodes)'),
        ('int main(int argc,char**argv){', 'int LPInheritedMain(int argc,char**argv){'),
    ]
    text = replace_exact(text, observed)
    relocations = []
    for relative in re.findall(r'^#include "([^"]+)"', text, re.MULTILINE):
        path = old_source.parent/relative
        if path.is_file():
            old = '#include "'+relative+'"'
            new = '#include "'+str(path.resolve()).replace('\\','/')+'"'
            text = text.replace(old, new)
            relocations.append((old,new))
    (d/'look_proposal_parent.inc').write_text(text, encoding='utf-8')
    reverse = text
    for old,new in reversed(relocations):
        reverse = reverse.replace(new,old)
    for old,new in reversed(observed):
        reverse = reverse.replace(new,old)
    if reverse != old_source.read_text(encoding='utf-8'):
        raise ValueError('Final E0024 parent reverse mismatch')
    command[command.index(str(old_source))] = str(source)
    command[command.index('/sourceDependencies')+1] = str(d/'actor-look-proposal-includes.json')
    command[command.index('/Fe:'+str(d/'actor-look-state.exe'))] = '/Fe:'+str(d/'actor-look-proposal.exe')
    command.insert(command.index('/link'), '/DLP_PROPOSED='+str(int(proposed)))
    (d/'proposal_helper.inc').write_text(HELPER if proposed else '')
    identity = {'schema':1, 'proposed':bool(proposed), 'timing':bool(timing), 'asan':bool(asan),
        'configuration':'cpu-quiet' if timing else 'counted', 'command':command,
        'compiler':inherited['compiler'], 'source_head':git_output('rev-parse','HEAD'),
        'source_tree':git_output('rev-parse','HEAD:src'), 'production_changed':False,
        'sources':[{'path':str(p.relative_to(ROOT)), 'sha256':sha(p)} for p in (source,Path(__file__),old_source,Path(parent.__file__),HOST/'g_cod1_actor_generic_host.inc',HOST/'g_cod1_actor_look_host.inc')],
        'parent_manifest_sha256':sha(parent_manifest), 'parent_manifest_role':'intermediate E0024 before experimental overlay; final fragments below are compiler inputs',
        'fragments':[{'path':p.name,'sha256':sha(p)} for p in sorted(d.glob('*.inc')) if p.name!='proposal_build.inc'],
        'overlay':edits,'helper':HELPER,'parent_observer_edits':observed,'parent_include_relocations':relocations,
        'parent_exact_reverse':True,'normalization':'UTF-8 universal-newline source; raw source hashes retained',
        'scope':'guarded owner-thread API component; explicit raw private-writer divergence; no production/performance/full-tick acceptance'}
    # Self-ID header is excluded from its own identity and verified separately.
    identity['helper_sha256'] = sha(d/'proposal_helper.inc')
    build_id = hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
    (d/'proposal_build.inc').write_text('#define LP_BUILD_ID "'+build_id+'"\n')
    (d/'actor-look-proposal-manifest.json').write_text(json.dumps({**identity,'build_id':build_id},indent=2)+'\n')
    return command


def validate_output(text):
    inherited = parent.validate_output(text)
    result = parent.one(text,'LOOK_PROPOSAL_RESULT ')
    cases = [json.loads(line[len('LOOK_PROPOSAL_CASE '):]) for line in text.splitlines() if line.startswith('LOOK_PROPOSAL_CASE ')]
    expected_names = ['ready0','ready1','limits180_blend600','negative_blend','nan_blend','tiny_blend','revision_max_minus1','revision_max','callback2_retire','callback2_reset_ranges','callback2_reentry','callback2_revision','callback1_revision','wrong_runtime','wrong_catalog','wrong_lease','bad_name_count','missing_nodes','missing_notify','missing_names','invalid_tree','frame_guard','resource_guard','fallback_native_off','fallback_stop','fallback_frame','fallback_advance','all32','callback2_slot_reuse','callback1_slot_reuse','zero_limits','raw_private_writer_counterexample']
    if set(result)!={'schema','proposed','configuration','build_id','cases','production_changed','performance_claim'} or type(result['schema']) is not int or result['schema']!=1 or type(result['proposed']) is not bool or type(result['cases']) is not int or result['cases']!=len(expected_names) or result['production_changed'] is not False or result['performance_claim'] is not False or result['configuration'] not in ('counted','cpu-quiet') or type(result['build_id']) is not str or not re.fullmatch('[0-9a-f]{64}',result['build_id']):
        raise ValueError('Invalid proposal result')
    if len(cases)!=len(expected_names) or text.splitlines().count('LOOK_PROPOSAL_CLEANUP PASS')!=1:
        raise ValueError('Incomplete proposal proof')
    for i,(case,name) in enumerate(zip(cases,expected_names)):
        if set(case)!={'case','name','accepted','callbacks','digest','pointer_stable','clones','prepublication_checks','privacy_probes'} or case['case']!=i or case['name']!=name or type(case['accepted']) is not bool or type(case['pointer_stable']) is not bool or any(type(case[k]) is not int or case[k]<0 for k in ('case','callbacks','clones','prepublication_checks','privacy_probes')) or type(case['digest']) is not str or not re.fullmatch('[0-9a-f]{16}',case['digest']):
            raise ValueError('Invalid finite proposal case')
        accepted = name in ('ready0','ready1','limits180_blend600','revision_max_minus1','callback2_reentry','callback1_revision','fallback_native_off','fallback_stop','fallback_frame','fallback_advance','all32','zero_limits') or name=='raw_private_writer_counterexample' and result['proposed']
        callbacks = 0 if name=='resource_guard' else 1 if name in ('negative_blend','nan_blend','tiny_blend','revision_max','wrong_runtime','wrong_catalog','wrong_lease','bad_name_count','missing_nodes','missing_notify','missing_names','invalid_tree','frame_guard','callback1_slot_reuse') else 2
        prechecks = int(name in ('ready0','ready1','limits180_blend600','revision_max_minus1','callback2_retire','callback2_reset_ranges','callback2_reentry','callback2_slot_reuse','zero_limits','raw_private_writer_counterexample'))
        probes = prechecks*(4 if result['proposed'] else 3)*(2 if name in ('callback2_retire','callback2_reset_ranges') else 1)
        stable = name not in ('callback2_retire','callback2_reset_ranges') and (name=='raw_private_writer_counterexample' or not accepted or result['proposed'] and not name.startswith('fallback_'))
        clones = 0 if result['configuration']=='cpu-quiet' or name in ('wrong_runtime','wrong_catalog','wrong_lease','resource_guard','callback1_slot_reuse') or result['proposed'] and not name.startswith('fallback_') else 32 if name=='all32' else 1
        if (case['accepted'],case['callbacks'],case['prepublication_checks'],case['privacy_probes'],case['pointer_stable'],case['clones'])!=(accepted,callbacks,prechecks,probes,stable,clones):
            raise ValueError('Wrong case path/state/privacy: '+name)
    return {'inherited':inherited,'result':result,'cases':cases}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--main',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True)
    p.add_argument('--proposed',action='store_true');p.add_argument('--timing',action='store_true');p.add_argument('--asan',action='store_true')
    a=p.parse_args()
    if os.name!='nt' or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not shutil.which('cl'):p.error('Use MSVC x86 environment')
    d=a.build_dir.resolve()
    if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src') or d.is_relative_to(ROOT/'.git') or d.is_relative_to(a.main.resolve().parent):p.error('Protected output path')
    if d.exists() and (not d.is_dir() or any(d.iterdir())):p.error('Build directory must be new or empty')
    d.mkdir(parents=True,exist_ok=True)
    report={'status':'running','steps':[],'resource_inputs':[]}
    try:
        api=windows_api();step=measure(build_command(d,a.proposed,a.timing,a.asan),d,'compile',api);report['steps'].append(step)
        if step['exit_code']:raise RuntimeError('Proposal build failed; retained logs')
        exe=d/'actor-look-proposal.exe';require_x86(exe);report['binary_sha256']=sha(exe)
        dependency=d/'actor-look-proposal-includes.json';data=json.loads(dependency.read_text(encoding='utf-8-sig'))
        if Path(data['Data']['Source']).resolve()!=ROOT/'tools/tests/actor_look_proposal_test.c':raise RuntimeError('Wrong actual compiler source')
        includes={Path(path).resolve() for path in data['Data']['Includes']}
        if not {ROOT/'src/game/g_local.h',ROOT/'src/game/bg_cod1_actor_look14.h',d/'setanim_ActorGenericTransactionCore.inc',d/'proposal_retire.inc',d/'look_proposal_parent.inc'}.issubset(includes):raise RuntimeError('Missing actual proposal compiler inputs')
        report['dependency']={'path':str(dependency),'sha256':sha(dependency),'data':data}
        with prepare_setanim_assets(a.main,d,report) as cwd:
            step=measure([str(exe)],d,'functional',api,cwd=cwd);report['steps'].append(step)
            if step['exit_code'] or Path(step['stderr']).read_bytes():raise RuntimeError('Proposal functional failure; retained logs')
            report['functional']=validate_output(Path(step['stdout']).read_text())
            manifest=json.loads((d/'actor-look-proposal-manifest.json').read_text())
            actual=report['functional']['result']
            if (actual['build_id'],actual['proposed'],actual['configuration'])!=(manifest['build_id'],a.proposed,manifest['configuration']):raise RuntimeError('Wrong compiled proposal identity')
        report['status']='passed'
    except BaseException as e:
        report.update(status='failed',error=type(e).__name__+': '+str(e));raise
    finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS '+str(d/'report.json'))


if __name__=='__main__':main()
