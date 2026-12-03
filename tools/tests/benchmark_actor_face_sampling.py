"""Actual-source private FACE sampler A/B; no compilation or source overlay."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import statistics
import sys

import run_actor_face_sampling_test as fixture
from native_game_eye_face_assets import prepare_assets
from run_native_game_runtime import measure,windows_api,require_x86

METRICS=('cpu_seconds','wall_seconds','peak_working_set_bytes','peak_pagefile_bytes')


def load(directory,candidate):
    d=Path(directory).resolve()
    checked=fixture.verify_inputs(d,check_current_sources=candidate)
    m=checked['manifest']
    if m.get('candidate')is not candidate or m.get('timing')is not True or m.get('asan')is not False or m.get('configuration')!='cpu-quiet':
        raise ValueError('Wrong actual-source CPU-quiet side')
    exe=d/'actor-face-sampling.exe';require_x86(exe)
    return {'path':str(exe),'sha256':fixture.sha(exe),'inputs':checked}


def summarize(report):
    result=[]
    for owners in (1,32):
        for backend in ('native','dense'):
            runs=[r for r in report['runs']if r['owners']==owners and r['backend']==backend]
            pairs=[p for p in report['pairs']if p['owners']==owners and p['backend']==backend]
            if not runs or not pairs:continue
            byside={side:[r for r in runs if r['side']==side]for side in ('control','candidate')}
            delta=statistics.median(p['cpu_delta_percent']for p in pairs)
            wins=sum(p['cpu_delta_percent']<0 for p in pairs)
            memory={metric:{side:max(r[metric]for r in samples)for side,samples in byside.items()}
                    for metric in ('peak_working_set_bytes','peak_pagefile_bytes')}
            for value in memory.values():value['passed']=value['candidate']<=value['control']+1048576
            minimum=min(r['cpu_seconds']for r in runs)
            cpu_pass=len(pairs)==8 and minimum>=1 and (delta<=-3 and wins>=6 if backend=='native'else delta<=2)
            result.append({'owners':owners,'backend':backend,'pairs':len(pairs),'minimum_cpu_seconds':minimum,
                'median_paired_cpu_delta_percent':delta,'candidate_wins':wins,
                'median_paired_wall_delta_percent':statistics.median(p['wall_delta_percent']for p in pairs),
                'variants':{side:{'samples':len(samples),'medians':{k:statistics.median(r[k]for r in samples)for k in METRICS},
                                   'cpu_microseconds_per_query':statistics.median(r['cpu_seconds']for r in samples)*1e6/report['iterations'],
                                   'ranges':{k:{'minimum':min(r[k]for r in samples),'maximum':max(r[k]for r in samples)}for k in METRICS}}
                            for side,samples in byside.items()},
                'memory':memory,'cpu_gate_passed':cpu_pass,'memory_gate_passed':all(v['passed']for v in memory.values())})
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--control',type=Path,required=True)
    parser.add_argument('--candidate',type=Path,required=True)
    parser.add_argument('--main',type=Path,required=True)
    parser.add_argument('--iterations',type=int,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--pilot-only',action='store_true')
    a=parser.parse_args()
    if os.name!='nt'or not 32<=a.iterations<=10000000 or a.iterations%32:parser.error('Windows and N32..10000000 multiple32 required')
    output=a.output.resolve();logs=output.parent/(output.stem+'-logs');installation=a.main.resolve().parent
    if output.exists()or logs.exists():parser.error('Preserve an existing run')
    if any(p==fixture.ROOT or p in fixture.ROOT.parents or p.is_relative_to(fixture.ROOT/'src')or
           p.is_relative_to(fixture.ROOT/'.git')or p==installation or p.is_relative_to(installation)for p in(output,logs)):
        parser.error('Protected output')
    binaries={'control':load(a.control,False),'candidate':load(a.candidate,True)}
    manifests={side:b['inputs']['manifest']for side,b in binaries.items()}
    if any(manifests['control'][key]!=manifests['candidate'][key]for key in('compiler','source_head','source_head_src_tree')):
        parser.error('Control/candidate compiler or source base differs')
    logs.mkdir(parents=True)
    report={'schema':1,'status':'running','pilot':bool(a.pilot_only),'iterations':a.iterations,
        'started_utc':datetime.now(timezone.utc).isoformat(),'source_parent':manifests['control']['source_head'],
        'control_source_tree':manifests['control']['source_head_src_tree'],
        'production_speed_claim':False,'full_game_tick_acceptance':False,
        'driver_sha256':fixture.sha(__file__),'fixture_runner_sha256':fixture.sha(fixture.__file__),
        'binaries':{side:{'path':b['path'],'sha256':b['sha256'],'build_id':b['inputs']['manifest']['build_id'],
                          'manifest_sha256':b['inputs']['manifest_sha256']}for side,b in binaries.items()},
        'scope':'whole direct child setup/decode/prime/oracles/checksum/cleanup; fixed warm2041 state, Ntotal queries roundrobin; extraction outsidechild',
        'gates':{'pairs_per_cell':8,'owners':[1,32],'backends':['native','dense'],'minimum_child_cpu_seconds':1,
                 'native_median_cpu_delta_max_percent':-3,'native_minimum_wins':6,'dense_median_cpu_delta_max_percent':2,
                 'maximum_extra_peak_memory_bytes':1048576,'architectural_only_fallback':False},
        'steps':[],'runs':[],'pairs':[],'resource_inputs':[]}
    try:
        api=windows_api()
        with prepare_assets(a.main,logs,report)as cwd:
            for number in range(1,(1 if a.pilot_only else 8)+1):
                cells=[(o,b)for o in(1,32)for b in('native','dense')]
                if number%2==0:cells.reverse()
                order=('control','candidate')if number%2 else('candidate','control')
                for owners,backend in cells:
                    samples={}
                    for side in order:
                        binary=binaries[side]
                        if fixture.sha(binary['path'])!=binary['sha256']:raise ValueError('Measured binary changed')
                        label=f'{backend}-{owners}-pair{number:02d}-{side}'
                        run=measure([binary['path'],'benchmark',str(a.iterations),str(owners),backend],logs,label,api,cwd=cwd)
                        run.update(side=side,owners=owners,backend=backend,pair=number,order=list(order));report['runs'].append(run)
                        if run['exit_code']or Path(run['stderr']).read_bytes():raise RuntimeError('A/B child failed: '+label)
                        run['validation']=fixture.validate_benchmark_output(Path(run['stdout']).read_text(encoding='utf-8'),a.iterations,owners,backend,binary['inputs']['manifest'])
                        print(f'{label}: CPU={run["cpu_seconds"]:.6f}s wall={run["wall_seconds"]:.6f}s',flush=True)
                        if not a.pilot_only and run['cpu_seconds']<1:raise ValueError('Formal child CPU below1s')
                        samples[side]=run
                    report['pairs'].append({'owners':owners,'backend':backend,'pair':number,'order':list(order),
                        'cpu_delta_percent':100*(samples['candidate']['cpu_seconds']/samples['control']['cpu_seconds']-1),
                        'wall_delta_percent':100*(samples['candidate']['wall_seconds']/samples['control']['wall_seconds']-1)})
        for side,binary in binaries.items():
            directory=a.candidate if side=='candidate'else a.control
            if fixture.sha(binary['path'])!=binary['sha256']or fixture.verify_inputs(directory,check_current_sources=side=='candidate')!=binary['inputs']:
                raise ValueError('A/B inputs changed during measurement')
        expected=8 if a.pilot_only else 64
        if len(report['runs'])!=expected or len(report['pairs'])!=expected//2:raise ValueError('Incomplete A/B cells')
        if any(not entry['temporary_assets_removed']for entry in report['resource_inputs']):raise ValueError('Private original context remains')
        report['summary']=summarize(report)
        report['accepted']=not a.pilot_only and len(report['summary'])==4 and all(r['cpu_gate_passed']and r['memory_gate_passed']for r in report['summary'])
        report['status']='passed'
    except BaseException as error:
        report.update(status='failed',error=type(error).__name__+': '+str(error));raise
    finally:
        report['finished_utc']=datetime.now(timezone.utc).isoformat();output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('PASS '+str(output))


if __name__=='__main__':
    main()
