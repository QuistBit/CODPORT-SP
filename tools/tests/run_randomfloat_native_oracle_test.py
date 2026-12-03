"""Conditional original supplied-float randomfloat oracle, never initialized GAME.
Build is read-only with respect to the original DLL. Only explicitly run children
load a temporary exact copy; inspect never calls an original GAME entry point.
"""
import argparse
import ast
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
from fractions import Fraction
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
import time
from run_native_game_runtime import ROOT,measure,windows_api,MemoryCounters,require_x86,git_output

PARENT='38d8fe1ddc901a968627181718227486d842cf8d'
SRC='5bb7b8dfe6028421ce9cb716b87eb7c968baf131'
GSC=ROOT/'src/game/cod1_gsc'
SOURCE=ROOT/'tools/tests/randomfloat_native_oracle_test.c'
EVIDENCE=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0038'
RETAIL=EVIDENCE/'original-boundary.json'
RETAIL_SHA='f3be394b37f80412e84159340eb0cda7ae343f4031945d253c429bf2a269b290'
BOUNDARY=EVIDENCE/'source-boundary.json'
REFERENCE=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0035/toolchain-reference.json'
BOUNDS=(0,0x80000000,0x08000000,0x88000000,0x08000001,0x3f800000,0xbf800000,0x3e4ccccd,0xbe4ccccd,0x3ecccccd,0x3f4ccccd,0x3e800000,0x3f7fffff,0x3f800001,0x7f7fffff,0xff7fffff)
SMOKE=(0,1,2,16383,16384,16385,32766,32767)
PURE=[GSC/'gsc_fixture.h',GSC/'gsc_float_arithmetic.inc',GSC/'gsc_randomfloat_payload.inc']


def require(ok,message):
    if not ok:raise ValueError(message)


def sha(path):
    with Path(path).open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def pin(path):
    p=Path(path).resolve();return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}


def save(path,value):Path(path).write_bytes((json.dumps(value,indent=2)+'\n').encode())
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
def same(a,b):return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)


def fnv(data):
    h=14695981039346656037
    for byte in data:h=((h^byte)*1099511628211)&((1<<64)-1)
    return h


