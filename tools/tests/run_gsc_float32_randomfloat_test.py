"""Whole production VM and Session typed-float32 randomfloat regression component."""
import argparse
import ast
import ctypes
from ctypes import wintypes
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
import time
from run_native_game_runtime import ROOT, MemoryCounters, windows_api, require_x86, git_output

PARENT='190feaacb6a189995d6807be0eeffc5e067adc91'
BASE_SRC='5bb7b8dfe6028421ce9cb716b87eb7c968baf131'
SOURCE=ROOT/'tools/tests/gsc_float32_randomfloat_test.c'
CONTROL=ROOT/'build/native-game-runtime/iteration-0039/control-source-v2'
CONTROL_RECEIPT=ROOT/'build/native-game-runtime/iteration-0039/control-source-receipt.json'
REFERENCE=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0035/toolchain-reference.json'
MANIFEST='gsc-float32-randomfloat-manifest.json'
EXE='gsc-float32-randomfloat.exe'
DEFAULT_NAMES=('default_exact','default_decimal_refused','default_integer511','default_integer513_refused','default_missing','default_string_refused','default_host_refused','default_reply_changed')
TYPED_NAMES=tuple('typed_pc'+str(pc)+'_rc'+str(rc)for pc in(24,53,64)for rc in range(4))+tuple('typed_int_pc'+str(pc)+'_rc'+str(rc)for pc in(24,53,64)for rc in range(4))+('typed_literal_integer513',)+('typed_dynamic_decimal','typed_negative_decimal','typed_negative_zero','typed_min_admitted','typed_subthreshold_refused','typed_float513','typed_integer513','typed_runtime_unselected','typed_runtime_mismatch','typed_draw_host_missing','typed_runtime_reentry','typed_reply_changed')
SESSION_NAMES=('session_current','session_profile_copy_wait','session_invalid_then_valid','session_late_selector','session_unload_reentry','session_selector_reentry','session_read_reentry','session_bad_operation','session_bad_bound','session_draw_overflow','session_reset_stale_id','session_missing_draw','session_integer513')


def require(ok,message):
    if not ok:raise ValueError(message)


def sha(path):
    with Path(path).open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def pin(path):
    p=Path(path).resolve();return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}


def save(path,value):Path(path).write_bytes((json.dumps(value,indent=2,allow_nan=False)+'\n').encode())
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,allow_nan=False).encode()).hexdigest()
def same(a,b):return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)


def measure(command,directory,label,api,timeout=180):
    kernel,psapi=api;stdout=directory/(label+'.stdout.log');stderr=directory/(label+'.stderr.log');process=None;handle=None;timed_out=False;started=time.perf_counter()
    with stdout.open('xb')as out,stderr.open('xb')as err:
        try:
            process=subprocess.Popen(command,cwd=directory,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW);handle=kernel.OpenProcess(0x0400|0x0010,False,process.pid);require(bool(handle),'Owned child accounting handle')
            try:code=process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:timed_out=True;process.kill();code=process.wait(timeout=10)
            created,exited,system,user=(wintypes.FILETIME()for _ in range(4));require(kernel.GetProcessTimes(handle,ctypes.byref(created),ctypes.byref(exited),ctypes.byref(system),ctypes.byref(user)),'Owned child CPU accounting');memory=MemoryCounters();memory.cb=ctypes.sizeof(memory);require(psapi.GetProcessMemoryInfo(handle,ctypes.byref(memory),memory.cb),'Owned child memory accounting')
        finally:
            if process is not None and process.poll()is None:process.kill();process.wait(timeout=10)
            if handle:kernel.CloseHandle(handle)
    seconds=lambda x:((x.dwHighDateTime<<32)|x.dwLowDateTime)/10_000_000
    return {'command':command,'cwd':str(directory),'exit_code':code,'timed_out':timed_out,'timeout_seconds':timeout,'owned_child_reaped':process.poll()is not None,'wall_seconds':time.perf_counter()-started,'user_cpu_seconds':seconds(user),'kernel_cpu_seconds':seconds(system),'cpu_seconds':seconds(user)+seconds(system),'peak_working_set_bytes':memory.PeakWorkingSetSize,'peak_pagefile_bytes':memory.PeakPagefileUsage,'stdout':str(stdout),'stderr':str(stderr)}


