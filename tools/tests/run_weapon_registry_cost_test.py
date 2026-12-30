"""Actual CW/CAR/Mask48 baseline; no production candidate or GAME bootstrap."""
import argparse
import ast
import sys
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import zipfile

from run_native_game_runtime import ROOT,git_output,measure,windows_api,MemoryCounters,require_x86
from native_game_setanim_assets import PIN,archive_receipt
from native_game_resource_suites import validate_main

SOURCE=ROOT/'tools/tests/weapon_registry_cost_test.c'
MASK=ROOT/'src/game/g_cod1_weapon_mask.inc'
SHARED=ROOT/'src/game/q_shared.c'
TYPES=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0035/type-size.json'
PARENT='7eea153f6da40a9f8c7814768ab14178475874c7'
SRC='5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'
ORIGINAL_NAMES=('30cal','30cal_prone','30cal_stand','BAR','BAR_slow','bren','colt','enfield','FG42','FG42_Auto','Flak88_Turret','FlakVierling_Turret','fraggrenade','kar98k','kar98k_pavlovsniper','kar98k_sniper','luger','m1carbine','m1carbine_medic','m1garand','mg42_bipod_duck','mg42_bipod_prone','mg42_bipod_stand','mg42_bipod_unmanned','mg42_panzerIV_tank','mg42_tiger_tank','MK1britishfrag','mosin_nagant','mosin_nagant_sniper','mp40','mp44','mp44_semi','panzerfaust','PanzerIV_Turret','ppsh','ppsh_semi','PTRS41_Antitank_Rifle','RGD-33russianfrag','springfield','stalingrad_ammo','sten','sten_engineer','Stielhandgranate','stuka_guns','t34_Turret','thompson','thompson_semi','tiger_Turret')

NAMES=tuple(name.lower()for name in ORIGINAL_NAMES)
REFERENCE=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0035/toolchain-reference.json'


def require(ok,message):
    if not ok:raise ValueError(message)


def sha(path):
    with Path(path).open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def save(path,value):Path(path).write_bytes((json.dumps(value,indent=2)+'\n').encode())
def pin(path):
    p=Path(path).resolve();return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()


def function_span(text,name):
    matches=list(re.finditer(r'^(?:static )?int '+re.escape(name)+r'\s*\(',text,re.M));require(len(matches)==1,'Exact production function '+name);start=matches[0].start();opened=text.index('{',start);depth=0
    for end in range(opened,len(text)):
        if text[end]=='{':depth+=1
        elif text[end]=='}':
            depth-=1
            if not depth:return start,end+1
    raise ValueError('Unclosed production body')


def fragments():
    text=MASK.read_bytes();s=text.decode();first=s.index('typedef struct {unsigned revision;int count;const cwDef_t*owner;cwDef_t bytes;} C1WeaponDefinition;');snapshot=function_span(s,'Cod1WeaponRegistrySnapshot');current=function_span(s,'Cod1WeaponMaskCurrent');ranges=[('actual_types_and_static_arrays',first,snapshot[0]),('Cod1WeaponRegistrySnapshot',*snapshot),('Cod1WeaponMaskCurrent',*current)]
    rows=[];parts=[]
    for name,start,end in ranges:
        start=len(s[:start].encode('utf-8'));end=len(s[:end].encode('utf-8'));body=text[start:end];parts.append(body);rows.append({'name':name,'source':str(MASK),'source_sha256':sha(MASK),'byte_start':start,'byte_end':end,'sha256':hashlib.sha256(body).hexdigest(),'bytes':len(body)})
    compiled=b'\n'.join(parts)+b'\n';return compiled,rows


def support_fragments():
    raw=SHARED.read_bytes();text=raw.decode();rows=[];parts=[]
    for name in('Q_islower','Q_stricmpn'):
        start,end=function_span(text,name);start=len(text[:start].encode('utf-8'));end=len(text[:end].encode('utf-8'));body=raw[start:end];parts.append(body);rows.append({'name':name,'source':str(SHARED),'source_sha256':sha(SHARED),'byte_start':start,'byte_end':end,'sha256':hashlib.sha256(body).hexdigest(),'bytes':len(body)})
    return b'\n'.join(parts)+b'\n',rows


