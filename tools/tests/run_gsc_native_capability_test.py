"""Whole production GSC compiler and public native-call capability diagnostics.
No runtime, GAME authority, stock execution or production implementation change.
"""
import argparse
import ast
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from run_native_game_runtime import ROOT,measure,windows_api,require_x86,git_output
from native_game_setanim_assets import PIN,archive_receipt
from native_game_resource_suites import validate_main

PARENT='7263dd1a79c7f2c479b833f9df597d49f2be6ecb'
SRC='5bb7b8dfe6028421ce9cb716b87eb7c968baf131'
GSC=ROOT/'src/game/cod1_gsc'
SOURCE=ROOT/'tools/tests/gsc_native_capability_test.c'
SOURCES=[SOURCE,GSC/'gsc_fixture.c',GSC/'gsc_session.c',GSC/'gsc_native_imports.c']
EVIDENCE=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0037'
CENSUS=EVIDENCE/'original-native-metadata.json'
BOUNDARY=EVIDENCE/'source-boundary.json'
REFERENCE=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0035/toolchain-reference.json'
WITNESSES=[ROOT/'src/game/gsc_host/g_cod1_gsc_test.c',ROOT/'src/game/gsc_host/g_cod1_randomfloat_host.inc',GSC/'gsc_session_modules.inc',GSC/'gsc_dynamic_randomfloat_descriptor.inc',GSC/'gsc_link_audit.inc',GSC/'gsc_expression_bind.inc',GSC/'gsc_vm_randomfloat.inc',GSC/'gsc_vm_r232_source_float.inc']
STOCK=[('combat.gsc','pak5.pk3','animscripts/combat.gsc',28037,'0af12f2ccebba5eaa2b0e970c869b691cf54b06228ad8231e65e3dc2bd6fc60e','randomfloat',350,'RechamberThread'),('burnville.gsc','pak4.pk3','maps/burnville.gsc',54680,'91bdabbbf0a5f539c8406ef37582596a447db00afa106200bb647f2d735e948c','magicbullet',563,'temp_bullet')]
NAMES=('default_unknown','literal_inexact_integer','literal_statement','literal_expression','literal_zero','literal_negative','literal_rounded_decimal','literal_parameter','literal_vector','literal_string','literal_missing_GetFloat','literal_extra_argument','dynamic_statement','dynamic_expression','dynamic_parameter','dynamic_field','dynamic_vector','dynamic_string','dynamic_rounded_decimal','dynamic_missing_GetFloat','dynamic_extra_argument','dynamic_callable_case','local_statement_shadow','local_expression_shadow','magicbullet_statement','magicbullet_expression','magicbullet_callable_case','magicbullet_local_script','qualified_magicbullet_missing','qualified_randomfloat_missing','counterfactual_map_decimal','counterfactual_map_vector')
LINK=(0,0,1,1,1,1,0,0,0,0,1,0,1,1,1,1,0,0,0,1,1,1,1,1,0,0,0,1,0,0,1,0)
NATIVE=(0,0,1,1,1,1,0,0,0,0,1,0,1,1,1,1,0,0,0,1,1,1,0,0,0,0,0,0,0,0,1,0)
ROOT_KINDS=((1,),(1,),(1,),(1,),(1,),(5,),(1,),(4,),(12,),(2,),(),(1,1),(1,),(1,),(4,),(8,),(12,),(2,),(1,),(),(1,1),(1,),(1,),(2,),(2,12,12),(2,12,12),(2,12,12),(2,12,12),(2,12,12),(1,),(1,),(12,))
NUMBERS=((.25,),(16777217,),(.25,),(.25,),(0,),(.5,),(.2,),(),(1,2,3),(),(),(.25,99),(.25,),(.25,),(),(),(1,2,3),(),(.2,),(),(.25,99),(.25,),(.2,),(),(0,0,0,1,1,1),(0,0,0,1,1,1),(0,0,0,1,1,1),(0,0,0,1,1,1),(0,0,0,1,1,1),(.25,),(.2,),(1,2,3))


def require(ok,message):
    if not ok:raise ValueError(message)


def sha(path):
    with Path(path).open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def pin(path):
    p=Path(path).resolve();return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}


def save(path,value):Path(path).write_bytes((json.dumps(value,indent=2)+'\n').encode())
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
def same(a,b):return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)