def actual_src_tree():
    handle,path=tempfile.mkstemp(prefix='ngr-rf32-index-');os.close(handle);Path(path).unlink()
    env=dict(os.environ,GIT_INDEX_FILE=path)
    def run(*args):
        value=subprocess.run(['git',*args],cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True);return value.stdout.decode().strip()
    try:
        run('read-tree','HEAD');run('add','-A','--','src');tree=run('write-tree');return run('rev-parse',tree+':src')
    finally:
        Path(path).unlink(missing_ok=True);Path(path+'.lock').unlink(missing_ok=True)


def source_boundary():
    require(git_output('branch','--show-current')=='optimization/native-game-runtime','Owned automation branch')
    require(subprocess.run(['git','merge-base','--is-ancestor',PARENT,'HEAD'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE).returncode==0,'Immutable control parent ancestry')
    return {'source_head':git_output('rev-parse','HEAD'),'source_head_src_tree':git_output('rev-parse','HEAD:src'),'actual_current_src_tree':actual_src_tree(),'reference_parent':PARENT,'control_src_tree':BASE_SRC}


def source_root(control):return CONTROL if control else ROOT
def sources(control):
    g=source_root(control)/'src/game/cod1_gsc';return [SOURCE,g/'gsc_fixture.c',g/'gsc_session.c',g/'gsc_native_imports.c']


def compiled_sources(directory,control):
    actual=sources(control);return [actual[0],directory/'gsc_float32_randomfloat_vm.c',*actual[2:]]


def vm_wrapper(control):
    path=(source_root(control)/'src/game/cod1_gsc/gsc_fixture.c').as_posix()
    return ('/* Exact whole production TU plus one declared owned Runtime fault seam. */\n#include "'+path+'"\nint RF32_TestSetNextOp(GscRuntime*r,uint64_t value){\n if(!r||r->started||r->advancing||r->executing_task||r->task_count||r->error[0]||r->next_randomfloat_operation!=1)return 0;\n r->next_randomfloat_operation=value;return 1;\n}\n').encode()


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
    return sorted(seen|{SOURCE,REFERENCE,CONTROL_RECEIPT,Path(sys.executable).resolve()},key=lambda p:str(p).casefold())


def control_receipt():
    receipt=json.loads(CONTROL_RECEIPT.read_bytes());require(receipt['source_parent']==PARENT and receipt['src_tree']==BASE_SRC and Path(receipt['control_source_root']).resolve()==CONTROL and receipt['file_count']==1839 and receipt['source_mode']=='complete-immutable-parent-src-tree-no-overlays','Immutable parent full-source receipt')
    require(pin(receipt['archive']['path'])==receipt['archive'],'Immutable parent source archive')
    records=receipt['records'];require(len(records)==1839 and len({row['path']for row in records})==1839,'Exact parent source inventory')
    for row in records:
        path=CONTROL/row['path'];require(path.resolve().is_relative_to(CONTROL)and path.is_file()and path.stat().st_size==row['bytes']and sha(path)==row['sha256'],'Immutable parent source tree bytes')
    return pin(CONTROL_RECEIPT)


def factory_source(control):
    g=source_root(control)/'src/game/cod1_gsc';out=[];origins=[]
    for filename,name,newname,ret in [('gsc_fixture.c','gsc_runtime_new_with_dynamic_randomfloat','makeRuntime','GscRuntime'),('gsc_session.c','gsc_session_create_with_dynamic_randomfloat','makeSession','GscSession')]:
        path=g/filename;text=path.read_text();match=re.search(r'^'+ret+r'\s*\*'+name+r'\((.*?)\)\s*\{',text,re.M|re.S);require(match is not None,'Exact actual public constructor signature');parameters=match.group(1).split(',');names=[re.search(r'([A-Za-z_]\w*)\s*$',item).group(1)for item in parameters]
        common={'program':'t->program','fog':'fog','user':'t','entities':'&entities','access':'&access','controls':'&controls','native_query_host':'&native','native_queries':'&native','randomfloat_host':'drawHost?&randomfloat:NULL','randomfloat':'drawHost?&randomfloat:NULL','error':'t->error','error_size':'sizeof(t->error)','err':'t->error','cap':'sizeof(t->error)','host':'&host'}
        args=[common.get(n,'NULL')for n in names]
        declarations=' GscEntityHost entities={t,lookup,record,validate};GscEntityAccessHost access={0};GscEntityControlHost controls={0};\n controls.user=t;controls.setorigin=record;\n'
        if ret=='GscRuntime':declarations+=' GscNativeQueryHost native={t,query};GscRandomFloatHost randomfloat={t,draw};\n'
        else:declarations+=' GscSessionHost host={1,t,readSource,releaseSource,sessionFog};GscSessionNativeQueryHost native={t,sessionQuery};GscSessionRandomFloatHost randomfloat={t,sessionDraw};\n'
        out.append('static '+ret+'*'+newname+'(Trial*t,int drawHost){\n'+declarations+' return '+name+'('+','.join(args)+');\n}\n');origins.append({'source':pin(path),'function':name,'signature':match.group(0)[:-1],'parameter_names':names,'argument_expressions':args})
    return ''.join(out).encode(),origins


def commands(directory,compiler,linker,library,asan,control):
    g=source_root(control)/'src/game/cod1_gsc';flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(g),'/I'+str(directory)]+(['/fsanitize=address','/Zi']if asan else['/GL'])
    compile_commands=[[compiler,*flags,str(path),'/Fo:'+str(directory/(path.stem+'.obj')),'/sourceDependencies',str(directory/'dependencies')]for path in compiled_sources(directory,control)]
    link=[linker,'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO','/OPT:REF','/STACK:8388608',*[str(directory/(path.stem+'.obj'))for path in compiled_sources(directory,control)],library,'/OUT:'+str(directory/EXE),'/MAP:'+str(directory/'gsc-float32-randomfloat.map')]+(['/DEBUG']if asan else['/LTCG'])
    return compile_commands,link