def commands(d,compiler,linker,asan,library):
    flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(ROOT/'src/game'),'/I'+str(d)]
    flags+=['/fsanitize=address','/Zi']if asan else['/GL']
    compile=[compiler,*flags,str(SOURCE),'/Fo:'+str(d/'weapon-registry-cost.obj'),'/sourceDependencies',str(d/'dependencies')]
    link=[linker,'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO',str(d/'weapon-registry-cost.obj'),library,'/OUT:'+str(d/'weapon-registry-cost.exe'),'/MAP:'+str(d/'weapon-registry-cost.map')]+(['/DEBUG']if asan else['/LTCG'])
    return compile,link


def capture(d):
    records=[]
    for p in sorted((d/'dependencies').glob('*.json')):
        data=json.loads(p.read_text(encoding='utf-8-sig'));require(Path(data['Data']['Source']).resolve()==SOURCE,'Actual primary compiler Source');records.append({'record':pin(p),'data':data,'inputs':[pin(q)for q in[SOURCE,*data['Data']['Includes']]]})
    require(len(records)==1,'One actual primary compilation');return records


def source_boundary():
    require(git_output('branch','--show-current')=='optimization/native-game-runtime'and git_output('rev-parse','HEAD:src')==SRC and not git_output('diff','HEAD','--','src')and not git_output('ls-files','--others','--exclude-standard','--','src'),'Own branch, unchanged production source boundary')
    require(subprocess.run(['git','merge-base','--is-ancestor',PARENT,'HEAD'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE).returncode==0,'Reference parent must remain an ancestor; no automatic branch operation')


def tool_sources():
    # Deterministic over-approximation of every static local import, including
    # function-local imports. External Python/stdlib modules are not claimed byte-pinned.
    todo=[Path(__file__).resolve()];seen=set();directory=ROOT/'tools/tests'
    while todo:
        path=todo.pop()
        if path in seen:continue
        seen.add(path);tree=ast.parse(path.read_bytes())
        for node in ast.walk(tree):
            names=[a.name.split('.')[0]for a in node.names]if isinstance(node,ast.Import)else[node.module.split('.')[0]]if isinstance(node,ast.ImportFrom)and node.module and not node.level else[]
            for name in names:
                candidate=(directory/(name+'.py')).resolve()
                if candidate.is_file()and candidate not in seen:todo.append(candidate)
    return sorted(seen|{SOURCE,MASK,SHARED,ROOT/'src/qcommon/files.c',ROOT/'src/game/bg_cod1_weapon_io.h',TYPES,PIN,REFERENCE,Path(sys.executable).resolve()},key=lambda p:str(p).casefold())


def build(d,asan,report):
    source_boundary();compiler=str(Path(shutil.which('cl')).resolve());linker=str(Path(shutil.which('link')).resolve());reference=json.loads(REFERENCE.read_text());require(sha(compiler)==reference['compiler']['sha256']and sha(linker)==reference['linker']['sha256'],'Pinned E35 compiler/linker toolchain');library=next((Path(q)/'kernel32.lib'for q in os.environ['LIB'].split(';')if(Path(q)/'kernel32.lib').is_file()),None);require(library is not None,'Explicit kernel32.lib required');library=str(library.resolve());compile,link=commands(d,compiler,linker,asan,library);fragment,rows=fragments();(d/'weapon_mask_current.inc').write_bytes(fragment);support,support_rows=support_fragments();(d/'q_stricmpn_actual.inc').write_bytes(support)
    identity={'schema':1,'configuration':'asan'if asan else'plain','asan':asan,'source_head':git_output('rev-parse','HEAD'),'reference_parent':PARENT,'production_src_tree':SRC,'production_changed':False,'candidate':False,'scope':'existing pure registry predicates; deliberate diagnostic cache binding, no entity/GAME authority','sources':[pin(p)for p in tool_sources()],'import_scope':'static local tool import closure plus data/reference/Python executable; stdlib not exhaustively byte-pinned','compiler':pin(compiler),'linker':pin(linker),'explicit_library':pin(library),'implicit_libraries':'MSVC/SDK default CRT LIB context, not exhaustively byte-pinned','compile_command':compile,'link_command':link,'fragments':rows,'fragment_file':pin(d/'weapon_mask_current.inc'),'support_fragments':support_rows,'support_file':pin(d/'q_stricmpn_actual.inc'),'expected_names':list(NAMES),'fp_context':'actual CW_TableParse installs/restores native x87/MXCSR context','build_configuration_comparison':'plain GL/LTCG vs ASan without LTO; coupled, not single-factor sanitizer overhead','environment':{k:os.environ.get(k,'')for k in('VCToolsInstallDir','WindowsSdkDir','INCLUDE','LIB','VSCMD_ARG_TGT_ARCH')}}
    bid=digest(identity);(d/'weapon_registry_cost_build.h').write_bytes(('#define WR_BUILD_ID "'+bid+'"\n#define WR_CONFIGURATION "'+identity['configuration']+'"\n').encode());(d/'dependencies').mkdir();save(d/'weapon-registry-cost-manifest.json',{'identity':identity,'build_id':bid})
    for phase,command in(('compile',compile),('link',link)):
        step=measure(command,d,phase,windows_api());step['phase']=phase;report['steps'].append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Actual build failed: '+phase)
    exe=d/'weapon-registry-cost.exe';require_x86(exe);runtime=None
    if asan:
        original=Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll';runtime=pin(original);shutil.copy2(original,d/original.name);require(sha(d/original.name)==runtime['sha256'],'Matching ASan runtime copy')
    record={'identity':identity,'build_id':bid,'capture':capture(d),'object':pin(d/'weapon-registry-cost.obj'),'binary':pin(exe),'map':pin(d/'weapon-registry-cost.map'),'asan_runtime':runtime};save(d/'weapon-registry-cost-manifest.json',record);return record


def verify_inputs(directory):
    source_boundary();d=Path(directory).resolve();path=d/'weapon-registry-cost-manifest.json';m=json.loads(path.read_text());i=m['identity'];require(digest(i)==m['build_id'],'Self build identity')
    for row in i['sources']+[i['compiler'],i['linker'],i['explicit_library'],i['fragment_file'],i['support_file'],m['object'],m['binary'],m['map']]:require(pin(row['path'])==row,'Pinned compiled input/artifact changed')
    require([row['path']for row in i['sources']]==[str(path.resolve())for path in tool_sources()],'Exact static owned-import/data source set')
    fragment,rows=fragments();require(rows==i['fragments']and fragment==(d/'weapon_mask_current.inc').read_bytes(),'Exact actual production fragment source/readback')
    support,support_rows=support_fragments();require(support_rows==i['support_fragments']and support==(d/'q_stricmpn_actual.inc').read_bytes(),'Exact actual support function source/readback')
    require(commands(d,i['compiler']['path'],i['linker']['path'],i['asan'],i['explicit_library']['path'])==(i['compile_command'],i['link_command']),'Exact compiler/linker recipe')
    require(capture(d)==m['capture'],'Actual compiler dependency byte readback');includes={r['path']for c in m['capture']for r in c['inputs']}
    for required in[ROOT/'src/game/bg_cod1_weapondef.h',ROOT/'src/game/bg_cod1_weapon_table14.inc',ROOT/'src/game/bg_cod1_ammo_registry.h',ROOT/'src/qcommon/cod1_exact_bytes_r242.h',ROOT/'src/game/q_shared.h',d/'weapon_mask_current.inc',d/'q_stricmpn_actual.inc',d/'weapon_registry_cost_build.h']:require(str(required.resolve())in includes,'Required actual compiled include: '+str(required))
    expected=('#define WR_BUILD_ID "'+m['build_id']+'"\n#define WR_CONFIGURATION "'+i['configuration']+'"\n').encode();require((d/'weapon_registry_cost_build.h').read_bytes()==expected,'Exact source identity header')
    require(i['expected_names']==list(NAMES)and i['candidate']is False and i['production_changed']is False,'Existing-check/resource scope')
    if m['asan_runtime']:require(pin(m['asan_runtime']['path'])==m['asan_runtime']and sha(d/Path(m['asan_runtime']['path']).name)==m['asan_runtime']['sha256'],'Runtime original/copy unchanged')
    return {'manifest':m,'manifest_sha256':sha(path)}


def expected_name_fingerprint():
    h=14695981039346656037
    for name in NAMES:
        for b in name.encode()+b'\0':h=((h^b)*1099511628211)&((1<<64)-1)
    return h


@contextmanager
def prepare_assets(main,logs,report):
    main=validate_main(main);logs=Path(logs).resolve();require(logs.is_dir()and not logs.is_relative_to(main.parent),'Resource logs must be outside original installation')
    expected={row['name']:row for row in json.loads(PIN.read_text())['original_pk3']};archive=main/'pak0.pk3';original_pin=archive_receipt(archive,expected);receipt={'schema':1,'suite':'weapon-registry-cost','archive':original_pin,'archive_inventory':pin(PIN),'resources':[],'ordered_names':list(NAMES),'ordered_original_zip_names':list(ORIGINAL_NAMES),'vfs_name_normalization':'ENGINE files.c Q_strlwr(filename_inzip)','source_name_fingerprint':expected_name_fingerprint(),'commercial_bytes_published':False};report.setdefault('resource_inputs',[]).append(receipt)
    tmp=tempfile.TemporaryDirectory(prefix='ngr-weapon-registry-');cwd=Path(tmp.name);receipt['private_directory']=str(cwd)
    try:
        with zipfile.ZipFile(archive)as z:
            entries=[row for row in z.infolist()if row.filename.lower().startswith('weapons/sp/')and not row.is_dir()];require(len(entries)==48 and len({row.filename.casefold()for row in entries})==48,'Complete unique original bank')
            names=[row.filename[11:]for row in entries];require(all(re.fullmatch(r'[A-Za-z0-9_-]{1,63}',name)for name in names),'Bounded real basenames');require(tuple(sorted(names,key=lambda x:x.upper().encode()))==ORIGINAL_NAMES,'Pinned exact original ZIP spelling/order');require(tuple(name.lower()for name in sorted(names,key=lambda x:x.upper().encode()))==NAMES,'Pinned actual lowercased VFS names')
            (cwd/'weapons/sp').mkdir(parents=True)
            for row in entries:
                data=z.read(row);destination=cwd/row.filename.lower();destination.write_bytes(data);receipt['resources'].append({'member':row.filename,'private_path':row.filename.lower(),'name':row.filename[11:].lower(),'bytes':len(data),'crc32':row.CRC,'sha256':hashlib.sha256(data).hexdigest()})
            (cwd/'weapons-list.bin').write_bytes(b''.join(name.lower().encode()+b'\0'for name in names))
        receipt['list_file']=pin(cwd/'weapons-list.bin');yield cwd
        require(all(sha(cwd/row['private_path'])==row['sha256']for row in receipt['resources']),'Private original bytes changed');require(sha(cwd/'weapons-list.bin')==receipt['list_file']['sha256'],'Private filename list changed');require(archive_receipt(archive,expected)==original_pin,'Source archive changed')
    finally:
        tmp.cleanup();receipt['cleanup_passed']=not cwd.exists();save(logs/'resource-inputs.json',receipt);require(receipt['cleanup_passed'],'Private resources cleanup')


def typed(row,keys):
    require(type(row)is dict and set(row)==set(keys),'Exact native record keys')
    for key,kind in keys.items():require(type(row[key])is kind,'Exact native type: '+key)


def parse(text):
    def unique(pairs):
        out={}
        for key,value in pairs:require(key not in out,'Duplicate native JSON key');out[key]=value
        return out
    lines=text.splitlines();require(len(lines)==3,'Exactly three native records');rows=[]
    for line in lines:
        marker,body=line.split(' ',1);rows.append((marker,json.loads(body,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))))
    return rows


