"""Current actual GSC/compiler and server-private actor module identity proof."""
import argparse
import ast
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

from run_native_game_runtime import ROOT,measure,windows_api,require_x86,git_output
from native_game_setanim_assets import PIN,archive_receipt
from native_game_resource_suites import validate_main

PARENT='6b1260f143ccb06b11f480124fbde7e5b94a4ed9'
BASE_SRC='5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'
GSC=ROOT/'src/game/cod1_gsc'
SOURCE=ROOT/'tools/tests/actor_module_identity_test.c'
CALLER=ROOT/'src/game/gsc_host/g_cod1_actor_bootstrap_host.inc'
HELPER=ROOT/'src/game/g_cod1_actor_module_name.h'
HOOKS=ROOT/'src/game/gsc_host/g_cod1_actor_entity_hooks.inc'
LAYOUT_SOURCES=[ROOT/'src/game/q_shared.h',ROOT/'src/game/g_cod1_actor.h',ROOT/'src/game/bg_cod1_entity_limits.h']
CENSUS=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0036/campaign-module-metadata.json'
REFERENCE=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0035/toolchain-reference.json'
STOCK_MEMBER='aitype/ally_airborne_BAR_82nd.gsc'
STOCK_SHA='014f371bd117b38feef229604aa14ec6a6826e19683c4c85de111b976a2bb9d7'
SOURCES=[SOURCE,GSC/'gsc_fixture.c',GSC/'gsc_session.c',GSC/'gsc_native_imports.c']


def require(ok,message):
    if not ok:raise ValueError(message)


def sha(path):
    with Path(path).open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def pin(path):
    p=Path(path).resolve();return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def save(path,value):Path(path).write_bytes((json.dumps(value,indent=2)+'\n').encode())
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
def same(a,b):return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)


def body_span(raw,name):
    found=list(re.finditer(rb'^(?:static )?int '+name.encode()+rb'\s*\(',raw,re.M));require(len(found)==1,'Exact production body '+name);start=found[0].start();opened=raw.index(b'{',start);depth=0
    for end in range(opened,len(raw)):
        if raw[end]==123:depth+=1
        elif raw[end]==125:
            depth-=1
            if not depth:return start,end+1
    raise ValueError('Unclosed production body')


def hook_fragments(candidate):
    parent=subprocess.check_output(['git','show',PARENT+':'+HOOKS.relative_to(ROOT).as_posix()],cwd=ROOT)
    require(re.search(rb'^#define GENTITYNUM_BITS[ \t]+COD1_ENTITY_BITS[ \t]*(?://[^\r\n]*)?\r?$',LAYOUT_SOURCES[0].read_bytes(),re.M)and re.search(rb'^#define COD1_ENTITY_BITS\s+11\s*$',LAYOUT_SOURCES[2].read_bytes(),re.M)and re.search(rb'^#define COD1_ACTOR_ENTITY_HOOKS_MAX\s+32\s*$',LAYOUT_SOURCES[1].read_bytes(),re.M),'Pinned source-derived capacities 2048 and 32')
    def history(raw):
        match=re.search(rb'typedef struct\s*\{[^}]+\}\s*ActorSpawnerHookHistory\s*;',raw);require(match is not None,'Actual private history type');return match.start(),match.end()
    start,end=history(parent);part=parent[start:end]
    parts=[b'#define ActorSpawnerHookHistory AMParentSpawnerHookHistory',part,b'#undef ActorSpawnerHookHistory'];rows=[{'name':'ActorSpawnerHookHistory','origin':'immutable-parent-git-source','reference':PARENT+':'+HOOKS.relative_to(ROOT).as_posix(),'whole_source_sha256':hashlib.sha256(parent).hexdigest(),'byte_start':start,'byte_end':end,'sha256':hashlib.sha256(part).hexdigest(),'bytes':len(part),'compiled_alias':'AMParentSpawnerHookHistory'}];fences=[]
    raw=HOOKS.read_bytes()if candidate else parent
    ranges=[('ActorSpawnerHookHistory',*history(raw))]+([('ActorSpawnerHookClassMatches',*body_span(raw,'ActorSpawnerHookClassMatches'))]if candidate else[])
    for name,start,end in ranges:
        part=raw[start:end];parts.append(part);rows.append({'name':name,'origin':'actual-current-worktree'if candidate else'immutable-parent-git-source','reference':str(HOOKS)if candidate else PARENT+':'+HOOKS.relative_to(ROOT).as_posix(),'whole_source_sha256':hashlib.sha256(raw).hexdigest(),'byte_start':start,'byte_end':end,'sha256':hashlib.sha256(part).hexdigest(),'bytes':len(part),'compiled_alias':name})
    if candidate:
        for name in('ActorSpawnerHookCurrent','ActorEntityPhaseCurrent','G_Cod1ActorRunEntityHookPhaseViaServices'):
            start,end=body_span(raw,name);fences.append({'name':name,'source':str(HOOKS),'source_sha256':sha(HOOKS),'byte_start':start,'byte_end':end,'sha256':hashlib.sha256(raw[start:end]).hexdigest(),'bytes':end-start,'role':'source-only real GAME/provider fence; not standalone runtime authority'})
        require(b'ActorSpawnerHookCurrent(ref,context->hookSerial[i])'in raw and b'context.hookSerial[i]=history->serial;'in raw and b'history->serial==serial'in raw and b'hookSerial[COD1_ACTOR_ENTITY_HOOKS_MAX]'in raw,'Captured original serial and raw-class certificate source binding')
    return b'\n'.join(parts)+b'\n',rows,fences


