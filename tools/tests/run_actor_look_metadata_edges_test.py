"""Supplemental MAX revision and Current refusal proof over frozen metadata code."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys

import run_actor_look_metadata_test as base
from run_native_game_runtime import measure,windows_api,require_x86,git_output
ROOT=base.ROOT


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def digest(text):return hashlib.sha256(text.encode()).hexdigest()


def build_command(directory,experimental=False,timing=False,asan=False):
    d=Path(directory).resolve();command=base.build_command(d,experimental,timing,asan)
    source=ROOT/'tools/tests/actor_look_metadata_test.c';original=source.read_text();old='int main(int argc,char**argv){';new='int LMEInheritedMain(int argc,char**argv){'
    emitted=base.base.edit(original,old,new);(d/'metadata_edges_base.inc').write_text(emitted,encoding='utf-8')
    reverse=(d/'metadata_edges_base.inc').read_text().replace(new,old)
    if reverse!=original:raise ValueError('Frozen metadata source reverse mismatch')
    primary=ROOT/'tools/tests/actor_look_metadata_edges_test.c';command[command.index(str(source))]=str(primary)
    command[command.index('/sourceDependencies')+1]=str(d/'actor-look-metadata-edges-includes.json')
    command[command.index('/Fe:'+str(d/'actor-look-metadata.exe'))]='/Fe:'+str(d/'actor-look-metadata-edges.exe')
    parent=d/'actor-look-metadata-manifest.json';parent_manifest=json.loads(parent.read_text())
    identity={'schema':1,'experimental':bool(experimental),'timing':bool(timing),'asan':bool(asan),'configuration':'cpu-quiet'if timing else 'counted','command':command,'compiler':parent_manifest['compiler'],
       'source_head':git_output('rev-parse','HEAD'),'source_tree':git_output('rev-parse','HEAD:src'),'production_changed':False,'performance_claim':False,'role':'supplemental-frozen-wrapper-edges',
       'sources':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)}for p in (primary,Path(__file__),source,Path(base.__file__))],
       'parent_manifest_sha256':sha(parent),'parent_manifest_role':'intermediate E0027 generation; frozen functions reused unchanged except explicit fixture main rename',
       'fragments':[{'path':p.name,'sha256':sha(p)}for p in sorted(d.glob('*.inc'))if p.name!='metadata_edges_build.inc'],
       'fixture_reverse':{'source':old,'generated':new,'original_normalized_sha256':digest(original),'reversed_normalized_sha256':digest(reverse),'exact_reverse':True},
       'scope':'four edge cases only; genuine LMOnce/certificate/Core/helper/Acquire/NotifyDrain reused; no production edit or performance experiment'}
    build_id=digest(json.dumps(identity,sort_keys=True));(d/'metadata_edges_build.inc').write_text(f'#define LME_BUILD_ID "{build_id}"\n')
    (d/'actor-look-metadata-edges-manifest.json').write_text(json.dumps({**identity,'build_id':build_id},indent=2)+'\n')
    return command


def verify_inputs(directory):
    d=Path(directory).resolve();path=d/'actor-look-metadata-edges-manifest.json';m=json.loads(path.read_text())
    if digest(json.dumps({k:v for k,v in m.items()if k!='build_id'},sort_keys=True))!=m['build_id']:raise ValueError('Edges build identity mismatch')
    for r in m['sources']:
        if sha(ROOT/r['path'])!=r['sha256']:raise ValueError('Frozen source changed')
    for r in m['fragments']:
        if sha(d/r['path'])!=r['sha256']:raise ValueError('Edges compiler input changed')
    if(d/'metadata_edges_build.inc').read_text()!=f'#define LME_BUILD_ID "{m["build_id"]}"\n':raise ValueError('Edges compiled identity changed')
    p=m['fixture_reverse'];reverse=(d/'metadata_edges_base.inc').read_text().replace(p['generated'],p['source'])
    if reverse!=(ROOT/'tools/tests/actor_look_metadata_test.c').read_text()or digest(reverse)!=p['original_normalized_sha256']:raise ValueError('Frozen metadata composition failed')
    if sha(d/'actor-look-metadata-manifest.json')!=m['parent_manifest_sha256']:raise ValueError('Intermediate metadata manifest changed')
    data=json.loads((d/'actor-look-metadata-edges-includes.json').read_text(encoding='utf-8-sig'))
    if Path(data['Data']['Source']).resolve()!=ROOT/'tools/tests/actor_look_metadata_edges_test.c':raise ValueError('Wrong actual edges compiler source')
    inputs=[Path(data['Data']['Source']),*[Path(p)for p in data['Data']['Includes']]]
    needed={d/p for p in ('metadata_edges_base.inc','metadata_edges_build.inc','metadata_notify.inc','setanim_ActorGenericTransactionCore.inc','setanim_xanim.inc','look_functions.inc')}
    if not needed.issubset({p.resolve()for p in inputs}):raise ValueError('Missing actual edges compiler dependencies')
    return {'manifest':m,'manifest_sha256':sha(path),'parent_manifest':json.loads((d/'actor-look-metadata-manifest.json').read_text()),'dependency':data,'compiler_inputs':[{'path':str(p),'sha256':sha(p)}for p in inputs]}


def validate_output(text):
    r=base.base.state.one(text,'LOOK_METADATA_EDGES_RESULT ')
    if set(r)!={'schema','experimental','configuration','build_id','cases','production_changed'}or type(r['schema'])is not int or r['schema']!=1 or type(r['experimental'])is not bool or r['configuration']not in ('counted','cpu-quiet')or type(r['build_id'])is not str or not re.fullmatch('[0-9a-f]{64}',r['build_id'])or type(r['cases'])is not int or r['cases']!=4 or r['production_changed']is not False or text.splitlines().count('LOOK_METADATA_EDGES_CLEANUP PASS')!=1:raise ValueError('Wrong supplemental edge proof')
    rows=[json.loads(l[len('LOOK_METADATA_EDGE '):])for l in text.splitlines()if l.startswith('LOOK_METADATA_EDGE ')]
    if len(rows)!=4:raise ValueError('Missing edge cases')
    for i,(c,name)in enumerate(zip(rows,('generic_max_minus1','generic_max_refused','current_false1','current_false2'))):
        if set(c)!={'case','name','look','acquired','capture','forwarded','digest','import_attempts','import_rows','completed_imports','look_callbacks','fault_fired','drain','current','deliver','trace','closure','command'}or any(type(c[k])is not bool for k in ('look','acquired','capture','forwarded','closure','command'))or any(type(c[k])is not int or c[k]<0 for k in ('case','import_attempts','import_rows','completed_imports','look_callbacks','fault_fired','drain','current','deliver'))or type(c['digest'])is not str or not re.fullmatch('[0-9a-f]{16}',c['digest']):raise ValueError('Wrong edge case schema')
        imports=int(i==0 and not r['experimental']and r['configuration']=='counted')
        expected={'case':i,'name':name,'look':i==0,'acquired':True,'capture':r['experimental']and i!=1,'forwarded':r['experimental']and i==0,'import_attempts':imports,'import_rows':imports*2078,'completed_imports':imports,'look_callbacks':2 if i in (0,3)else 1,'fault_fired':int(i>=2),'drain':1,'current':1,'deliver':0,'trace':'C','closure':True,'command':True}
        if any(c[k]!=v for k,v in expected.items()):raise ValueError('Wrong supplemental edge semantics: '+name)
    return {'result':r,'cases':rows}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--main',type=Path,required=True);p.add_argument('--build-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if os.name!='nt'or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl'):p.error('Use MSVC x86 environment')
    root=a.build_root.resolve();out=a.output.resolve();a.main=base.validate_main(a.main)
    if root==ROOT or root in ROOT.parents or root.is_relative_to(ROOT/'src')or root.is_relative_to(ROOT/'.git')or root.is_relative_to(a.main.parent):p.error('Protected output')
    if root.exists()and any(root.iterdir())or out.exists():p.error('Build root/report must be new')
    root.mkdir(parents=True,exist_ok=True);out.parent.mkdir(parents=True,exist_ok=True)
    report={'status':'running','source_parent':git_output('rev-parse','HEAD'),'production_changed':False,'performance_claim':False,'steps':[],'builds':[],'results':[],'resource_inputs':[]}
    try:
        api=windows_api()
        for config,timing,asan,rounds in (('canonical',False,False,4),('cpu-quiet',True,False,1),('asan',False,True,1)):
            for experiment in (False,True):
                side='experiment'if experiment else 'control';d=root/config/side;d.mkdir(parents=True)
                command=build_command(d,experiment,timing,asan);s=measure(command,d,'compile',api);s.update(phase='compile',config=config,side=side);report['steps'].append(s)
                if s['exit_code']:raise RuntimeError('Edges build failed: '+str(d))
                exe=d/'actor-look-metadata-edges.exe';require_x86(exe);inputs=verify_inputs(d);report['builds'].append({'config':config,'side':side,'binary':str(exe),'binary_sha256':sha(exe),'inputs':inputs})
                with base.prepare_assets(a.main,d,report)as cwd:
                    for repeat in range(rounds):
                        s=measure([str(exe)],d,'functional-'+str(repeat+1),api,cwd=cwd);s.update(phase='functional',config=config,side=side,round=repeat+1);report['steps'].append(s)
                        if s['exit_code']or Path(s['stderr']).read_bytes():raise RuntimeError('Edges child failed: '+str(d))
                        checked=validate_output(Path(s['stdout']).read_text());m=inputs['manifest'];r=checked['result']
                        if(r['experimental'],r['configuration'],r['build_id'])!=(experiment,m['configuration'],m['build_id']):raise ValueError('Wrong compiled edge identity')
                        report['results'].append({'config':config,'side':side,'round':repeat+1,'validation':checked})
                if sha(exe)!=report['builds'][-1]['binary_sha256']or verify_inputs(d)!=inputs:raise ValueError('Retained edges inputs changed')
        normalize=lambda c:{k:v for k,v in c.items()if k not in ('capture','forwarded','import_attempts','import_rows','completed_imports')}
        reference=[normalize(c)for c in report['results'][0]['validation']['cases']]
        if any([normalize(c)for c in r['validation']['cases']]!=reference for r in report['results']):raise ValueError('Supplemental edge differential mismatch')
        for context in report['resource_inputs']:
            if not context['temporary_assets_removed']or Path(context['working_directory']).exists():raise ValueError('Private edge resources not removed')
        report.update(status='passed',functional_cases=4,functional_children=len(report['results']))
    except BaseException as e:report.update(status='failed',error=type(e).__name__+': '+str(e));print(report['error'],file=sys.stderr)
    finally:out.write_text(json.dumps(report,indent=2)+'\n')
    print(report['status'].upper()+' '+str(out));return 0 if report['status']=='passed'else 1


if __name__=='__main__':sys.exit(main())
