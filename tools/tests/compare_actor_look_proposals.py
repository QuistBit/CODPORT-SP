"""Reproduce the bounded Look64 feasibility proof, not a speed experiment."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import run_actor_look_proposal_test as suite
from native_game_setanim_assets import prepare_setanim_assets
from native_game_resource_suites import validate_main
from run_native_game_runtime import measure, windows_api, require_x86, git_output


def canonical_identity(manifest):
    value={k:v for k,v in manifest.items() if k!='build_id'}
    return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()


def verify_inputs(directory, command):
    manifest_path=directory/'actor-look-proposal-manifest.json'
    m=json.loads(manifest_path.read_text())
    if m['command']!=command or canonical_identity(m)!=m['build_id']:
        raise ValueError('Actual command/build identity mismatch')
    for row in m['sources']:
        if suite.sha(suite.ROOT/row['path'])!=row['sha256']:raise ValueError('Source changed')
    for row in m['fragments']:
        if suite.sha(directory/row['path'])!=row['sha256']:raise ValueError('Compiler fragment changed')
    if suite.sha(directory/'proposal_helper.inc')!=m['helper_sha256']:raise ValueError('Helper changed')
    if (directory/'proposal_build.inc').read_text()!='#define LP_BUILD_ID "'+m['build_id']+'"\n':raise ValueError('Compiled identity header mismatch')
    inherited=json.loads((directory/'actor-look-state-source-manifest.json').read_text())
    if suite.sha(directory/'actor-look-state-source-manifest.json')!=m['parent_manifest_sha256']:raise ValueError('Intermediate parent manifest changed')
    old_fragments={r['path']:r['sha256'] for r in inherited['fragments']}
    for name,row in m['overlay'].items():
        text=(directory/name).read_text()
        for old,new in reversed(row['changes']):
            if text.count(new)!=1:raise ValueError('Nonunique reverse patch')
            text=text.replace(new,old)
        if hashlib.sha256(text.encode()).hexdigest()!=row['before_normalized_sha256']:raise ValueError('Overlay is not reversible')
        if row.get('before_raw_sha256') and row['before_raw_sha256']!=old_fragments[name]:raise ValueError('Overlay source does not link to E0024')
    text=(directory/'look_proposal_parent.inc').read_text()
    for old,new in reversed(m['parent_include_relocations']):text=text.replace(new,old)
    for old,new in reversed(m['parent_observer_edits']):text=text.replace(new,old)
    if text!=(suite.ROOT/'tools/tests/actor_look_state_test.c').read_text():raise ValueError('Compiled parent reverse failed')
    dependency=directory/'actor-look-proposal-includes.json'
    d=json.loads(dependency.read_text(encoding='utf-8-sig'))
    if Path(d['Data']['Source']).resolve()!=suite.ROOT/'tools/tests/actor_look_proposal_test.c':raise ValueError('Wrong compiler source')
    paths=[Path(d['Data']['Source']),*[Path(p) for p in d['Data']['Includes']]]
    required={directory/p for p in ('proposal_build.inc','proposal_helper.inc','proposal_retire.inc','look_proposal_parent.inc','setanim_ActorGenericTransactionCore.inc')}
    if not required.issubset({p.resolve() for p in paths}):raise ValueError('Missing actual includes')
    return {'manifest':m,'manifest_sha256':suite.sha(manifest_path),'parent_manifest':inherited,
            'parent_setanim_manifest':json.loads((directory/'actor-setanim-source-manifest.json').read_text()),
            'compiler_dependency':d,'dependency_sha256':suite.sha(dependency),
            'compiler_inputs':[{'path':str(p),'sha256':suite.sha(p)} for p in paths]}


def common_cases(result):
    return [{k:r[k] for k in ('case','name','accepted','callbacks','digest')}
            for r in result['cases'] if r['name']!='raw_private_writer_counterexample']


def negative_checks(text):
    rows=[]
    def reject(name, transform):
        try:suite.validate_output(transform(text))
        except (ValueError,TypeError,KeyError):rows.append(name);return
        raise ValueError('Protocol accepted '+name)
    for prefix in ('LOOK_PROPOSAL_RESULT ','LOOK_PROPOSAL_CASE ','LOOK_STATE_RESULT ','LOOK_STATE_FP '):
        reject('missing:'+prefix,lambda s,p=prefix:'\n'.join(l for l in s.splitlines() if not l.startswith(p)))
    reject('cleanup-missing',lambda s:s.replace('LOOK_PROPOSAL_CLEANUP PASS',''))
    reject('duplicate-result',lambda s:s+'\n'+next(l for l in s.splitlines() if l.startswith('LOOK_PROPOSAL_RESULT ')))
    for key,value in (('schema',True),('production_changed',True),('performance_claim',True),('cases',31),('build_id','wrong')):
        def mutate(s,k=key,v=value):
            lines=s.splitlines();i=next(i for i,l in enumerate(lines) if l.startswith('LOOK_PROPOSAL_RESULT '));r=json.loads(lines[i].split(' ',1)[1]);r[k]=v;lines[i]='LOOK_PROPOSAL_RESULT '+json.dumps(r);return '\n'.join(lines)
        reject('result:'+key,mutate)
    for index in range(32):
        for key in ('accepted','callbacks','pointer_stable','clones','prepublication_checks','privacy_probes'):
            def mutate(s,n=index,k=key):
                lines=s.splitlines();indices=[i for i,l in enumerate(lines) if l.startswith('LOOK_PROPOSAL_CASE ')];i=indices[n];r=json.loads(lines[i].split(' ',1)[1]);r[k]=not r[k] if type(r[k]) is bool else r[k]+1;lines[i]='LOOK_PROPOSAL_CASE '+json.dumps(r);return '\n'.join(lines)
            reject('case:'+str(index)+':'+key,mutate)
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--main',type=Path,required=True);p.add_argument('--build-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--canonical-rounds',type=int,default=4)
    a=p.parse_args();a.main=validate_main(a.main);root=a.build_root.resolve();out=a.output.resolve()
    if not 1<=a.canonical_rounds<=10:p.error('canonical rounds1..10')
    if root==suite.ROOT or root in suite.ROOT.parents or root.is_relative_to(suite.ROOT/'src') or root.is_relative_to(suite.ROOT/'.git') or root.is_relative_to(a.main.parent):p.error('Protected build root')
    if out.exists() or out.is_relative_to(suite.ROOT/'src') or out.is_relative_to(suite.ROOT/'.git') or out.is_relative_to(a.main.parent):p.error('Protected or existing report')
    if root.exists() and any(root.iterdir()):p.error('Build root must be new or empty')
    root.mkdir(parents=True,exist_ok=True);out.parent.mkdir(parents=True,exist_ok=True)
    report={'status':'running','source_parent':git_output('rev-parse','HEAD'),'production_src_tree':git_output('rev-parse','HEAD:src'),
            'driver_sha256':suite.sha(Path(__file__)),'production_changed':False,'performance_claim':False,'steps':[],'builds':[],'results':[],'resource_inputs':[],
            'scope':'guarded owner-thread API finite proof; E15 authority/Face leaves fixtures; no outer LookInvoke, VM/Session, campaign or fulltick',
            'comparison':'31 permitted-API cases semantic return/order/digest match; pointer/clone/privacy architecture facts independently pinned; raw-private-write case deliberately diverges'}
    try:
        api=windows_api()
        for config,timing,asan,rounds in (('canonical',False,False,a.canonical_rounds),('cpu-quiet',True,False,1),('asan',False,True,1)):
            for proposed in (False,True):
                side='proposed' if proposed else 'control';d=root/config/side;d.mkdir(parents=True)
                command=suite.build_command(d,proposed,timing,asan);step=measure(command,d,'compile',api);step.update(phase='compile',config=config,side=side);report['steps'].append(step)
                if step['exit_code']:raise RuntimeError('Compilation failed: '+str(d))
                exe=d/'actor-look-proposal.exe';require_x86(exe);inputs=verify_inputs(d,command)
                report['builds'].append({'config':config,'side':side,'binary':str(exe),'binary_sha256':suite.sha(exe),'inputs':inputs})
                with prepare_setanim_assets(a.main,d,report) as cwd:
                    for repeat in range(rounds):
                        step=measure([str(exe)],d,'functional-'+str(repeat+1),api,cwd=cwd);step.update(phase='functional',config=config,side=side,round=repeat+1);report['steps'].append(step)
                        if step['exit_code'] or Path(step['stderr']).read_bytes():raise RuntimeError('Actual child failed: '+str(d))
                        text=Path(step['stdout']).read_text();r=suite.validate_output(text);m=inputs['manifest']
                        if (r['result']['build_id'],r['result']['proposed'],r['result']['configuration'])!=(m['build_id'],proposed,m['configuration']):raise ValueError('Compiled identity mismatch')
                        report['results'].append({'config':config,'side':side,'round':repeat+1,'validation':r})
                        if config=='canonical' and repeat==0:
                            report.setdefault('negative_protocol',[]).append({'side':side,'checks':negative_checks(text)})
                    for args in (['unexpected'],['benchmark','128','1']):
                        step=measure([str(exe),*args],d,'cli-'+str(len(args)),api,cwd=cwd);step.update(phase='negative-cli',config=config,side=side);report['steps'].append(step)
                        if step['exit_code']!=2 or Path(step['stdout']).read_bytes() or Path(step['stderr']).read_bytes():raise ValueError('CLI did not refuse malformed invocation')
                if suite.sha(exe)!=report['builds'][-1]['binary_sha256'] or verify_inputs(d,command)!=inputs:raise ValueError('Inputs changed during verification')
        reference=common_cases(report['results'][0]['validation'])
        for row in report['results']:
            if common_cases(row['validation'])!=reference:raise ValueError('Permitted API differential mismatch')
        for context in report['resource_inputs']:
            if not context['temporary_assets_removed'] or Path(context['working_directory']).exists():raise ValueError('Private resources not removed')
        report.update(status='passed',decision='ACCEPTED_BOUNDED_PROPOSAL_PROOF',permitted_cases=31,explicit_counterexamples=1,functional_children=len(report['results']))
    except BaseException as e:
        report.update(status='failed',error=type(e).__name__+': '+str(e));print(report['error'],file=sys.stderr)
    finally:out.write_text(json.dumps(report,indent=2)+'\n')
    print(report['status'].upper()+' '+str(out));return 0 if report['status']=='passed' else 1


if __name__=='__main__':sys.exit(main())
