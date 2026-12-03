"""Build and validate a finite owned PE32 sampler fixture, with no GAME code."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import time

from run_native_game_runtime import measure,windows_api,git_output,require_x86

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'tools/tests/wow64_sampling_fixture.c'
SAMPLER=ROOT/'tools/tests/native_game_wow64_sampler.py'
REFERENCE=ROOT/'build/native-game-runtime/iteration-0033/final/plain/actor-engine-observer-manifest.json'


def require(ok,message):
    if not ok:raise RuntimeError(message)


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save(path,value):Path(path).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8',newline='\n')
def pin(path):
    p=Path(path).resolve();return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}


def commands(d,compiler,linker,library):
    return ([compiler,'/nologo','/W4','/WX','/O2','/Oy-','/GS','/MD','/Gy-','/c',str(SOURCE),'/Fo:'+str(d/'sampling-fixture.obj'),'/sourceDependencies',str(d/'dependencies')],
            [linker,'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO',str(d/'sampling-fixture.obj'),library,'/OUT:'+str(d/'sampling-fixture.exe'),'/MAP:'+str(d/'sampling-fixture.map')])


def pe(path):
    b=Path(path).read_bytes();off=struct.unpack_from('<I',b,60)[0];machine,count=struct.unpack_from('<HH',b,off+4);opt=off+24;size=struct.unpack_from('<H',b,off+20)[0]
    require(machine==0x14c and struct.unpack_from('<H',b,opt)[0]==0x10b,'Actual PE32 x86 required');sections=[]
    for i in range(count):
        p=opt+size+i*40;name=b[p:p+8].rstrip(b'\0').decode();virtual,rva=struct.unpack_from('<II',b,p+8);flags=struct.unpack_from('<I',b,p+36)[0];sections.append({'name':name,'rva':rva,'bytes':virtual,'code':bool(flags&0x20)})
    return {'machine':machine,'image_base':struct.unpack_from('<I',b,opt+28)[0],'sections':sections}


def capture(d):
    rows=[]
    for p in sorted((d/'dependencies').glob('*.json')):
        data=json.loads(p.read_text(encoding='utf-8-sig'));require(Path(data['Data']['Source']).resolve()==SOURCE,'Actual fixture compiler Source');rows.append({'record':pin(p),'data':data,'inputs':[pin(q)for q in[SOURCE,*data['Data']['Includes']]]})
    require(len(rows)==1,'Exactly one fixture compilation');return rows


def build(d,report):
    reference=json.loads(REFERENCE.read_text())['identity'];compiler=shutil.which('cl');linker=shutil.which('link');require(compiler and linker,'MSVC compiler/linker required');compiler=str(Path(compiler).resolve());linker=str(Path(linker).resolve())
    require(Path(compiler).resolve()==Path(reference['compiler']['path']).resolve() and sha(compiler)==reference['compiler']['sha256'],'E35 compiler identity');require(Path(linker).resolve()==Path(reference['linker']['path']).resolve() and sha(linker)==reference['linker']['sha256'],'E35 linker identity')
    library=next((Path(q)/'kernel32.lib'for q in os.environ['LIB'].split(';')if(Path(q)/'kernel32.lib').is_file()),None);require(library is not None,'Resolved kernel32.lib required')
    library=library.resolve();compile,link=commands(d,compiler,linker,str(library));identity={'schema':1,'scope':'standalone sampler sanity fixture; no GAME implementation/acceptance or performance claim','source_head':git_output('rev-parse','HEAD'),'production_src_tree':git_output('rev-parse','HEAD:src'),'sources':[pin(p)for p in(SOURCE,Path(__file__),SAMPLER)],'compiler':pin(compiler),'linker':pin(linker),'explicit_library':pin(library),'compile_command':compile,'link_command':link,'reference_manifest':pin(REFERENCE),'fresh_fixture_compilations':1,'reused_game_objects':0,'implicit_libraries':'MSVC/SDK default LIB context; not exhaustively byte-pinned','environment':{k:os.environ.get(k,'')for k in('VCToolsInstallDir','WindowsSdkDir','INCLUDE','LIB','VSCMD_ARG_TGT_ARCH')}}
    (d/'dependencies').mkdir();save(d/'sampling-fixture-manifest.json',{'identity':identity})
    for phase,command in(('compile',compile),('link',link)):
        step=measure(command,d,phase,windows_api());report['steps'].append(step);require(step['exit_code']==0 and not Path(step['stderr']).read_bytes(),'Fixture build failed: '+phase)
    exe=d/'sampling-fixture.exe';require_x86(exe);record={'identity':identity,'compiler_capture':capture(d),'object':pin(d/'sampling-fixture.obj'),'binary':pin(exe),'map':pin(d/'sampling-fixture.map'),'pe':pe(exe)};save(d/'sampling-fixture-manifest.json',record);return record


def verify_inputs(directory):
    d=Path(directory).resolve();p=d/'sampling-fixture-manifest.json';m=json.loads(p.read_text());i=m['identity']
    for r in i['sources']+[i['compiler'],i['linker'],i['explicit_library'],i['reference_manifest'],m['object'],m['binary'],m['map']]:require(pin(r['path'])==r,'Pinned fixture/tool input changed')
    compile,link=commands(d,i['compiler']['path'],i['linker']['path'],i['explicit_library']['path']);require(i['compile_command']==compile and i['link_command']==link,'Exact fixture commands');require(capture(d)==m['compiler_capture'] and pe(m['binary']['path'])==m['pe'],'Actual compiler inputs and PE readback');require(i['fresh_fixture_compilations']==1 and i['reused_game_objects']==0,'Fixture compile scope')
    return {'manifest':m,'manifest_sha256':sha(p)}


def wait_lines(path,count,process,timeout=5):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        lines=Path(path).read_text().splitlines()
        if len(lines)>=count:return lines
        require(process.poll()is None,'Fixture exited before expected output');time.sleep(.01)
    raise RuntimeError('Bounded fixture receipt deadline')


def parse_line(line,marker):
    require(line.startswith(marker+' '),'Fixture receipt marker')
    def unique(pairs):
        value={}
        for key,item in pairs:
            require(key not in value,'Duplicate fixture JSON key');value[key]=item
        return value
    value=json.loads(line[len(marker)+1:],object_pairs_hook=unique);require(type(value)is dict,'Object fixture receipt');return value


def functional(d,manifest,report):
    import native_game_wow64_sampler as sampler
    stdout=d/'fixture.stdout.log';stderr=d/'fixture.stderr.log';process=None
    with stdout.open('xb')as out,stderr.open('xb')as err:
        process=subprocess.Popen([manifest['binary']['path']],stdin=subprocess.PIPE,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
        report['child']={'pid':process.pid,'command':[manifest['binary']['path']],'hidden':True,'stdout':str(stdout),'stderr':str(stderr),'owned':True}
        try:
            ready=parse_line(wait_lines(stdout,1,process)[0],'WOW64_FIXTURE_READY');require(ready['pid']==process.pid and ready['pointer_bits']==32 and ready['watchdog_ms']==15000 and ready['probe_iterations']==1048576,'Finite actual x86 READY')
            owner=sampler.bind_owned_process(process,manifest['binary']['path']);module_maps={'sampling-fixture.exe':{'map_path':Path(manifest['map']['path']),'map_sha256':manifest['map']['sha256'],'image_sha256':manifest['binary']['sha256']}}
            report['ready']=ready;report['owner']=sampler.owner_receipt(owner)
            require(set(ready)=={'schema','pid','tid','image_path','image_base','probe_rva','pointer_bits','watchdog_ms','probe_iterations'} and all(type(ready[k])is int for k in ready if k!='image_path') and type(ready['image_path'])is str and ready['schema']==1 and ready['tid']>0,'Exact typed fixture READY schema')
            require(Path(ready['image_path']).resolve()==Path(manifest['binary']['path']).resolve(),'READY actual image path')
            import re
            rows=[line for line in Path(manifest['map']['path']).read_text().splitlines()if re.match(r'^\s*[0-9a-fA-F]+:[0-9a-fA-F]+\s+_Wow64SamplingProbe\s',line)]
            require(len(rows)==1 and ' f 'in rows[0] and 'sampling-fixture.obj'in rows[0],'Exact native probe map symbol owner')
            map_address=int(rows[0].split()[2],16);require(map_address-manifest['pe']['image_base']==ready['probe_rva'],'Independent probe RVA')
            probe=next(row for row in manifest['pe']['sections']if row['name']=='.wprobe');require(probe['code']and probe['rva']<=ready['probe_rva']<probe['rva']+probe['bytes'],'Isolated executable probe section')
            report['probe_section']=probe;report['probe_map_row']=rows[0];report['negatives']=[]
            def refused(name,operation):
                try:operation()
                except sampler.SamplerError as error:
                    receipt=error.receipt;counters=receipt['counters'];require(all(type(counters[k])is int and counters[k]==0 for k in('suspend_attempts','resume_attempts','successful_suspends','successful_resumes')),'Negative must reject before any suspension: '+name);report['negatives'].append({'name':name,'receipt':receipt});return
                raise RuntimeError('Negative unexpectedly accepted: '+name)
            common={'sample_count':1,'interval_seconds':0,'max_pause_seconds':.1,'max_frames':40,'thread_id':ready['tid']}
            refused('wrong_pid',lambda:sampler.sample_owned_process(owner,**common,expected_pid=process.pid+1))
            refused('wrong_image',lambda:sampler.sample_owned_process(owner,**common,expected_image=Path(sys.executable)))
            refused('wrong_creation_time',lambda:sampler.sample_owned_process(owner,**common,expected_creation_time=report['owner']['creation_time100ns']+1))
            foreign=ctypes.WinDLL('kernel32').GetCurrentThreadId();different={**common,'thread_id':foreign};refused('foreign_thread_owner',lambda:sampler.sample_owned_process(owner,**different))
            missing={**common,'thread_id':0xfffffffe};refused('missing_thread',lambda:sampler.sample_owned_process(owner,**missing))
            command=[sys.executable,'-c',"import sys; print('READY64',flush=True); sys.stdin.buffer.readline()"]
            with(d/'x64.stdout.log').open('xb')as xout,(d/'x64.stderr.log').open('xb')as xerr:
                x64=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=xout,stderr=xerr,creationflags=subprocess.CREATE_NO_WINDOW);report['architecture_child']={'pid':x64.pid,'command':command,'hidden':True,'owned':True}
                try:
                    require(wait_lines(d/'x64.stdout.log',1,x64)==['READY64'],'Owned x64 target ready')
                    def architecture():
                        other=sampler.bind_owned_process(x64,Path(sys.executable));return sampler.sample_owned_process(other,sample_count=1,interval_seconds=0,max_pause_seconds=.1,max_frames=40)
                    refused('native_x64_architecture',architecture)
                finally:
                    if x64.poll()is None:
                        x64.stdin.write(b'stop\n');x64.stdin.flush()
                        try:x64.wait(timeout=5)
                        except subprocess.TimeoutExpired:x64.kill();x64.wait(timeout=5);report['architecture_child']['forced_cleanup']=True
                    x64.stdin.close();report['architecture_child']['exit_code']=x64.returncode
                require(x64.returncode==0,'Owned x64 child clean stop')
            report['exception_faults']=[]
            def memory_fault(name,expected,operation):
                try:operation()
                except sampler.SamplerError as error:
                    receipt=error.receipt;require(isinstance(error.__cause__,MemoryError) and receipt['reason']==name,'Exact declared fixture-only MemoryError')
                    require(all(type(receipt['counters'][k])is int and receipt['counters'][k]==expected for k in('suspend_attempts','resume_attempts','successful_suspends','successful_resumes')),'MemoryError suspension/resumption counts')
                    require(receipt['balanced_suspends'] and receipt['all_threads_resumed'] and receipt['memory_writes']==0 and not receipt['samples'],'Failed capture retained, balanced, never invented as valid')
                    if expected:require(receipt['last_suspend_return']==0 and receipt['last_resume_return']==1 and receipt['last_pause_seconds']<.1,'Actual post-Suspend fault resumed own increment')
                    report['exception_faults'].append({'name':name,'scope':'fixture-only Python diagnostic helper fault; no GAME/native memory changes','receipt':receipt});return
                raise RuntimeError('Declared MemoryError did not occur: '+name)
            original_context=sampler._Context
            class PreallocationFault(original_context):
                def __init__(self):raise MemoryError('fixture_context_preallocation_memory_error')
            try:
                sampler._Context=PreallocationFault
                memory_fault('fixture_context_preallocation_memory_error',0,lambda:sampler.sample_owned_process(owner,**common,module_maps=module_maps))
            finally:sampler._Context=original_context
            original_read=sampler._read_frame
            def read_fault(*args):raise MemoryError('fixture_frame_read_memory_error')
            try:
                sampler._read_frame=read_fault
                memory_fault('fixture_frame_read_memory_error',1,lambda:sampler.sample_owned_process(owner,**common,module_maps=module_maps))
            finally:sampler._read_frame=original_read
            require(process.poll()is None and sampler._Context is original_context and sampler._read_frame is original_read,'Owned fixture remains live; diagnostic hooks restored before ordinary capture')
            samples=sampler.sample_owned_process(owner,sample_count=10,interval_seconds=.05,max_pause_seconds=.1,max_frames=40,thread_id=ready['tid'],module_maps=module_maps)
            report['samples']=samples
            require(samples['balanced_suspends'] and samples['all_threads_resumed'] and samples['memory_writes']==0,'Balanced actual context capture')
            require(len(samples['samples'])==10,'Exact finite sample count')
            report['probe_hits']=sum(ready['image_base']+probe['rva']<=row['eip']<ready['image_base']+probe['rva']+probe['bytes']for row in samples['samples'])
            require(report['probe_hits']>0 and all(row['esp']>0 and row['ebp']>0 for row in samples['samples']),'Actual live EIP in independent probe section and nonzero ESP/EBP')
            require(any(any(frame['symbol']=='_Wow64SamplingStep' for frame in row['stack'][1:])for row in samples['samples']),'Actual frame-pointer return resolves Step caller')
            require(all(row['stack'][0]['kind']=='eip' and row['stack'][0]['address']==row['eip'] and row['resumed'] and row['prior_suspend_count']==0 and row['resume_return_count']==1 for row in samples['samples']),'Exact current-EIP and resume semantics')
            require(all(samples['counters'][k]==10 for k in('suspend_attempts','resume_attempts','successful_suspends','successful_resumes')),'Ten balanced native samples')
            process.stdin.write(b'stop\n');process.stdin.flush();report['child']['exit_code']=process.wait(timeout=5)
            require(process.returncode==0 and not stderr.read_bytes(),'Fixture clean stop')
        finally:
            if process.poll()is None:
                try:process.stdin.write(b'stop\n');process.stdin.flush();process.wait(timeout=5)
                except BaseException:process.kill();process.wait(timeout=5);report['child']['forced_cleanup']=True
            if process.stdin:process.stdin.close()
    lines=stdout.read_text().splitlines();require(len(lines)==2,'Finite exact fixture output');report['stop']=parse_line(lines[1],'WOW64_FIXTURE_STOP');require(set(report['stop'])=={'schema','rounds','state','elapsed_ms'} and all(type(x)is int for x in report['stop'].values()) and report['stop']['schema']==1 and report['stop']['rounds']>0 and report['stop']['elapsed_ms']<15000,'Exact typed fixture stop within watchdog')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',required=True,type=Path);a=p.parse_args()
    if os.name!='nt'or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or struct.calcsize('P')!=8:p.error('MSVC x86 tools with 64-bit Python required')
    d=a.build_dir.resolve()
    if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or(d.exists()and(not d.is_dir()or any(d.iterdir()))):p.error('New/empty safe output directory required')
    d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[]}
    try:
        manifest=build(d,report);report['inputs']=verify_inputs(d);functional(d,manifest,report);require(verify_inputs(d)==report['inputs'],'Fixture inputs changed');report['status']='passed'
    except BaseException as e:
        report.update(status='failed',error=type(e).__name__+': '+str(e))
        if hasattr(e,'receipt'):report['sampler_failure']=e.receipt
        raise
    finally:save(d/'report.json',report)
    print('PASS '+str(d/'report.json'))


if __name__=='__main__':main()
