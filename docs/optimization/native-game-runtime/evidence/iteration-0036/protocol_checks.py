"""E0038 component evidence checks. Run only after root GO; never edit assets.
Only generated component build-local files are temporarily changed and restored.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path('C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
BASE=ROOT/'build/native-game-runtime/iteration-0036'
sys.path.insert(0,str(ROOT/'tools/tests'))
import run_actor_module_identity_test as w


def require(ok,message):
    if not ok:raise ValueError(message)


def load(path):
    def unique(pairs):
        value={}
        for key,item in pairs:require(key not in value,'Duplicate metadata key');value[key]=item
        return value
    return json.loads(Path(path).read_text(encoding='utf-8-sig'),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))


def save(path,value):Path(path).write_bytes((json.dumps(value,indent=2)+'\n').encode())
def same(a,b):return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)
def pin(path):return w.pin(path)


def read_components():
    values={};vm=None;common_layout=None;common_source=None
    for role in('control','candidate'):
        for config in('plain','asan'):
            key=role+'/'+config;directory=BASE/'components'/role/config;inputs=w.verify_inputs(directory);manifest=inputs['manifest'];report_path=BASE/'functional'/role/config/'report.json';report=load(report_path)
            require(report['status']=='passed'and same(report['inputs'],inputs),'Passed intended compiled inputs '+key)
            require(len(report['steps'])==1 and len(report['resource_inputs'])==1,'One functional child/context '+key);step=report['steps'][0];resources=report['resource_inputs'][0]
            require(step['phase']=='native'and type(step['exit_code'])is int and step['exit_code']==0 and step['command']==[str(directory/'actor-module-identity.exe')]and not Path(step['stderr']).read_bytes(),'Functional native argv/exit/stderr '+key)
            require(resources['cleanup_passed']is True and not Path(resources['private_directory']).exists()and resources['original_payloads_published']is False and resources['GAME_authority']is False,'Private resource cleanup/scope '+key)
            require(same(load(report_path.parent/'resource-inputs.json'),resources),'Exact private context peer '+key)
            text=Path(step['stdout']).read_text();parsed=w.validate_output(text,manifest,resources);require(same(parsed,report['validation']),'Strict native report readback '+key)
            expected_candidate=role=='candidate';require(type(manifest['identity']['candidate'])is bool and manifest['identity']['candidate']==expected_candidate and manifest['identity']['configuration']==config and manifest['identity']['asan']==(config=='asan'),'Typed source role/configuration '+key)
            source={k:v for k,v in parsed['source'].items()if k not in('build_id','configuration','candidate')};layout={k:v for k,v in parsed['layout'].items()if k not in('history_bytes','history_delta','history_static_delta','phase_hook_serial_bytes_source')}
            if vm is None:vm=parsed['vm'];common_source=source;common_layout=layout
            else:require(same(vm,parsed['vm'])and same(common_source,source)and same(common_layout,layout),'Exact VM/common ABI/stock identity across all four binaries')
            s=parsed['server'];require(s['stock_admitted']==(90 if expected_candidate else 88)and s['metadata_sequence_admitted']==(2117 if expected_candidate else 2106),'Independent bounded admission differential '+key)
            require(parsed['layout']['history_bytes']==(176 if expected_candidate else 48)and parsed['layout']['host_bytes']==4736,'Observed cross-config host size and actual history delta '+key)
            values[key]={'directory':directory,'manifest':manifest,'report':report,'report_path':report_path,'resources':resources,'text':text,'parsed':parsed,'inputs':inputs}
    return values,{'VM':vm,'common_layout':common_layout,'common_source':common_source,'full_host_size_observed_x86':4736,'leaf_raw_class_cases_are_not_certificate_or_lifecycle_proof':True}


def native_text(rows):return '\n'.join(marker+' '+json.dumps(row,separators=(',',':'))for marker,row in rows)+'\n'


def typed_negatives(value):
    rows=[(line.split(' ',1)[0],json.loads(line.split(' ',1)[1]))for line in value['text'].splitlines()];tests=[]
    def changed(name,index,key,item):
        clone=copy.deepcopy(rows);clone[index][1][key]=item;tests.append((name,native_text(clone)))
    tests.extend([('missing_line','\n'.join(value['text'].splitlines()[:-1])+'\n'),('duplicate_line',value['text']+value['text'].splitlines()[-1]+'\n'),('reordered_lines',native_text([rows[-1],*rows[:-1]])),('malformed_json',value['text'].replace('{','[',1)),('duplicate_raw_key',value['text'].replace('"schema":1','"schema":1,"schema":1',1)),('source_not_object',native_text([(rows[0][0],[]),*rows[1:]]))])
    for i,(marker,row)in enumerate(rows):
        changed('extra_field_'+marker,i,'unexpected',0)
        clone=copy.deepcopy(rows);del clone[i][1]['schema'];tests.append(('missing_schema_'+marker,native_text(clone)))
        changed('bool_schema_'+marker,i,'schema',True)
    for name,i,key,item in[
        ('source_candidate_int',0,'candidate',int(value['manifest']['identity']['candidate'])),('source_bad_build',0,'build_id','0'*64),('source_stock_bool',0,'stock_fnv64',True),('source_script_execution',0,'stock_execution',True),
        ('layout_wrong_pointer',1,'pointer_bytes',8),('layout_history_bool',1,'history_bytes',True),('layout_wrong_delta',1,'history_delta',127),('layout_wrong_capacity',1,'capacity',33),
        ('server_wrong_stock',2,'stock_admitted',89),('server_wrong_sequence',2,'metadata_sequence_calls',2116),('server_byte_hole',2,'suffix_byte_cases',255),('server_false_atomic',2,'refusal_state_preserved',False),('server_guard_int',2,'raw_comparator_is_not_certificate',1),
        ('VM_wrong_wire_profiles',3,'wire_link_profiles',3),('VM_wrong_strict_policy',3,'strict_function_case_refusals',0),('VM_wrong_names_policy',3,'names_function_case_matches',0),('VM_link_refusal_int',3,'stock_link_refused_missing_dependencies',1),
        ('result_bootstrap_claim',4,'GAME_bootstrap_execution',True),('result_script_claim',4,'stock_GSC_execution',True),('result_status_bool',4,'status',True)]:changed(name,i,key,item)
    tests.append(('nonfinite_stock',value['text'].replace('"stock_fnv64":'+str(value['resources']['stock_fnv64']),'"stock_fnv64":NaN',1)))
    result=[]
    for name,text in tests:
        require(text!=value['text'],'Meaningful parser mutation '+name)
        try:w.validate_output(text,value['manifest'],value['resources'])
        except ValueError as error:result.append({'name':name,'refused':True,'error_type':type(error).__name__})
        else:raise ValueError('Protocol mutation accepted: '+name)
    return result


def checks(output):
    output=Path(output).resolve();require(output.is_relative_to(BASE.resolve())and not output.exists(),'New iteration-local protocol output required');output.mkdir(parents=True)
    values,semantic=read_components();record={'schema':1,'status':'running','source':pin(__file__),'original_assets_modified':False,'production_sources_modified':False,'typed_negatives':[],'input_tampers':[],'cli_refusals':[],'semantic':semantic,'functional_reports':[]};save(output/'protocol.json',record)
    try:
        for key,value in values.items():
            record['functional_reports'].append({'key':key,'file':pin(value['report_path']),'build_id':value['manifest']['build_id']})
            record['typed_negatives'].append({'key':key,'cases':typed_negatives(value)})
            directory=value['directory']
            for name in('actual_add_module_name.inc','actual_spawner_class.inc','actor_module_identity_build.h','actor-module-identity-manifest.json'):
                path=directory/name;original=path.read_bytes();before=pin(path)
                try:
                    if name.endswith('.json'):
                        mutated=load(path);mutated['identity']['source_mode']='protocol-unaccepted-mode';path.write_bytes((json.dumps(mutated,indent=2)+'\n').encode())
                    else:path.write_bytes(original+b'\n/* protocol-local-byte-probe */\n')
                    require(path.read_bytes()!=original,'Actual local mutation')
                    try:w.verify_inputs(directory)
                    except ValueError as error:row={'key':key,'file':before,'refused':True,'error_type':type(error).__name__}
                    else:raise ValueError('Changed local input accepted '+key+'/'+name)
                finally:path.write_bytes(original)
                require(path.read_bytes()==original and pin(path)==before and same(w.verify_inputs(directory),value['inputs']),'Exact build-local restoration '+key+'/'+name);row['restored']=True;record['input_tampers'].append(row)
            command=[str(directory/'actor-module-identity.exe'),'unexpected'];child=subprocess.run(command,cwd=output,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15);prefix=key.replace('/','-');out=output/(prefix+'.stdout.log');err=output/(prefix+'.stderr.log');out.write_bytes(child.stdout);err.write_bytes(child.stderr)
            require(child.returncode==2 and not child.stdout and not child.stderr,'Native malformed CLI refusal '+key);record['cli_refusals'].append({'key':key,'command':command,'cwd':str(output),'exit_code':child.returncode,'stdout':pin(out),'stderr':pin(err),'private_resource_context_created':False})
        for value in values.values():require(same(w.verify_inputs(value['directory']),value['inputs']),'Final exact original input readback')
        record.update(status='passed',typed_negative_count=sum(len(r['cases'])for r in record['typed_negatives']),input_tamper_count=len(record['input_tampers']),native_cli_refusals=len(record['cli_refusals']),restoration_passed=True)
    except BaseException as error:record.update(status='failed',error=type(error).__name__+': '+str(error));raise
    finally:save(output/'protocol.json',record)
    return record


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();value=checks(args.output);print(json.dumps({k:value[k]for k in('status','typed_negative_count','input_tamper_count','native_cli_refusals','restoration_passed')},indent=2))


if __name__=='__main__':main()