def source_boundary():
    require(git_output('branch','--show-current')=='optimization/native-game-runtime','Owned automation branch')
    require(subprocess.run(['git','merge-base','--is-ancestor',PARENT,'HEAD'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE).returncode==0,'Accepted parent ancestry')
    require(git_output('rev-parse','HEAD:src')==SRC and not git_output('diff','--name-only','HEAD','--','src')and not git_output('ls-files','--others','--exclude-standard','--','src'),'Unchanged accepted production source')


def tools_sources():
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
    return sorted(seen|set(PURE)|{SOURCE,RETAIL,BOUNDARY,REFERENCE,Path(sys.executable).resolve()},key=lambda p:str(p).casefold())


def original_spec(original):
    require(sha(RETAIL)==RETAIL_SHA,'Frozen retail closure witness');witness=json.loads(RETAIL.read_bytes());expected=witness['retail_GAME'];original=Path(original).resolve();require(original.is_file()and original.name.lower()=='gamex86.dll'and pin(original)['sha256']==expected['sha256']and original.stat().st_size==expected['bytes'],'Exact accepted original DLL');data=original.read_bytes();nt=struct.unpack_from('<I',data,60)[0];require(data[:2]==b'MZ'and data[nt:nt+4]==b'PE\0\0'and struct.unpack_from('<H',data,nt+4)[0]==0x14c and struct.unpack_from('<H',data,nt+24)[0]==0x10b and struct.unpack_from('<I',data,nt+52)[0]==0x20000000,'Original PE32/preferred base')
    require(struct.unpack_from('<II',data,nt+24+96+9*8)==(0,0),'Original image has no TLS directory/callback entry');count=struct.unpack_from('<H',data,nt+6)[0];optional=struct.unpack_from('<H',data,nt+20)[0];sections=[]
    for index in range(count):
        at=nt+24+optional+40*index;name=data[at:at+8].split(b'\0')[0].decode('ascii');virtual,rva,raw_size,raw=struct.unpack_from('<IIII',data,at+8);sections.append({'name':name,'rva':rva,'virtual':virtual,'raw':raw,'raw_size':raw_size})
    def region(rva,size):
        matches=[s for s in sections if s['rva']<=rva and rva+size<=s['rva']+s['raw_size']];require(len(matches)==1,'Original file-backed region');offset=matches[0]['raw']+rva-matches[0]['rva'];require(offset+size<=len(data),'Original raw region bounds');return data[offset:offset+size]
    selected=[r for r in witness['instruction_ranges']if r['label']in('vmMain command admission/dispatch','vmMain command13 branch','script API table handoff')];require(len(selected)==3,'Closed actual dispatcher/branch/binder ranges');rows=[]
    for row in selected:
        start=int(row['start_inclusive'],16)-0x20000000;size=int(row['end_exclusive'],16)-int(row['start_inclusive'],16);raw=region(start,size);require(hashlib.sha256(raw).hexdigest()==row['raw_range_sha256'],'Actual original closed-range SHA');rows.append({'label':row['label'],'rva':start,'bytes':size,'sha256':row['raw_range_sha256'],'fnv64':fnv(raw),'kind':1})
    prior=witness['prior_E0039_original_witness'];require(pin(prior['path'])==prior,'Immutable E0039 kernel witness');metadata=json.loads(Path(prior['path']).read_bytes());kernel=next(row for row in metadata['bounded_retail_instruction_observations']['range_decodes']if row['native']=='randomfloat');raw=region(0x34a80,96);require(hashlib.sha256(raw).hexdigest()==kernel['raw_range_sha256'],'Whole96-byte original randomfloat range');rows.append({'label':'original randomfloat96','rva':0x34a80,'bytes':96,'sha256':kernel['raw_range_sha256'],'fnv64':fnv(raw),'kind':1})
    for label,rva,size,kind in(('command13 jump entry',0x1cf80,4,1),('original scaling constants',0x9a250,8,0)):
        raw=region(rva,size);rows.append({'label':label,'rva':rva,'bytes':size,'sha256':hashlib.sha256(raw).hexdigest(),'fnv64':fnv(raw),'kind':kind})
    require(struct.unpack('<I',region(0x1cf80,4))[0]==0x2001ce75 and struct.unpack('<II',region(0x9a250,8))==(0x47000000,0x4f800000),'Exact dispatch and power-of-two scaling constants')
    relocation_rva,relocation_bytes=struct.unpack_from('<II',data,nt+24+96+5*8);relocation_data=region(relocation_rva,relocation_bytes);relocations=[];offset=0
    while offset<len(relocation_data):
        require(offset+8<=len(relocation_data),'Relocation block header');page,size=struct.unpack_from('<II',relocation_data,offset);require(size>=8 and size%2==0 and offset+size<=len(relocation_data),'Bounded relocation block')
        for at in range(offset+8,offset+size,2):
            word=struct.unpack_from('<H',relocation_data,at)[0];kind=word>>12;rva=page+(word&4095)
            if not kind:continue
            if any(row['rva']<=rva<row['rva']+row['bytes']for row in rows):require(kind==3,'Only witnessed HIGHLOW relocations; preferred base required');relocations.append({'rva':rva,'type':kind,'raw_value':struct.unpack('<I',region(rva,4))[0]})
        offset+=size
    require(pow(0x343fd,-1,1<<32)==0xb9b33155,'Independent inverse LCG arithmetic')
    return {'original':pin(original),'file_fnv64':fnv(data),'preferred_base':0x20000000,'TLS_directory_zero':True,'regions':rows,'closed_region_relocations':relocations,'load_policy':'DONT_RESOLVE_DLL_REFERENCES; require preferred base; no DllMain/import resolution/GAME_INIT','actual_handoff':'vmMain command13 local102DWORD table, original binder writes408-byte imports and20-byte exports','manual_module_writes':'Only owned four-byte RNG state, restored before unload','retail_witness':pin(RETAIL),'kernel_witness':prior}


def commands(directory,compiler,linker,library,asan):
    flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(GSC),'/I'+str(directory)]+(['/fsanitize=address','/Zi']if asan else['/GL'])
    compile=[compiler,*flags,str(SOURCE),'/Fo:'+str(directory/'oracle.obj'),'/sourceDependencies',str(directory/'dependencies.json')]
    link=[linker,'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO','/OPT:REF',str(directory/'oracle.obj'),library,'/OUT:'+str(directory/'randomfloat-native-oracle.exe'),'/MAP:'+str(directory/'oracle.map')]+(['/DEBUG']if asan else['/LTCG'])
    return compile,link