def caller_fragment(candidate):
    raw=CALLER.read_bytes()if candidate else subprocess.check_output(['git','show',PARENT+':'+CALLER.relative_to(ROOT).as_posix()],cwd=ROOT)
    found=list(re.finditer(rb'^static int Cod1ActorPrefixAddModuleName\s*\(',raw,re.M));require(len(found)==1,'One exact whole actual caller');start=found[0].start();opened=raw.index(b'{',start);depth=0
    for end in range(opened,len(raw)):
        if raw[end]==123:depth+=1
        elif raw[end]==125:
            depth-=1
            if not depth:break
    require(depth==0,'Complete actual body');body=raw[start:end+1]
    return body+b'\n',{'name':'Cod1ActorPrefixAddModuleName','origin':'actual-current-worktree'if candidate else'immutable-parent-git-source','reference':str(CALLER)if candidate else PARENT+':'+CALLER.relative_to(ROOT).as_posix(),'whole_source_sha256':hashlib.sha256(raw).hexdigest(),'byte_start':start,'byte_end':end+1,'body_sha256':hashlib.sha256(body).hexdigest(),'body_bytes':len(body)}


def tool_sources(candidate):
    todo=[Path(__file__).resolve()];seen=set();directory=ROOT/'tools/tests'
    while todo:
        p=todo.pop()
        if p in seen:continue
        seen.add(p)
        for n in ast.walk(ast.parse(p.read_bytes())):
            names=[a.name.split('.')[0]for a in n.names]if isinstance(n,ast.Import)else[n.module.split('.')[0]]if isinstance(n,ast.ImportFrom)and n.module and not n.level else[]
            for name in names:
                q=(directory/(name+'.py')).resolve()
                if q.is_file()and q not in seen:todo.append(q)
    return sorted(seen|set(SOURCES)|set(LAYOUT_SOURCES)|{CALLER,HOOKS,CENSUS,PIN,REFERENCE,Path(sys.executable).resolve()}|({HELPER}if candidate else set()),key=lambda p:str(p).casefold())


def source_boundary():
    require(git_output('branch','--show-current')=='optimization/native-game-runtime','Own automation branch')
    require(subprocess.run(['git','merge-base','--is-ancestor',PARENT,'HEAD'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE).returncode==0,'Immutable control parent ancestry')


def commands(d,compiler,linker,library,candidate,asan):
    flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(GSC),'/I'+str(ROOT/'src/game'),'/I'+str(d)]+(['/fsanitize=address','/Zi']if asan else['/GL'])
    compile=[[compiler,*flags,str(source),'/Fo:'+str(d/(source.stem+'.obj')),'/sourceDependencies',str(d/'dependencies')]for source in SOURCES]
    link=[linker,'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO','/OPT:REF','/STACK:8388608',*[str(d/(p.stem+'.obj'))for p in SOURCES],library,'/OUT:'+str(d/'actor-module-identity.exe'),'/MAP:'+str(d/'actor-module-identity.map')]+(['/DEBUG']if asan else['/LTCG'])
    return compile,link


