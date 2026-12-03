"""E0037 lossless metadata packer. Run only after root ends timing quiet.
No native children, compilation, timing, input edits or commercial asset copying.
This produces raw-pack/functional collection receipts, never a final decision.
"""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import sys
import zlib

ROOT=Path(__file__).resolve().parents[5]
BASE=ROOT/'build/native-game-runtime/iteration-0035'
LIMIT=700000
JSON_NAMES={'report.json','resource-inputs.json','weapon-registry-cost-manifest.json','functional.json','pilot.json','formal.json','formal-freeze.json','protocol.json','superseded.json','precompile-freeze.json','precompile-freeze-v2.json','precompile-freeze-v3.json','resource-bank-metadata.json','type-size.json','toolchain-reference.json','functional-batches-v2.json'}
GENERATED={'weapon_registry_cost_build.h','weapon_mask_current.inc','q_stricmpn_actual.inc'}
SOURCES={'weapon_registry_cost_test.c','run_weapon_registry_cost_test.py'}
OPAQUE_SUFFIXES={'.exe','.obj','.map','.pdb','.dll','.lib','.exp','.ilk','.ipdb','.iobj','.pk3','.bin','.res','.o','.pyc'}


def require(ok,message):
    if not ok:raise ValueError(message)


def sha(path):
    with Path(path).open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def pin(path):
    p=Path(path).resolve();return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}


def load(path):
    def unique(pairs):
        value={}
        for key,item in pairs:require(key not in value,'Duplicate metadata JSON key');value[key]=item
        return value
    return json.loads(Path(path).read_text(encoding='utf-8-sig'),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))


def save(path,value):
    raw=(json.dumps(value,indent=2,ensure_ascii=True)+'\n').encode();require(len(raw)<=LIMIT,'Container exceeds700k bytes/chars');Path(path).write_bytes(raw);return pin(path)


def same(left,right):return json.dumps(left,sort_keys=True,allow_nan=False)==json.dumps(right,sort_keys=True,allow_nan=False)


def classification(path,explicit=False):
    name=path.name;suffix=path.suffix.lower()
    if suffix in OPAQUE_SUFFIXES:return 'opaque-build-or-unknown-binary'
    if name in GENERATED:return 'raw-generated-test-source'
    if name in SOURCES:return 'raw-test-source'
    if suffix=='.log':return 'raw-process-log'
    if suffix=='.json'and(name in JSON_NAMES or name.endswith('-outer.json')or path.parent.name=='dependencies'):return 'raw-metadata-json'
    if explicit and suffix in{'.py','.c','.md','.json'}:return 'raw-explicit-reproducer-or-metadata'
    return 'opaque-unrecognized-extension-or-name'


class Pack:
    def __init__(self,output):self.output=Path(output);self.records=[];self.opaque=[];self.fragments=[];self.pending=[]
    def flush(self):
        if not self.pending:return
        name='raw-pack-'+str(len(self.fragments)+1).zfill(4)+'.json';value={'schema':1,'encoding':'independent-zlib-base64-chunks','records':self.pending};ref=save(self.output/name,value);ref['file']=name;ref['chunk_records']=len(self.pending);self.fragments.append(ref);self.pending=[]
    def add(self,path,role):
        original=pin(path);raw=Path(path).read_bytes();require(len(raw)==original['bytes']and hashlib.sha256(raw).hexdigest()==original['sha256'],'Stable raw bytes at read')
        refs=[];rebuilt=[]
        # Bounded pieces keep both high-entropy logs and compressible JSON bounded.
        chunks=range(0,len(raw),262144)if raw else[0]
        for number,start in enumerate(chunks):
            block=raw[start:start+262144];packed=zlib.compress(block,9);require(zlib.decompress(packed)==block,'Lossless raw compression');entry={'original_path':original['path'],'original_sha256':original['sha256'],'ordinal':number,'offset':start,'bytes':len(block),'sha256':hashlib.sha256(block).hexdigest(),'encoding':'zlib+base64','content':base64.b64encode(packed).decode()}
            if self.pending and len(json.dumps({'schema':1,'encoding':'independent-zlib-base64-chunks','records':self.pending+[entry]},indent=2))>LIMIT-1000:self.flush()
            require(len(json.dumps(entry,indent=2))<LIMIT-1000,'Bounded chunk record');refs.append({'container_ordinal':len(self.fragments),'record_ordinal':len(self.pending),'ordinal':number,'offset':start,'bytes':len(block),'sha256':entry['sha256']});self.pending.append(entry);rebuilt.append(zlib.decompress(base64.b64decode(entry['content'],validate=True)))
        require(b''.join(rebuilt)==raw,'Complete byte-exact roundtrip');self.records.append({**original,'role':role,'chunks':refs})
    def opaque_pin(self,path,role):self.opaque.append({**pin(path),'role':role,'raw_payload_retained':False})
    def finish(self):
        self.flush()
        for row in self.records:
            blocks=[]
            for ref in row['chunks']:
                container=load(self.output/self.fragments[ref['container_ordinal']]['file']);item=container['records'][ref['record_ordinal']];block=zlib.decompress(base64.b64decode(item['content'],validate=True));require(item['original_path']==row['path']and item['ordinal']==ref['ordinal']and item['offset']==sum(len(x)for x in blocks)and len(block)==ref['bytes']and hashlib.sha256(block).hexdigest()==ref['sha256'],'Published raw chunk readback');blocks.append(block)
            result=b''.join(blocks);require(len(result)==row['bytes']and hashlib.sha256(result).hexdigest()==row['sha256'],'Published raw reassembly')