def capture(directory,control):
    rows=[]
    for path in sorted((directory/'dependencies').glob('*.json')):
        value=json.loads(path.read_text(encoding='utf-8-sig'));source=Path(value['Data']['Source']).resolve();require(source in compiled_sources(directory,control),'Actual allowed compiler Source');rows.append({'record':pin(path),'data':value,'inputs':[pin(p)for p in[source,*value['Data']['Includes']]]})
    require(sorted(row['data']['Data']['Source'].casefold()for row in rows)==sorted(str(p).casefold()for p in compiled_sources(directory,control)),'Exact actual four-TU compiler multiset');return rows


def build(directory,asan,control,report):
    boundary=source_boundary();parent=control_receipt();compiler=str(Path(shutil.which('cl')).resolve());linker=str(Path(shutil.which('link')).resolve());reference=json.loads(REFERENCE.read_bytes());require(sha(compiler)==reference['compiler']['sha256']and sha(linker)==reference['linker']['sha256'],'Accepted toolchain identities');library=next((Path(p)/'kernel32.lib'for p in os.environ['LIB'].split(';')if(Path(p)/'kernel32.lib').is_file()),None);require(library is not None,'Explicit kernel32.lib');library=str(library.resolve());compile_commands,link=commands(directory,compiler,linker,library,asan,control);factory,origins=factory_source(control)
    identity={'schema':1,'asan':asan,'candidate':not control,'configuration':'asan'if asan else'plain',**boundary,'compiled_src_tree':BASE_SRC if control else boundary['actual_current_src_tree'],'source_mode':'whole-immutable-parent-include-plus-owned-counter-fault-seam'if control else'whole-current-production-include-plus-owned-counter-fault-seam','sources':[pin(p)for p in tool_sources()],'control_source_receipt':parent,'factory_origins':origins,'factory_sha256':hashlib.sha256(factory).hexdigest(),'compiler':pin(compiler),'linker':pin(linker),'explicit_library':pin(library),'compile_commands':compile_commands,'link_command':link,'implicit_libraries':'MSVC/SDK CRT context, not exhaustively byte-pinned','environment':{k:os.environ.get(k,'')for k in('VCToolsInstallDir','WindowsSdkDir','INCLUDE','LIB','VSCMD_ARG_TGT_ARCH')}}
    bid=digest(identity);header=('#define RF32_BUILD_ID "'+bid+'"\n#define RF32_CONFIGURATION "'+identity['configuration']+'"\n#define RF32_AVAILABLE '+str(int(not control))+'\n').encode();(directory/'gsc_float32_randomfloat_build.h').write_bytes(header);(directory/'gsc_float32_randomfloat_factory.inc').write_bytes(factory);(directory/'gsc_float32_randomfloat_vm.c').write_bytes(vm_wrapper(control));(directory/'dependencies').mkdir();save(directory/MANIFEST,{'identity':identity,'build_id':bid})
    for index,command in enumerate(compile_commands):
        step=measure(command,directory,'compile-'+str(index),windows_api());step['phase']='compile';report['steps'].append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Actual compile exit/stderr')
    step=measure(link,directory,'link',windows_api());step['phase']='link';report['steps'].append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Actual link exit/stderr');binary=directory/EXE;require_x86(binary);runtime=None
    if asan:
        original=Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll';runtime=pin(original);shutil.copy2(original,directory/original.name);require(sha(directory/original.name)==runtime['sha256'],'Matching ASan runtime copied')
    result={'identity':identity,'build_id':bid,'capture':capture(directory,control),'objects':[pin(directory/(p.stem+'.obj'))for p in compiled_sources(directory,control)],'binary':pin(binary),'map':pin(directory/'gsc-float32-randomfloat.map'),'asan_runtime':runtime};save(directory/MANIFEST,result);return result