def capture(d):
    out=[]
    for p in sorted((d/'dependencies').glob('*.json')):
        data=json.loads(p.read_text(encoding='utf-8-sig'));source=Path(data['Data']['Source']).resolve();require(source in SOURCES,'Actual allowed compiler Source');out.append({'record':pin(p),'data':data,'inputs':[pin(q)for q in[source,*data['Data']['Includes']]]})
    require(sorted(row['data']['Data']['Source'].casefold()for row in out)==sorted(str(p).casefold()for p in SOURCES),'Exact four-TU compiler multiset');return out


def build(d,candidate,asan,report):
    source_boundary();compiler=str(Path(shutil.which('cl')).resolve());linker=str(Path(shutil.which('link')).resolve());reference=json.loads(REFERENCE.read_text());require(sha(compiler)==reference['compiler']['sha256']and sha(linker)==reference['linker']['sha256'],'Pinned actual toolchain');library=next((Path(q)/'kernel32.lib'for q in os.environ['LIB'].split(';')if(Path(q)/'kernel32.lib').is_file()),None);require(library is not None,'Explicit kernel32.lib');library=str(library.resolve());compile,link=commands(d,compiler,linker,library,candidate,asan);fragment,origin=caller_fragment(candidate);(d/'actual_add_module_name.inc').write_bytes(fragment);hook=None
    body,parts,fences=hook_fragments(candidate);(d/'actual_spawner_class.inc').write_bytes(body);hook={'compiled_parts':parts,'source_only_fences':fences,'generated':pin(d/'actual_spawner_class.inc')}
    identity={'schema':1,'candidate':candidate,'asan':asan,'configuration':'asan'if asan else'plain','source_head':git_output('rev-parse','HEAD'),'control_parent':PARENT,'control_src_tree':BASE_SRC,'source_mode':'actual-candidate-server-caller'if candidate else'immutable-parent-server-caller','scope':'actual whole standalone compiler+Session/import objects; pure declaration host is a diagnostic input, not GAME/bootstrap authority','sources':[pin(p)for p in tool_sources(candidate)],'compiler':pin(compiler),'linker':pin(linker),'explicit_library':pin(library),'compile_commands':compile,'link_command':link,'caller_origin':origin,'generated_caller':pin(d/'actual_add_module_name.inc'),'hook_guard_binding':hook,'implicit_libraries':'MSVC/SDK CRT context, not exhaustively byte-pinned','environment':{k:os.environ.get(k,'')for k in('VCToolsInstallDir','WindowsSdkDir','INCLUDE','LIB','VSCMD_ARG_TGT_ARCH')}}
    bid=digest(identity);header=('#define AM_BUILD_ID "'+bid+'"\n#define AM_CONFIGURATION "'+identity['configuration']+'"\n#define AM_CANDIDATE '+str(int(candidate))+'\n').encode();(d/'actor_module_identity_build.h').write_bytes(header);(d/'dependencies').mkdir();save(d/'actor-module-identity-manifest.json',{'identity':identity,'build_id':bid})
    for index,command in enumerate(compile):
        step=measure(command,d,'compile-'+str(index),windows_api());step['phase']='compile';report['steps'].append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Actual compile failed')
    step=measure(link,d,'link',windows_api());step['phase']='link';report['steps'].append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Actual link failed');exe=d/'actor-module-identity.exe';require_x86(exe);runtime=None
    if asan:
        original=Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll';runtime=pin(original);shutil.copy2(original,d/original.name);require(sha(d/original.name)==runtime['sha256'],'Matching runtime copied')
    record={'identity':identity,'build_id':bid,'capture':capture(d),'objects':[pin(d/(p.stem+'.obj'))for p in SOURCES],'binary':pin(exe),'map':pin(d/'actor-module-identity.map'),'asan_runtime':runtime};save(d/'actor-module-identity-manifest.json',record);return record


