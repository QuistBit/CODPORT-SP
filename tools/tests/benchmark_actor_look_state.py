"""Repeated whole-child CPU baseline of one native-on Look state workload.

1/32 owners are workloads of one production revision, not control/candidate.
Setup, original resource parsing, priming, final full-state oracle, separately
reported follow-up reconciliation and cleanup remain inside child CPU/wall.
"""
import argparse
import json
from pathlib import Path
import platform
import statistics
import sys

from native_game_setanim_assets import prepare_setanim_assets
from native_game_resource_suites import validate_main
from run_actor_look_state_test import validate_benchmark_output
from run_native_game_runtime import ROOT,git_output,measure,require_x86,sha256,windows_api


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('binary','main','output-dir'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--queries',type=int,default=20000);p.add_argument('--rounds',type=int,default=6)
    p.add_argument('--pilot-only',action='store_true');p.add_argument('--counted',action='store_true')
    a=p.parse_args()
    if not 32<=a.queries<=1000000 or not 1<=a.rounds<=100:p.error('queries32..1000000; rounds1..100')
    binary=a.binary.resolve();require_x86(binary)
    try:a.main=validate_main(a.main)
    except ValueError as e:p.error(str(e))
    out=a.output_dir.resolve()
    if out==ROOT or out in ROOT.parents or out.is_relative_to(ROOT/'src') or out.is_relative_to(ROOT/'.git') or out.is_relative_to(a.main.parent):p.error('output must stay outside original installation,production andGit roots')
    if out.exists() and (not out.is_dir() or any(out.iterdir())):p.error('output directory must be new or empty')
    out.mkdir(parents=True,exist_ok=True)
    manifest=binary.parent/'actor-look-state-source-manifest.json'
    report={'schema':1,'status':'running','source_parent':git_output('rev-parse','HEAD'),'production_src_tree':git_output('rev-parse','HEAD:src'),
        'driver_sha256':sha256(Path(__file__)),'validator_sha256':sha256(ROOT/'tools/tests/run_actor_look_state_test.py'),
        'binary':str(binary),'binary_sha256':sha256(binary),'manifest':str(manifest),'queries':a.queries,'counted':a.counted,'pilot_only':a.pilot_only,
        'environment':{'os':platform.platform(),'cpu':platform.processor()},
        'scope':'actual GenericTransaction/Core/LookApply/whole x86 Look kernel; native-on,warm,same-tick YAW_LIMITS,ready0,original2078ATR/5clips; controlled current/controller/frame/resources; no outer LookInvoke,VM/Session,pose or fullGameTick',
        'measurement':'whole direct child CPU,wall,peak memory includes parsing/construction/priming,request formation,actual loop/checksum,final2078state oracle,separate follow-up reconciliation and cleanup; PK3 extraction outside child',
        'comparison':'one production revision,two owner-count workloads; no new candidate or speed claim',
        'runs':[],'resource_inputs':[]}
    try:
        api=windows_api();m=json.loads(manifest.read_text(encoding='utf-8'));report.update(manifest_sha256=sha256(manifest),build_id=m['build_id'])
        if m.get('timing') is not (not a.counted) or m.get('asan') is not False or m.get('configuration')!=('counted' if a.counted else 'cpu-quiet'):raise ValueError('Use counted companion or observation-free CPU-quiet manifest')
        with prepare_setanim_assets(a.main,out,report) as cwd:
            for repeat in range(1 if a.pilot_only or a.counted else a.rounds):
                for actors in (1,32) if repeat%2==0 else (32,1):
                    s=measure([str(binary),'benchmark',str(a.queries),str(actors)],out,f'run-{repeat+1:02d}-{actors}',api,cwd=cwd)
                    s.update(round=repeat+1,actors=actors,queries=a.queries);report['runs'].append(s)
                    if s['exit_code'] or Path(s['stderr']).stat().st_size:raise RuntimeError('Actual Look benchmark failed or wrote stderr; retained logs')
                    s['validation']=validate_benchmark_output(Path(s['stdout']).read_text(encoding='utf-8'),a.queries,actors,not a.counted,m['build_id'])
                    if not a.counted and not a.pilot_only and s['cpu_seconds']<1:raise ValueError('Formal child CPU below1s; retain this series and calibrate separately')
        if sha256(binary)!=report['binary_sha256'] or sha256(manifest)!=report['manifest_sha256'] or sha256(ROOT/'tools/tests/run_actor_look_state_test.py')!=report['validator_sha256']:raise ValueError('Measured binary,manifest or validator changed')
        report['summary']=[]
        for actors in (1,32):
            rows=[s for s in report['runs'] if s['actors']==actors]
            report['summary'].append({'actors':actors,'samples':len(rows),'queries':a.queries,
                'median_cpu_us_per_operation':statistics.median(s['cpu_seconds']*1e6/a.queries for s in rows),
                'minimum_cpu_seconds':min(s['cpu_seconds'] for s in rows),'maximum_cpu_seconds':max(s['cpu_seconds'] for s in rows),
                'median_wall_us_per_operation':statistics.median(s['wall_seconds']*1e6/a.queries for s in rows),
                'maximum_working_set_bytes':max(s['peak_working_set_bytes'] for s in rows),'maximum_pagefile_bytes':max(s['peak_pagefile_bytes'] for s in rows)})
        enough=all(s['cpu_seconds']>=1 for s in report['runs'])
        report.update(status='passed',cpu_intervals_sufficient=enough,
            decision='COUNTED' if a.counted else ('CALIBRATED' if enough else 'CALIBRATION_TOO_SHORT') if a.pilot_only else 'BASELINE')
    except BaseException as e:
        report.update(status='failed',error=f'{type(e).__name__}: {e}');print(report['error'],file=sys.stderr)
    finally:(out/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f"{report['status'].upper()} {out/'report.json'}")
    return 0 if report['status']=='passed' else 1


if __name__=='__main__':sys.exit(main())