def verify_inputs(directory,check_current_sources=True):
    directory=Path(directory).resolve();path=directory/MANIFEST;manifest=json.loads(path.read_bytes());identity=manifest['identity'];require(type(identity['asan'])is bool and type(identity['candidate'])is bool and identity['configuration']==('asan'if identity['asan']else'plain')and digest(identity)==manifest['build_id'],'Typed source/configuration/build identity');control=not identity['candidate']
    if check_current_sources:require(source_boundary()['actual_current_src_tree']==identity['actual_current_src_tree']and control_receipt()==identity['control_source_receipt'],'Actual current and immutable parent source identity; HEAD may advance without source change')
    require(identity['compiled_src_tree']==(BASE_SRC if control else identity['actual_current_src_tree'])and identity['source_mode']==('whole-immutable-parent-include-plus-owned-counter-fault-seam'if control else'whole-current-production-include-plus-owned-counter-fault-seam'),'Truthful compiled-side source identity')
    for row in identity['sources']+[identity['compiler'],identity['linker'],identity['explicit_library'],manifest['binary'],manifest['map'],*manifest['objects']]:require(pin(row['path'])==row,'Pinned compiler/source/artifact changed')
    require([row['path']for row in identity['sources']]==[str(p.resolve())for p in tool_sources()],'Complete actual owned-source set')
    require(commands(directory,identity['compiler']['path'],identity['linker']['path'],identity['explicit_library']['path'],identity['asan'],control)==(identity['compile_commands'],identity['link_command'])and capture(directory,control)==manifest['capture'],'Exact actual command and compiler-input readback')
    factory,origins=factory_source(control);require(origins==identity['factory_origins']and hashlib.sha256(factory).hexdigest()==identity['factory_sha256']and(directory/'gsc_float32_randomfloat_factory.inc').read_bytes()==factory,'Generated public factory wiring exact source/readback')
    require((directory/'gsc_float32_randomfloat_vm.c').read_bytes()==vm_wrapper(control),'Exact unchanged whole production TU include plus declared owned counter fault seam')
    header=('#define RF32_BUILD_ID "'+manifest['build_id']+'"\n#define RF32_CONFIGURATION "'+identity['configuration']+'"\n#define RF32_AVAILABLE '+str(int(not control))+'\n').encode();require((directory/'gsc_float32_randomfloat_build.h').read_bytes()==header,'Exact generated identity header')
    primary=next(row for row in manifest['capture']if Path(row['data']['Data']['Source']).resolve()==SOURCE);includes={row['path']for row in primary['inputs']};g=source_root(control)/'src/game/cod1_gsc'
    required=[directory/'gsc_float32_randomfloat_build.h',directory/'gsc_float32_randomfloat_factory.inc',g/'gsc_fixture.h',g/'gsc_session.h']+([]if control else[g/'gsc_float32_randomfloat.h']);require(all(str(p.resolve())in includes for p in required),'Actual public APIs, factory wiring and identity compiled')
    for row in manifest['capture']:
        src=Path(row['data']['Data']['Source']).resolve()
        if src!=SOURCE:
            if src==directory/'gsc_float32_randomfloat_vm.c':require(str((g/'gsc_fixture.c').resolve())in{r['path']for r in row['inputs']},'Actual whole production VM body compiled as include')
            else:require(src.is_relative_to(g),'Production TU origin side')
            for included in row['data']['Data']['Includes']:
                p=Path(included).resolve()
                if p.is_relative_to(ROOT/'src')or p.is_relative_to(CONTROL/'src'):require(p.is_relative_to(source_root(control)/'src'),'No mixed-side production include')
    if manifest['asan_runtime']:
        runtime=manifest['asan_runtime'];require(pin(runtime['path'])==runtime and sha(directory/Path(runtime['path']).name)==runtime['sha256'],'Original/copied compiler ASan runtime')
    return {'manifest_path':str(path),'manifest_sha256':sha(path),'manifest':manifest}