def canonical_bank(path,w):
    data=load(path);require(data['status']=='read_original_resource_metadata'and data['member_count']==48 and data['PK3_count']==16 and data['all_matching_members_in_pak0']is True and data['casefold_unique']is True and data['resource_payloads_written']is False,'Independent complete original bank metadata')
    rows=data['source_ordered_rows'];require(len(rows)==48 and tuple(row['basename'].lower()for row in rows)==w.NAMES,'Pinned exact runtime VFS bank names');require(len({row['member']for row in rows})==48,'Unique actual member list');return {row['member']:row for row in rows}


def check_resource(receipt,canonical,w,archive):
    require(receipt['suite']=='weapon-registry-cost'and receipt['commercial_bytes_published']is False and receipt['cleanup_passed']is True,'Metadata-only cleaned private resource context')
    private=Path(receipt['private_directory']);require(not private.exists(),'Private directory still exists: '+str(private));require(receipt['ordered_names']==list(w.NAMES)and receipt['ordered_original_zip_names']==list(w.ORIGINAL_NAMES)and receipt['source_name_fingerprint']==w.expected_name_fingerprint(),'Exact actual/original name inventories')
    a=receipt['archive'];require(a['archive']=='pak0.pk3'and a['archive_bytes']==archive['bytes']and a['archive_sha256']==archive['sha256'],'Pinned original archive')
    rows=receipt['resources'];require(len(rows)==48 and {row['member']for row in rows}==set(canonical),'Exact48 original resources')
    allowed={'member','private_path','name','bytes','crc32','sha256'}
    for row in rows:
        require(type(row)is dict and set(row)==allowed,'Only bounded resource metadata; no payload fields');expected=canonical[row['member']];require(type(row['bytes'])is int and type(row['crc32'])is int and row['bytes']==expected['bytes']and row['crc32']==int(expected['crc32'],16)and row['sha256']==expected['sha256'],'Actual member byte/hash/CRC metadata');require(row['name']==expected['basename'].lower()and row['private_path']=='weapons/sp/'+row['name'],'Faithful lowercased VFS spelling')
    # The actual list may follow PK3 directory order; its digest is metadata only.
    require(set(receipt['list_file'])=={'path','bytes','sha256'}and type(receipt['list_file']['bytes'])is int and receipt['list_file']['bytes']>48 and re.fullmatch('[0-9a-f]{64}',receipt['list_file']['sha256']),'Bounded private filename-list descriptor')
    return {'private_directory':str(private),'cleanup_passed':True,'resources':48,'archive_sha256':a['archive_sha256']}