def header(identity,bid):
    spec=identity['original_spec'];text='#define ORACLE_BUILD_ID "'+bid+'"\n#define ORACLE_CONFIGURATION "'+identity['configuration']+'"\n#define ORACLE_FILE_BYTES '+str(spec['original']['bytes'])+'\n#define ORACLE_FILE_FNV UINT64_C('+str(spec['file_fnv64'])+')\n#define ORACLE_REGION_COUNT '+str(len(spec['regions']))+'\nstatic const struct{uint32_t rva;size_t bytes;uint64_t fnv;int kind;}oracleRegions[ORACLE_REGION_COUNT]={\n'
    text+=''.join('{'+str(row['rva'])+','+str(row['bytes'])+',UINT64_C('+str(row['fnv64'])+'),'+str(row['kind'])+'},\n'for row in spec['regions']);return(text+'};\n').encode()


def capture(directory):
    path=directory/'dependencies.json';value=json.loads(path.read_text(encoding='utf-8-sig'));require(Path(value['Data']['Source']).resolve()==SOURCE,'Actual direct primary compiler Source');return {'record':pin(path),'data':value,'inputs':[pin(p)for p in[value['Data']['Source'],*value['Data']['Includes']]]}


def build(directory,asan,original,report):
    source_boundary();compiler=str(Path(shutil.which('cl')).resolve());linker=str(Path(shutil.which('link')).resolve());reference=json.loads(REFERENCE.read_bytes());require(sha(compiler)==reference['compiler']['sha256']and sha(linker)==reference['linker']['sha256'],'Accepted toolchain identities');library=next((Path(p)/'kernel32.lib'for p in os.environ['LIB'].split(';')if(Path(p)/'kernel32.lib').is_file()),None);require(library is not None,'Explicit kernel32.lib');library=str(library.resolve());compile,link=commands(directory,compiler,linker,library,asan)
    identity={'schema':1,'asan':asan,'configuration':'asan'if asan else'plain','source_head':git_output('rev-parse','HEAD'),'source_head_src_tree':SRC,'reference_parent':PARENT,'source_mode':'direct-production-include-no-overlay','scope':'Conditional unchanged retail arithmetic/LCG with authored float-payload callbacks; no original getter coercion, ambient FP, initialized ENGINE/GAME or speed claim','sources':[pin(p)for p in tools_sources()],'original_spec':original_spec(original),'compiler':pin(compiler),'linker':pin(linker),'explicit_library':pin(library),'compile_command':compile,'link_command':link,'implicit_libraries':'MSVC/SDK CRT context, not exhaustively byte-pinned','environment':{k:os.environ.get(k,'')for k in('VCToolsInstallDir','WindowsSdkDir','INCLUDE','LIB','VSCMD_ARG_TGT_ARCH')}};bid=digest(identity);(directory/'randomfloat_native_oracle_build.h').write_bytes(header(identity,bid));save(directory/'randomfloat-native-oracle-manifest.json',{'identity':identity,'build_id':bid})
    for phase,command in(('compile',compile),('link',link)):
        step=measure(command,directory,phase,windows_api());step['phase']=phase;report['steps'].append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Fixture '+phase+' exit/stderr')
    binary=directory/'randomfloat-native-oracle.exe';require_x86(binary);runtime=None
    if asan:
        original_runtime=Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll';runtime=pin(original_runtime);shutil.copy2(original_runtime,directory/original_runtime.name);require(sha(directory/original_runtime.name)==runtime['sha256'],'Matching ASan runtime copied')
    manifest={'identity':identity,'build_id':bid,'capture':capture(directory),'object':pin(directory/'oracle.obj'),'binary':pin(binary),'map':pin(directory/'oracle.map'),'asan_runtime':runtime};save(directory/'randomfloat-native-oracle-manifest.json',manifest);return manifest