def projection(bound,draw,rounding):
    """Independent exact rational binary32 rounding, not the C mantissa kernel."""
    numerator,denominator=abs(struct.unpack('<f',struct.pack('<I',bound))[0]).as_integer_ratio();numerator*=draw;denominator*=32768;sign=bound>>31
    if not numerator:return sign<<31
    exponent=numerator.bit_length()-denominator.bit_length()
    if(exponent>=0 and numerator<denominator<<exponent)or(exponent<0 and numerator<<-exponent<denominator):exponent-=1
    shift=23-exponent;scaled=numerator<<shift if shift>=0 else numerator;divisor=denominator if shift>=0 else denominator<<-shift;significand,remainder=divmod(scaled,divisor)
    increment=(2*remainder>divisor or(2*remainder==divisor and significand&1))if rounding==0 else bool(remainder)and((rounding==1 and sign)or(rounding==2 and not sign));significand+=int(increment)
    if significand==1<<24:significand>>=1;exponent+=1
    require(-126<=exponent<=127 and 1<<23<=significand<1<<24,'Independent rational normal domain');return(sign<<31)|((exponent+127)<<23)|(significand&0x7fffff)


def typed(row,fields):require(type(row)is dict and set(row)==set(fields)and all(type(row[k])is typ for k,typ in fields.items()),'Strict native field names/types')


