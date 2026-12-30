"""Paired quiet/profiled overhead and raw native-pipeline attribution.

Eight repeats per cell alternate A/B and B/A, with changing sampling offset.
QPC categories are wall durations; process CPU is only an overhead gate.
"""
import argparse
import json
from pathlib import Path
import platform
import statistics
import sys

from native_game_stance_session_assets import prepare_stance_session_assets
from native_game_resource_suites import validate_main
from run_actor_stance_native_profile_test import validate_benchmark_output
from run_native_game_runtime import ROOT,git_output,measure,require_x86,sha256,windows_api

CATEGORIES=('dispatch','stack_arg_expand','invoke_self','game_self','current','outside_native','bookkeeping')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--quiet',type=Path,required=True);p.add_argument('--profiled',type=Path,required=True)
    p.add_argument('--main',type=Path,required=True);p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--queries',type=int,default=65536);p.add_argument('--period',type=int,default=127);p.add_argument('--pilot-only',action='store_true')
    a=p.parse_args()
    if not 128<=a.queries<=1000000 or a.queries%128 or not 1<=a.period<=1024:p.error('queries must be a multiple of128 in128..1000000; period1..1024')
    if any(not any(b%a.period==repeat%a.period for b in range(1,a.queries//64-1)) for repeat in range(1 if a.pilot_only else 8)):
        p.error('Every requested sampling offset needs at least one steady batch')
    for k in ('quiet','profiled'):setattr(a,k,getattr(a,k).resolve());require_x86(getattr(a,k))
    try:a.main=validate_main(a.main)
    except ValueError as e:p.error(str(e))
    out=a.output_dir.resolve()
    if out==ROOT or out in ROOT.parents or out.is_relative_to(ROOT/'src') or out.is_relative_to(ROOT/'.git') or out.is_relative_to(a.main.parent):p.error('output must stay outside original installation,production andGit roots')
    if out.exists() and (not out.is_dir() or any(out.iterdir())):p.error('output directory must be new or empty')
    out.mkdir(parents=True,exist_ok=True)
    report={'schema':1,'status':'running','source_parent':git_output('rev-parse','HEAD'),'production_src_tree':git_output('rev-parse','HEAD:src'),
        'driver_sha256':sha256(Path(__file__)),'validator_sha256':sha256(ROOT/'tools/tests/run_actor_stance_native_profile_test.py'),
        'queries':a.queries,'period':a.period,'pilot_only':a.pilot_only,
        'environment':{'os':platform.platform(),'cpu':platform.processor()},
        'scope':'same E0021 actual caller8cells/64batch/50ms/normalbudgets; sampled steady public-advance envelope, no first/last batch; generated source hooks with reverseproof',
        'measurement':'wholechild CPU/wall/memory including setup/cleanup for overhead; raw QPC wall exclusivecategories incloutside/bookkeeping; no correctedCPU or fullGameTick claim',
        'gate':{'pairs_each_cell':8,'median_cpu_overhead_maximum_percent':5,'minimum_cpu_seconds_each_child':1,'largest_stability_minimum':6,'raw_qpc_is_wall':True},
        'binaries':[],'pairs':[],'resource_inputs':[]}
    try:
        api=windows_api();manifests={}
        for variant in ('quiet','profiled'):
            binary=getattr(a,variant);path=binary.parent/'actor-stance-native-profile-source-manifest.json'
            m=json.loads(path.read_text(encoding='utf-8'));manifests[variant]=m
            if m.get('profiling') is not (variant=='profiled') or m.get('asan') is not False:raise ValueError('Wrong quiet/profiled source configuration')
            report['binaries'].append({'variant':variant,'path':str(binary),'sha256':sha256(binary),'manifest':str(path),'manifest_sha256':sha256(path),'build_id':m['build_id']})
        cells=[(mode,actors,vm) for actors in (1,32) for mode in ('read','setter') for vm in ('legacy','stack')]
        with prepare_stance_session_assets(a.main,out,report) as cwd:
            for repeat in range(1 if a.pilot_only else 8):
                offset=repeat%a.period
                for mode,actors,vm in cells if repeat%2==0 else reversed(cells):
                    pair={'pair':repeat+1,'mode':mode,'actors':actors,'vm':vm,'queries':a.queries,'period':a.period,'offset':offset,'order':['quiet','profiled'] if repeat%2==0 else ['profiled','quiet']}
                    report['pairs'].append(pair)
                    for variant in pair['order']:
                        step=measure([str(getattr(a,variant)),'benchmark',str(a.queries),mode,str(actors),vm,str(a.period),str(offset)],out,f'pair-{repeat+1:02d}-{mode}-{actors}-{vm}-{variant}',api,cwd=cwd)
                        pair[variant]=step
                        if step['exit_code'] or Path(step['stderr']).stat().st_size:raise RuntimeError('Native profiler child failed or wrote stderr; retained logs')
                        step['validation']=validate_benchmark_output(Path(step['stdout']).read_text(encoding='utf-8'),a.queries,mode,actors,vm,variant=='profiled',a.period,offset,manifests[variant]['build_id'])
                        if step['cpu_seconds']<1:raise ValueError('CPU interval below1s; calibrate separately before formal series')
                    q=pair['quiet']['validation']['workload']['result'];r=pair['profiled']['validation']['workload']['result']
                    if {k:v for k,v in q.items() if k!='build_id'}!={k:v for k,v in r.items() if k!='build_id'}:raise ValueError('Quiet/profiled workload differs')
                    pair['cpu_overhead_percent']=(pair['profiled']['cpu_seconds']/pair['quiet']['cpu_seconds']-1)*100
                    profile=pair['profiled']['validation']['profile'];ticks=profile['category_ticks']
                    tied=[k for k in CATEGORIES if ticks[k]==max(ticks.values())]
                    pair['largest']=tied[0] if len(tied)==1 else None;pair['largest_ties']=tied if len(tied)>1 else []
                    pair['category_ns_per_sampled_call']={k:ticks[k]*1e9/profile['frequency']/(profile['samples']*64) for k in CATEGORIES}
        for b in report['binaries']:
            if sha256(Path(b['path']))!=b['sha256'] or sha256(Path(b['manifest']))!=b['manifest_sha256']:raise ValueError('Measured binary or manifest changed')
        if sha256(ROOT/'tools/tests/run_actor_stance_native_profile_test.py')!=report['validator_sha256']:raise ValueError('Validator changed during series')
        report['summary']=[]
        for mode,actors,vm in cells:
            rows=[r for r in report['pairs'] if (r['mode'],r['actors'],r['vm'])==(mode,actors,vm)]
            overhead=statistics.median(r['cpu_overhead_percent'] for r in rows)
            wins={k:sum(r['largest']==k for r in rows) for k in CATEGORIES};largest=max(CATEGORIES,key=lambda k:wins[k])
            report['summary'].append({'mode':mode,'actors':actors,'vm':vm,'pairs':len(rows),'median_cpu_overhead_percent':overhead,
                'minimum_cpu_seconds':min(r[v]['cpu_seconds'] for r in rows for v in ('quiet','profiled')),
                'median_category_ns_per_sampled_call':{k:statistics.median(r['category_ns_per_sampled_call'][k] for r in rows) for k in CATEGORIES},
                'largest_counts':wins,'largest':largest,'largest_stable':wins[largest]>=6,
                'overhead_gate_passed':len(rows)==8 and overhead<=5,
                'peak_working_set_bytes':{v:max(r[v]['peak_working_set_bytes'] for r in rows) for v in ('quiet','profiled')}})
        gate=all(r['overhead_gate_passed'] for r in report['summary'])
        stable=all(r['largest_stable'] for r in report['summary'])
        eligible=[]
        for mode in ('read','setter'):
            stack=[r for r in report['summary'] if r['mode']==mode and r['vm']=='stack']
            if len(stack)==2 and all(r['largest_stable'] for r in stack) and stack[0]['largest']==stack[1]['largest'] and stack[0]['largest'] not in ('outside_native','bookkeeping'):
                eligible.append({'mode':mode,'category':stack[0]['largest'],'actors':[1,32]})
        decision=('CALIBRATED' if a.pilot_only else 'REJECT_OVERHEAD' if not gate else
                  'INCONCLUSIVE_UNSTABLE' if not stable else
                  'ACCEPTED_NATIVE_REGION_EVIDENCE' if eligible else 'NO_NATIVE_COST_PROOF')
        report.update(status='passed',overhead_gate_passed=gate,stability_gate_passed=stable,
            eligible_native_regions=eligible,decision=decision,
            implementation_gate='Requires separate exact redundancy/lifetime/callback proof and control/candidate acceptance; this experiment changes no production code')
    except BaseException as e:
        report.update(status='failed',error=f'{type(e).__name__}: {e}');print(report['error'],file=sys.stderr)
    finally:(out/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f"{report['status'].upper()} {out/'report.json'}")
    return 0 if report['status']=='passed' else 1


if __name__=='__main__':sys.exit(main())
