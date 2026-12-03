"""Whole-child baseline of existing native/dense GetEye/FACE paths.

No compilation or production candidate. Calibrate a common query count in
separate pilot runs, freeze it, then use eight alternating backend pairs for
each owner count. CPU is GetProcessTimes user+kernel, distinct from wall time.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import statistics
import sys

import run_actor_eye_face_benchmark_test as fixture
from native_game_eye_face_assets import prepare_assets
from run_native_game_runtime import measure, windows_api, require_x86

METRICS=('cpu_seconds','wall_seconds','peak_working_set_bytes','peak_pagefile_bytes')


def summarize(report):
    result=[]
    for owners in (1,32):
        runs=[r for r in report['runs'] if r['owners']==owners]
        pairs=[p for p in report['pairs'] if p['owners']==owners]
        if not runs or not pairs:
            continue
        row={'owners':owners,'queries_per_child':report['iterations'],'pairs':len(pairs),
             'minimum_cpu_seconds':min(r['cpu_seconds']for r in runs),
             'median_paired_native_over_dense_cpu_ratio':statistics.median(p['native_over_dense_cpu_ratio']for p in pairs),
             'median_paired_native_over_dense_wall_ratio':statistics.median(p['native_over_dense_wall_ratio']for p in pairs),
             'existing_backends':{}}
        for backend in ('native','dense'):
            samples=[r for r in runs if r['backend']==backend]
            medians={k:statistics.median(r[k]for r in samples)for k in METRICS}
            row['existing_backends'][backend]={'samples':len(samples),'medians':medians,
                'ranges':{k:{'minimum':min(r[k]for r in samples),'maximum':max(r[k]for r in samples)}for k in METRICS},
                'median_cpu_microseconds_per_query':medians['cpu_seconds']*1e6/report['iterations'],
                'median_wall_microseconds_per_query':medians['wall_seconds']*1e6/report['iterations'],
                'maximum_peak_working_set_bytes':max(r['peak_working_set_bytes']for r in samples),
                'maximum_peak_pagefile_bytes':max(r['peak_pagefile_bytes']for r in samples)}
        result.append(row)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-dir',type=Path,required=True,help='verified CPU-quiet retained build')
    parser.add_argument('--main',type=Path,required=True,help='original Steam Main with pinned PK3')
    parser.add_argument('--iterations',type=int,required=True,help='total queries, evenly round robin across owners')
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--pilot-only',action='store_true')
    options=parser.parse_args()
    if os.name!='nt' or not 32<=options.iterations<=10_000_000 or options.iterations%32:
        parser.error('Windows and query count32..10000000 divisible by32 required')
    output=options.output.resolve()
    logs=output.parent/(output.stem+'-logs')
    installation=options.main.resolve().parent
    if output.exists()or logs.exists():
        parser.error('Preserve existing report/logs; choose a new destination')
    if any(p==fixture.ROOT or p in fixture.ROOT.parents or p.is_relative_to(fixture.ROOT/'src')or
           p.is_relative_to(fixture.ROOT/'.git')or p==installation or p.is_relative_to(installation)
           for p in (output,logs)):
        parser.error('Protected output location')
    inputs=fixture.verify_inputs(options.build_dir)
    manifest=inputs['manifest']
    if manifest.get('timing')is not True or manifest.get('asan')is not False or manifest.get('configuration')!='cpu-quiet':
        parser.error('Only the verified CPU-quiet non-ASan build can be measured')
    executable=options.build_dir.resolve()/'actor-eye-face-benchmark.exe'
    require_x86(executable)
    binary_sha=fixture.sha(executable)
    logs.mkdir(parents=True)
    report={'schema':1,'status':'running','pilot':bool(options.pilot_only),
        'iterations':options.iterations,'started_utc':datetime.now(timezone.utc).isoformat(),
        'source_parent':manifest['source_head'],'production_src_tree':manifest['source_head_src_tree'],
        'production_changed':False,'production_speed_claim':False,'full_game_tick_acceptance':False,
        'baseline_only':True,'driver_sha256':fixture.sha(__file__),
        'fixture_runner_sha256':fixture.sha(fixture.__file__),
        'binary':{'path':str(executable),'sha256':binary_sha,'build_id':manifest['build_id'],
                  'manifest_sha256':inputs['manifest_sha256'],'compiler_inputs':len(inputs['compiler_inputs'])},
        'environment':{'os':platform.platform(),'cpu':platform.processor(),'logical_cpus':os.cpu_count(),
                       'python':sys.version,'compiler':manifest['compiler']},
        'measurement_scope':'whole direct child: original-resource decode, setup, prime, hot query loop, full oracles and cleanup; extraction before child',
        'workload':'same-tick warm fixed original headlook2041; N total queries round robin across1/32 owners; one backend per child',
        'acceptance':{'pairs_per_owner':8,'owners':[1,32],'minimum_formal_child_cpu_seconds':1,
                      'performance_gain_gate':None,'memory_gain_gate':None},
        'steps':[],'runs':[],'pairs':[],'resource_inputs':[]}
    try:
        api=windows_api()
        with prepare_assets(options.main,logs,report)as cwd:
            for number in range(1,(1 if options.pilot_only else 8)+1):
                owner_order=(1,32)if number%2 else(32,1)
                backend_order=('native','dense')if number%2 else('dense','native')
                for owners in owner_order:
                    samples={}
                    for backend in backend_order:
                        if fixture.sha(executable)!=binary_sha:
                            raise ValueError('Measured binary changed')
                        label=f'owners{owners}-pair{number:02d}-{backend}'
                        run=measure([str(executable),'benchmark',str(options.iterations),str(owners),backend],logs,label,api,cwd=cwd)
                        run.update(owners=owners,backend=backend,pair=number,order=list(backend_order))
                        report['runs'].append(run)
                        if run['exit_code']or Path(run['stderr']).read_bytes():
                            raise RuntimeError('Baseline child failed: '+label)
                        run['validation']=fixture.validate_benchmark_output(Path(run['stdout']).read_text(encoding='utf-8'),options.iterations,owners,backend,manifest)
                        print(f'{label}: CPU={run["cpu_seconds"]:.6f}s wall={run["wall_seconds"]:.6f}s',flush=True)
                        if not options.pilot_only and run['cpu_seconds']<1:
                            raise ValueError('Formal child CPU below predeclared1s')
                        samples[backend]=run
                    report['pairs'].append({'owners':owners,'pair':number,'order':list(backend_order),
                        'native_over_dense_cpu_ratio':samples['native']['cpu_seconds']/samples['dense']['cpu_seconds'],
                        'native_over_dense_wall_ratio':samples['native']['wall_seconds']/samples['dense']['wall_seconds']})
        if fixture.sha(executable)!=binary_sha or fixture.verify_inputs(options.build_dir)!=inputs:
            raise ValueError('Compiler inputs or binary changed during measurements')
        if any(not entry['temporary_assets_removed']for entry in report['resource_inputs']):
            raise ValueError('Private original-resource context remains')
        expected=4 if options.pilot_only else 32
        if len(report['runs'])!=expected or len(report['pairs'])!=expected//2:
            raise ValueError('Incomplete alternating baseline')
        report.update(status='passed',summary=summarize(report))
    except BaseException as error:
        report.update(status='failed',error=type(error).__name__+': '+str(error))
        raise
    finally:
        report['finished_utc']=datetime.now(timezone.utc).isoformat()
        output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('PASS '+str(output))


if __name__=='__main__':
    main()