def authored_cases():
    found=re.findall(r'^ \{"([^"\n]+)",("(?:\\.|[^"\\])*")\s*,"([^"\n]+)",(\d+),(\d+),(\d+)\}',SOURCE.read_text(),re.M)
    require(len(found)==32,'Exact authored C matrix literal metadata')
    rows=[]
    for index,(name,literal,target,profile,link,native)in enumerate(found):
        data=ast.literal_eval(literal).encode('ascii');require(name==NAMES[index]and int(link)==LINK[index]and int(native)==NATIVE[index],'Independent predeclared authored matrix identity');raw=re.search(r'\b('+target+r')\s*\(',data.decode(),re.I);require(raw is not None,'Authored target syntax token')
        rows.append({'name':name,'profile':int(profile),'target':target,'raw_target':raw.group(1),'bytes':len(data),'fnv64':fnv(data),'requested_module':'other'if index in(28,29)else''})
    return rows


def source_boundary():
    require(git_output('branch','--show-current')=='optimization/native-game-runtime','Owned automation branch')
    require(subprocess.run(['git','merge-base','--is-ancestor',PARENT,'HEAD'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE).returncode==0,'Accepted parent ancestry')
    require(git_output('rev-parse','HEAD:src')==SRC and not git_output('diff','--name-only','HEAD','--','src')and not git_output('ls-files','--others','--exclude-standard','--','src'),'Unchanged accepted production src tree')


def tool_sources():
    todo=[Path(__file__).resolve()];seen=set();directory=ROOT/'tools/tests'
    while todo:
        path=todo.pop()
        if path in seen:continue
        seen.add(path)
        for node in ast.walk(ast.parse(path.read_bytes())):
            names=[a.name.split('.')[0]for a in node.names]if isinstance(node,ast.Import)else[node.module.split('.')[0]]if isinstance(node,ast.ImportFrom)and node.module and not node.level else[]
            for name in names:
                candidate=(directory/(name+'.py')).resolve()
                if candidate.is_file()and candidate not in seen:todo.append(candidate)
    return sorted(seen|set(SOURCES)|set(WITNESSES)|{CENSUS,BOUNDARY,PIN,REFERENCE,Path(sys.executable).resolve()},key=lambda p:str(p).casefold())


def commands(directory,compiler,linker,library,asan):
    flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(GSC),'/I'+str(directory)]+(['/fsanitize=address','/Zi']if asan else['/GL'])
    compile_commands=[[compiler,*flags,str(path),'/Fo:'+str(directory/(path.stem+'.obj')),'/sourceDependencies',str(directory/'dependencies')]for path in SOURCES]
    link=[linker,'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO','/OPT:REF','/STACK:8388608',*[str(directory/(path.stem+'.obj'))for path in SOURCES],library,'/OUT:'+str(directory/'gsc-native-capability.exe'),'/MAP:'+str(directory/'gsc-native-capability.map')]+(['/DEBUG']if asan else['/LTCG'])
    return compile_commands,link


def capture(directory):
    rows=[]
    for path in sorted((directory/'dependencies').glob('*.json')):
        value=json.loads(path.read_text(encoding='utf-8-sig'));source=Path(value['Data']['Source']).resolve();require(source in SOURCES,'Actual allowed compiler Source');rows.append({'record':pin(path),'data':value,'inputs':[pin(p)for p in[source,*value['Data']['Includes']]]})
    require(sorted(row['data']['Data']['Source'].casefold()for row in rows)==sorted(str(p).casefold()for p in SOURCES),'Exact four-TU compiler multiset');return rows