def verify_inputs(directory,check_current_sources=True):
    if check_current_sources:source_boundary()
    directory=Path(directory).resolve();path=directory/'randomfloat-native-oracle-manifest.json';manifest=json.loads(path.read_bytes());identity=manifest['identity'];require(type(identity['asan'])is bool and identity['configuration']==('asan'if identity['asan']else'plain')and identity['source_mode']=='direct-production-include-no-overlay'and identity['source_head_src_tree']==SRC and digest(identity)==manifest['build_id'],'Typed source/configuration/self ID')
    for row in identity['sources']+[identity['compiler'],identity['linker'],identity['explicit_library'],manifest['object'],manifest['binary'],manifest['map']]:require(pin(row['path'])==row,'Pinned source/tool/artifact changed')
    require([row['path']for row in identity['sources']]==[str(p.resolve())for p in tools_sources()]and same(original_spec(identity['original_spec']['original']['path']),identity['original_spec']),'Complete source set and exact original closed image witness')
    require(commands(directory,identity['compiler']['path'],identity['linker']['path'],identity['explicit_library']['path'],identity['asan'])==(identity['compile_command'],identity['link_command'])and capture(directory)==manifest['capture'],'Exact build recipe and actual compiler input readback');includes={row['path']for row in manifest['capture']['inputs']};require(all(str(p.resolve())in includes for p in PURE)and str((directory/'randomfloat_native_oracle_build.h').resolve())in includes,'Whole actual production headers/includes compiled, no overlay')
    require((directory/'randomfloat_native_oracle_build.h').read_bytes()==header(identity,manifest['build_id']),'Exact generated metadata/self-ID source')
    if manifest['asan_runtime']:require(pin(manifest['asan_runtime']['path'])==manifest['asan_runtime']and sha(directory/Path(manifest['asan_runtime']['path']).name)==manifest['asan_runtime']['sha256'],'ASan runtime/copy identities')
    return {'manifest':manifest,'manifest_sha256':sha(path)}


@contextmanager
def prepare_assets(original,logs,report):
    original=Path(original).resolve();spec=original_spec(original);logs=Path(logs).resolve();require(logs.is_dir()and not logs.is_relative_to(original.parent)and logs!=original.parent,'Retained metadata outside original installation');expected_parent=Path(tempfile.gettempdir()).resolve(strict=True);temporary=tempfile.TemporaryDirectory(prefix='ngr-retail-rng-');directory=Path(temporary.name);owned=directory.resolve(strict=True);private=directory/'gamex86.dll';receipt={'schema':1,'suite':'randomfloat-native-oracle','original':spec['original'],'private_directory':str(directory),'resolved_private_directory':str(owned),'expected_temp_parent':str(expected_parent),'commercial_payloads_published':False,'original_file_modified':False,'original_GAME_authority':False,'post_original_check_passed':False,'post_private_check_passed':False};report.setdefault('resource_inputs',[]).append(receipt)
    def owned_target():
        require(directory.name.startswith('ngr-retail-rng-')and owned.parent==expected_parent and owned!=ROOT and not owned.is_relative_to(ROOT)and not owned.is_relative_to(original.parent)and not original.parent.is_relative_to(owned),'Owned private target stays directly under resolved Temp root')
        require(not directory.is_symlink()and not directory.is_junction()and directory.resolve(strict=True)==owned,'Same owned absolute target before recursive cleanup')
    file_identity=None
    try:
        owned_target();shutil.copyfile(original,private);require(sha(private)==spec['original']['sha256']and not os.path.samefile(original,private),'Exact distinct private original copy');file_identity=(private.stat().st_dev,private.stat().st_ino);os.chmod(private,stat.S_IREAD);receipt['private_file']=pin(private);receipt['private_file_read_only_during_child']=True;yield directory
    finally:
        try:
            receipt['original_after']=pin(original);receipt['post_original_check_passed']=receipt['original_after']==spec['original'];receipt['original_file_modified']=not receipt['post_original_check_passed'];require(receipt['post_original_check_passed'],'Original DLL byte identity after every outcome')
            if private.exists():
                receipt['private_after']=pin(private);receipt['post_private_check_passed']=receipt['private_after']['bytes']==spec['original']['bytes']and receipt['private_after']['sha256']==spec['original']['sha256']and not private.is_symlink()and private.resolve().parent==owned and(private.stat().st_dev,private.stat().st_ino)==file_identity and not os.path.samefile(original,private);require(receipt['post_private_check_passed'],'Exact owned private copy after every outcome')
            else:require(False,'Private original copy disappeared before checked cleanup')
        finally:
            try:
                owned_target()
                if private.exists():
                    require(not private.is_symlink()and private.resolve().parent==owned and(private.stat().st_dev,private.stat().st_ino)==file_identity and not os.path.samefile(original,private),'Only the distinct owned private file may have its read-only bit reset');os.chmod(private,stat.S_IREAD|stat.S_IWRITE)
                temporary.cleanup();receipt['cleanup_passed']=not directory.exists();require(receipt['cleanup_passed'],'Private original copy cleanup')
            except BaseException:
                temporary._finalizer.detach();receipt['cleanup_passed']=not directory.exists();receipt['unchecked_recursive_delete_prevented']=True;raise
            finally:save(logs/'resource-inputs.json',receipt)


