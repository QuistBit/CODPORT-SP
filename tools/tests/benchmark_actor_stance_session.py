"""Repeated whole-child CPU baseline of real Session/VM/GAME stance calls.

Existing legacy/stack paths are workloads of one source, not a new candidate.
Pilot reports all cells, including insufficient CPU intervals, for calibration.
"""
import argparse
import json
import os
from pathlib import Path
import platform
import statistics
import sys

from native_game_stance_session_assets import prepare_stance_session_assets
from native_game_resource_suites import validate_main
from run_actor_stance_session_bench_test import validate_benchmark_output
from run_native_game_runtime import ROOT,git_output,measure,require_x86,sha256,windows_api


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True);p.add_argument('--main',type=Path,required=True)
    p.add_argument('--output-dir',type=Path,required=True);p.add_argument('--queries',type=int,default=65536)
    p.add_argument('--rounds',type=int,default=6);p.add_argument('--pilot-only',action='store_true');p.add_argument('--counted',action='store_true')
    a=p.parse_args()
    if not 128<=a.queries<=1000000 or a.queries%128 or not 1<=a.rounds<=100:p.error('queries must be a multiple of128 in128..1000000; rounds1..100')
    binary=a.binary.resolve();require_x86(binary)
    try:a.main=validate_main(a.main)
    except ValueError as e:p.error(str(e))
    output=a.output_dir.resolve();install=a.main.parent
    if output==ROOT or output in ROOT.parents or output.is_relative_to(ROOT/'src') or output.is_relative_to(ROOT/'.git') or output.is_relative_to(install):p.error('output must stay outside original installation, production sources and Git metadata')
    if output.exists() and (not output.is_dir() or any(output.iterdir())):p.error('output directory must be new or empty')
    output.mkdir(parents=True,exist_ok=True)
    manifest_path=binary.parent/'actor-stance-session-bench-source-manifest.json'
    report={'schema':1,'status':'running','source_parent':git_output('rev-parse','HEAD'),'production_src_tree':git_output('rev-parse','HEAD:src'),
        'driver_sha256':sha256(Path(__file__)),'validator_sha256':sha256(ROOT/'tools/tests/run_actor_stance_session_bench_test.py'),
        'binary':str(binary),'binary_sha256':sha256(binary),'manifest':str(manifest_path),
        'queries':a.queries,'counted':a.counted,'pilot_only':a.pilot_only,
        'environment':{'os':platform.platform(),'cpu':platform.processor(),'logical_cpus':os.cpu_count(),'python':sys.version},
        'scope':'normal public Session/VM/Sessionquery/wholeGAME stance with script-owned actor refs,64call batches/wait0.05/normal50msadvances; controlled entity/resource/certificate leaves; no complete GAME tick',
        'measurement':'whole direct child CPU,wall,peak memory: startup/catalog parsing/script compile/priming/advances/checksum/final oracle/cleanup included; original PK3 preparation outside measured child',
        'comparison':'one production source and eight existing VM/read/setter/owner workloads; no new optimization candidate or speed acceptance','runs':[],'resource_inputs':[]}
    try:
        api=windows_api();m=json.loads(manifest_path.read_text(encoding='utf-8'))
        report['manifest_sha256']=sha256(manifest_path);report['build_id']=m['build_id']
        if m.get('timing') is not (not a.counted) or m.get('asan') is not False or m.get('configuration')!=('counted' if a.counted else 'cpu-quiet'):
            raise ValueError('Use counted companion or actual observation-free cpu-quiet manifest')
        # Adjacent interpreter modes reverse together on alternate repeats.
        cells=[(mode,actors,vm) for actors in (1,32) for mode in ('read','setter') for vm in ('legacy','stack')]
        with prepare_stance_session_assets(a.main,output,report) as cwd:
            for repeat in range(1 if a.pilot_only else a.rounds):
                for mode,actors,vm in cells if repeat%2==0 else reversed(cells):
                    s=measure([str(binary),'benchmark',str(a.queries),mode,str(actors),vm],output,f'run-{repeat+1:02d}-{mode}-{actors}-{vm}',api,cwd=cwd)
                    s.update(round=repeat+1,mode=mode,actors=actors,vm=vm,queries=a.queries);report['runs'].append(s)
                    if s['exit_code'] or Path(s['stderr']).stat().st_size:raise RuntimeError('Native caller benchmark failed or wrote stderr; retained logs')
                    s['validation']=validate_benchmark_output(Path(s['stdout']).read_text(encoding='utf-8'),a.queries,mode,actors,vm,not a.counted,m['build_id'])
                    if not a.counted and not a.pilot_only and s['cpu_seconds']<1:raise ValueError('Formal child CPU below1s; keep failed series and calibrate separately')
        if sha256(binary)!=report['binary_sha256'] or sha256(manifest_path)!=report['manifest_sha256'] or sha256(ROOT/'tools/tests/run_actor_stance_session_bench_test.py')!=report['validator_sha256']:
            raise ValueError('Binary,manifest or validator changed during measurement')
        report['summary']=[]
        for mode,actors,vm in cells:
            rows=[s for s in report['runs'] if (s['mode'],s['actors'],s['vm'])==(mode,actors,vm)]
            report['summary'].append({'mode':mode,'actors':actors,'vm':vm,'samples':len(rows),'queries':a.queries,
                'median_cpu_us_per_operation':statistics.median(s['cpu_seconds']*1e6/a.queries for s in rows),
                'minimum_cpu_seconds':min(s['cpu_seconds'] for s in rows),'maximum_cpu_seconds':max(s['cpu_seconds'] for s in rows),
                'median_wall_us_per_operation':statistics.median(s['wall_seconds']*1e6/a.queries for s in rows),
                'maximum_working_set_bytes':max(s['peak_working_set_bytes'] for s in rows),'maximum_pagefile_bytes':max(s['peak_pagefile_bytes'] for s in rows)})
        enough=all(s['cpu_seconds']>=1 for s in report['runs'])
        report.update(status='passed',cpu_intervals_sufficient=enough,
            decision='COUNTED' if a.counted else ('CALIBRATED' if enough else 'CALIBRATION_TOO_SHORT') if a.pilot_only else 'BASELINE')
    except BaseException as e:
        report.update(status='failed',error=f'{type(e).__name__}: {e}');print(report['error'],file=sys.stderr)
    finally:(output/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f"{report['status'].upper()} {output/'report.json'}")
    return 0 if report['status']=='passed' else 1


if __name__=='__main__':sys.exit(main())