def verify_functional(index_path,all_reports,w,verified):
    index=load(index_path);require(type(index['status'])is str and index['status'].upper().startswith('PASS'),'Functional index must be completed');runs=index['runs'];require(len(runs)==42,'Exactly42 accepted batch receipts');ranges={'plain':[],'asan':[]};totals={};semantic=None;rows=[]
    for item in runs:
        config=item['configuration'];start,end=item['start'],item['end'];require(config in ranges and type(start)is int and type(end)is int and 0<=start<end<=19440 and item['status']=='passed','Accepted typed functional range');p=Path(item['report']).resolve();require(p in all_reports and sha(p)==item['report_sha256'],'Accepted exact report SHA');report=all_reports[p];require(report['status']=='passed'and report['mode']=='check'and same(report['inputs'],verified[config]),'Actual accepted build/configuration')
        native=[row for row in report['steps']if row.get('phase')=='native'];require(len(native)==1,'One actual functional native child');step=native[0];require(type(step['exit_code'])is int and step['exit_code']==0 and step['timed_out']is False and not Path(step['stderr']).read_bytes(),'Functional native exit/stderr/timeout');require(step['command']==[str(BASE/'build-v3'/config/'weapon-registry-cost.exe'),'check',str(start),str(end-start)],'Actual exact functional argv')
        parsed=w.validate_output(Path(step['stdout']).read_text(),mode='check',iterations=128,manifest=verified[config]['manifest'],resources=report['resource_inputs'][-1],byte_start=start,byte_count=end-start);require(same(parsed,report['validation']),'Strict native functional readback')
        source={key:value for key,value in parsed['source'].items()if key not in('build_id','configuration')};value={'source':source,'layout':parsed['layout']}
        if semantic is None:semantic=value
        else:require(same(semantic,value),'Exact cross-process/config semantic bank/ABI receipts; only build ID/config omitted')
        ranges[config].append((start,end));rows.append({'configuration':config,'start':start,'end':end,'report':pin(p),'check':parsed['check']})
    for config,expected_count in(('plain',4),('asan',38)):
        ordered=sorted(ranges[config]);require(len(ordered)==expected_count and ordered[0][0]==0 and ordered[-1][1]==19440 and all(a[1]==b[0]for a,b in zip(ordered,ordered[1:])),'Exact contiguous no-overlap full19440 coverage '+config)
        require(ordered==([(i*4860,(i+1)*4860)for i in range(4)]if config=='plain'else[(i,min(i+512,19440))for i in range(0,19440,512)]),'Predeclared exact batch partition')
        totals[config]={'accepted_native_children':expected_count,'distinct_last_definition_byte_cases':19440,'selected_row_cases':144*expected_count,'state_cases':18*expected_count,'recovery_pairs':19440+162*expected_count}
    return {'status':'PASS_EXACT_FUNCTIONAL_COVERAGE','index':pin(index_path),'accepted_reports':42,'totals':totals,'cross_configuration_semantic_receipt':semantic,'runs':rows,'excluded':['original timed-out ASan4860 child','ASanone-byte diagnostic probe']}