def run_child(builddir,cwd,logs,mode):
    command=[str(builddir/'randomfloat-native-oracle.exe'),mode];out_path=logs/'native.stdout.log';err_path=logs/'native.stderr.log';kernel,psapi=windows_api();start=time.perf_counter();timed_out=False;process=None
    try:
        with out_path.open('xb')as out,err_path.open('xb')as err:
            process=subprocess.Popen(command,cwd=cwd,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
            try:process.wait(timeout=60)
            except subprocess.TimeoutExpired:timed_out=True;process.kill();process.wait(timeout=5)
            born,dead,system,user=(wintypes.FILETIME()for _ in range(4));memory=MemoryCounters();memory.cb=ctypes.sizeof(memory);owned_handle=int(process._handle);require(kernel.GetProcessTimes(owned_handle,ctypes.byref(born),ctypes.byref(dead),ctypes.byref(system),ctypes.byref(user))and psapi.GetProcessMemoryInfo(owned_handle,ctypes.byref(memory),memory.cb),'Popen-owned process accounting handle')
    finally:
        if process is not None and process.poll()is None:process.kill();process.wait(timeout=5)
    seconds=lambda value:((value.dwHighDateTime<<32)|value.dwLowDateTime)/1e7
    return {'phase':'native','command':command,'cwd':str(cwd),'exit_code':process.returncode,'timed_out':timed_out,'wall_seconds':time.perf_counter()-start,'user_cpu_seconds':seconds(user),'kernel_cpu_seconds':seconds(system),'cpu_seconds':seconds(user)+seconds(system),'peak_working_set_bytes':memory.PeakWorkingSetSize,'peak_pagefile_bytes':memory.PeakPagefileUsage,'stdout':str(out_path),'stderr':str(err_path),'hidden':True,'ownership':'Popen-owned handle only; no external PID scan/termination','timeout_seconds':60}


def typed(value,fields):
    require(type(value)is dict and set(value)==set(fields),'Exact native record keys')
    for key,kind in fields.items():require(type(value[key])is kind,'Exact native type '+key)


def round_ratio(numerator,denominator,sign,rounding):
    if not numerator:return sign<<31
    exponent=numerator.bit_length()-denominator.bit_length()
    if(exponent>=0 and numerator<denominator<<exponent)or(exponent<0 and numerator<<-exponent<denominator):exponent-=1
    shift=23-exponent;scaled=numerator<<shift if shift>=0 else numerator;divisor=denominator if shift>=0 else denominator<<-shift;significand,remainder=divmod(scaled,divisor)
    increment=(2*remainder>divisor or(2*remainder==divisor and significand&1))if rounding==0 else bool(remainder)and((rounding==1 and sign)or(rounding==2 and not sign))
    significand+=int(increment)
    if significand==1<<24:significand>>=1;exponent+=1
    require(-126<=exponent<=127 and 1<<23<=significand<1<<24,'Independent reference stays in declared normal domain');return(sign<<31)|((exponent+127)<<23)|(significand&0x7fffff)


@lru_cache(maxsize=128)
def expected_hash(bound,rounding,mode):
    value=abs(struct.unpack('<f',struct.pack('<I',bound))[0]);numerator,denominator=value.as_integer_ratio();denominator*=32768;h=14695981039346656037
    for draw in(range(32768)if mode=='full'else SMOKE):
        word=round_ratio(numerator*draw,denominator,bound>>31,rounding)
        for _ in range(4):h=((h^(word&255))*1099511628211)&((1<<64)-1);word>>=8
    return h


def narrow(bound):
    magnitude=bound&0x7fffffff;biased=magnitude>>23
    if not magnitude:return True
    if not 16<=biased<255:return False
    mantissa=0x800000|(magnitude&0x7fffff)
    while not mantissa&1:mantissa>>=1
    return mantissa<=511


def validate_output(text,mode,manifest,resources):
    require(mode in('inspect','smoke','full'),'Declared finite mode')
    def unique(pairs):
        value={}
        for key,item in pairs:require(key not in value,'Duplicate native JSON key');value[key]=item
        return value
    lines=text.splitlines();markers=['ORACLE_SOURCE','ORACLE_IMAGE']+([]if mode=='inspect'else['ORACLE_GUARD']*16+['ORACLE_CELL']*192)+['ORACLE_RESULT'];require(len(lines)==len(markers)and [line.split(' ',1)[0]for line in lines]==markers,'Exact native phase/case order and complete count');rows=[json.loads(line.split(' ',1)[1],object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))for line in lines];identity=manifest['identity'];spec=identity['original_spec'];source=rows[0];expected={'schema':1,'build_id':manifest['build_id'],'configuration':identity['configuration'],'mode':mode,'source_mode':'direct-production-include-no-overlay','pointer_bytes':4,'GAME_authority':False,'original_getter_coercion_claim':False,'original_ambient_FP_claim':False,'exceptions_masked':True,'retail_instrumented':False,'fixture_sanitized':identity['asan']};typed(source,{k:type(v)for k,v in expected.items()});require(source==expected,'Actual source/configuration and conditional ABI scope')
    image=rows[1];expected={'schema':1,'preferred_base':0x20000000,'file_bytes':737280,'file_fnv64':spec['file_fnv64'],'verified_ranges':len(spec['regions']),'load_flag':1,'DllMain_called':False,'import_resolution_requested':False,'GAME_init_called':False,'code_RX':True,'data_RW':True,'file_identity_verified':True};typed(image,{k:type(v)for k,v in expected.items()});require(image==expected and resources['original']==spec['original']and resources['private_file']['sha256']==spec['original']['sha256'],'Exact original image/file identity, zero initialization')
    guards=[];cells=[]
    if mode!='inspect':
        invalid=(0x07ffffff,0x00800000,0x007fffff,0x7f800000,0xff800000,0x7fc00000,0x7f800001,0x3f800000);tokens=('0.2','0.4','0.8','0.25','1e-1','1000000000000000000')
        for index,row in enumerate(rows[2:18]):
            if index<8:expected={'schema':1,'case':16+index,'kind':'domain','input':invalid[index],'draw':1 if index<7 else 32768,'accepted':False,'output':0xa5a5a5a5,'sentinel_preserved':True}
            elif index<14:
                j=index-8;value=Fraction(tokens[j])if j<4 else None;output=round_ratio(value.numerator,value.denominator,0,0)if value is not None else 0xa5a5a5a5;expected={'schema':1,'case':16+index,'kind':'decimal','token':tokens[j],'accepted':j<4,'output':output,'sentinel_preserved':j>=4}
            else:
                j=index-14;expected={'schema':1,'case':16+index,'kind':'odd_boundary','input':0x40004000 if j else 0x3fff8000,'narrow_accepted':not j,'broad_accepted':True,'odd_output':0xa5a5a5a5 if j else 511,'exponent_output':12345 if j else-8}
            typed(row,{k:type(v)for k,v in expected.items()});require(row==expected,'Exact pure32 case/domain/decimal mathematical proof');guards.append(row)
        count=32768 if mode=='full'else 8
        for index,row in enumerate(rows[18:-1]):
            bound_index=index//12;pc=(24,53,64)[index%12//4];rounding=index%4;expected_cw={24:0x007f,53:0x027f,64:0x037f}[pc]|rounding<<10;expected=expected_hash(BOUNDS[bound_index],rounding,mode)
            fields={k:int for k in('schema','case','bound','pc','rounding','cw','draws','native_calls','native_hash','port_hash','get_calls','set_calls','mxcsr_before','mxcsr_after','caller_cw_before','caller_cw_after','sticky_flags_observed')};fields.update({k:bool for k in('narrow_accepted','cw_preserved','stack_balanced','tag_empty','caller_environment_restored')});typed(row,fields)
            require((row['schema'],row['case'],row['bound'],row['pc'],row['rounding'],row['cw'],row['draws'],row['native_calls'],row['get_calls'],row['set_calls'])==(1,bound_index,BOUNDS[bound_index],pc,rounding,expected_cw,count,count,count,count),'Exact finite cell selection/native callback counts')
            require(row['native_hash']==expected and row['port_hash']==expected and row['narrow_accepted']==narrow(BOUNDS[bound_index])and all(row[k]is True for k in('cw_preserved','stack_balanced','tag_empty','caller_environment_restored')),'Independent rational projection checksum and observed ABI/FP invariants')
            require(row['sticky_flags_observed']in(0,32) and 0<=row['mxcsr_before']<=0xffffffff and row['mxcsr_before']==row['mxcsr_after']and 0<=row['caller_cw_before']<=65535 and row['caller_cw_before']==row['caller_cw_after'],'Observed sticky flags; caller control restored, no ambient-policy claim');cells.append(row)
    result=rows[-1];expected={'schema':1,'status':'passed','mode':mode,'native_calls':0 if mode=='inspect'else(6291456 if mode=='full'else 1536),'original_native_entry_calls':0 if mode=='inspect'else(6291456 if mode=='full'else 1536),'world_startup_calls':0,'retail_instrumented':False,'vmMain_calls':0 if mode=='inspect'else 1,'cells':0 if mode=='inspect'else 192,'guards':0 if mode=='inspect'else 16,'module_unloaded':True,'code_verified':True,'actual_handoff':mode!='inspect','GAME_init_called':False,'original_GetFloat_conversion_proved':False,'speed_claim':False};typed(result,{k:type(v)for k,v in expected.items()});require(result==expected,'Completed scoped oracle, not full GAME/native semantics');return {'source':source,'image':image,'guards':guards,'cells':cells,'result':result}