def validate_output(text,manifest):
    def unique(pairs):
        out={}
        for k,v in pairs:require(k not in out,'Duplicate native JSON key');out[k]=v
        return out
    candidate=manifest['identity']['candidate'];names=DEFAULT_NAMES+(TYPED_NAMES+SESSION_NAMES if candidate else());expected_count=len(names)*2;lines=text.splitlines();exhaustion_count=4 if candidate else 2;markers=['RF32_SOURCE']+['RF32_CASE']*expected_count+['RF32_EXHAUSTION']*exhaustion_count+(['RF32_DOMAIN']*12+['RF32_SELECTORS']if candidate else[])+['RF32_RESULT'];require([line.split(' ',1)[0]for line in lines]==markers,'Exact finite native marker order/count');rows=[json.loads(line.split(' ',1)[1],object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))for line in lines]
    expected={'schema':1,'build_id':manifest['build_id'],'configuration':manifest['identity']['configuration'],'candidate':candidate,'pointer_bytes':4,'profile_bytes':8,'whole_production_VM':True,'diagnostic_hosts':True,'GAME_authority':False,'original_DLL_calls':0};typed(rows[0],{k:type(v)for k,v in expected.items()});require(rows[0]==expected,'Exact source/build/authority classification')
    fields={k:int for k in('schema','case','precision_bits','rounding','outputs','output_bits','draw_calls','commits','request_bound','request_operation','reads','releases','current_seen','reentry_return')};fields.update({k:str for k in('name','backend')});fields.update({k:bool for k in('typed','link','start','advance')});cases=rows[1:1+expected_count]
    for index,row in enumerate(cases):
        typed(row,fields);name=names[index%len(names)];require(row['schema']==1 and row['case']==index and row['name']==name and row['backend']==('legacy'if index<len(names)else'stack')and row['typed']==(not name.startswith('default_')),'Exact finite case identity')
        pc=53;rc=0
        if name.startswith(('typed_pc','typed_int_pc')):pc,rc=map(int,re.match(r'typed_(?:int_)?pc(\d+)_rc(\d+)',name).groups())
        require(row['precision_bits']==pc and row['rounding']==rc,'Copied explicit profile')
        session=name.startswith('session_');draws=0 if name in('default_decimal_refused','default_integer513_refused','default_missing','default_string_refused','typed_subthreshold_refused','typed_runtime_unselected','typed_runtime_mismatch','typed_draw_host_missing','session_read_reentry','session_missing_draw')else 1
        success=draws==1 and name not in('default_host_refused','default_reply_changed','typed_runtime_reentry','typed_reply_changed','session_unload_reentry','session_selector_reentry','session_bad_operation','session_bad_bound','session_draw_overflow')
        require(row['draw_calls']==draws and row['commits']==draws and row['outputs']==int(success),'Independent before/after draw and output semantics')
        require(row['link']==(name not in('session_read_reentry','session_missing_draw'))and row['start']==(success or name in ('session_profile_copy_wait','session_integer513'))and row['advance']==(name in ('session_profile_copy_wait','session_integer513')),'Exact link/start/advance outcomes')
        bound=0x3e800000 if name.startswith('default_')else 0x3e4ccccd
        if name=='default_integer511':bound=0x43ff8000
        if name=='typed_negative_decimal':bound=0xbe4ccccd
        if name=='typed_negative_zero':bound=0x80000000
        if name=='typed_min_admitted':bound=0x08000000
        if name in ('typed_float513','typed_integer513','typed_literal_integer513','session_integer513'):bound=0x44004000
        if name.startswith('typed_int_pc'):bound=0x4b800001 if rc==2 else 0x4b800000
        require(row['output_bits']==(projection(bound,16383,rc)if success else 0xdeadbeef),'Independent exact binary32 output/sentinel')
        require(row['request_bound']==((bound if name.startswith('default_')else 0x3f800000)if draws else 0)and row['request_operation']==draws,'Neutral request and fresh operation1; no unintended draw')
        require(row['reads']==(2 if name=='session_reset_stale_id'else 1 if session else 0)and row['releases']==row['reads']and row['current_seen']==(draws if session else 0),'Exact public source lifetime/Session running witness')
        require(row['reentry_return']==(0 if name in('typed_runtime_reentry','session_unload_reentry','session_selector_reentry','session_read_reentry')else-1),'Actual reentrant refusal')
    exhaustion_rows=rows[1+expected_count:1+expected_count+exhaustion_count]
    for index,row in enumerate(exhaustion_rows):
        expected={'schema':1,'backend':('legacy'if index<(2 if candidate else 1)else'stack'),'typed':bool(candidate and index%2),'owned_Runtime_counter_fault_seam':True,'first_operation':(1<<64)-1,'draw_calls':1,'commits':1,'outputs':0,'start':False,'GAME_owner_writes':0};typed(row,{k:type(v)for k,v in expected.items()});require(row==expected,'Actual MAX to zero reservation/refusal with owned diagnostic counter seam')
    domain_rows=rows[1+expected_count+exhaustion_count:1+expected_count+exhaustion_count+12]if candidate else[]
    if candidate:
        domainbits=(0x7f800000,0xff800000,0x7fc00000,1,0x00800000,0x07ffffff)
        for index,row in enumerate(domain_rows):
            expected={'schema':1,'backend':'legacy'if index<6 else'stack','index':index%6,'bits':domainbits[index%6],'stage':'upstream_finite_native_query'if index%6<3 else'typed_randomfloat_bound','link':True,'start':False,'draw_calls':0,'commits':0,'outputs':0};typed(row,{k:type(v)for k,v in expected.items()});require(row==expected,'Exact public domain refusal with source-qualified upstream stage')
        expected={'schema':1,'public_Program_checks':11,'GAME_authority':False,'Session_reverse_resource_guard_source_only':True};typed(rows[-2],{k:type(v)for k,v in expected.items()});require(rows[-2]==expected,'Selector execution/source-only boundary')
    expected={'schema':1,'status':'passed','cases':expected_count,'legacy_stack_backends':2,'GAME_authority':False,'original_DLL_calls':0};typed(rows[-1],{k:type(v)for k,v in expected.items()});require(rows[-1]==expected,'Actual finite completion scope');return {'source':rows[0],'cases':cases,'exhaustion':exhaustion_rows,'domains':domain_rows,'selectors':rows[-2]if candidate else None,'result':rows[-1]}


