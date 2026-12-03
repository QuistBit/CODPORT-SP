"""E0038 metadata-only lossless retention. Execute only after root GO.
No compilation, native children, asset extraction, source changes or final decision.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

ROOT=Path('C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
BASE=ROOT/'build/native-game-runtime/iteration-0036'
EVIDENCE=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0036'
SCRATCH=Path(__file__).resolve().parent
UTILITY=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0035/collect.py'
sys.path.insert(0,str(ROOT/'tools/tests'))
import run_actor_module_identity_test as w
spec=importlib.util.spec_from_file_location('e37_lossless_packer',UTILITY);utility=importlib.util.module_from_spec(spec);spec.loader.exec_module(utility)
spec=importlib.util.spec_from_file_location('e38_protocol_reader',SCRATCH/'protocol_checks.py');protocol=importlib.util.module_from_spec(spec);spec.loader.exec_module(protocol)
require=utility.require
pin=utility.pin
load=utility.load
same=utility.same
save=utility.save
GENERATED={'actual_add_module_name.inc','actual_spawner_class.inc','actor_module_identity_build.h'}
OPAQUE={'.exe','.obj','.map','.pdb','.dll','.lib','.exp','.ilk','.ipdb','.iobj','.pk3','.bin','.res','.o','.pyc','.index'}
SCRIPT_SUFFIXES={'.py','.ps1','.md','.patch'}
FORBIDDEN_PAYLOAD_SUFFIXES={'.gsc','.bsp','.iwi','.dds','.wav','.mp3','.atr','.xanim','.xmodel','.xmodelsurf','.xmodelparts','.xmodelalias'}


def classify(path,explicit=False):
    suffix=path.suffix.lower()
    require(suffix not in FORBIDDEN_PAYLOAD_SUFFIXES,'Original/Game payload must never be retained: '+str(path))
    if any(part.startswith('windows-x86')for part in path.parts)and 'inputs'in path.parts:return 'opaque-copied-source-input-hash-only'
    if suffix in OPAQUE:return 'opaque-build-or-index-hash-only'
    if suffix=='.rsp':return 'raw-build-response-file'
    if suffix=='.log':return 'raw-process-log'
    if suffix=='.json':return 'raw-metadata-json'
    if path.name in GENERATED:return 'raw-generated-test-source'
    if path.name in{'wolfconfig.cfg','ngr_module_probe.cfg'}:return 'raw-generated-test-profile'
    if explicit and suffix in SCRIPT_SUFFIXES|{'.c','.h','.inc'}:return 'raw-explicit-source-or-reproducer'
    return 'opaque-unrecognized-name-hash-only'


def removed_private_member(path,private):
    path=Path(path);private=Path(private);parent=private.parent;member_parent=path.parent
    require(not path.exists()and not private.exists()and not member_parent.exists(),'Private directory and every member remain removed')
    require(parent.is_dir()and member_parent.parent.is_dir(),'Both recorded existing Temp ancestors must exist')
    require(os.path.samefile(parent,member_parent.parent),'Win32 existing ancestor identity, not a string substitution')
    canonical_parent=parent.resolve(strict=True);canonical=canonical_parent/private.name
    require(member_parent.parent.resolve(strict=True)==canonical_parent and member_parent.name==private.name,'Same owned leaf below exact existing ancestor')
    require(private.resolve()==canonical and member_parent.resolve()==canonical,'Strict canonical private parent equality after cleanup')
    return True


def check_resources(reports):
    contexts=[];seen=set();archive=None;members=None
    original=next(row for row in load(w.PIN)['original_pk3']if row['name']=='pak5.pk3')
    for path,report in reports.items():
        for row in report.get('resource_inputs',[]):
            if row.get('suite')!='actor-module-identity':
                # Other suites retain their own contracts; never silently relabel them.
                require(row.get('cleanup_passed')is True and not Path(row['private_directory']).exists(),'Other recorded resource context cleanup')
                contexts.append({'report':str(path),'suite':row.get('suite'),'private_directory':row['private_directory'],'cleanup_passed':True,'scope':'Other suite receipt; not actor-module functional evidence'});continue
            require(row['schema']==1 and row['original_payloads_published']is False and row['GAME_authority']is False and row['cleanup_passed']is True,'Metadata-only cleaned original stock input')
            private=Path(row['private_directory']);require(not private.exists()and str(private)not in seen,'Distinct private context removed');seen.add(str(private));require(same(load(path.parent/'resource-inputs.json'),row),'Exact context metadata peer')
            a=row['archive'];require(a['archive']=='pak5.pk3'and a['archive_bytes']==original['bytes']and a['archive_sha256']==original['sha256'],'Pinned original archive metadata')
            require(row['stock_member']==w.STOCK_MEMBER and row['stock_source_bytes']==2101 and row['stock_source_sha256']==w.STOCK_SHA and row['stock_fnv64']==7697676614326071674,'Original stock source descriptor, no source payload')
            require(row['census']==pin(w.CENSUS)and row['unique_stock_classes']==90 and row['sequence_maps']==49 and row['sequence_calls']==2117,'Complete original campaign declaration metadata')
            require(row['control_stock_admitted']==88 and row['candidate_stock_admitted']==90 and row['control_sequence_admitted']==2106 and row['candidate_sequence_admitted']==2117,'Exact scoped declaration differential')
            files=row['private_files'];require(len(files)==3 and {Path(f['path']).name for f in files}=={'stock_actor.gsc','stock-classnames.tsv','map-sequences.tsv'},'Only three declared private files')
            for f in files:require(set(f)=={'path','bytes','sha256'}and type(f['bytes'])is int and f['bytes']>0 and removed_private_member(f['path'],private),'Private files metadata only, removed')
            stock=next(f for f in files if Path(f['path']).name=='stock_actor.gsc');require(stock['bytes']==2101 and stock['sha256']==w.STOCK_SHA,'Exact original private source descriptor')
            signature={Path(f['path']).name:(f['bytes'],f['sha256'])for f in files}
            if members is None:members=signature;archive=a
            else:require(same(signature,members)and same(a,archive),'Exact private source/metadata/archive identity across configurations')
            contexts.append({'report':str(path),'suite':row['suite'],'private_directory':str(private),'cleanup_passed':True,'private_files_metadata':signature,'stock_GSC_payload_retained':False})
    require(len(seen)==4,'Exactly four accepted component resource contexts')
    return contexts


def collect(output,protocol_path,extras,raw_log_review=None):
    output=Path(output).resolve();require(output.is_relative_to(EVIDENCE.resolve())and not output.exists(),'New evidence-local retention directory required');output.mkdir(parents=True)
    values,semantic=protocol.read_components();protocol_data=load(protocol_path);require(protocol_data['status']=='passed'and protocol_data['restoration_passed']is True and protocol_data['original_assets_modified']is False and protocol_data['production_sources_modified']is False,'Completed protocol with exact input restoration')
    require(same(protocol_data['semantic'],semantic)and protocol_data['input_tamper_count']==16 and protocol_data['native_cli_refusals']==4,'Exact protocol scope')
    require(protocol_data['typed_negative_count']==sum(len(r['cases'])for r in protocol_data['typed_negatives'])and all(case['refused']is True for row in protocol_data['typed_negatives']for case in row['cases'])and all(row['restored']is True and row['refused']is True for row in protocol_data['input_tampers']),'Every recorded negative refused/restored')
    require(len(protocol_data['typed_negatives'])==4 and {row['key']for row in protocol_data['typed_negatives']}==set(values),'All four source/configuration parser domains')
    for row in protocol_data['cli_refusals']:
        require(row['exit_code']==2 and row['private_resource_context_created']is False and pin(row['stdout']['path'])==row['stdout']and pin(row['stderr']['path'])==row['stderr']and row['stdout']['bytes']==0 and row['stderr']['bytes']==0,'Raw native malformed-CLI refusals')
    files=sorted(p for p in BASE.rglob('*')if p.is_file());require(all(not p.is_symlink()and p.resolve().is_relative_to(BASE.resolve())for p in files),'No artifact link escapes')
    reports={p.resolve():load(p)for p in files if p.name=='report.json'};resources=check_resources(reports);functional=[];builds=[];sensitive_logs={}
    for path,report in reports.items():
        if report.get('publication_requires_raw_log_review')is True:
            for row in report.get('raw_logs',[]):
                require(pin(row['path'])=={k:row[k]for k in('path','bytes','sha256')},'Exact raw Engine log descriptor');sensitive_logs[Path(row['path']).resolve()]=row
    approvals={}
    if raw_log_review is not None:
        review=load(raw_log_review);require(review['schema']==1 and review['status']=='reviewed','Explicit original-snippet review receipt')
        for row in review['logs']:
            require(set(row)=={'path','bytes','sha256','approved_for_lossless_retention','contains_original_script_or_asset_payload'}and row['approved_for_lossless_retention']is True and row['contains_original_script_or_asset_payload']is False,'Only approved snippet-free Engine logs retained')
            path=Path(row['path']).resolve();require(path in sensitive_logs and pin(path)=={k:row[k]for k in('path','bytes','sha256')}and path not in approvals,'Unique matching reviewed Engine log');approvals[path]=row
    counts={'component_compile_attempts':0,'component_link_attempts':0,'functional_native_children':0,'native_cli_refusals':4,'full_build_or_central_steps_not_inferred_from_component_counts':True}
    for key,value in values.items():
        role,config=key.split('/');build_path=value['directory']/'report.json';build=load(build_path);require(build['status']=='passed'and same(build['inputs'],value['inputs'])and len(build['steps'])==5,'Complete real four-TU component build')
        require([step['phase']for step in build['steps']]==['compile']*4+['link'],'Actual four compile/one link command order')
        for step in build['steps']:require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Successful component compile/link stderr')
        m=value['manifest'];counts['component_compile_attempts']+=4;counts['component_link_attempts']+=1;counts['functional_native_children']+=1
        builds.append({'key':key,'report':pin(build_path),'manifest':pin(value['directory']/'actor-module-identity-manifest.json'),'build_id':m['build_id'],'binary':m['binary'],'actual_compiler_input_count':sum(len(row['inputs'])for row in m['capture']),'actual_translation_units':4,'source_mode':m['identity']['source_mode'],'caller_origin':m['identity']['caller_origin'],'hook_guard_binding':m['identity']['hook_guard_binding']})
        functional.append({'key':key,'report':pin(value['report_path']),'validation':value['parsed'],'scope':'Actual declaration/compiler proof, raw comparator leaf; source-only captured-serial/provider guards, no GAME certificate execution'})
    pack=utility.Pack(output)
    explicit=[Path(__file__),SCRATCH/'protocol_checks.py',UTILITY,w.SOURCE,Path(w.__file__),w.CENSUS,Path(protocol_path),*map(Path,extras)]
    if raw_log_review is not None:explicit.append(Path(raw_log_review))
    explicit.extend(p for p in SCRATCH.iterdir()if p.is_file()and p.suffix.lower()in SCRIPT_SUFFIXES|{'.json'})
    explicit.extend(p for p in EVIDENCE.iterdir()if p.is_file()and p.suffix.lower()in{'.json','.md','.patch'})
    all_files={p.resolve():False for p in files}
    for p in explicit:require(p.is_file(),'Explicit retained metadata missing: '+str(p));all_files[p.resolve()]=True
    for path,allowed in sorted(all_files.items(),key=lambda row:str(row[0]).casefold()):
        role='opaque-unreviewed-Engine-log-hash-only'if path in sensitive_logs and path not in approvals else classify(path,allowed)
        if role.startswith('raw-'):
            if path.suffix.lower()=='.json':load(path)
            pack.add(path,role)
        else:pack.opaque_pin(path,role)
    pack.finish();require(all(pin(row['path'])['sha256']==row['sha256']for row in pack.records+pack.opaque),'All originals stable across lossless retention')
    opaque_parts=[];opaque_inline=pack.opaque
    if len(json.dumps(pack.opaque,indent=2))>250000:
        opaque_inline=[]
        for start in range(0,len(pack.opaque),400):
            path=output/('opaque-inventory-'+str(len(opaque_parts)+1).zfill(4)+'.json');rows=pack.opaque[start:start+400];ref=save(path,{'schema':1,'scope':'Opaque copied source/build output hash descriptors only; no payload bytes','offset':start,'records':rows});ref['file']=path.name;ref['record_count']=len(rows);opaque_parts.append(ref)
        require(sum(row['record_count']for row in opaque_parts)==len(pack.opaque),'Complete bounded opaque descriptor inventory')
    index={'schema':1,'scope':'E0038 lossless metadata/log/test-source snapshot; opaque build outputs hash-only','collector':pin(__file__),'lossless_packer_dependency':pin(UTILITY),'protocol_source':pin(SCRATCH/'protocol_checks.py'),'raw_files':pack.records,'opaque_files':opaque_inline,'opaque_inventory_parts':opaque_parts,'containers':pack.fragments,'raw_file_count':len(pack.records),'opaque_file_count':len(pack.opaque),'raw_bytes':sum(r['bytes']for r in pack.records),'lossless_reassembly_verified':True,'maximum_container_bytes':utility.LIMIT,'commercial_asset_payloads_retained':False,'original_GSC_or_BSP_text_retained':False,'Engine_log_review':None if raw_log_review is None else pin(raw_log_review),'Engine_logs_approved_raw':len(approvals),'Engine_logs_unreviewed_hash_only':len(set(sensitive_logs)-set(approvals))}
    index_ref=save(output/'raw-index.json',index)
    verdict={'schema':1,'status':'COLLECTED_COMPONENT_PROOF_VERIFIED','functional':functional,'builds':builds,'common_semantic_receipt':semantic,'counts':counts,'resource_contexts':resources,'resource_cleanup_status':'PASS_ALL_RECORDED_CONTEXTS','protocol':pin(protocol_path),'protocol_counts':{k:protocol_data[k]for k in('typed_negative_count','input_tamper_count','native_cli_refusals')},'raw_index':index_ref,'startup_acceptance_made':False,'final_experiment_decision_made':False,'speed_claim':False,'full_game_tick_acceptance':False,'raw_class_leaf_is_not_certificate_or_lifecycle_proof':True,'Engine_logs_approved_raw':len(approvals),'Engine_logs_unreviewed_hash_only':len(set(sensitive_logs)-set(approvals))}
    result=save(output/'collection-verdict.json',verdict)
    for value in values.values():require(same(w.verify_inputs(value['directory']),value['inputs']),'Frozen actual compiled inputs unchanged through retention')
    return {'status':verdict['status'],'raw_index':index_ref,'collection_verdict':result,'counts':counts,'resource_contexts':len(resources),'raw_files':len(pack.records),'containers':len(pack.fragments)}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--protocol',type=Path,required=True);parser.add_argument('--extra',type=Path,action='append',default=[]);parser.add_argument('--raw-log-review',type=Path);args=parser.parse_args();print(json.dumps(collect(args.output,args.protocol,args.extra,args.raw_log_review),indent=2))


if __name__=='__main__':main()