def main():
    parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group(required=True);group.add_argument('--build-dir',type=Path);group.add_argument('--reuse-build',type=Path);parser.add_argument('--output',type=Path);parser.add_argument('--original-dll',type=Path);parser.add_argument('--asan',action='store_true');parser.add_argument('--build-only',action='store_true');parser.add_argument('--mode',choices=('inspect','smoke','full'),default='inspect');args=parser.parse_args()
    if os.name!='nt':parser.error('Windows only')
    if args.reuse_build and(args.asan or args.build_only or not args.output):parser.error('Reuse requires output and no build options')
    if args.build_dir and(os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link')):parser.error('Use MSVC x86 environment')
    original=(args.original_dll or Path(json.loads(RETAIL.read_bytes())['retail_GAME']['path'])).resolve()
    try:original_spec(original)
    except(ValueError,OSError)as error:parser.error(str(error))
    directory=(args.output if args.reuse_build else args.build_dir).resolve()
    if directory==ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT/'src')or directory.is_relative_to(ROOT/'.git')or directory==original.parent or directory.is_relative_to(original.parent)or(args.reuse_build and(directory==args.reuse_build.resolve()or directory.is_relative_to(args.reuse_build.resolve())))or(directory.exists()and(not directory.is_dir()or any(directory.iterdir()))):parser.error('New/empty safe output outside original installation required')
    directory.mkdir(parents=True,exist_ok=True);report={'status':'running','mode':args.mode,'steps':[]}
    try:
        builddir=args.reuse_build.resolve()if args.reuse_build else directory
        if not args.reuse_build:build(builddir,args.asan,original,report)
        verified=verify_inputs(builddir);report['inputs']=verified;require(pin(original)==verified['manifest']['identity']['original_spec']['original'],'Intended original file identity/path')
        if not args.build_only:
            with prepare_assets(original,directory,report)as cwd:
                step=run_child(builddir,cwd,directory,args.mode);report['steps'].append(step);require(step['exit_code']==0 and not step['timed_out']and not Path(step['stderr']).read_bytes(),'Owned oracle child exit/timeout/stderr');report['validation']=validate_output(Path(step['stdout']).read_text(),args.mode,verified['manifest'],report['resource_inputs'][-1])
        require(same(verify_inputs(builddir),verified),'Frozen inputs changed through run');report['status']='passed'
    except BaseException as error:report.update(status='failed',error=type(error).__name__+': '+str(error));raise
    finally:save(directory/'report.json',report)
    print('PASS '+str(directory/'report.json'))


if __name__=='__main__':main()
