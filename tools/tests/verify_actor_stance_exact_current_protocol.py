"""Adversarial ExactCurrent receipts and paired-driver failure/cleanup checks.

Run outside active CPU measurement. No production/test-source mutation: only
in-memory receipts and explicitly retained scratch binary/manifest copies are
changed. Structural validator failures and comparator-only differences have
separate receipts; a structurally valid new error/state byte is not evidence
that the structural validator knows the expected control process's result.
"""
import argparse
import copy
import hashlib
import importlib
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import traceback


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def receipt_lines(text,prefix):return [line for line in text.splitlines() if line.startswith(prefix)]


def change_receipt(text,prefix,index,change):
    lines=text.splitlines();indexes=[i for i,line in enumerate(lines) if line.startswith(prefix)]
    if not 0<=index<len(indexes):raise ValueError("Missing mutation receipt")
    at=indexes[index];value=json.loads(lines[at][len(prefix):]);change(value);lines[at]=prefix+json.dumps(value,separators=(',',':'))
    return '\n'.join(lines)+'\n'


def flip_hex(value,index):
    raw=bytearray.fromhex(value);raw[index]^=1;return raw.hex()


def context_paths(value):
    if isinstance(value,dict):
        if 'cwd' in value and 'log_directory' in value:yield value['cwd']
        if 'working_directory' in value and 'temporary_assets_removed' in value:yield value['working_directory']
        for nested in value.values():yield from context_paths(nested)
    elif isinstance(value,list):
        for nested in value:yield from context_paths(nested)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('repo','guard-build-root','benchmark-build-root','main','output','scratch'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--allow-native',action='store_true',help='run outside active CPU measurement; starts real child processes')
    args=parser.parse_args()
    if not args.allow_native:parser.error('Native/driver checks require --allow-native outside active CPU measurement')
    repo=args.repo.resolve();guards=args.guard_build_root.resolve();benchmarks=args.benchmark_build_root.resolve();scratch=args.scratch.resolve()
    installation=args.main.resolve().parent if args.main.name.lower()=='main' else args.main.resolve()
    protected=(repo/'src',repo/'.git',installation)
    if scratch==repo or scratch in repo.parents or any(scratch==p or scratch.is_relative_to(p) for p in protected):parser.error('Scratch must stay outside original installation, production and Git')
    if scratch.exists() and (not scratch.is_dir() or any(scratch.iterdir())):parser.error('Scratch directory must be new or empty')
    output=args.output.resolve()
    if output.exists():parser.error('Output report must be new')
    if any(output==p or output.is_relative_to(p) for p in protected):parser.error('Output inside protected original installation/production/Git')
    scratch.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(repo/'tools/tests'))
    validator=importlib.import_module('run_actor_stance_exact_current_test');driver=importlib.import_module('benchmark_actor_exact_current');runtime=importlib.import_module('run_native_game_runtime')
    if validator.ROOT.resolve()!=repo or driver.ROOT.resolve()!=repo:raise ValueError('Imported test/driver repo mismatch')
    report={'schema':1,'status':'running','source_parent':runtime.git_output('rev-parse','HEAD'),'script_sha256':sha(__file__),
      'validator_sha256':sha(repo/'tools/tests/run_actor_stance_exact_current_test.py'),'driver_sha256':sha(repo/'tools/tests/benchmark_actor_exact_current.py'),
      'scope':'structural receipt guards, exact comparison with one proven ASLR pointer range, real CLI/driver refusal and cleanup; no CPU performance experiment',
      'positive':[],'negative':[],'differential_only':[],'native_cli':[],'driver_failures':[],'source_gate':[],'input_logs':[],'binaries':[]}
    try:
        texts={}
        for variant in ('control','candidate'):
            for configuration,wanted_runs in (('canonical',4),('quiet',1),('asan',1)):
                folder=guards/(variant+'-'+configuration);manifest_path=folder/'actor-stance-exact-current-source-manifest.json'
                manifest=json.loads(manifest_path.read_text(encoding='utf-8'));found=[]
                for path in sorted(folder.glob('*.stdout.log')):
                    text=path.read_text(encoding='utf-8')
                    if not receipt_lines(text,'STANCE_EXACT_RESULT '):continue
                    value=validator.validate_output(text)
                    if (value['result']['build_id'],value['result']['configuration'])!=(manifest['build_id'],manifest['configuration']):raise ValueError('Retained compiled guard identity mismatch')
                    report['input_logs'].append({'path':str(path),'sha256':sha(path),'manifest':str(manifest_path),'manifest_sha256':sha(manifest_path)})
                    found.append(text)
                if len(found)!=wanted_runs:raise ValueError(f'Expected {wanted_runs} final runs in {folder}, got {len(found)}')
                texts[(variant,configuration)]=found
                report['positive'].append({'name':variant+'-'+configuration,'runs':len(found),'cases_each':36,'build_id':manifest['build_id']})
                binary=folder/'actor-stance-exact-current.exe';report['binaries'].append({'path':str(binary),'sha256':sha(binary)})
        reference=texts[('control','canonical')][0];candidate=texts[('candidate','canonical')][0]
        for key,values in texts.items():
            for index,text in enumerate(values):
                proof=validator.compare_outputs(reference,text);report['positive'].append({'name':'differential-'+key[0]+'-'+key[1]+'-'+str(index+1),**proof})
        base=validator.validate_output(candidate);case_prefix='STANCE_EXACT_CASE ';result_prefix='STANCE_EXACT_RESULT '
        def refused(name,callback,category='negative'):
            try:callback()
            except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,struct.error) as error:
                report[category].append({'name':name,'refused':True,'error':type(error).__name__+': '+str(error)});return
            raise RuntimeError('Adversarial protocol accepted: '+name)
        def result_change(name,change):refused(name,lambda:validator.validate_output(change_receipt(candidate,result_prefix,0,change)))
        def case_change(name,change,index=0):refused(name,lambda:validator.validate_output(change_receipt(candidate,case_prefix,index,change)))
        for name,change in {
            'result_schema_bool':lambda r:r.update(schema=True),'result_case_count_bool':lambda r:r.update(cases=True),
            'result_cases':lambda r:r.update(cases=35),'result_unknown_field':lambda r:r.update(invented=0),
            'result_configuration':lambda r:r.update(configuration='cpu-quiet'),'result_build_id':lambda r:r.update(build_id='BAD'),
            'result_actor_float':lambda r:r.update(actor_bytes=float(r['actor_bytes'])),
            'result_old_actor_size':lambda r:r.update(actor_bytes=13376),'result_entity_size':lambda r:r.update(entity_bytes=3124),
            'result_sentient_size':lambda r:r.update(sentient_bytes=151),'result_request_size':lambda r:r.update(request_bytes=76),
            'result_pointer_bytes':lambda r:r.update(pointer_bytes=8),'result_normalization_offset':lambda r:r.update(entity_targetname_offset=2549),
            'result_normalization_offset_bool':lambda r:r.update(entity_targetname_offset=True),'result_authority_false':lambda r:r.update(actual_authorities=False),
            'result_entity_oracle_false':lambda r:r.update(full_entity_equality=False),'result_actor_oracle_integer':lambda r:r.update(full_actor_equality=1),
        }.items():result_change(name,change)
        for name,text in (
            ('missing_result','\n'.join(l for l in candidate.splitlines() if not l.startswith(result_prefix))),
            ('duplicate_result',candidate+receipt_lines(candidate,result_prefix)[0]+'\n'),
            ('missing_case',candidate.replace(receipt_lines(candidate,case_prefix)[0]+'\n','',1)),
            ('duplicate_case',candidate+receipt_lines(candidate,case_prefix)[0]+'\n'),
            ('missing_pass',candidate.replace('PASS actor stance ExactCurrent','PASS wrong',1)),
            ('duplicate_pass',candidate+'PASS actor stance ExactCurrent\n'),
            ('missing_bind','\n'.join(l for l in candidate.splitlines() if not l.startswith('R243 STANCE_SESSION_BOUND '))),
        ):refused(name,lambda text=text:validator.validate_output(text))
        for name,change,index in (
            ('case_unknown_field',lambda r:r.update(invented=0),0),('case_index_bool',lambda r:r.update(case=True),0),
            ('case_stack_integer',lambda r:r.update(stack=0),0),('case_session_ok_integer',lambda r:r.update(session_ok=1),0),
            ('case_queries_float',lambda r:r.update(queries=1.0),0),('case_negative_counter',lambda r:r.update(certificates=-1),0),
            ('case_wrong_selection',lambda r:r.update(scenario='read_false'),0),('case_wrong_state',lambda r:r.update(state='failed'),0),
            ('case_missing_error',lambda r:r.update(error=''),5),('case_error_type',lambda r:r.update(error=1),5),
            ('case_wrong_marker',lambda r:r.update(marker=2),0),('case_wrong_final_mask',lambda r:r.update(final_mask=7),0),
            ('case_nested_count',lambda r:r.update(nested=0),5),('case_cancelled_count',lambda r:r.update(cancelled_observed=0),5),
            ('case_retired_check_missing',lambda r:r.update(retired_checks=0),0),('case_guard_count',lambda r:r.update(guard_rejects=85),3),
            ('case_wrong_callback_entered',lambda r:r.update(wrong_callback_calls=1),3),
            ('request_size',lambda r:r.update(request_hex=r['request_hex'][:-2]),0),('request_byte_changed',lambda r:r.update(request_hex=flip_hex(r['request_hex'],16)),0),
            ('request_padding_changed',lambda r:r.update(request_hex=flip_hex(r['request_hex'],79)),0),('request_preprovider_fabricated',lambda r:r.update(request_hex=flip_hex(r['request_hex'],0)),14),
            ('normalization_numeric_byte_changed',lambda r:r.update(entity_semantic_hex=flip_hex(r['entity_semantic_hex'],0)),0),
            ('normalization_pointer_not_zero',lambda r:r.update(entity_semantic_hex=flip_hex(r['entity_semantic_hex'],2548)),0),
            ('actor_hex_malformed',lambda r:r.update(actor_hex='g'+r['actor_hex'][1:]),0),('sentient_hex_short',lambda r:r.update(sentient_hex=r['sentient_hex'][:-2]),0),
            ('entity_hex_short',lambda r:r.update(entity_hex=r['entity_hex'][:-2]),0),
            ('event_unknown_kind',lambda r:r['events'][0].__setitem__(0,6),0),('event_bool',lambda r:r['events'][0].__setitem__(4,True),0),
            ('event_map_receipt',lambda r:next(e for e in r['events'] if e[0]==1).__setitem__(1,78),0),
            ('event_entity_args',lambda r:next(e for e in r['events'] if e[0]==5).__setitem__(2,129),0),
            ('event_query_args',lambda r:next(e for e in r['events'] if e[0]==3).__setitem__(2,2),0),
            ('event_count_mismatch',lambda r:r['events'].append(copy.deepcopy(r['events'][0])),0),
        ):case_change(name,change,index)
        # These remain structurally valid. Their rejection belongs specifically
        # to exact control/candidate comparison, never to the structural parser.
        def differential(name,change,index=0):
            modified=change_receipt(candidate,case_prefix,index,change);validator.validate_output(modified)
            refused(name,lambda:validator.compare_outputs(reference,modified),'differential_only')
        differential('actor_numeric_byte',lambda r:r.update(actor_hex=flip_hex(r['actor_hex'],0)))
        differential('sentient_numeric_byte',lambda r:r.update(sentient_hex=flip_hex(r['sentient_hex'],0)))
        differential('entity_numeric_byte',lambda r:r.update(entity_hex=flip_hex(r['entity_hex'],0),entity_semantic_hex=flip_hex(r['entity_semantic_hex'],0)))
        differential('actual_error_text',lambda r:r.update(error='different retained failure'),5)
        def event_order(r):
            a=0;b=next(i for i,event in enumerate(r['events']) if event!=r['events'][a]);r['events'][a],r['events'][b]=r['events'][b],r['events'][a]
        differential('external_callback_order',event_order)
        def nonce(r):
            r['call']+=1;raw=bytearray.fromhex(r['request_hex']);raw[48:56]=struct.pack('<Q',r['call']);r['request_hex']=raw.hex()
        differential('minted_call_identity',nonce)
        # A different raw targetname address is the sole declared normalization.
        def pointer(r):
            raw=bytearray.fromhex(r['entity_hex']);raw[2548:2552]=bytes((1,2,3,4));r['entity_hex']=raw.hex()
        altered=change_receipt(candidate,case_prefix,0,pointer)
        report['positive'].append({'name':'only_targetname_pointer_normalized',**validator.compare_outputs(reference,altered)})
        binary=guards/'candidate-canonical/actor-stance-exact-current.exe'
        for arguments in (['garbage'],['benchmark'],['--help'],['0'],['benchmark','128','read','1','legacy']):
            command=[str(binary),*arguments];run=subprocess.run(command,cwd=scratch,capture_output=True,timeout=30)
            if run.returncode!=2 or run.stdout or run.stderr:raise RuntimeError('Wrong actual CLI refusal: '+repr(arguments))
            report['native_cli'].append({'command':command,'exit_code':run.returncode,'stdout_bytes':len(run.stdout),'stderr_bytes':len(run.stderr)})
        control=benchmarks/'control/cpu-quiet/actor-stance-session-bench.exe';changed=benchmarks/'candidate/cpu-quiet/actor-stance-session-bench.exe'
        for path in (control,changed):report['binaries'].append({'path':str(path),'sha256':sha(path)})
        wrapper=scratch/'stderr_child.py';wrapper.write_text("import subprocess,sys\nr=subprocess.run(sys.argv[1:])\nsys.stderr.write('protocol stderr sentinel\\n')\nraise SystemExit(r.returncode)\n",encoding='utf-8')
        def run_driver(out,c=control,d=changed,observer=None):
            oldargv=sys.argv[:];original_measure=driver.measure
            if observer is not None:driver.measure=observer
            sys.argv=['benchmark_actor_exact_current.py','--control',str(c),'--candidate',str(d),'--main',str(args.main.resolve()),'--output-dir',str(out),'--queries','128','--pilot-only']
            try:code=driver.main()
            finally:driver.measure=original_measure;sys.argv=oldargv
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
            if len(intercepted)!=1 or intercepted[0]['exit_code']!=0:raise RuntimeError('Expected one actual exit-zero child')
            step=intercepted[0];stdout=Path(step['stdout']).read_text(encoding='utf-8');stderr=Path(step['stderr']).read_bytes()
            if scenario=='wrong_zero_exit':
                if len(receipt_lines(stdout,'STANCE_SESSION_BENCHMARK '))!=8 or 'PASS actor stance Session benchmark cells=8' not in stdout or stderr or 'Missing/duplicate receipt' not in saved['error']:raise RuntimeError('No real default-eight-cell false-success witness')
            elif b'protocol stderr sentinel' not in stderr or 'wrote stderr' not in saved['error']:raise RuntimeError('No real stderr refusal witness')
            cwds=sorted(set(context_paths(saved)))
            if not cwds or any(Path(path).exists() for path in cwds) or any(row.get('temporary_assets_removed') is not True for row in saved['resource_inputs']):raise RuntimeError('Private original assets survived driver failure')
            report['driver_failures'].append({'scenario':scenario,'driver_exit_code':code,'status':saved['status'],'error':saved['error'],'actual_step':step,
              'report':str(out/'report.json'),'report_sha256':sha(out/'report.json'),'private_cwds_removed':cwds})
        # Both genuine CPU-quiet inventories from candidate, distinct executable
        # paths. The source-difference gate must reject before any child or PK3
        # preparation; neither frozen binary nor original manifest is modified.
        copied=[]
        for variant in ('control','candidate'):
            folder=scratch/'both-candidate-inventory'/variant;folder.mkdir(parents=True)
            target=folder/changed.name;shutil.copy2(changed,target)
            source=changed.parent/'actor-stance-session-bench-source-manifest.json';shutil.copy2(source,folder/source.name);copied.append(target)
        attempted=[]
        def no_child(*arguments,**keywords):attempted.append(True);raise RuntimeError('Source gate admitted a child')
        out=scratch/'source-gate-result';code,saved=run_driver(out,*copied,observer=no_child)
        if attempted or saved['pairs'] or saved['resource_inputs'] or 'source' not in saved['error'].lower():raise RuntimeError('Source inventory gate failed before-child contract')
        report['source_gate'].append({'scenario':'both_candidate_inventories','driver_exit_code':code,'error':saved['error'],'actual_children':0,'resource_contexts':0,'report':str(out/'report.json'),'report_sha256':sha(out/'report.json'),
          'copied_binaries':[{'path':str(path),'sha256':sha(path)} for path in copied]})
        if any(sha(row['path'])!=row['sha256'] for row in report['binaries']):raise RuntimeError('Final retained binary changed during protocol')
        if sha(repo/'tools/tests/run_actor_stance_exact_current_test.py')!=report['validator_sha256'] or sha(repo/'tools/tests/benchmark_actor_exact_current.py')!=report['driver_sha256']:raise RuntimeError('Frozen validator/driver changed during protocol')
        report.update(status='passed',negative_count=len(report['negative']),differential_only_count=len(report['differential_only']))
    except BaseException as error:
        report.update(status='failed',error=type(error).__name__+': '+str(error),traceback=traceback.format_exc());raise
    finally:
        output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f"PASS exact-current protocol structural={len(report['negative'])} differential={len(report['differential_only'])} native_cli={len(report['native_cli'])} driver_failures={len(report['driver_failures'])} source_gate={len(report['source_gate'])}")


if __name__=='__main__':main()