def build(directory,asan,report):
    source_boundary();compiler=str(Path(shutil.which('cl')).resolve());linker=str(Path(shutil.which('link')).resolve());reference=json.loads(REFERENCE.read_bytes());require(sha(compiler)==reference['compiler']['sha256']and sha(linker)==reference['linker']['sha256'],'Accepted toolchain identities');library=next((Path(p)/'kernel32.lib'for p in os.environ['LIB'].split(';')if(Path(p)/'kernel32.lib').is_file()),None);require(library is not None,'Explicit kernel32.lib');library=str(library.resolve());compile_commands,link=commands(directory,compiler,linker,library,asan)
    identity={'schema':1,'asan':asan,'configuration':'asan'if asan else'plain','source_head':git_output('rev-parse','HEAD'),'source_head_src_tree':SRC,'reference_parent':PARENT,'source_mode':'whole-current-production-compiler-no-overlay','scope':'Public compile/link/audit/syntax diagnostics; no runtime or GAME authority. Stock profile3 is a declared relevant parser-capability projection, not full Session admission.','sources':[pin(p)for p in tool_sources()],'source_only_GAME_profile_witnesses':[pin(p)for p in WITNESSES],'compiler':pin(compiler),'linker':pin(linker),'explicit_library':pin(library),'compile_commands':compile_commands,'link_command':link,'implicit_libraries':'MSVC/SDK CRT context, not exhaustively byte-pinned','environment':{k:os.environ.get(k,'')for k in('VCToolsInstallDir','WindowsSdkDir','INCLUDE','LIB','VSCMD_ARG_TGT_ARCH')}}
    bid=digest(identity);(directory/'gsc_native_capability_build.h').write_bytes(('#define CAP_BUILD_ID "'+bid+'"\n#define CAP_CONFIGURATION "'+identity['configuration']+'"\n').encode());(directory/'dependencies').mkdir();save(directory/'gsc-native-capability-manifest.json',{'identity':identity,'build_id':bid})
    for index,command in enumerate(compile_commands):
        step=measure(command,directory,'compile-'+str(index),windows_api());step['phase']='compile';report['steps'].append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Actual compile exit/stderr')
    step=measure(link,directory,'link',windows_api());step['phase']='link';report['steps'].append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Actual link exit/stderr');binary=directory/'gsc-native-capability.exe';require_x86(binary);runtime=None
    if asan:
        original=Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll';runtime=pin(original);shutil.copy2(original,directory/original.name);require(sha(directory/original.name)==runtime['sha256'],'Matching ASan runtime copied')
    result={'identity':identity,'build_id':bid,'capture':capture(directory),'objects':[pin(directory/(p.stem+'.obj'))for p in SOURCES],'binary':pin(binary),'map':pin(directory/'gsc-native-capability.map'),'asan_runtime':runtime};save(directory/'gsc-native-capability-manifest.json',result);return result


def verify_inputs(directory,check_current_sources=True):
    if check_current_sources:source_boundary()
    directory=Path(directory).resolve();path=directory/'gsc-native-capability-manifest.json';manifest=json.loads(path.read_bytes());identity=manifest['identity'];require(type(identity['asan'])is bool and identity['configuration']==('asan'if identity['asan']else'plain')and identity['source_head_src_tree']==SRC and identity['source_mode']=='whole-current-production-compiler-no-overlay'and digest(identity)==manifest['build_id'],'Typed source/configuration/build identity')
    for row in identity['sources']+[identity['compiler'],identity['linker'],identity['explicit_library'],manifest['binary'],manifest['map'],*manifest['objects']]:require(pin(row['path'])==row,'Pinned compiler/source/artifact changed')
    require([row['path']for row in identity['sources']]==[str(p.resolve())for p in tool_sources()]and identity['source_only_GAME_profile_witnesses']==[pin(p)for p in WITNESSES],'Complete actual owned-source set and source-only GAME boundary')
    require(commands(directory,identity['compiler']['path'],identity['linker']['path'],identity['explicit_library']['path'],identity['asan'])==(identity['compile_commands'],identity['link_command'])and capture(directory)==manifest['capture'],'Exact actual command and compiler-input readback')
    primary=next(row for row in manifest['capture']if Path(row['data']['Data']['Source']).resolve()==SOURCE);includes={row['path']for row in primary['inputs']};require(str((directory/'gsc_native_capability_build.h').resolve())in includes and str((GSC/'gsc_fixture.h').resolve())in includes and str((GSC/'gsc_session.h').resolve())in includes,'Actual public APIs and identity header compiled')
    require((directory/'gsc_native_capability_build.h').read_bytes()==('#define CAP_BUILD_ID "'+manifest['build_id']+'"\n#define CAP_CONFIGURATION "'+identity['configuration']+'"\n').encode(),'Exact self-ID input')
    if manifest['asan_runtime']:require(pin(manifest['asan_runtime']['path'])==manifest['asan_runtime']and sha(directory/Path(manifest['asan_runtime']['path']).name)==manifest['asan_runtime']['sha256'],'ASan runtime/copy identities')
    return {'manifest':manifest,'manifest_sha256':sha(path)}


def fnv(data):
    result=14695981039346656037
    for byte in data:result=((result^byte)*1099511628211)&((1<<64)-1)
    return result