def verify_inputs(directory):
    source_boundary();d=Path(directory).resolve();p=d/'actor-module-identity-manifest.json';m=json.loads(p.read_text());i=m['identity'];require(digest(i)==m['build_id'],'Self source identity')
    for row in i['sources']+[i['compiler'],i['linker'],i['explicit_library'],i['generated_caller'],m['binary'],m['map'],*m['objects']]:require(pin(row['path'])==row,'Pinned input/artifact changed')
    require([row['path']for row in i['sources']]==[str(p.resolve())for p in tool_sources(i['candidate'])],'Complete static owned-source set')
    fragment,origin=caller_fragment(i['candidate']);require(origin==i['caller_origin']and fragment==(d/'actual_add_module_name.inc').read_bytes(),'Exact actual complete caller/readback')
    require(commands(d,i['compiler']['path'],i['linker']['path'],i['explicit_library']['path'],i['candidate'],i['asan'])==(i['compile_commands'],i['link_command']),'Exact compiler/linker recipes');require(capture(d)==m['capture'],'Actual compiler inputs readback')
    primary=next(row for row in m['capture']if Path(row['data']['Data']['Source']).resolve()==SOURCE);includes={row['path']for row in primary['inputs']};require(str((d/'actual_add_module_name.inc').resolve())in includes and str((GSC/'gsc_session.h').resolve())in includes and str((d/'actual_spawner_class.inc').resolve())in includes,'Actual caller/public types/history compiled')
    body,parts,fences=hook_fragments(i['candidate']);require(i['hook_guard_binding']=={'compiled_parts':parts,'source_only_fences':fences,'generated':pin(d/'actual_spawner_class.inc')}and body==(d/'actual_spawner_class.inc').read_bytes(),'Exact history/raw comparison compiled bodies vs source-only provider fence binding')
    if i['candidate']:
        require(str(HELPER.resolve())in includes,'Actual private candidate helper compiled')
    else:require(str(HELPER.resolve())not in includes,'Control does not compile candidate helper')
    expected=('#define AM_BUILD_ID "'+m['build_id']+'"\n#define AM_CONFIGURATION "'+i['configuration']+'"\n#define AM_CANDIDATE '+str(int(i['candidate']))+'\n').encode();require((d/'actor_module_identity_build.h').read_bytes()==expected,'Exact identity header')
    if m['asan_runtime']:require(pin(m['asan_runtime']['path'])==m['asan_runtime']and sha(d/Path(m['asan_runtime']['path']).name)==m['asan_runtime']['sha256'],'Pinned ASan runtime/copy')
    return {'manifest':m,'manifest_sha256':sha(p)}


def fnv(data):
    value=14695981039346656037
    for byte in data:value=((value^byte)*1099511628211)&((1<<64)-1)
    return value


