"""Finite paired CPU experiment of a private ExactCurrent source candidate.

Same accepted E0021 actual caller workload; no hot timer/counter observations.
Whole-child CPU/wall/memory include setup, script work and cleanup. No full-tick
or original-engine equivalence follows from these component measurements.
"""
import argparse
import json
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
    for name in ('control','candidate','main','output-dir'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--queries',type=int,default=65536);p.add_argument('--pilot-only',action='store_true')
    a=p.parse_args()
    if not 128<=a.queries<=1000000 or a.queries%128:p.error('queries must be a multiple of128 in128..1000000')
    for name in ('control','candidate'):setattr(a,name,getattr(a,name).resolve());require_x86(getattr(a,name))
    try:a.main=validate_main(a.main)
    except ValueError as e:p.error(str(e))
    out=a.output_dir.resolve()
    if out==ROOT or out in ROOT.parents or out.is_relative_to(ROOT/'src') or out.is_relative_to(ROOT/'.git') or out.is_relative_to(a.main.parent):p.error('output must stay outside original installation,production andGit roots')
    if out.exists() and (not out.is_dir() or any(out.iterdir())):p.error('output directory must be new or empty')
    out.mkdir(parents=True,exist_ok=True)
    report={'schema':1,'status':'running','source_parent':git_output('rev-parse','HEAD'),
        'driver_sha256':sha256(Path(__file__)),'validator_sha256':sha256(ROOT/'tools/tests/run_actor_stance_session_bench_test.py'),
        'queries':a.queries,'pilot_only':a.pilot_only,
        'environment':{'os':platform.platform(),'cpu':platform.processor()},
        'scope':'same E0021 actual Session/VM/Sessionquery/Game stance,8cells,64calls/batch,wait0.05,normal50msadvances/budgets,controlled entity/resource/cert leaves',
        'measurement':'whole direct child CPU,wall,peak memory includes startup/catalog parsing/script compile/priming/checksum/advances/final oracle/cleanup; PK3 preparation outside child',
        'gate':{'pairs_each_cell':8,'stack_median_cpu_change_maximum_percent':-3,'stack_minimum_cpu_wins':6,
            'legacy_median_cpu_change_maximum_percent':2,'candidate_peak_working_set_maximum_extra_bytes':1048576,'minimum_cpu_seconds_each_child':1},
        'binaries':[],'pairs':[],'resource_inputs':[]}
    try:
        api=windows_api();manifests={}
        for variant in ('control','candidate'):
            binary=getattr(a,variant);path=binary.parent/'actor-stance-session-bench-source-manifest.json'
            m=json.loads(path.read_text(encoding='utf-8'));manifests[variant]=m
            if m.get('timing') is not True or m.get('asan') is not False or m.get('configuration')!='cpu-quiet':raise ValueError('Use actual observation-free CPU-quiet manifests')
            report['binaries'].append({'variant':variant,'path':str(binary),'sha256':sha256(binary),'manifest':str(path),'manifest_sha256':sha256(path),'build_id':m['build_id']})
        if a.control==a.candidate:raise ValueError('Control and candidate must be distinct binaries')
        sources={v:{r['path'].replace('\\','/'):r['sha256'] for r in manifests[v]['sources']} for v in ('control','candidate')}
        if sources['control'].keys()!=sources['candidate'].keys() or manifests['control']['compiler']!=manifests['candidate']['compiler']:raise ValueError('Control/candidate source inventory or compiler differs')
        changed={path for path in sources['control'] if sources['control'][path]!=sources['candidate'][path]}
        if changed!={'src/game/cod1_gsc/stance-vm.inc'}:raise ValueError('Exactly the declared private stance VM source must differ')
        report['production_source_comparison']={'changed_sources':sorted(changed),'control_sha256':sources['control'][next(iter(changed))],'candidate_sha256':sources['candidate'][next(iter(changed))]}
        cells=[(mode,actors,vm) for actors in (1,32) for mode in ('read','setter') for vm in ('legacy','stack')]
        with prepare_stance_session_assets(a.main,out,report) as cwd:
            for repeat in range(1 if a.pilot_only else 8):
                for mode,actors,vm in cells if repeat%2==0 else reversed(cells):
                    pair={'pair':repeat+1,'mode':mode,'actors':actors,'vm':vm,'queries':a.queries,'order':['control','candidate'] if repeat%2==0 else ['candidate','control']}
                    report['pairs'].append(pair)
                    for variant in pair['order']:
                        step=measure([str(getattr(a,variant)),'benchmark',str(a.queries),mode,str(actors),vm],out,f'pair-{repeat+1:02d}-{mode}-{actors}-{vm}-{variant}',api,cwd=cwd)
                        pair[variant]=step
                        if step['exit_code'] or Path(step['stderr']).stat().st_size:raise RuntimeError('Actual native benchmark failed or wrote stderr; retained logs')
                        step['validation']=validate_benchmark_output(Path(step['stdout']).read_text(encoding='utf-8'),a.queries,mode,actors,vm,True,manifests[variant]['build_id'])
                        if step['cpu_seconds']<1:raise ValueError('CPU interval below1s; calibrate separately before formal series')
                    c=pair['control']['validation'];r=pair['candidate']['validation']
                    if {k:v for k,v in c['result'].items() if k!='build_id'}!={k:v for k,v in r['result'].items() if k!='build_id'} or c['counters']!=r['counters']:raise ValueError('Control/candidate workload differs')
                    pair['cpu_change_percent']=(pair['candidate']['cpu_seconds']/pair['control']['cpu_seconds']-1)*100
        for b in report['binaries']:
            if sha256(Path(b['path']))!=b['sha256'] or sha256(Path(b['manifest']))!=b['manifest_sha256']:raise ValueError('Measured binary or manifest changed')
        if sha256(ROOT/'tools/tests/run_actor_stance_session_bench_test.py')!=report['validator_sha256']:raise ValueError('Validator changed during series')
        report['summary']=[]
        for mode,actors,vm in cells:
            rows=[r for r in report['pairs'] if (r['mode'],r['actors'],r['vm'])==(mode,actors,vm)]
            delta=statistics.median(r['cpu_change_percent'] for r in rows);wins=sum(r['cpu_change_percent']<0 for r in rows)
            peaks={v:max(r[v]['peak_working_set_bytes'] for r in rows) for v in ('control','candidate')}
            speed=len(rows)==8 and (delta<=-3 and wins>=6 if vm=='stack' else delta<=2)
            memory=peaks['candidate']<=peaks['control']+1048576
            report['summary'].append({'mode':mode,'actors':actors,'vm':vm,'pairs':len(rows),'median_cpu_change_percent':delta,'cpu_wins':wins,
                'minimum_cpu_seconds':min(r[v]['cpu_seconds'] for r in rows for v in ('control','candidate')),
                'median_cpu_us_per_operation':{v:statistics.median(r[v]['cpu_seconds']*1e6/a.queries for r in rows) for v in ('control','candidate')},
                'median_wall_us_per_operation':{v:statistics.median(r[v]['wall_seconds']*1e6/a.queries for r in rows) for v in ('control','candidate')},
                'peak_working_set_bytes':peaks,'peak_pagefile_bytes':{v:max(r[v]['peak_pagefile_bytes'] for r in rows) for v in ('control','candidate')},
                'cpu_gate_passed':speed,'memory_gate_passed':memory})
        cpu=all(r['cpu_gate_passed'] for r in report['summary']);memory=all(r['memory_gate_passed'] for r in report['summary'])
        report.update(status='passed',cpu_gate_passed=cpu,memory_gate_passed=memory,
            decision='CALIBRATED' if a.pilot_only else 'ACCEPTED_PERFORMANCE' if cpu and memory else 'REJECT_PERFORMANCE',
            implementation_gate='Performance only; exact semantic/source/callback/ASan acceptance and full module/graph validation required before production acceptance')
    except BaseException as e:
        report.update(status='failed',error=f'{type(e).__name__}: {e}');print(report['error'],file=sys.stderr)
    finally:(out/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f"{report['status'].upper()} {out/'report.json'}")
    return 0 if report['status']=='passed' else 1


if __name__=='__main__':sys.exit(main())
