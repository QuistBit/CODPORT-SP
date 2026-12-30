"""Adversarial E0022 validation. Run outside active CPU measurement.

No production/test-source mutation. Uses final retained binaries/logs, mutates
only in-memory receipts, and exercises driver failure persistence/asset cleanup.
"""
import argparse
import copy
import hashlib
import importlib
import json
from pathlib import Path
import subprocess
import sys
import traceback


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def replace_receipt(text,prefix,change):
    lines=text.splitlines();indexes=[i for i,line in enumerate(lines) if line.startswith(prefix)]
    if len(indexes)!=1:raise ValueError("Expected one receipt for mutation")
    index=indexes[0];value=json.loads(lines[index][len(prefix):]);change(value);lines[index]=prefix+json.dumps(value,separators=(',',':'))
    return '\n'.join(lines)+'\n'


def find_log(folder):
    for path in sorted(folder.glob('*.stdout.log')):
        text=path.read_text(encoding='utf-8')
        if 'STANCE_NATIVE_CLOCK_TEST ' in text and 'PASS actor stance native profile cells=8 semantic=22' in text:return path,text
    raise ValueError('No final composite log in '+str(folder))


def first_cell(text):
    lines=text.splitlines();starts=[i for i,line in enumerate(lines) if line.startswith('R243 STANCE_SESSION_BOUND ')]
    return '\n'.join(lines[starts[0]:starts[1]])+'\n'