@contextmanager
def prepare_assets(main,logs,report):
    main=validate_main(main);logs=Path(logs).resolve();require(logs.is_dir()and not logs.is_relative_to(main.parent),'Retained logs outside original installation');census=json.loads(CENSUS.read_text());require(census['status']=='completed_original_metadata_census'and census['resource_payloads_written']is False and census['original_GSC_or_BSP_text_published']is False,'Independent original campaign metadata');expected={row['name']:row for row in json.loads(PIN.read_text())['original_pk3']};archive=main/'pak5.pk3';original=archive_receipt(archive,expected);receipt={'schema':1,'suite':'actor-module-identity','census':pin(CENSUS),'archive':original,'stock_member':STOCK_MEMBER,'stock_source_sha256':STOCK_SHA,'stock_source_bytes':2101,'unique_stock_classes':90,'sequence_maps':49,'sequence_calls':2117,'GAME_authority':False,'original_payloads_published':False};report.setdefault('resource_inputs',[]).append(receipt);tmp=tempfile.TemporaryDirectory(prefix='ngr-actor-module-');cwd=Path(tmp.name);receipt['private_directory']=str(cwd)
    try:
        with zipfile.ZipFile(archive)as z:
            matches=[row for row in z.infolist()if row.filename==STOCK_MEMBER];require(len(matches)==1,'Exact original stock module member');info=matches[0];data=z.read(info);require(len(data)==2101 and hashlib.sha256(data).hexdigest()==STOCK_SHA,'Unmodified stock module bytes');receipt['stock_crc32']=info.CRC;receipt['stock_fnv64']=fnv(data);(cwd/'stock_actor.gsc').write_bytes(data)
        unique=[]
        rejected=set(census['baseline_grammar_rejected_stock_classnames']);require(not census['casefold_grammar_rejected_stock_classnames'],'Current complete stock suffix corpus admitted')
        for module in census['actor_modules_from_BSP']:
            for raw in module['raw_classnames']:unique.append((raw,module['canonical_module'],int(raw not in rejected),1))
        require(len(unique)==90 and len({row[0]for row in unique})==90,'Complete unique stock classname corpus');(cwd/'stock-classnames.tsv').write_text(''.join(f'{raw}\t{module}\t{control}\t{candidate}\n'for raw,module,control,candidate in unique),encoding='ascii',newline='\n');receipt['control_stock_admitted']=sum(row[2]for row in unique);receipt['candidate_stock_admitted']=sum(row[3]for row in unique)
        lines=[];calls=control_calls=candidate_calls=0
        for index,bsp in enumerate(census['BSP_members']):
            lines.append(f'M\t{index}\n');entries=[];control_roots=set();candidate_roots=set()
            for row in bsp['actor_classes']:
                for ordinal in row['entity_ordinals']:entries.append((ordinal,row))
            for ordinal,row in sorted(entries,key=lambda pair:pair[0]):
                control=int(row['baseline_lowercase_grammar_accepted']);candidate=int(row['ascii_casefold_grammar_accepted']);lines.append(f'C\t{row["classname"]}\t{row["canonical_module"]}\t{control}\t{candidate}\n');calls+=1;control_calls+=control;candidate_calls+=candidate
                if control:control_roots.add(row['canonical_module'])
                if candidate:candidate_roots.add(row['canonical_module'])
            require(len(candidate_roots)<=32 and len(control_roots)<=32,'Unchanged actual module capacity');lines.append(f'E\t{len(control_roots)}\t{len(candidate_roots)}\n')
        require(len(census['BSP_members'])==49 and calls==2117,'Complete metadata-driven per-map sequence count');(cwd/'map-sequences.tsv').write_text(''.join(lines),encoding='ascii',newline='\n');receipt.update(control_sequence_admitted=control_calls,candidate_sequence_admitted=candidate_calls);receipt['private_files']=[pin(cwd/name)for name in('stock_actor.gsc','stock-classnames.tsv','map-sequences.tsv')];yield cwd
        require(all(sha(row['path'])==row['sha256']for row in receipt['private_files']),'Private original/metadata bytes unchanged');require(archive_receipt(archive,expected)==original,'Original archive unchanged')
    finally:tmp.cleanup();receipt['cleanup_passed']=not cwd.exists();save(logs/'resource-inputs.json',receipt);require(receipt['cleanup_passed'],'Private resources cleanup')


def typed(row,keys):
    require(type(row)is dict and set(row)==set(keys),'Exact native fields')
    for key,kind in keys.items():require(type(row[key])is kind,'Exact native type: '+key)