@contextmanager
def prepare_assets(main,logs,report):
    main=validate_main(main);logs=Path(logs).resolve();require(logs.is_dir()and not logs.is_relative_to(main.parent),'Retained logs outside original install');expected={row['name']:row for row in json.loads(PIN.read_bytes())['original_pk3']};census=json.loads(CENSUS.read_bytes());require(census['status']=='completed_read_only_original_metadata'and census['original_payloads_written']is False and census['original_GSC_text_published']is False,'Independent original metadata only');receipt={'schema':1,'suite':'gsc-native-capability','stock_GSC_modified':False,'original_payloads_published':False,'GAME_authority':False,'census':pin(CENSUS),'archives':[],'resources':[]};report.setdefault('resource_inputs',[]).append(receipt);temporary=tempfile.TemporaryDirectory(prefix='ngr-gsc-capability-');directory=Path(temporary.name);receipt['private_directory']=str(directory)
    try:
        for filename,archive,member,size,digest_value,target,line,owner in STOCK:
            archive_pin=archive_receipt(main/archive,expected)
            with zipfile.ZipFile(main/archive)as package:
                entries=[i for i in package.infolist()if i.filename==member];require(len(entries)==1,'Exact selected original member');info=entries[0];data=package.read(info)
            require(len(data)==size and hashlib.sha256(data).hexdigest()==digest_value and b'\0'not in data,'Whole unchanged original source');(directory/filename).write_bytes(data);matches=[row for row in census['target_line_matches']if row['member']==member and row['archive']==archive];require(len(matches)==1 and matches[0]['sha256']==digest_value,'Independent selected stock descriptor');sites=[s for s in matches[0]['sites']if s['native_candidate']==target and s['line']==line];require(len(sites)==1 and sites[0]['enclosing_function']['name']==owner,'Independent static owner/source coordinates');site=sites[0];raw_call=data[site['raw_offset']:site['raw_offset']+site['call_bytes']];require(hashlib.sha256(raw_call).hexdigest()==site['call_sha256'],'Exact private lexical target source span')
            record={'private_file':pin(directory/filename),'member':member,'archive':archive,'bytes':size,'sha256':digest_value,'crc32':info.CRC,'fnv64':fnv(data),'target':target,'line':line,'owner':owner,'argc':site['argc'],'lexical_offset':site['raw_offset'],'line_sha256':site['line_sha256'],'source_function_attribution':'Independent source inference checked against actual compiler public owner','first_string':None}
            if target=='magicbullet':
                match=re.match(rb'magicbullet\s*\(\s*"([^"\\]*)"',raw_call);require(match is not None and len(match.group(1))==4,'Bounded first literal metadata');record['first_string']={'bytes':len(match.group(1)),'fnv64':fnv(match.group(1))}
            receipt['archives'].append(archive_pin);receipt['resources'].append(record)
        yield directory
    finally:
        try:
            for row in receipt['resources']:require(pin(row['private_file']['path'])==row['private_file'],'Private whole input changed')
            require([archive_receipt(main/row['archive'],expected)for row in receipt['resources']]==receipt['archives'],'Original archives unchanged')
        finally:temporary.cleanup();receipt['cleanup_passed']=not directory.exists();save(logs/'resource-inputs.json',receipt)
        require(receipt['cleanup_passed'],'Private resources cleanup')


def typed(value,fields):
    require(type(value)is dict and set(value)==set(fields),'Exact native record keys')
    for key,kind in fields.items():require(type(value[key])is kind,'Exact native type '+key)


def bits(number):return struct.unpack('<I',struct.pack('<f',number))[0]


def validate_tree(nodes,argc,root_kinds,numeric,first_string=None):
    require(type(nodes)is list and len(nodes)<=64,'Bounded actual argument tree');roots=[];numbers=[]
    fields={key:int for key in('expr','depth','parent','kind','operator','left','right','argc','integer_tag','number_bits','string_bytes','string_fnv64')};fields['args']=list
    for node in nodes:
        typed(node,fields);require(0<=node['depth']<=12 and 0<=node['kind']<=22 and 0<=node['argc']<=16 and len(node['args'])==node['argc']and all(type(x)is int and x>=0 for x in node['args'])and 0<=node['number_bits']<=0xffffffff and 0<=node['string_fnv64']<1<<64,'Actual bounded typed syntax node')
        if node['parent']==-1:require(node['depth']==0,'Root depth');roots.append(node)
        if node['kind']==1:numbers.append(node['number_bits'])
        else:require(node['number_bits']==0,'Non-number syntax has no numeric payload claim')
        if node['kind']not in(2,3,20,21):require(node['string_bytes']==0 and node['string_fnv64']==0,'No string payload on non-string syntax')
    require(len(roots)==argc and tuple(x['kind']for x in roots)==tuple(root_kinds),'Exact argument count/root kinds')
    require(numbers==[bits(x)for x in numeric],'Pinned numeric argument bit patterns')
    if first_string is not None:require(roots[0]['string_bytes']==first_string['bytes']and roots[0]['string_fnv64']==first_string['fnv64'],'Independent original string length/hash, no literal text')