def walk_cwds(value):
    if isinstance(value,dict):
        if 'cwd' in value and 'log_directory' in value:yield value['cwd']
        for nested in value.values():yield from walk_cwds(nested)
    elif isinstance(value,list):
        for nested in value:yield from walk_cwds(nested)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--build-root',type=Path,required=True)
    parser.add_argument('--main',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--scratch',type=Path,required=True,help='new/empty directory outside active CPU measurements')
    parser.add_argument('--allow-native',action='store_true',help='run outside active CPU measurement; starts real child processes')
    args=parser.parse_args()
    if not args.allow_native:parser.error('Native/driver protocol requires --allow-native outside active CPU measurement')
    repo=args.repo.resolve();build=args.build_root.resolve();scratch=args.scratch.resolve()
    if scratch.exists() and any(scratch.iterdir()):parser.error('Scratch runs directory must be new or empty')
    scratch.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(repo/'tools/tests'))
    validator=importlib.import_module('run_actor_stance_native_profile_test')
    driver=importlib.import_module('profile_actor_stance_native')
    runtime=importlib.import_module('run_native_game_runtime')
    report={'schema':1,'status':'running','source_parent':runtime.git_output('rev-parse','HEAD'),
            'script_sha256':sha(__file__),'validator_sha256':sha(repo/'tools/tests/run_actor_stance_native_profile_test.py'),
            'driver_sha256':sha(repo/'tools/tests/profile_actor_stance_native.py'),'positive':[],'negative':[],'native_cli':[],'driver_failures':[]}
    try:
        ppath,ptext=find_log(build/'profiled');qpath,qtext=find_log(build/'cpu-quiet')
        report['input_logs']=[{'path':str(path),'sha256':sha(path)} for path in (ppath,qpath)]
        for name,text in (('profiled',ptext),('cpu-quiet',qtext)):
            value=validator.validate_output(text);report['positive'].append({'name':name,'cells':len(value['cells']),'selftest':value['selftest'],'clock_test':value['clock_test']})
        pcell,qcell=first_cell(ptext),first_cell(qtext)
        pobj=validator.bench.one(pcell,'STANCE_NATIVE_PROFILE ');qobj=validator.bench.one(qcell,'STANCE_NATIVE_PROFILE ')
        def validate(text,enabled=True):
            original=pobj if enabled else qobj
            return validator.validate_benchmark_output(text,256,'read',1,'legacy',enabled,127,1,original['build_id'])
        validate(pcell);validate(qcell,False)
        def refused(name,callback):
            try:callback()
            except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError) as error:
                report['negative'].append({'name':name,'refused':True,'error':type(error).__name__+': '+str(error)});return
            raise RuntimeError('Adversarial receipt accepted: '+name)
        def mutation(name,prefix,change,text=pcell,enabled=True,composite=False):
            modified=replace_receipt(text,prefix,change)
            refused(name,lambda:validator.validate_output(modified) if composite else validate(modified,enabled))
        prefix='STANCE_NATIVE_PROFILE '
        changes={
            'enabled_mismatch':lambda r:r.update(enabled=False),
            'configuration_mismatch':lambda r:r.update(configuration='cpu-quiet'),
            'build_id_mismatch':lambda r:r.update(build_id='0'*64),
            'schema_bool':lambda r:r.update(schema=True),
            'period_mismatch':lambda r:r.update(period=251),
            'offset_bool':lambda r:r.update(offset=True),
            'iterations_mismatch':lambda r:r.update(iterations=384),
            'actor_count_mismatch':lambda r:r.update(actors=32),
            'vm_mismatch':lambda r:r.update(vm='stack'),
            'mode_mismatch':lambda r:r.update(mode='setter'),
            'sample_count_mismatch':lambda r:r.update(samples=r['samples']+1),
            'first_batch_included':lambda r:r.update(batch_ordinals=[0]),
            'last_batch_included':lambda r:r.update(batch_ordinals=[3]),
            'duplicate_batch':lambda r:r.update(batch_ordinals=[1,1],samples=2),
            'owner_count_mismatch':lambda r:r.update(per_owner_counts=[65]),
            'owner_count_bool':lambda r:r.update(per_owner_counts=[True]),
            'dispatch_entry_missing':lambda r:r['entry_counts'].update(dispatch=63),
            'legacy_arg_entry':lambda r:r['entry_counts'].update(stack_arg_expand=64),
            'invoke_entry_missing':lambda r:r['entry_counts'].update(invoke_self=63),
            'game_entry_missing':lambda r:r['entry_counts'].update(game_self=63),
            'current_entry_missing':lambda r:r['entry_counts'].update(current=1343),
            'root_entry_extra':lambda r:r['entry_counts'].update(outside_native=2),
            'bookkeeping_entry_extra':lambda r:r['entry_counts'].update(bookkeeping=r['entry_counts']['bookkeeping']+1),
            'tick_partition_mismatch':lambda r:r['category_ticks'].update(current=r['category_ticks']['current']+1),
            'negative_tick':lambda r:r['category_ticks'].update(dispatch=-1),
            'float_tick':lambda r:r['category_ticks'].update(dispatch=1.0),
            'bool_tick':lambda r:r['category_ticks'].update(dispatch=True),
            'total_mismatch':lambda r:r.update(total_ticks=r['total_ticks']+1),
            'physical_read_mismatch':lambda r:r.update(qpc_reads=r['qpc_reads']+4),
            'physical_read_bool':lambda r:r.update(qpc_reads=True),
            'open_depth':lambda r:r.update(final_depth=1),
            'wrong_max_depth':lambda r:r.update(max_depth=4),
            'clock_failure':lambda r:r.update(clock_failures=1),
            'clock_nonmonotonic':lambda r:r.update(monotonic=False),
            'balance_false':lambda r:r.update(balanced=False),
            'zero_frequency':lambda r:r.update(frequency=0),
            'unknown_category':lambda r:r['category_ticks'].update(invented=0),
            'unknown_field':lambda r:r.update(invented=0),
        }
        for name,change in changes.items():mutation(name,prefix,change)
        for name,change in {
            'quiet_frequency':lambda r:r.update(frequency=1),
            'quiet_read':lambda r:r.update(qpc_reads=1),
            'quiet_owner':lambda r:r.update(per_owner_counts=[1]),
            'quiet_category':lambda r:r['category_ticks'].update(dispatch=1),
        }.items():mutation(name,prefix,change,qcell,False)
        work='STANCE_SESSION_BENCHMARK '
        for name,change in {
            'work_checksum':lambda r:r.update(checksum=r['checksum']+1),
            'work_accepted':lambda r:r.update(accepted=255),
            'work_mask':lambda r:r.update(final_masks=[3]),
            'work_mask_bool':lambda r:r.update(final_masks=[True]),
            'work_build':lambda r:r.update(build_id='1'*64),
            'work_configuration':lambda r:r.update(configuration='profiled'),
        }.items():mutation(name,work,change)
        mutation('hot_observer_write','STANCE_SESSION_BENCH_COUNTERS ',lambda r:r.update(queries=1))
        for name,text in (
            ('missing_bind','\n'.join(line for line in pcell.splitlines() if not line.startswith('R243 STANCE_SESSION_BOUND '))),
            ('missing_profile','\n'.join(line for line in pcell.splitlines() if not line.startswith(prefix))),
            ('duplicate_profile',pcell+'\n'+next(line for line in pcell.splitlines() if line.startswith(prefix))),
            ('duplicate_workload',pcell+'\n'+next(line for line in pcell.splitlines() if line.startswith(work))),
        ):refused(name,lambda text=text:validate(text))
        mutation('semantic_timer_not_executed','STANCE_NATIVE_SELFTEST ',lambda r:r.update(current_entries=1),ptext,True,True)
        mutation('semantic_timer_depth_open','STANCE_NATIVE_SELFTEST ',lambda r:r.update(final_depth=1),ptext,True,True)
        mutation('clock_selftest_fake_qpc','STANCE_NATIVE_CLOCK_TEST ',lambda r:r.update(actual_qpc_reads=1),ptext,True,True)
        mutation('clock_selftest_casecount','STANCE_NATIVE_CLOCK_TEST ',lambda r:r.update(cases=3),ptext,True,True)
        mutation('clock_selftest_schema_bool','STANCE_NATIVE_CLOCK_TEST ',lambda r:r.update(schema=True),ptext,True,True)
        for name,profile,period,offset in (('profiling_int',1,127,1),('period_bool',True,True,0),('offset_bool',True,127,True),('period_zero',True,0,0)):
            refused(name,lambda profile=profile,period=period,offset=offset:validator.validate_benchmark_output(pcell,256,'read',1,'legacy',profile,period,offset,pobj['build_id']))
        binary=build/'profiled/actor-stance-native-profile.exe';quiet=build/'cpu-quiet/actor-stance-native-profile.exe'
        report['binaries']=[{'path':str(path),'sha256':sha(path)} for path in (binary,quiet)]
        badargs=[['garbage'],['benchmark'],['benchmark','0','read','1','legacy','127','1'],['benchmark','64','read','1','legacy','127','1'],
                 ['benchmark','256','read','2','legacy','127','1'],['benchmark','256','bad','1','legacy','127','1'],['benchmark','256','read','1','gpu','127','1'],
                 ['benchmark','256','read','1','legacy','0','0'],['benchmark','256','read','1','legacy','127','127'],['benchmark','256','read','1','legacy','-1','0'],
                 ['benchmark','1000001','read','1','legacy','127','1']]
        for i,arguments in enumerate(badargs):
            command=[str(binary),*arguments];run=subprocess.run(command,cwd=scratch,capture_output=True,timeout=30)
            if run.returncode!=2 or run.stdout or run.stderr:raise RuntimeError('Wrong native CLI guard: '+repr(arguments))
            report['native_cli'].append({'command':command,'exit_code':run.returncode,'stdout_bytes':len(run.stdout),'stderr_bytes':len(run.stderr)})
        wrapper=scratch/'stderr_child.py';wrapper.write_text("import subprocess,sys\nr=subprocess.run(sys.argv[1:])\nsys.stderr.write('protocol stderr sentinel\\n')\nraise SystemExit(r.returncode)\n")
        for scenario in ('wrong_zero_exit','real_stderr'):
            out=scratch/scenario;original_measure=driver.measure;oldargv=sys.argv[:];intercepted=[]
            def observed_measure(command,directory,label,api,*,cwd=None):
                actual=[str(command[0])] if scenario=='wrong_zero_exit' else [sys.executable,'-B',str(wrapper),*map(str,command)]
                step=original_measure(actual,directory,label,api,cwd=cwd);intercepted.append(step);return step
            driver.measure=observed_measure
            sys.argv=['profile_actor_stance_native.py','--quiet',str(quiet),'--profiled',str(binary),'--main',str(args.main.resolve()),'--output-dir',str(out),'--queries','256','--period','1','--pilot-only']
            try:exit_code=driver.main()
            finally:driver.measure=original_measure;sys.argv=oldargv
            saved=json.loads((out/'report.json').read_text())
            if exit_code!=1 or saved['status']!='failed' or len(intercepted)!=1 or intercepted[0]['exit_code']!=0:raise RuntimeError('Driver false success/failure not persisted: '+scenario)
            if scenario=='real_stderr' and not Path(intercepted[0]['stderr']).stat().st_size:raise RuntimeError('No real child stderr generated')
            contexts=list(walk_cwds(saved))
            if not contexts or any(Path(path).exists() for path in contexts):raise RuntimeError('Private asset cwd survived driver failure')
            report['driver_failures'].append({'scenario':scenario,'driver_exit_code':exit_code,'status':saved['status'],'error':saved['error'],'actual_step':intercepted[0],
                                             'report':str(out/'report.json'),'report_sha256':sha(out/'report.json'),'private_cwds_removed':contexts})
        if any(sha(row['path'])!=row['sha256'] for row in report['binaries']):raise RuntimeError('Final binary changed during protocol')
        report['status']='passed';report['negative_count']=len(report['negative'])
    except BaseException as error:
        report.update(status='failed',error=type(error).__name__+': '+str(error),traceback=traceback.format_exc());raise
    finally:
        args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('PASS protocol negatives='+str(len(report['negative']))+' native_cli='+str(len(report['native_cli']))+' driver_failures='+str(len(report['driver_failures'])))


if __name__=='__main__':main()
