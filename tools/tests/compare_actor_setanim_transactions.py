"""Paired quiet control/candidate replay of actual typed SETANIM transactions.

Every cell requires >=5% median process CPU reduction and >=6/8 wins. Timers and
observation counters must be disabled in both native binaries. Original resource
preparation is outside child measurement; startup/prefill/cleanup are included.
"""
import argparse
import json
from pathlib import Path
import platform
import statistics
import sys

from native_game_setanim_assets import prepare_setanim_assets
from native_game_resource_suites import validate_main
from profile_actor_setanim_transaction import one_json, validate_workload, validate_profile, validate_detail
from run_native_game_runtime import ROOT,git_output,measure,require_x86,sha256,windows_api


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--control',type=Path,required=True)
    parser.add_argument('--candidate',type=Path,required=True)
    parser.add_argument('--main',type=Path,required=True)
    parser.add_argument('--output-dir',type=Path,required=True)
    parser.add_argument('--queries',type=int,default=400000)
    parser.add_argument('--pilot-only',action='store_true')
    options=parser.parse_args()
    if not 32<=options.queries<=1000000 or options.queries%32:
        parser.error('queries must be 32..1000000 and a multiple of32')
    for name in ('control','candidate'):
        setattr(options,name,getattr(options,name).resolve());require_x86(getattr(options,name))
    try:options.main=validate_main(options.main)
    except ValueError as error:parser.error(str(error))
    output=options.output_dir.resolve()
    install=options.main.parent if options.main.name.lower()=='main' else options.main
    if output==ROOT or output in ROOT.parents or output.is_relative_to(ROOT/'src') or output.is_relative_to(ROOT/'.git') or output.is_relative_to(install):
        parser.error('output must stay outside original installation, production sources and Git metadata')
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        parser.error('output directory must be new or empty')
    output.mkdir(parents=True,exist_ok=True)
    report={'status':'running','source_parent':git_output('rev-parse','HEAD'),'driver_sha256':sha256(Path(__file__)),
        'validator_sha256':sha256(ROOT/'tools/tests/profile_actor_setanim_transaction.py'),
        'pilot_only':options.pilot_only,'environment':{'os':platform.platform(),'cpu':platform.processor()},
        'scope':'same E0015 full-layout typed Invoke/Core component on original ATR2078/five clips; controlled current/controller/frame/resources; no full GAME tick, campaign or VM/Session marshalling',
        'measurement':'whole direct child process CPU, wall, peak memory; startup/prefill/final cleanup included; original PK3 preparation outside measured child',
        'predeclared_gate':{'median_cpu_delta_percent_maximum_each_cell':-5,'minimum_candidate_wins_each_cell':6,
            'pairs_each_cell':8,'minimum_cpu_seconds_each_variant':1,'architectural_only_fallback':False},
        'binaries':[],'pairs':[],'resource_inputs':[]}
    manifests={}
    try:
        api=windows_api()
        for variant in ('control','candidate'):
            binary=getattr(options,variant);path=binary.parent/'actor-setanim-source-manifest.json'
            manifest=json.loads(path.read_text(encoding='utf-8'));manifests[variant]=manifest
            if (manifest.get('configuration')!='quiet' or manifest.get('timing') is not True
                    or manifest.get('profiling') is not False or manifest.get('detail') is not False):
                raise ValueError('Comparison requires actual quiet configuration manifests')
            report['binaries'].append({'variant':variant,'path':str(binary),'sha256':sha256(binary),
                'manifest':str(path),'manifest_sha256':sha256(path),'build_id':manifest['build_id']})
        cells=[(mode,actors) for actors in (1,32) for mode in ('ordinary','specialized')]
        with prepare_setanim_assets(options.main,output,report) as cwd:
            for repeat in range(1 if options.pilot_only else 8):
                for mode,actors in cells if repeat%2==0 else reversed(cells):
                    pair={'pair':repeat+1,'mode':mode,'actors':actors,'queries':options.queries,
                        'order':['control','candidate'] if repeat%2==0 else ['candidate','control']}
                    report['pairs'].append(pair)
                    for variant in pair['order']:
                        step=measure([str(getattr(options,variant)),'benchmark',str(options.queries),mode,str(actors),'127','0'],
                            output,f'pair-{repeat+1:02d}-{mode}-{actors}-{variant}',api,cwd=cwd)
                        pair[variant]=step
                        if step['exit_code'] or Path(step['stderr']).stat().st_size:
                            raise RuntimeError('Native comparison failed or wrote stderr; see retained logs')
                        text=Path(step['stdout']).read_text(encoding='utf-8')
                        step.update(validate_workload(text,options.queries,mode,actors))
                        profile=one_json(text,'SETANIM_PROFILE ');detail=one_json(text,'SETANIM_DETAIL ')
                        step.update(profile=profile,detail=detail)
                        build_id=manifests[variant]['build_id']
                        extra=validate_detail(detail,profile,'quiet',options.queries,mode,actors,127,0,build_id)
                        validate_profile(profile,'quiet',options.queries,mode,actors,127,0,build_id,extra)
                        if step['cpu_seconds']<1:raise ValueError('Native process is too short; increase fixed workload in a new pilot')
                    if pair['control']['receipt']!=pair['candidate']['receipt'] or pair['control']['layout']!=pair['candidate']['layout']:
                        raise ValueError('Control/candidate workload or layout differs')
                    pair['cpu_delta_percent']=(pair['candidate']['cpu_seconds']/pair['control']['cpu_seconds']-1)*100
                    pair['wall_delta_percent']=(pair['candidate']['wall_seconds']/pair['control']['wall_seconds']-1)*100
        for binary in report['binaries']:
            if sha256(Path(binary['path']))!=binary['sha256'] or sha256(Path(binary['manifest']))!=binary['manifest_sha256']:
                raise ValueError('Binary or manifest changed during comparison')
        report['summary']=[]
        for mode,actors in cells:
            rows=[p for p in report['pairs'] if p['mode']==mode and p['actors']==actors]
            cpu=statistics.median(p['cpu_delta_percent'] for p in rows)
            wins=sum(p['candidate']['cpu_seconds']<p['control']['cpu_seconds'] for p in rows)
            ties=sum(p['candidate']['cpu_seconds']==p['control']['cpu_seconds'] for p in rows)
            report['summary'].append({'mode':mode,'actors':actors,'pairs':len(rows),'queries':options.queries,
                'median_cpu_delta_percent':cpu,'median_wall_delta_percent':statistics.median(p['wall_delta_percent'] for p in rows),
                'cpu_delta_minimum_percent':min(p['cpu_delta_percent'] for p in rows),'cpu_delta_maximum_percent':max(p['cpu_delta_percent'] for p in rows),
                'candidate_wins':wins,'ties':ties,'candidate_losses':len(rows)-wins-ties,
                'median_control_cpu_us_per_operation':statistics.median(p['control']['cpu_seconds']*1e6/options.queries for p in rows),
                'median_candidate_cpu_us_per_operation':statistics.median(p['candidate']['cpu_seconds']*1e6/options.queries for p in rows),
                'minimum_cpu_seconds_each_variant':min(p[v]['cpu_seconds'] for p in rows for v in ('control','candidate')),
                'peak_working_set_bytes':{v:max(p[v]['peak_working_set_bytes'] for p in rows) for v in ('control','candidate')},
                'speed_gate_passed':len(rows)==8 and cpu<=-5 and wins>=6})
        report['speed_gate_passed']=all(row['speed_gate_passed'] for row in report['summary'])
        report['decision']='CALIBRATED' if options.pilot_only else 'PERFORMANCE_GATE_PASSED' if report['speed_gate_passed'] else 'REJECT'
        report['status']='passed'
    except BaseException as error:
        report.update(status='failed',error=f'{type(error).__name__}: {error}');print(report['error'],file=sys.stderr)
    finally:(output/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f"{report['status'].upper()} {output/'report.json'}")
    return 0 if report['status']=='passed' else 1


if __name__=='__main__':sys.exit(main())