def validate_output(text,manifest,resources):
    def unique(pairs):
        result={}
        for key,value in pairs:require(key not in result,'Duplicate native JSON key');result[key]=value
        return result
    lines=text.splitlines();require(len(lines)==36 and [line.split(' ',1)[0]for line in lines]==['CAPABILITY_SOURCE']+['CAPABILITY_CASE']*34+['CAPABILITY_RESULT'],'Exact finite native marker order/count');rows=[json.loads(line.split(' ',1)[1],object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))for line in lines];source=rows[0];identity=manifest['identity'];expected={'schema':1,'build_id':manifest['build_id'],'configuration':identity['configuration'],'authored_cases':32,'stock_cases':2,'pointer_bytes':4,'float_bytes':4,'runtime_construction':False,'GAME_authority':False,'stock_execution':False,'numeric_semantics_claim':False,'audit_randomfloat_tag':30,'expression_randomfloat_tag':23};typed(source,{k:type(v)for k,v in expected.items()});require(source==expected,'Source/configuration and zero-authority scope; independently source-derived enum extension tags');authored=authored_cases()
    casefields={k:int for k in('schema','case','profile','target_line','source_bytes','source_fnv64','draws','diagnostic_bytes','diagnostic_fnv64','diagnostic_line')};casefields.update({k:str for k in('name','module','target')});casefields.update({k:bool for k in('stock','compile_ok','link_ok','runtime_permission','authored_entry_bridge')});casefields.update({k:list for k in('arguments_before','arguments_after')});casefields.update(before=dict,after=dict)
    snapshotfields={k:int for k in('matched','site_kind','binding','outcome','issues','instruction','expr','function_index','module_index','line','col','offset','argc','expression_target_kind','function_arity','function_code_start','function_code_end','function_expr_start','function_expr_end')};snapshotfields.update({k:str for k in('module','function','name','requested_module')});snapshotfields.update({k:bool for k in('expression_binding_available','expression_committed','audit_randomfloat_native','expression_randomfloat_native')});snapshotfields['args']=list
    for index,row in enumerate(rows[1:-1]):
        require(type(row)is dict and row.get('compile_ok')is True,'Exact typed owner proof requires full stock/authored module compile; earlier parse refusal is retained but incomplete');typed(row,casefields);require(row['schema']==1 and row['case']==index and row['stock']==(index>=32)and row['runtime_permission']is False and row['draws']==0 and row['authored_entry_bridge']==(index>=32),'Exact finite selection and no execution')
        for name in('before','after'):
            snap=row[name];typed(snap,snapshotfields);require(snap['matched']==1 and snap['module']==row['module']and snap['name'].lower()==row['target']and snap['line']>0 and snap['col']>0 and snap['offset']<row['source_bytes']and snap['argc']==len(snap['args'])and 0<=snap['argc']<=16 and all(type(x)is int and x>=0 for x in snap['args']),'Actual public target coordinates/function/args')
        before,after=row['before'],row['after'];require(before['expression_committed']is False and after['expression_committed']==(row['link_ok']and after['expression_binding_available']),'Exact pre/post actual committed-expression policy')
        for snap in(before,after):
            require(snap['audit_randomfloat_native']==(snap['binding']==30)and snap['expression_randomfloat_native']==(snap['expression_binding_available']and snap['expression_target_kind']==23),'Exact actual public binding tag/flag consistency')
            if not snap['expression_binding_available']:require(snap['expression_target_kind']==0 and snap['expression_committed']is False,'No expression binding for a statement')
        stable=('instruction','expr','function_index','module_index','line','col','offset','module','function','name','requested_module','argc','args','function_arity','function_code_start','function_code_end','function_expr_start','function_expr_end');require(all(before[k]==after[k]for k in stable)and same(row['arguments_before'],row['arguments_after']),'Syntax/owner stable across attempted link; resolution fields may roll back')
        require(row['diagnostic_bytes']>=0 and 0<=row['diagnostic_fnv64']<1<<64 and row['diagnostic_line']>=0,'Sanitized bounded diagnostic metadata')
        if not row['link_ok']:require(after['expression_committed']is False,'Failed link cannot grant committed expression')
        if index<32:
            entry=authored[index];profile=0 if index==0 else 1 if index<=11 else 4 if index>=30 else 2;require(row['source_bytes']==entry['bytes']and row['source_fnv64']==entry['fnv64']and row['target']==entry['target']and before['name']==entry['raw_target']and before['requested_module']==entry['requested_module'],'Actual authored full source/target identity');require(row['name']==NAMES[index]and row['profile']==profile and row['module']=='diagnostic/case'and row['target_line']==0 and row['link_ok']==bool(LINK[index]),'Predeclared authored link matrix')
            observed=row['link_ok']and(after['audit_randomfloat_native']or after['expression_randomfloat_native']);require(observed==bool(NATIVE[index]),'Observed actual link/native resolution distinction');validate_tree(row['arguments_before'],before['argc'],ROOT_KINDS[index],NUMBERS[index])
            require(before['function']=='main'and before['line']==1,'Authored source owner/line')
        else:
            stock=resources['resources'][index-32];require(row['name']==('stock_combat'if index==32 else'stock_burnville')and row['profile']==3 and row['module']==stock['member'][:-4]and row['target']==stock['target']and row['target_line']==stock['line']and row['source_bytes']==stock['bytes']and row['source_fnv64']==stock['fnv64']and before['line']==stock['line']and before['offset']==stock['lexical_offset']and before['function']==stock['owner']and before['argc']==stock['argc']and row['link_ok']is False,'Whole exact original stock public typed target proof; partial graph not admitted')
            require(before['name']==stock['target']and before['requested_module']=='','Exact original unqualified raw target spelling');validate_tree(row['arguments_before'],before['argc'],(1,)if index==32 else(2,6,6),(.2,)if index==32 else(10,10,100,0,0,20),stock['first_string'])
    result=rows[-1];expected={'schema':1,'status':'completed','authored_passed':32,'stock_compiled':2,'stock_diagnostics':2,'runtime_construction':False,'draws':0,'GAME_authority':False,'console_calls':0,'stock_payloads_published':False};typed(result,{k:type(v)for k,v in expected.items()});require(result==expected,'Completed whole-stock diagnostic boundary, not runtime acceptance');return {'source':source,'cases':rows[1:-1],'result':result}