def collect_raw(output,functional_index,scan_root=BASE,resource_metadata=None,scratch_dir=None):
    output=Path(output).resolve();scan_root=Path(scan_root).resolve();require(scan_root==BASE.resolve(),'Only declared iteration35 build tree may be scanned');require(output!=ROOT and output not in ROOT.parents and not output.is_relative_to(ROOT/'src')and not output.is_relative_to(ROOT/'.git'),'Protected source/Git output');require(not output.is_relative_to(scan_root)and not scan_root.is_relative_to(output),'Pack output separated from scanned artifacts')
    output.mkdir(parents=True,exist_ok=True);require(not any(output.iterdir()),'New/empty packed output required')
    sys.path.insert(0,str(ROOT/'tools/tests'));import run_weapon_registry_cost_test as w
    verified={config:w.verify_inputs(BASE/'build-v3'/config)for config in('plain','asan')}
    require(resource_metadata is not None,'Independent resource metadata path required');canonical=canonical_bank(resource_metadata,w);archive=next(row for row in load(w.PIN)['original_pk3']if row['name']=='pak0.pk3')
    files=sorted(p for p in scan_root.rglob('*')if p.is_file());require(all(not p.is_symlink()and p.resolve().is_relative_to(scan_root)for p in files),'No symlink/junction escape in scanned files')
    reports={p.resolve():load(p)for p in files if p.name=='report.json'};resources=[];private_seen=set();successful_benchmarks=[]
    for path,report in reports.items():
        for receipt in report.get('resource_inputs',[]):
            checked=check_resource(receipt,canonical,w,archive);require(checked['private_directory']not in private_seen,'One context cannot be counted twice');private_seen.add(checked['private_directory']);single=path.parent/'resource-inputs.json';require(single.is_file()and same(load(single),receipt),'Exact report/private-resource metadata peer');resources.append({'report':pin(path),'report_status':report['status'],**checked})
        if report.get('status')=='passed'and report.get('mode')in('car','mask'):
            config=report['inputs']['manifest']['identity']['configuration'];require(same(report['inputs'],verified[config]),'Successful benchmark intended compiled inputs');native=[step for step in report['steps']if step.get('phase')=='native'];require(len(native)==1,'One native benchmark child');step=native[0];require(step['exit_code']==0 and step['timed_out']is False and not Path(step['stderr']).read_bytes(),'Successful benchmark native outcome');mode=report['mode'];n=report['validation']['benchmark']['iterations'];parsed=w.validate_output(Path(step['stdout']).read_text(),mode=mode,iterations=n,manifest=verified[config]['manifest'],resources=report['resource_inputs'][-1]);require(same(parsed,report['validation']),'Successful benchmark strict checksum/counter readback');successful_benchmarks.append({'report':pin(path),'configuration':config,'route':mode,'iterations':n,'scoped_thread_cpu_100ns':parsed['benchmark']['scoped_thread_user_100ns']+parsed['benchmark']['scoped_thread_kernel_100ns']})
    functional=verify_functional(functional_index,reports,w,verified)
    counts={'compile_attempts':0,'link_attempts':0,'native_attempts_from_report_steps':0,'CLI_protocol_refusals':0,'reports':len(reports),'resource_contexts':len(resources)};step_rows=[]
    for path,report in reports.items():
        for step in report.get('steps',[]):
            phase=step.get('phase');key={'compile':'compile_attempts','link':'link_attempts','native':'native_attempts_from_report_steps'}.get(phase)
            if key:counts[key]+=1;step_rows.append({'report':str(path),'phase':phase,'exit_code':step.get('exit_code'),'timed_out':step.get('timed_out',False),'command':step.get('command'),'stdout':step.get('stdout'),'stderr':step.get('stderr')})
    protocol_paths=[p for p in files if p.name=='protocol.json']
    for path in protocol_paths:counts['CLI_protocol_refusals']+=len(load(path).get('cli_refusals',[]))
    counts['native_attempts_including_cli_refusals']=counts['native_attempts_from_report_steps']+counts['CLI_protocol_refusals']
    series={}
    for name in('pilot.json','formal-freeze.json','formal.json'):
        path=BASE/'series'/name
        series[name]={'presence':'missing','status':'MISSING'}if not path.exists()else{'presence':'present','status':load(path).get('status','NO_STATUS_FIELD'),'file':pin(path)}
    pack=Pack(output);extras=[Path(__file__),Path(resource_metadata),Path(functional_index),ROOT/'tools/tests/weapon_registry_cost_test.c',ROOT/'tools/tests/run_weapon_registry_cost_test.py',w.TYPES,w.REFERENCE]
    if scratch_dir is not None:extras+=[p for p in Path(scratch_dir).resolve().iterdir()if p.is_file()and p.suffix.lower()in{'.py','.json'}]
    all_files={p.resolve():(p,False)for p in files}
    for path in extras:all_files[path.resolve()]=(path,True)
    for path,explicit in(sorted(all_files.values(),key=lambda row:str(row[0]).casefold())):
        role=classification(path,explicit)
        if role.startswith('raw-'):
            if path.suffix.lower()=='.json':load(path)
            pack.add(path,role)
        else:pack.opaque_pin(path,role)
    pack.finish();require(all(pin(row['path'])['sha256']==row['sha256']for row in pack.records+pack.opaque),'All originals stable across collection')
    collection={'schema':1,'scope':'Lossless metadata/log/test-source snapshot; opaque build outputs hash-only; no final experiment decision','root':str(scan_root),'raw_files':pack.records,'opaque_files':pack.opaque,'containers':pack.fragments,'raw_file_count':len(pack.records),'opaque_file_count':len(pack.opaque),'raw_bytes':sum(r['bytes']for r in pack.records),'lossless_reassembly_verified':True,'maximum_container_bytes':LIMIT,'commercial_asset_payloads_retained':False,'collector':pin(__file__),'compiled_input_pins':{config:{'manifest_sha256':v['manifest_sha256'],'binary':v['manifest']['binary'],'compiler_input_count':len(v['manifest']['capture'][0]['inputs'])}for config,v in verified.items()}}
    require(len(json.dumps(collection,indent=2))<LIMIT,'Index must be bounded');index_ref=save(output/'raw-index.json',collection)
    verdict={'schema':1,'status':'COLLECTED_FUNCTIONAL_VERIFIED','functional':functional,'resource_contexts':resources,'resource_cleanup_status':'PASS_ALL_RECORDED_CONTEXTS','all_report_step_counts':counts,'steps':step_rows,'successful_benchmark_children':successful_benchmarks,'timing_file_status':series,'timing_acceptance_decision_made':False,'final_experiment_decision_made':False,'production_changed':False,'raw_index':index_ref}
    verdict_ref=save(output/'collection-verdict.json',verdict);require(all(w.verify_inputs(BASE/'build-v3'/config)==verified[config]for config in verified),'Compiled sources/headers/artifacts unchanged through collection')
    return {'status':'COLLECTED_FUNCTIONAL_VERIFIED','raw_index':index_ref,'collection_verdict':verdict_ref,'counts':counts,'timing_file_status':series}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--functional-index',type=Path,required=True);p.add_argument('--scan-root',type=Path,default=BASE);p.add_argument('--resource-metadata',type=Path,required=True);p.add_argument('--scratch-dir',type=Path);args=p.parse_args();print(json.dumps(collect_raw(args.output,args.functional_index,args.scan_root,args.resource_metadata,args.scratch_dir),indent=2))


if __name__=='__main__':main()