def validate_output(text,mode='check',iterations=0,manifest=None,resources=None,byte_start=0,byte_count=19440):
    rows=parse(text);require([x[0]for x in rows]==['WEAPON_REGISTRY_SOURCE','WEAPON_REGISTRY_LAYOUT','WEAPON_REGISTRY_CHECK'if mode=='check'else'WEAPON_REGISTRY_BENCHMARK'],'Exact native record order');source,layout,result=[x[1]for x in rows]
    typed(source,{'schema':int,'build_id':str,'configuration':str,'pointer_bits':int,'bank_count':int,'name_fingerprint':int,'family_count':int,'registry_hash':int,'metadata_fingerprint':int,'backend_avx2':bool,'max_entities':int,'role':str,'production_changed':bool})
    require(source['schema']==1 and source['pointer_bits']==32 and source['bank_count']==48 and source['name_fingerprint']==expected_name_fingerprint()and source['family_count']==43 and source['registry_hash']==0x56ad0aa0 and source['metadata_fingerprint']>0 and source['max_entities']==1024 and source['role']=='actual-existing-predicates'and source['production_changed']is False,'Actual original bank/source facts')
    if manifest:require(source['build_id']==manifest['build_id']and source['configuration']==manifest['identity']['configuration'],'Intended native configuration/build')
    if resources:require(resources['ordered_names']==list(NAMES)and resources['source_name_fingerprint']==source['name_fingerprint'],'Native table vs private resource metadata')
    types=json.loads(TYPES.read_text());expected={'schema':1};mapping=[('cw','cwDef_t'),('mask','C1WeaponDefinition'),('cache','cod1AmmoRegistryCache_t'),('receipt','cod1AmmoRegistryReceipt_t')]
    expected.update(cw_def=19440,cw_align=8,mask_def=19456,mask_align=8,cache=1244544,cache_align=8,receipt=19300,receipt_align=4)
    for prefix,name in mapping:expected[prefix+'_offsets']=[row['offset']for row in next(t for t in types['types']if t['requested_name']==name)['fields']]
    typed(layout,{key:(list if isinstance(value,list)else int)for key,value in expected.items()});require(all(type(v)is int for value in layout.values()if type(value)is list for v in value),'Typed ABI offsets');require(layout==expected,'Actual compile ABI vs actual x86 PDB/source pins')
    if mode=='check':
        expected={'schema':1,'byte_start':byte_start,'byte_count':byte_count,'last_definition_bytes':19440,'row_selected_byte_cases':144,'state_cases':18,'recovery_pairs':byte_count+162,'car_root_refused':True,'mask_root_accepted':True,'cache_valid_flag_ignored_by_leaf':True,'raw_fault_bank_restored':True,'actual_reset_refused':True,'reloaded':True};typed(result,{k:type(v)for k,v in expected.items()});require(result==expected,'Exact bounded functional proof')
    else:
        typed(result,{'schema':int,'route':str,'iterations':int,'checksum':int,'all_current':bool,'bank_count':int,'logical_definition_bytes_per_check':int,'scoped_thread_user_100ns':int,'scoped_thread_kernel_100ns':int,'scoped_process_user_100ns':int,'scoped_process_kernel_100ns':int,'wall_qpc_ticks':int,'qpc_frequency':int});require(result['schema']==1 and result['route']==mode and result['iterations']==iterations and result['checksum']==iterations*(iterations+1)//2 and result['all_current']is True and result['bank_count']==48 and result['logical_definition_bytes_per_check']==933120,'Actual unchanged-check benchmark oracle');require(all(result[k]>=0 for k in result if k.endswith('_100ns'))and result['wall_qpc_ticks']>0 and result['qpc_frequency']>0,'Finite separate CPU/wall counters')
    return {'source':source,'layout':layout,'check'if mode=='check'else'benchmark':result}


def run_child(build,cwd,logs,mode,iterations,byte_start=0,byte_count=19440):
    build=Path(build).resolve();logs=Path(logs).resolve();command=[str(build/'weapon-registry-cost.exe'),*(['check',str(byte_start),str(byte_count)]if mode=='check'else[mode,str(iterations)])];stdout=logs/'native.stdout.log';stderr=logs/'native.stderr.log';kernel,psapi=windows_api();handle=None;process=None;begin=time.perf_counter();timed_out=False
    with stdout.open('xb')as out,stderr.open('xb')as err:
        process=subprocess.Popen(command,cwd=cwd,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW);handle=kernel.OpenProcess(0x410,False,process.pid)
        try:
            require(handle,'Owned child accounting handle')
            try:process.wait(timeout=60)
            except subprocess.TimeoutExpired:timed_out=True;process.kill();process.wait(timeout=5)
            born,dead,system,user=(wintypes.FILETIME()for _ in range(4));memory=MemoryCounters();memory.cb=ctypes.sizeof(memory);require(kernel.GetProcessTimes(handle,ctypes.byref(born),ctypes.byref(dead),ctypes.byref(system),ctypes.byref(user))and psapi.GetProcessMemoryInfo(handle,ctypes.byref(memory),memory.cb),'Actual whole-child CPU/memory')
        finally:
            if process.poll()is None:process.kill();process.wait(timeout=5)
            if handle:kernel.CloseHandle(handle)
    sec=lambda v:((v.dwHighDateTime<<32)|v.dwLowDateTime)/1e7
    return {'phase':'native','command':command,'cwd':str(cwd),'exit_code':process.returncode,'timed_out':timed_out,'wall_seconds':time.perf_counter()-begin,'user_cpu_seconds':sec(user),'kernel_cpu_seconds':sec(system),'cpu_seconds':sec(user)+sec(system),'peak_working_set_bytes':memory.PeakWorkingSetSize,'peak_pagefile_bytes':memory.PeakPagefileUsage,'stdout':str(stdout),'stderr':str(stderr),'hidden':True}


def main():
    p=argparse.ArgumentParser(description=__doc__);group=p.add_mutually_exclusive_group(required=True);group.add_argument('--build-dir',type=Path);group.add_argument('--reuse-build',type=Path);p.add_argument('--output',type=Path);p.add_argument('--main',type=Path);p.add_argument('--asan',action='store_true');p.add_argument('--build-only',action='store_true');p.add_argument('--mode',choices=('check','car','mask'),default='check');p.add_argument('--check-only',action='store_true');p.add_argument('--iterations',type=int,default=128);p.add_argument('--byte-start',type=int,default=0);p.add_argument('--byte-count',type=int,default=19440);a=p.parse_args()
    if os.name!='nt':p.error('Windows only')
    if a.check_only:a.mode='check'
    if not(1<=a.iterations<=10000000 and 0<=a.byte_start<19440 and 0<a.byte_count<=19440-a.byte_start):p.error('Bounded iterations/byte range required')
    if a.reuse_build and(a.asan or a.build_only or not a.output):p.error('Reuse requires --output and no build options')
    if not a.build_only and not a.main:p.error('--main required for original private resources')
    if a.build_dir and(os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link')):p.error('Use MSVC x86 environment for compilation')
    d=(a.output if a.reuse_build else a.build_dir).resolve()
    if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or(a.reuse_build and(d==a.reuse_build.resolve()or d.is_relative_to(a.reuse_build.resolve())))or(d.exists()and(not d.is_dir()or any(d.iterdir()))):p.error('New/empty safe output required')
    d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'mode':'build-only'if a.build_only else a.mode}
    try:
        directory=a.reuse_build.resolve()if a.reuse_build else d
        if not a.reuse_build:build(directory,a.asan,report)
        verified=verify_inputs(directory);report['inputs']=verified
        if not a.build_only:
            with prepare_assets(a.main,d,report)as cwd:
                step=run_child(directory,cwd,d,a.mode,a.iterations,a.byte_start,a.byte_count);report['steps'].append(step);require(step['exit_code']==0 and not step['timed_out']and not Path(step['stderr']).read_bytes(),'Native validation/timeout/stderr gate');report['validation']=validate_output(Path(step['stdout']).read_text(),a.mode,a.iterations,verified['manifest'],report['resource_inputs'][-1],a.byte_start,a.byte_count)
        require(verify_inputs(directory)==verified,'Frozen build inputs changed');report['status']='passed'
    except BaseException as error:report.update(status='failed',error=type(error).__name__+': '+str(error));raise
    finally:save(d/'report.json',report)
    print('PASS '+str(d/'report.json'))


if __name__=='__main__':main()
