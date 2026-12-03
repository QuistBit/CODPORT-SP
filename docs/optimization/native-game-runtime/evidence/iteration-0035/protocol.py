"""Bounded E0037 typed-wire, input-integrity, resource and native CLI refusals."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path(r'C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime')
BASE=ROOT/'build/native-game-runtime/iteration-0035'
sys.path.insert(0,str(ROOT/'tools/tests'))
import run_weapon_registry_cost_test as w


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,value):path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')


def main():
    out=BASE/'protocol';out.mkdir(exist_ok=False)
    evidence={'schema':1,'status':'INCOMPLETE','typed_refusals':[], 'input_refusals':[],
              'resource_refusals':[],'cli_refusals':[],'driver_sha256':sha(Path(__file__))}
    try:
        contexts=[]
        for mode,path in [('check',BASE/'functional/plain-0-4860/report.json'),
                          ('car',BASE/'series/pilot-car-0-plain/report.json')]:
            report=json.loads(path.read_bytes());step=next(s for s in report['steps']if s['phase']=='native')
            raw=Path(step['stdout']).read_text();rows=w.parse(raw)
            count=rows[2][1].get('iterations',0)
            args=(mode,count,report['inputs']['manifest'],report['resource_inputs'][0],0,4860)
            assert w.validate_output(raw,*args)==report['validation']
            contexts.append((mode,raw,rows,args))
        for mode,raw,rows,args in contexts:
            def refuse(label,text):
                try:w.validate_output(text,*args)
                except ValueError as error:
                    evidence['typed_refusals'].append({'mode':mode,'case':label,'exception':type(error).__name__,'reason':str(error)});return
                raise AssertionError('Accepted malformed receipt: '+label)
            def mutated(label,index,key,value):
                changed=copy.deepcopy(rows);changed[index][1][key]=value
                refuse(label,'\n'.join(marker+' '+json.dumps(row)for marker,row in changed)+'\n')
            refuse('missing_record','\n'.join(raw.splitlines()[:2])+'\n')
            refuse('extra_record',raw+raw.splitlines()[0]+'\n')
            refuse('reordered_records','\n'.join(reversed(raw.splitlines()))+'\n')
            refuse('duplicate_JSON_key',raw.replace('"schema":1','"schema":1,"schema":1',1))
            refuse('unknown_marker',raw.replace('WEAPON_REGISTRY_SOURCE','UNKNOWN',1))
            mutated('source_schema_bool',0,'schema',True)
            mutated('source_bank_bool',0,'bank_count',True)
            mutated('wrong_build_id',0,'build_id','wrong')
            mutated('wrong_configuration',0,'configuration','asan')
            mutated('wrong_name_fingerprint',0,'name_fingerprint',rows[0][1]['name_fingerprint']^1)
            mutated('backend_bool_type',0,'backend_avx2',1)
            mutated('extra_source_field',0,'unexpected',1)
            mutated('wrong_cw_size',1,'cw_def',19439)
            mutated('align_bool',1,'cw_align',True)
            offsets=copy.deepcopy(rows[1][1]['cw_offsets']);offsets[0]=False
            mutated('offset_bool',1,'cw_offsets',offsets)
            mutated('extra_layout_field',1,'unexpected',1)
            if mode=='check':
                for key,value in [('byte_start',1),('byte_count',True),('last_definition_bytes',19439),
                                  ('recovery_pairs',0),('mask_root_accepted',False),
                                  ('raw_fault_bank_restored',False),('reloaded',False),('unexpected',1)]:
                    mutated('check_'+key,2,key,value)
            else:
                for key,value in [('route','mask'),('iterations',rows[2][1]['iterations']+1),
                                  ('checksum',rows[2][1]['checksum']+1),('all_current',False),
                                  ('bank_count',True),('logical_definition_bytes_per_check',True),
                                  ('scoped_thread_user_100ns',-1),('scoped_thread_kernel_100ns',False),
                                  ('wall_qpc_ticks',0),('qpc_frequency',0),('unexpected',1)]:
                    mutated('benchmark_'+key,2,key,value)
        # All native children must be reaped before these temporary mutations.
        build=BASE/'build-v3/plain';verified=w.verify_inputs(build)
        targets=[w.SOURCE,build/'q_stricmpn_actual.inc',build/'weapon_mask_current.inc',
                 build/'weapon_registry_cost_build.h',build/'weapon-registry-cost.exe',
                 build/'weapon-registry-cost.obj',next((build/'dependencies').glob('*.json')),
                 build/'weapon-registry-cost-manifest.json']
        for path in targets:
            original=path.read_bytes();changed=bytearray(original);changed[-1]^=1
            try:
                path.write_bytes(changed)
                try:w.verify_inputs(build)
                except (ValueError,UnicodeError)as error:
                    record={'path':str(path),'original_bytes':len(original),
                            'original_sha256':hashlib.sha256(original).hexdigest(),
                            'exception':type(error).__name__,'reason':str(error)}
                else:raise AssertionError('Accepted changed input: '+str(path))
            finally:path.write_bytes(original)
            assert path.read_bytes()==original and w.verify_inputs(build)==verified
            record['restored_exactly']=True;evidence['input_refusals'].append(record)
        with tempfile.TemporaryDirectory(prefix='ngr-wrong-bank-')as private:
            main=Path(private)/'Main';main.mkdir();(main/'pak0.pk3').write_bytes(b'wrong-bank')
            report={}
            try:
                with w.prepare_assets(main,out,report):raise AssertionError('Yielded wrong original bank')
            except ValueError as error:
                evidence['resource_refusals'].append({'case':'private_wrong_pak0','exception':type(error).__name__,
                    'reason':str(error),'original_installation_modified':False,'yielded_assets':False})
        assert not Path(private).exists();evidence['wrong_bank_private_cleanup']=True
        for config in ('plain','asan'):
            exe=BASE/'build-v3'/config/'weapon-registry-cost.exe'
            for index,args in enumerate([['car','0'],['check','19440','1']]):
                command=[str(exe),*args];result=subprocess.run(command,cwd=out,capture_output=True,
                    timeout=10,creationflags=subprocess.CREATE_NO_WINDOW)
                stdout=out/f'{config}-cli-{index}.stdout.log';stderr=out/f'{config}-cli-{index}.stderr.log'
                stdout.write_bytes(result.stdout);stderr.write_bytes(result.stderr)
                assert result.returncode==2 and not result.stdout and not result.stderr
                evidence['cli_refusals'].append({'command':command,'exit':result.returncode,
                    'stdout':str(stdout),'stderr':str(stderr),'no_original_assets_required':True})
        for config in ('plain','asan'):w.verify_inputs(BASE/'build-v3'/config)
        evidence['status']='PASS_BOUNDED_PROTOCOL'
    except Exception as error:evidence['failure']=repr(error);raise
    finally:save(out/'protocol.json',evidence)
    print(json.dumps({k:len(evidence[k])for k in ('typed_refusals','input_refusals','resource_refusals','cli_refusals')}))


if __name__=='__main__':main()