def validate_output(text,manifest,resources):
    def unique(pairs):
        out={}
        for key,value in pairs:require(key not in out,'Duplicate native JSON key');out[key]=value
        return out
    lines=text.splitlines();markers=['ACTOR_MODULE_SOURCE','ACTOR_MODULE_LAYOUT','ACTOR_MODULE_SERVER','ACTOR_MODULE_VM','ACTOR_MODULE_RESULT'];require(len(lines)==5 and[line.split(' ',1)[0]for line in lines]==markers,'Exact native marker order');rows=[json.loads(line.split(' ',1)[1],object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))for line in lines];source,layout,server,vm,result=rows;i=manifest['identity'];candidate=i['candidate']
    expected={'schema':1,'build_id':manifest['build_id'],'configuration':i['configuration'],'candidate':candidate,'stock_bytes':2101,'stock_fnv64':resources['stock_fnv64'],'stock_execution':False,'GAME_authority':False};typed(source,{k:type(v)for k,v in expected.items()});require(source==expected,'Actual source/configuration/stock content identity')
    typed(layout,{'schema':int,'pointer_bytes':int,'host_bytes':int,'capacity':int,'root_bytes':int,'module_count_offset':int,'module_roots_offset':int,'history_bytes':int,'parent_history_bytes':int,'history_delta':int,'history_capacity_source':int,'history_static_delta':int,'phase_hook_serial_bytes_source':int});require(layout['schema']==1 and layout['pointer_bytes']==4 and layout['capacity']==32 and layout['root_bytes']==128 and layout['module_count_offset']==4 and layout['module_roots_offset']==8 and layout['host_bytes']>=layout['module_roots_offset']+4096 and layout['history_bytes']==(176 if candidate else 48)and layout['parent_history_bytes']==48 and layout['history_delta']==(128 if candidate else 0)and layout['history_capacity_source']==2048 and layout['history_static_delta']==(262144 if candidate else 0)and layout['phase_hook_serial_bytes_source']==(256 if candidate else 0),'Actual public host/history x86 layout; static capacity and PhaseContext growth source-derived')
    expected={'schema':1,'edge_cases':20,'suffix_byte_cases':256,'suffix_helper_cases':256 if candidate else 0,'capacity_calls':36,'unique_stock_cases':90,'stock_admitted':resources['candidate_stock_admitted'if candidate else'control_stock_admitted'],'stock_refused':90-resources['candidate_stock_admitted'if candidate else'control_stock_admitted'],'metadata_sequence_maps':49,'metadata_sequence_calls':2117,'metadata_sequence_admitted':resources['candidate_sequence_admitted'if candidate else'control_sequence_admitted'],'metadata_sequence_refused':2117-resources['candidate_sequence_admitted'if candidate else'control_sequence_admitted'],'direct_helper_cases':9 if candidate else 0,'raw_class_comparison_cases':9 if candidate else 0,'raw_comparator_is_not_certificate':True,'refusal_state_preserved':True,'raw_classnames_preserved':True,'full_capacity_alias_checked':True};typed(server,{k:type(v)for k,v in expected.items()});require(server==expected,'Complete stock/edge/capacity server declaration proof')
    expected={'schema':1,'stock_compile_profiles':2,'stock_function_labels':3,'stock_dependency_modules':12,'stock_link_refused_missing_dependencies':True,'wire_link_profiles':4,'duplicate_refusals':4,'strict_function_case_refusals':6,'names_function_case_matches':6,'factory_function_policy_unchanged':True,'canonical_module_identity':True,'server_digit_first_preserved':True,'VM_digit_first_refused':True};typed(vm,{k:type(v)for k,v in expected.items()});require(vm==expected,'Actual stock compile-only and separate linked VM wire proof')
    expected={'schema':1,'status':'passed','GAME_bootstrap_execution':False,'stock_GSC_execution':False,'stock_GSC_modified':False};typed(result,{k:type(v)for k,v in expected.items()});require(result==expected,'Explicit component acceptance boundary');return dict(zip(('source','layout','server','vm','result'),rows))


def main():
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--build-dir',type=Path);g.add_argument('--reuse-build',type=Path);p.add_argument('--output',type=Path);p.add_argument('--main',type=Path);p.add_argument('--candidate',action='store_true');p.add_argument('--asan',action='store_true');p.add_argument('--build-only',action='store_true');a=p.parse_args()
    if os.name!='nt':p.error('Windows only')
    if a.reuse_build and(a.candidate or a.asan or a.build_only or not a.output):p.error('Reuse requires output and no build options')
    if not a.build_only and not a.main:p.error('--main required')
    if a.build_dir and(os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link')):p.error('Use MSVC x86 environment')
    d=(a.output if a.reuse_build else a.build_dir).resolve()
    if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or(a.reuse_build and(d==a.reuse_build.resolve()or d.is_relative_to(a.reuse_build.resolve())))or(d.exists()and(not d.is_dir()or any(d.iterdir()))):p.error('New/empty safe output required')
    d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[]}
    try:
        directory=a.reuse_build.resolve()if a.reuse_build else d
        if not a.reuse_build:build(directory,a.candidate,a.asan,report)
        verified=verify_inputs(directory);report['inputs']=verified
        if not a.build_only:
            with prepare_assets(a.main,d,report)as cwd:
                step=measure([str(directory/'actor-module-identity.exe')],d,'native',windows_api(),cwd=cwd);step['phase']='native';report['steps'].append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Native functional exit/stderr');report['validation']=validate_output(Path(step['stdout']).read_text(),verified['manifest'],report['resource_inputs'][-1])
        require(verify_inputs(directory)==verified,'Frozen compiled inputs changed');report['status']='passed'
    except BaseException as error:report.update(status='failed',error=type(error).__name__+': '+str(error));raise
    finally:save(d/'report.json',report)
    print('PASS '+str(d/'report.json'))


if __name__=='__main__':main()
