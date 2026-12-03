"""Repeated whole-child CPU baseline of the production GAME stance component.

Read/setter and owner counts are distinct workloads, not a speed comparison.
Run all managed compilation before timing. Use canonical builds for --counted.
"""
import argparse
import json
import os
from pathlib import Path
import platform
import statistics
import sys

from run_actor_stance_query_test import validate_benchmark_output
from run_native_game_runtime import ROOT,git_output,measure,require_x86,sha256,windows_api


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary',type=Path,required=True)
    parser.add_argument('--output-dir',type=Path,required=True)
    parser.add_argument('--queries',type=int,default=1000000)
    parser.add_argument('--rounds',type=int,default=6)
    parser.add_argument('--pilot-only',action='store_true')
    parser.add_argument('--counted',action='store_true')
    options=parser.parse_args()
    if not 32<=options.queries<=5000000 or options.queries%32 or not 1<=options.rounds<=100:
        parser.error('queries must be a multiple of32 in32..5000000; rounds1..100')
    binary=options.binary.resolve();require_x86(binary)
    output=options.output_dir.resolve()
    if output==ROOT or output in ROOT.parents or output.is_relative_to(ROOT/'src') or output.is_relative_to(ROOT/'.git'):
        parser.error('output must stay outside production sources and Git metadata')
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        parser.error('output directory must be new or empty')
    output.mkdir(parents=True,exist_ok=True)
    manifest_path=binary.parent/'actor-stance-source-manifest.json'
    report={'schema':1,'status':'running','source_parent':git_output('rev-parse','HEAD'),
        'production_src_tree':git_output('rev-parse','HEAD:src'),
        'driver_sha256':sha256(Path(__file__)),
        'validator_sha256':sha256(ROOT/'tools/tests/run_actor_stance_query_test.py'),
        'binary':str(binary),'binary_sha256':sha256(binary),'manifest':str(manifest_path),
        'queries':options.queries,'counted':options.counted,'pilot_only':options.pilot_only,
        'environment':{'os':platform.platform(),'cpu':platform.processor(),'logical_cpus':os.cpu_count(),'python':sys.version},
        'scope':'actual whole GAME stance query/data/path kernel on full GAME records; controlled current/session/buffer/map/flag-provider authority; no VM/Session marshalling, real Pathfinder or full GAME tick',
        'measurement':'whole direct child CPU, wall, peak memory including startup, owner priming and final cleanup',
        'comparison':'one production source baseline; workloads are not control/candidate variants; no speed claim',
        'runs':[]}
    try:
        api=windows_api()
        manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
        report['manifest_sha256']=sha256(manifest_path);report['build_id']=manifest['build_id']
        if (manifest.get('timing') is not (not options.counted)
                or manifest.get('asan') is not False
                or manifest.get('configuration')!=('counted' if options.counted else 'quiet')):
            raise ValueError('Use the actual quiet manifest for CPU timing or canonical manifest for counted runs')
        cells=[(mode,actors) for actors in (1,32) for mode in ('read','setter')]
        for repeat in range(1 if options.pilot_only else options.rounds):
            for mode,actors in cells if repeat%2==0 else reversed(cells):
                step=measure([str(binary),'benchmark',str(options.queries),mode,str(actors)],output,
                    f'run-{repeat+1:02d}-{mode}-{actors}',api)
                step.update(round=repeat+1,mode=mode,actors=actors,queries=options.queries)
                report['runs'].append(step)
                if step['exit_code'] or Path(step['stderr']).stat().st_size:
                    raise RuntimeError('Native stance child failed or wrote stderr; see retained logs')
                receipt=validate_benchmark_output(Path(step['stdout']).read_text(encoding='utf-8'),
                    options.queries,mode,actors,not options.counted,manifest['build_id'])
                if not isinstance(receipt,dict):raise ValueError('Validator did not return a receipt object')
                step['validation']=receipt
                if not options.counted and step['cpu_seconds']<1:
                    raise ValueError('CPU interval below1s; calibrate a larger fixed workload in a new pilot')
        if sha256(binary)!=report['binary_sha256'] or sha256(manifest_path)!=report['manifest_sha256']:
            raise ValueError('Binary or source manifest changed during measurement')
        if sha256(ROOT/'tools/tests/run_actor_stance_query_test.py')!=report['validator_sha256']:
            raise ValueError('Validator changed during measurement')
        report['summary']=[]
        for mode,actors in cells:
            rows=[r for r in report['runs'] if r['mode']==mode and r['actors']==actors]
            report['summary'].append({'mode':mode,'actors':actors,'samples':len(rows),
                'queries':options.queries,
                'median_cpu_us_per_operation':statistics.median(r['cpu_seconds']*1e6/options.queries for r in rows),
                'minimum_cpu_seconds':min(r['cpu_seconds'] for r in rows),
                'maximum_cpu_seconds':max(r['cpu_seconds'] for r in rows),
                'median_wall_us_per_operation':statistics.median(r['wall_seconds']*1e6/options.queries for r in rows),
                'maximum_working_set_bytes':max(r['peak_working_set_bytes'] for r in rows),
                'maximum_pagefile_bytes':max(r['peak_pagefile_bytes'] for r in rows)})
        report.update(status='passed',decision='COUNTED' if options.counted else 'CALIBRATED' if options.pilot_only else 'BASELINE')
    except BaseException as error:
        report.update(status='failed',error=f'{type(error).__name__}: {error}');print(report['error'],file=sys.stderr)
    finally:(output/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f"{report['status'].upper()} {output/'report.json'}")
    return 0 if report['status']=='passed' else 1


if __name__=='__main__':sys.exit(main())