def main():
    parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group(required=True);group.add_argument('--build-dir',type=Path);group.add_argument('--reuse-build',type=Path);parser.add_argument('--output',type=Path);parser.add_argument('--control',action='store_true');parser.add_argument('--asan',action='store_true');parser.add_argument('--build-only',action='store_true');args=parser.parse_args()
    if os.name!='nt':parser.error('Windows only')
    if args.reuse_build and(args.asan or args.control or args.build_only or not args.output):parser.error('Reuse requires output and no build options')
    if args.build_dir and(os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link')):parser.error('Use MSVC x86 environment')
    directory=(args.output if args.reuse_build else args.build_dir).resolve()
    if directory==ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT/'src')or directory.is_relative_to(ROOT/'.git')or(args.reuse_build and(directory==args.reuse_build.resolve()or directory.is_relative_to(args.reuse_build.resolve())))or(directory.exists()and(not directory.is_dir()or any(directory.iterdir()))):parser.error('New/empty safe output required')
    directory.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[]}
    try:
        builddir=args.reuse_build.resolve()if args.reuse_build else directory
        if not args.reuse_build:build(builddir,args.asan,args.control,report)
        verified=verify_inputs(builddir);report['inputs']=verified
        if not args.build_only:
            step=measure([str(builddir/EXE)],directory,'native',windows_api(),timeout=60);step['phase']='native';report['steps'].append(step);require(step['exit_code']==0 and not step['timed_out']and not Path(step['stderr']).read_bytes(),'Native actual VM regression exit/stderr');report['validation']=validate_output(Path(step['stdout']).read_text(),verified['manifest'])
        require(same(verify_inputs(builddir),verified),'Frozen compiled inputs changed');report['status']='passed'
    except BaseException as error:report.update(status='failed',error=type(error).__name__+': '+str(error));raise
    finally:save(directory/'report.json',report)
    print('PASS '+str(directory/'report.json'))


if __name__=='__main__':main()