def main():
    parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group(required=True);group.add_argument('--build-dir',type=Path);group.add_argument('--reuse-build',type=Path);parser.add_argument('--output',type=Path);parser.add_argument('--main',type=Path);parser.add_argument('--asan',action='store_true');parser.add_argument('--build-only',action='store_true');args=parser.parse_args()
    if os.name!='nt':parser.error('Windows only')
    if args.reuse_build and(args.asan or args.build_only or not args.output):parser.error('Reuse requires output and no build options')
    if not args.build_only and not args.main:parser.error('--main required')
    if args.build_dir and(os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link')):parser.error('Use MSVC x86 environment')
    original_main=validate_main(args.main)if args.main else None
    directory=(args.output if args.reuse_build else args.build_dir).resolve()
    if original_main and(directory==original_main.parent or directory in original_main.parent.parents or directory.is_relative_to(original_main.parent)):parser.error('Output must not overlap original installation')
    if directory==ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT/'src')or directory.is_relative_to(ROOT/'.git')or(args.reuse_build and(directory==args.reuse_build.resolve()or directory.is_relative_to(args.reuse_build.resolve())))or(directory.exists()and(not directory.is_dir()or any(directory.iterdir()))):parser.error('New/empty safe output required')
    directory.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[]}
    try:
        builddir=args.reuse_build.resolve()if args.reuse_build else directory
        if not args.reuse_build:build(builddir,args.asan,report)
        verified=verify_inputs(builddir);report['inputs']=verified
        if not args.build_only:
            with prepare_assets(args.main,directory,report)as cwd:
                step=measure([str(builddir/'gsc-native-capability.exe')],directory,'native',windows_api(),cwd=cwd);step['phase']='native';report['steps'].append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Native diagnostic exit/stderr');report['validation']=validate_output(Path(step['stdout']).read_text(),verified['manifest'],report['resource_inputs'][-1])
        require(same(verify_inputs(builddir),verified),'Frozen compiled inputs changed');report['status']='passed'
    except BaseException as error:report.update(status='failed',error=type(error).__name__+': '+str(error));raise
    finally:save(directory/'report.json',report)
    print('PASS '+str(directory/'report.json'))


if __name__=='__main__':main()
