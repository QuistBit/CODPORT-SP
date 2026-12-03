"""Adversarial bounded Look baseline protocol. Run outside CPU measurement.

No frozen fixture, production, driver or retained binary is edited. Mutations
are in-memory receipts or a private scratch manifest copy. Real children prove
CLI refusal, actual exit-zero wrong protocol, stderr refusal and asset cleanup.
"""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import traceback


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows(text,prefix):return [line for line in text.splitlines() if line.startswith(prefix)]


def change_receipt(text,prefix,change,index=0):
    lines=text.splitlines();indexes=[i for i,line in enumerate(lines) if line.startswith(prefix)]
    if not 0<=index<len(indexes):raise ValueError('Missing receipt mutation anchor')
    at=indexes[index];value=json.loads(lines[at][len(prefix):]);change(value);lines[at]=prefix+json.dumps(value,separators=(',',':'))
    return '\n'.join(lines)+'\n'


def private_paths(value):
    if isinstance(value,dict):
        if 'cwd' in value and 'log_directory' in value:yield value['cwd']
        if 'working_directory' in value and 'temporary_assets_removed' in value:yield value['working_directory']
        for nested in value.values():yield from private_paths(nested)
    elif isinstance(value,list):
        for nested in value:yield from private_paths(nested)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('repo','build-root','main','output','scratch'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--allow-native',action='store_true',help='run outside active CPU measurement; starts actual children')
    a=p.parse_args()
    if not a.allow_native:p.error('Native/driver checks require --allow-native outside active CPU measurement')
    repo=a.repo.resolve();build=a.build_root.resolve();scratch=a.scratch.resolve();output=a.output.resolve()
    installation=a.main.resolve().parent if a.main.name.lower()=='main' else a.main.resolve();protected=(repo/'src',repo/'.git',installation)
    if scratch==repo or scratch in repo.parents or any(scratch==path or scratch.is_relative_to(path) for path in protected):p.error('Scratch inside protected original installation/production/Git')
    if scratch.exists() and (not scratch.is_dir() or any(scratch.iterdir())):p.error('Scratch must be new or empty')
    if output.exists():p.error('Output report must be new')
    if any(output==path or output.is_relative_to(path) for path in protected):p.error('Output inside protected original installation/production/Git')
    scratch.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(repo/'tools/tests'))
    validator=importlib.import_module('run_actor_look_state_test');driver=importlib.import_module('benchmark_actor_look_state');runtime=importlib.import_module('run_native_game_runtime')
    if validator.ROOT.resolve()!=repo or driver.ROOT.resolve()!=repo:raise ValueError('Imported source repo mismatch')
    report={'schema':1,'status':'running','source_parent':runtime.git_output('rev-parse','HEAD'),'script_sha256':sha(__file__),
      'validator_sha256':sha(repo/'tools/tests/run_actor_look_state_test.py'),'driver_sha256':sha(repo/'tools/tests/benchmark_actor_look_state.py'),
      'scope':'typed finite Look24/FP4/layout/native-on/2078 logical names, workload and scoped counters; protocol refusal only, not a performance series',
      'positive':[],'negative':[],'native_cli':[],'driver_failures':[],'manifest_gate':[],'input_logs':[],'binaries':[]}
    try:
        texts={};benchmarks={};manifests={}
        for configuration,count in (('canonical',4),('cpu-quiet',1),('asan',1)):
            folder=build/configuration;manifest_path=folder/'actor-look-state-source-manifest.json';manifest=json.loads(manifest_path.read_text(encoding='utf-8'));manifests[configuration]=manifest
            functional=[];companion=[]
            for path in sorted(folder.glob('*.stdout.log')):
                text=path.read_text(encoding='utf-8')
                if rows(text,'LOOK_STATE_RESULT '):
                    value=validator.validate_output(text);functional.append(text)
                    if (value['result']['build_id'],value['result']['configuration'])!=(manifest['build_id'],manifest['configuration']):raise ValueError('Functional compiled identity mismatch')
                elif rows(text,'LOOK_STATE_BENCHMARK '):
                    receipt=json.loads(rows(text,'LOOK_STATE_BENCHMARK ')[0][len('LOOK_STATE_BENCHMARK '):]);actors=receipt['actors']
                    if type(actors) is not int or actors not in (1,32):raise ValueError('Companion actors malformed')
                    value=validator.validate_benchmark_output(text,128,actors,manifest['timing'],manifest['build_id']);companion.append((actors,text))
                    benchmarks[(configuration,actors)]=text
                else:continue
                report['input_logs'].append({'path':str(path),'sha256':sha(path),'manifest':str(manifest_path),'manifest_sha256':sha(manifest_path)})
            if len(functional)!=count or sorted(actor for actor,_ in companion)!=[1,32]:raise ValueError('Missing final functional/companion logs in '+str(folder))
            texts[configuration]=functional[0];report['positive'].append({'configuration':configuration,'functional_runs':count,'cases_each':24,'fp_rounding_modes':4,'companion_queries':128,'companion_actors':[1,32],'build_id':manifest['build_id']})
            binary=folder/'actor-look-state.exe';report['binaries'].append({'path':str(binary),'sha256':sha(binary)})
        source=texts['canonical'];quiet=benchmarks[('cpu-quiet',1)];counted=benchmarks[('canonical',1)]
        def refused(name,callback):
            try:callback()
            except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError) as error:
                report['negative'].append({'name':name,'refused':True,'error':type(error).__name__+': '+str(error)});return
            raise RuntimeError('Adversarial Look protocol accepted: '+name)
        def functional(name,prefix,change,index=0):refused(name,lambda:validator.validate_output(change_receipt(source,prefix,change,index)))
        result='LOOK_STATE_RESULT ';case='LOOK_STATE_CASE ';layout='LOOK_STATE_LAYOUT ';fp='LOOK_STATE_FP '
        for name,change in {
            'result_schema_bool':lambda r:r.update(schema=True),'result_case_count':lambda r:r.update(cases=23),
            'result_case_count_bool':lambda r:r.update(cases=True),'result_unknown_field':lambda r:r.update(invented=0),
            'result_configuration':lambda r:r.update(configuration='profiled'),'result_build_id':lambda r:r.update(build_id='BAD'),
            'result_core_false':lambda r:r.update(actual_core=False),'result_apply_integer':lambda r:r.update(actual_apply=1),
            'result_outer_invoke_claim':lambda r:r.update(outer_invoke=True),'result_names_float':lambda r:r.update(semantic_names=2078.0),
            'result_names_wrong':lambda r:r.update(semantic_names=2077),
        }.items():functional(name,result,change)
        for name,change in {
            'layout_request_wrong':lambda r:r.update(request=583),'layout_request_bool':lambda r:r.update(request=True),
            'layout_look_state':lambda r:r.update(look_state=60),'layout_actor_float':lambda r:r.update(actor=13376.0),
            'layout_entity_wrong':lambda r:r.update(entity=3124),'layout_ordinals':lambda r:r.update(ordinals=2077),
            'layout_name_capacity':lambda r:r.update(name_capacity=2),'layout_native_off':lambda r:r.update(native_on=False),
            'layout_native_integer':lambda r:r.update(native_on=1),
        }.items():functional(name,layout,change)
        for name,change in {
            'fp_cases_bool':lambda r:r.update(cases=True),'fp_cases_wrong':lambda r:r.update(cases=3),
            'fp_rounding_count':lambda r:r.update(rounding_modes=3),'fp_cw_false':lambda r:r.update(cw_preserved=False),
            'fp_mxcsr_integer':lambda r:r.update(mxcsr_preserved=1),'fp_raw_output_false':lambda r:r.update(raw_output=False),
            'fp_whole_transaction_claim':lambda r:r.update(scope='whole_transaction'),
        }.items():functional(name,fp,change)
        for name,change,index in (
            ('case_index_bool',lambda r:r.update(case=True),0),('case_accepted_integer',lambda r:r.update(accepted=1),0),
            ('case_callbacks_wrong',lambda r:r.update(callbacks=1),0),('case_callback_bool',lambda r:r.update(callbacks=True),0),
            ('case_negative_fault',lambda r:r.update(fault_fired=-1),0),('case_missing_refusal',lambda r:r.update(accepted=True),3),
            ('case_revision1_wrong_refusal',lambda r:r.update(accepted=False),9),('case_fp_callback_invented',lambda r:r.update(callbacks=2),23),
        ):functional(name,case,change,index)
        for name,prefix in (('result',result),('case',case),('layout',layout),('fp',fp)):
            lines=rows(source,prefix)
            missing=source.replace(lines[0]+'\n','',1);duplicate=source+lines[0]+'\n'
            refused('missing_'+name,lambda text=missing:validator.validate_output(text));refused('duplicate_'+name,lambda text=duplicate:validator.validate_output(text))
        refused('missing_pass',lambda:validator.validate_output(source.replace('PASS actor Look state','PASS wrong',1)))
        refused('missing_cleanup',lambda:validator.validate_output(source.replace('LOOK_STATE_CLEANUP PASS','LOOK_STATE_CLEANUP missing',1)))
        def validate_benchmark(text,timing=True,n=128,actors=1,build_id=None):
            return validator.validate_benchmark_output(text,n,actors,timing,build_id or manifests['cpu-quiet' if timing else 'canonical']['build_id'])
        def benchmark(name,prefix,change,text=quiet,timing=True):refused(name,lambda:validate_benchmark(change_receipt(text,prefix,change),timing))
        work='LOOK_STATE_BENCHMARK ';counters='LOOK_STATE_COUNTERS ';reconcile='LOOK_STATE_RECONCILE '
        for name,change in {
            'work_schema_bool':lambda r:r.update(schema=True),'work_queries':lambda r:r.update(queries=127),
            'work_actors_bool':lambda r:r.update(actors=True),'work_accepted':lambda r:r.update(accepted=127),
            'work_checksum':lambda r:r.update(checksum=r['checksum']+1),'work_checksum_float':lambda r:r.update(checksum=float(r['checksum'])),
            'work_configuration':lambda r:r.update(configuration='counted'),'work_build_id':lambda r:r.update(build_id='0'*64),
            'work_native_off':lambda r:r.update(native=False),'work_ready_invented':lambda r:r.update(ready=1),
            'work_ordinals':lambda r:r.update(ordinals=2077),'work_semantic_names':lambda r:r.update(semantic_names=2077),
        }.items():benchmark(name,work,change)
        for name,change in {
            'counter_unknown_field':lambda r:r.update(invented=0),'counter_negative_copy_bytes':lambda r:r.update(copy_bytes=-1),
            'counter_bool_copy_calls':lambda r:r.update(copy_calls=True),'quiet_hot_alloc_counter':lambda r:r.update(allocations=1),
            'quiet_hot_clone_counter':lambda r:r.update(clones=1),'quiet_hot_import_counter':lambda r:r.update(imports=1),
        }.items():benchmark(name,counters,change)
        for field in ('clones','pool_hits','dense_validation_calls','dense_validation_rows','callbacks','transactions','accepted','allocations'):
            benchmark('counted_'+field,counters,lambda r,field=field:r.update({field:r[field]+1}),counted,False)
        for field in ('imports','import_rows','pool_misses','journal_stages','ordinary_commits','specialized_commits'):
            benchmark('counted_unexpected_'+field,counters,lambda r,field=field:r.update({field:1}),counted,False)
        for name,change,text,timing in (
            ('reconcile_not_current',lambda r:r.update(revision_current=False),quiet,True),
            ('quiet_reconcile_counter',lambda r:r.update(imports=1),quiet,True),
            ('counted_followup_import_hidden',lambda r:r.update(imports=0),counted,False),
            ('counted_followup_rows',lambda r:r.update(rows=2077),counted,False),
            ('reconcile_actor_bool',lambda r:r.update(actors=True),counted,False),
        ):benchmark(name,reconcile,change,text,timing)
        for name,prefix in (('workload',work),('counters',counters),('reconcile',reconcile)):
            line=rows(quiet,prefix)[0]
            refused('benchmark_missing_'+name,lambda text=quiet.replace(line+'\n','',1):validate_benchmark(text))
            refused('benchmark_duplicate_'+name,lambda text=quiet+line+'\n':validate_benchmark(text))
        refused('protocol_timing_integer',lambda:validator.validate_benchmark_output(quiet,128,1,1,manifests['cpu-quiet']['build_id']))
        refused('protocol_queries_bool',lambda:validate_benchmark(quiet,n=True))
        refused('protocol_actor_bool',lambda:validate_benchmark(quiet,actors=True))
        binary=build/'cpu-quiet/actor-look-state.exe'
        badargs=[['garbage'],['benchmark'],['benchmark','0','1'],['benchmark','32','2'],['benchmark','31','32'],
          ['benchmark','1000001','1'],['benchmark','-1','1'],['benchmark','128','1','extra']]
        for arguments in badargs:
            command=[str(binary),*arguments];run=subprocess.run(command,cwd=scratch,capture_output=True,timeout=30)
            if run.returncode!=2 or run.stdout or run.stderr:raise RuntimeError('Wrong actual CLI refusal: '+repr(arguments))
            report['native_cli'].append({'command':command,'exit_code':run.returncode,'stdout_bytes':len(run.stdout),'stderr_bytes':len(run.stderr)})
        wrapper=scratch/'stderr_child.py';wrapper.write_text("import subprocess,sys\nr=subprocess.run(sys.argv[1:])\nsys.stderr.write('protocol stderr sentinel\\n')\nraise SystemExit(r.returncode)\n",encoding='utf-8')
        def run_driver(out,selected=binary,observer=None):
            oldargv=sys.argv[:];original=driver.measure
            if observer is not None:driver.measure=observer
            sys.argv=['benchmark_actor_look_state.py','--binary',str(selected),'--main',str(a.main.resolve()),'--output-dir',str(out),'--queries','128','--pilot-only']
            try:code=driver.main()
            finally:driver.measure=original;sys.argv=oldargv
            saved=json.loads((out/'report.json').read_text(encoding='utf-8'))
            if code!=1 or saved['status']!='failed':raise RuntimeError('Driver false success/failure not persisted')
            return code,saved
        original_measure=driver.measure
        for scenario in ('wrong_zero_exit','real_stderr'):
            intercepted=[];out=scratch/scenario
            def observed(command,directory,label,api,*,cwd=None):
                actual=[str(command[0])] if scenario=='wrong_zero_exit' else [sys.executable,'-B',str(wrapper),*map(str,command)]
                step=original_measure(actual,directory,label,api,cwd=cwd);intercepted.append(step);return step
            code,saved=run_driver(out,observer=observed)
            if len(intercepted)!=1 or intercepted[0]['exit_code']!=0:raise RuntimeError('Expected exactly one real exit-zero child')
            step=intercepted[0];stdout=Path(step['stdout']).read_text(encoding='utf-8');stderr=Path(step['stderr']).read_bytes()
            if scenario=='wrong_zero_exit':
                if len(rows(stdout,'LOOK_STATE_CASE '))!=24 or 'PASS actor Look state' not in stdout or stderr or 'Missing/duplicate LOOK_STATE_BENCHMARK' not in saved['error']:raise RuntimeError('No real default24 wrong-protocol witness')
            elif b'protocol stderr sentinel' not in stderr or 'wrote stderr' not in saved['error']:raise RuntimeError('No real stderr refusal witness')
            contexts=sorted(set(private_paths(saved)))
            if not contexts or any(Path(path).exists() for path in contexts) or any(row.get('temporary_assets_removed') is not True for row in saved['resource_inputs']):raise RuntimeError('Private original assets survived driver failure')
            report['driver_failures'].append({'scenario':scenario,'driver_exit_code':code,'error':saved['error'],'actual_step':step,'report':str(out/'report.json'),'report_sha256':sha(out/'report.json'),'private_cwds_removed':contexts})
        folder=scratch/'wrong-manifest';folder.mkdir();copied=folder/binary.name;shutil.copy2(binary,copied)
        source=binary.parent/'actor-look-state-source-manifest.json';modified=json.loads(source.read_text());modified['configuration']='counted'
        (folder/source.name).write_text(json.dumps(modified,indent=2)+'\n')
        attempted=[]
        def no_child(*arguments,**keywords):attempted.append(True);raise RuntimeError('Manifest gate admitted a child')
        out=scratch/'manifest-gate-result';code,saved=run_driver(out,copied,no_child)
        if attempted or saved['runs'] or saved['resource_inputs'] or 'manifest' not in saved['error'].lower():raise RuntimeError('Manifest gate failed before-child contract')
        report['manifest_gate'].append({'scenario':'cpuquiet_config_mismatch','driver_exit_code':code,'error':saved['error'],'actual_children':0,'resource_contexts':0,'report':str(out/'report.json'),'report_sha256':sha(out/'report.json'),'copied_binary_sha256':sha(copied)})
        if any(sha(row['path'])!=row['sha256'] for row in report['binaries']):raise RuntimeError('Final retained binary changed during protocol')
        if sha(repo/'tools/tests/run_actor_look_state_test.py')!=report['validator_sha256'] or sha(repo/'tools/tests/benchmark_actor_look_state.py')!=report['driver_sha256']:raise RuntimeError('Frozen validator/driver changed during protocol')
        report.update(status='passed',negative_count=len(report['negative']))
    except BaseException as error:
        report.update(status='failed',error=type(error).__name__+': '+str(error),traceback=traceback.format_exc());raise
    finally:
        output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f"PASS Look protocol negatives={len(report['negative'])} native_cli={len(report['native_cli'])} driver_failures={len(report['driver_failures'])} manifest_gate={len(report['manifest_gate'])}")


if __name__=='__main__':main()
