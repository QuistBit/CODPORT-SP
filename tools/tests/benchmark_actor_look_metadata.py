"""Paired same-source Look->Acquire experiment; not a production speed claim."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import statistics
import sys

import run_actor_look_metadata_test as suite
from native_game_resource_suites import validate_main
from run_native_game_runtime import ROOT,git_output,measure,require_x86,sha256,windows_api


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('control','experiment','main','output-dir'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--queries',type=int,default=50000);p.add_argument('--pairs',type=int,default=8)
    p.add_argument('--pilot-only',action='store_true');p.add_argument('--counted',action='store_true')
    a=p.parse_args()
    if not 32<=a.queries<=1000000 or not 1<=a.pairs<=100:p.error('queries32..1000000; pairs1..100')
    if not a.pilot_only and not a.counted and a.pairs!=8:p.error('Formal proof requires exactly8pairs percell')
    a.main=validate_main(a.main);out=a.output_dir.resolve()
    if out==ROOT or out in ROOT.parents or out.is_relative_to(ROOT/'src') or out.is_relative_to(ROOT/'.git') or out.is_relative_to(a.main.parent):p.error('Protected output')
    if out.exists() and (not out.is_dir() or any(out.iterdir())):p.error('Use a new/empty output directory')
    out.mkdir(parents=True,exist_ok=True)
    report={'schema':1,'status':'running','source_parent':git_output('rev-parse','HEAD'),'production_src_tree':git_output('rev-parse','HEAD:src'),
        'production_changed':False,'production_speed_claim':False,'driver_sha256':sha256(Path(__file__)),
        'validator_sha256':sha256(ROOT/'tools/tests/run_actor_look_metadata_test.py'),'queries':a.queries,'pairs':a.pairs,'pilot_only':a.pilot_only,'counted':a.counted,
        'environment':{'os':platform.platform(),'cpu':platform.processor()},'binaries':{},'runs':[],'resource_inputs':[],
        'scope':'same accepted production Look/Core/Acquire/helper; explicit outside-Core experimental certificate wrapper; one Look+oneAcquire peroperation; native-on same-tick ready0 1/32owners; actual original resources; controlled authority leaves; no outerLookInvoke/fulltick frequency claim',
        'measurement':'whole direct-child CPU/wall/peak memory includes bank parsing/setup/prime/request formation/loop/checksum/final sparse+dense oracle/cleanup; PK3 extraction outside child; control has no experimental capture/check overhead'}
    try:
        api=windows_api()
        for side in ('control','experiment'):
            binary=getattr(a,side).resolve();require_x86(binary);path=binary.parent/'actor-look-metadata-manifest.json';m=json.loads(path.read_text())
            if m.get('experimental') is not (side=='experiment') or m.get('reuse') is not (side=='experiment') or m.get('timing') is not (not a.counted) or m.get('asan') is not False or m.get('source_mode')!='same-accepted-production' or m.get('role')!='experimental-metadata-forwarding-wrapper' or m.get('production_changed') is not False or m.get('production_diff_sha256')!=hashlib.sha256(b'').hexdigest() or m.get('configuration')!=('counted' if a.counted else 'cpu-quiet'):raise ValueError('Wrong metadata experiment configuration: '+side)
            suite.verify_inputs(binary.parent)
            report['binaries'][side]={'path':str(binary),'sha256':sha256(binary),'manifest':str(path),'manifest_sha256':sha256(path),'data':m}
        c,n=[report['binaries'][side]['data']for side in ('control','experiment')]
        if c['source_tree']!=n['source_tree'] or c['source_tree']!=report['production_src_tree']:raise ValueError('Production revisions differ')
        with suite.prepare_assets(a.main,out,report)as cwd:
            for pair in range(1 if a.pilot_only or a.counted else a.pairs):
                for actors in ((1,32) if pair%2==0 else (32,1)):
                    for side in (('control','experiment') if pair%2==0 else ('experiment','control')):
                        b=report['binaries'][side];m=b['data'];step=measure([b['path'],'benchmark',str(a.queries),str(actors)],out,f'pair-{pair+1:02d}-{actors}-{side}',api,cwd=cwd)
                        step.update(pair=pair+1,actors=actors,side=side,queries=a.queries);report['runs'].append(step)
                        if step['exit_code'] or Path(step['stderr']).read_bytes():raise RuntimeError('Actual metadata benchmark failed or stderr not empty')
                        step['validation']=suite.validate_benchmark_output(Path(step['stdout']).read_text(),a.queries,actors,not a.counted,m['build_id'],side=='experiment')
                        if not a.counted and not a.pilot_only and step['cpu_seconds']<1:raise ValueError('Formal child CPU below1s; keep series and recalibrate separately')
        for side,b in report['binaries'].items():
            if sha256(Path(b['path']))!=b['sha256'] or sha256(Path(b['manifest']))!=b['manifest_sha256']:raise ValueError('Binary or manifest changed')
        if sha256(ROOT/'tools/tests/run_actor_look_metadata_test.py')!=report['validator_sha256']:raise ValueError('Validator changed')
        report['summary']=[]
        for actors in (1,32):
            pairs=[]
            for pair in range(1 if a.pilot_only or a.counted else a.pairs):
                rows={r['side']:r for r in report['runs']if r['actors']==actors and r['pair']==pair+1};c,n=rows['control'],rows['experiment']
                pairs.append({'pair':pair+1,'order':[r['side']for r in report['runs']if r['actors']==actors and r['pair']==pair+1],
                    'cpu_delta_percent':(n['cpu_seconds']/c['cpu_seconds']-1)*100 if c['cpu_seconds']else None,
                    'wall_delta_percent':(n['wall_seconds']/c['wall_seconds']-1)*100,'cpu_win':n['cpu_seconds']<c['cpu_seconds']})
            summary={'actors':actors,'pairs':pairs,'cpu_wins':sum(r['cpu_win']for r in pairs),
                'median_cpu_delta_percent':statistics.median(r['cpu_delta_percent']for r in pairs)if all(r['cpu_delta_percent']is not None for r in pairs)else None,
                'median_wall_delta_percent':statistics.median(r['wall_delta_percent']for r in pairs)}
            for side in ('control','experiment'):
                rows=[r for r in report['runs']if r['actors']==actors and r['side']==side]
                summary[side]={'median_cpu_us_per_operation':statistics.median(r['cpu_seconds']*1e6/a.queries for r in rows),
                    'median_wall_us_per_operation':statistics.median(r['wall_seconds']*1e6/a.queries for r in rows),'minimum_cpu_seconds':min(r['cpu_seconds']for r in rows),
                    'maximum_working_set_bytes':max(r['peak_working_set_bytes']for r in rows),'maximum_pagefile_bytes':max(r['peak_pagefile_bytes']for r in rows)}
            report['summary'].append(summary)
        enough=all(r['cpu_seconds']>=1 for r in report['runs'])
        report.update(status='passed',cpu_intervals_sufficient=enough,decision='COUNTED'if a.counted else('CALIBRATED'if enough else'CALIBRATION_TOO_SHORT')if a.pilot_only else'EXPERIMENT_MEASURED')
    except BaseException as e:
        report.update(status='failed',error=type(e).__name__+': '+str(e));print(report['error'],file=sys.stderr)
    finally:(out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['status'].upper()+' '+str(out/'report.json'));return 0 if report['status']=='passed'else 1


if __name__=='__main__':sys.exit(main())
