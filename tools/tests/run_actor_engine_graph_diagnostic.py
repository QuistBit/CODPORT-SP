"""Bounded live graph-phase diagnosis using the unchanged E0035 ASan GAME DLL.

This diagnostic stops its owned child after planned samples or a watchdog.
It does not accept a completed GAME graph, campaign or performance result.
"""
from console_log import console_log_path
import argparse
import base64
import ctypes
from ctypes import wintypes
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import zlib

import native_game_wow64_sampler as sampler
import run_actor_engine_observer_test as builder
import run_actor_engine_observer_probe as previous
import run_wow64_sampling_test as fixture_harness
from run_native_game_runtime import ROOT, MemoryCounters, git_output, require_x86, windows_api

PARENT='73610916329bc2f6bd6a74c88006e552d4b25911'
SRC='5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'
PREVIOUS=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0033'
BUILD=ROOT/'build/native-game-runtime/iteration-0033/final/asan'
MARKER='NGR_DIAG_GRAPH_START'


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def require(ok,message):
    if not ok:raise ValueError(message)


def save(path,value):
    Path(path).write_text(json.dumps(value,indent=2,ensure_ascii=True)+'\n',encoding='utf-8',newline='\n')


def published(path):
    path=Path(path)
    data=subprocess.check_output(['git','show',PARENT+':'+path.relative_to(ROOT).as_posix()],cwd=ROOT)
    require(data==path.read_bytes(),'Published E0035 file changed: '+str(path))
    return {'path':str(path),'sha256':sha(path),'bytes':len(data)}


def frozen_inputs():
    require(git_output('rev-parse','HEAD')==PARENT and git_output('rev-parse','HEAD:src')==SRC
            and not git_output('diff','--name-only','HEAD','--','src')
            and not git_output('ls-files','--others','--exclude-standard','--','src'),'Frozen parent/production boundary')
    parent_ref=published(PREVIOUS/'input-manifest.json');parent=json.loads((PREVIOUS/'input-manifest.json').read_text())
    lane=next(r for r in parent['builds']if r['configuration']=='asan')
    verified=builder.verify_inputs(BUILD,check_current_sources=False);manifest=verified['manifest']
    require(verified['manifest_sha256']==lane['DLL_manifest_sha256'] and manifest['build_id']==lane['DLL_build_id']
            and manifest['identity']['production_src_tree']==SRC,'Published unchanged E0035 ASan DLL bridge')
    for row in manifest['identity']['sources']:
        require(sha(ROOT/row['path'])==row['sha256'],'Frozen compiled source/tool bytes changed')
    # E0035 proves the historical E0029 CRLF/LF transport bridge; do not rewrite it.
    bridge_ref=published(PREVIOUS/'legacy-E0029-manifest-bridge.json')
    run_ref=parent['actual_ENGINE_runs'][0];run_file=PREVIOUS/run_ref['file'];published(run_file)
    require(sha(run_file)==run_ref['sha256'],'Immutable ENGINE run descriptor')
    raw=json.loads(run_file.read_text())[0]['raw_report'];require(raw['encoding']=='zlib+base64','Finite parent report encoding')
    data=zlib.decompress(base64.b64decode(raw['content'],validate=True))
    require(len(data)==raw['bytes']and hashlib.sha256(data).hexdigest()==raw['sha256'],'Parent report byte reconstruction')
    reference=json.loads(data);require(reference['status']=='OBSERVER_BOUNDARY_PASSED'and reference['profile']=='legacy-reference','Actual plain reference only')
    return verified,manifest,reference,{'parent_manifest':parent_ref,'legacy_manifest_bridge':bridge_ref,
        'ASan_DLL_manifest_sha256':verified['manifest_sha256'],'reused_actual_GAME_objects':len(verified['reused_game_objects']),
        'fresh_GAME_compilations':0,'fresh_observer_compilations':0,'compiled_source_head':manifest['identity']['source_head'],
        'current_source_head':PARENT,'production_src_tree':SRC,'symbol_bindings':verified['export_symbol_rvas']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--fixture-report',type=Path,required=True)
    args=p.parse_args()
    require(os.name=='nt','Windows diagnostic only')
    output=args.output.resolve();game=args.game.resolve();fixture=args.fixture_report.resolve()
    require(not output.exists() and not output.is_relative_to(game) and not game.is_relative_to(output)
            and not output.is_relative_to(BUILD) and not BUILD.is_relative_to(output),'New isolated diagnostic output')
    fixture_result=json.loads(fixture.read_text());fixture_verified=fixture_harness.verify_inputs(fixture.parent)
    require(fixture_result['status']=='passed'and fixture_result['inputs']==fixture_verified
            and len(fixture_result['negatives'])==6 and fixture_result['probe_hits']>0
            and len(fixture_result['samples']['samples'])==10
            and fixture_result['samples']['balanced_suspends']and fixture_result['samples']['all_threads_resumed']
            and fixture_result['child']['exit_code']==0,'Verified source-pinned owned x86 sampler fixture required')
    checked,manifest,reference,bridge=frozen_inputs()
    settings=PREVIOUS/'reference-settings.json';published(settings)
    require(sha(settings)==previous.REFERENCE_SETTINGS_SHA256,'Frozen explicit reference settings')
    sources=[Path(__file__),Path(sampler.__file__),Path(builder.__file__),Path(previous.__file__),Path(fixture_harness.__file__)]
    source_pins=[{'path':str(path),'sha256':sha(path)}for path in sources]
    pk3=sorted((game/'Main').glob('*.pk3'))
    resources=[{'name':path.name,'bytes':path.stat().st_size,'sha256':sha(path)}for path in pk3]
    require(resources==reference['original_pk3']and len(resources)==16,'Exact original resource hashes')
    engine=previous.ENGINE;dll=BUILD/'qagamex86.dll';asan=Path(manifest['identity']['compiler']['path']).parent/'clang_rt.asan_dynamic-i386.dll'
    expected_engine=next(row for row in reference['runtime']if row['name']=='WolfSP.exe')
    require(sha(engine)==expected_engine['sha256'],'Pinned actual ENGINE EXE')
    runtime_inputs=[engine,dll,asan]
    require(sha(asan)=='2454136c93f64bd9d46e2858d34f0fb88ddd9638b245d7e6d935a7160a3b3ca0'
            and asan.stat().st_size==1427320,'Frozen E0035 compiler ASan runtime bytes')
    runtime_pins=[{'source':str(path),'name':path.name,'bytes':path.stat().st_size,'sha256':sha(path)}for path in runtime_inputs]
    for path in runtime_inputs:require_x86(path)
    output.mkdir(parents=True);runtime=output/'runtime';profile=output/'profile';runtime.mkdir();(profile/'main').mkdir(parents=True)
    for path in runtime_inputs:
        shutil.copyfile(path,runtime/path.name);require(sha(path)==sha(runtime/path.name),'Private runtime copy')
    text=previous.config_text(['training'],json.loads(settings.read_text())).replace('cod1_graph_prepare\n','echo '+MARKER+'\ncod1_graph_prepare\n')
    config=profile/'main/ngr_graph_diagnostic.cfg';config.write_text(text,encoding='ascii',newline='\n')
    launch={'dedicated':'1','fs_basepath':str(profile),'fs_homepath':str(profile),'fs_cdpath':str(game),'fs_game':'main','vm_game':'0','logfile':'2','com_introplayed':'1'}
    command=[str(runtime/'WolfSP.exe')]
    for key,value in launch.items():command.extend(('+set',key,value))
    command.extend(('+exec',config.name));require(len(subprocess.list2cmdline(command[1:]).encode('mbcs'))<1024,'WinMain command line truncation')
    report={'schema':1,'started_utc':datetime.now(timezone.utc).isoformat(),'status':'prepared','source_parent':PARENT,
        'production_src_tree':SRC,'production_changed':False,'performance_claim':False,'full_E0035_acceptance':False,
        'source_pins':source_pins,'fixture_report':{'path':str(fixture),'sha256':sha(fixture)},'input_bridge':bridge,
        'runtime':runtime_pins,'original_pk3':resources,'settings_sha256':sha(settings),'build_id':manifest['build_id'],
        'config':{'path':str(config),'sha256':sha(config),'text':text},'command':command,'cwd':str(runtime),
        'watchdog_seconds':240,'planned_bursts':3,'samples_per_burst':5,'burst_interval_seconds':12,
        'graph_completion_claim':False,'actual_context_samples':0,'bursts':[]}
    save(output/'report.json',report)
    console=console_log_path(profile);kernel,psapi=windows_api();handle=None;process=None;begin=time.perf_counter();stop_reason=None;failure=None
    startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW;startup.wShowWindow=0
    module_maps={'qagamex86.dll':{'map_path':manifest['link_map']['path'],'map_sha256':manifest['link_map']['sha256'],'image_sha256':manifest['binary']['sha256']}}
    try:
        with (output/'stdout.log').open('xb')as out,(output/'stderr.log').open('xb')as err:
            process=subprocess.Popen(command,cwd=runtime,stdout=out,stderr=err,startupinfo=startup,creationflags=subprocess.CREATE_NO_WINDOW)
            handle=kernel.OpenProcess(0x410,False,process.pid)
            if not handle:raise ctypes.WinError(ctypes.get_last_error())
            owner=sampler.bind_owned_process(process,runtime/'WolfSP.exe');report['owner']=sampler.owner_receipt(owner);report['status']='running';save(output/'report.json',report)
            marker_at=None;next_burst=None
            while process.poll()is None:
                now=time.perf_counter()
                if now-begin>=240:stop_reason='watchdog';break
                console=console_log_path(profile)
                current=console.read_text(encoding='utf-8',errors='strict')if console.exists()else''
                if MARKER in current and marker_at is None:
                    states=[previous.json_object(line.removeprefix('NGR_OBSERVER_STATE '))for line in current.splitlines()if line.startswith('NGR_OBSERVER_STATE ')]
                    require(len(states)==1 and states[0]['label']=='training_before'and states[0]['mapname']=='training','Actual pre-graph state required')
                    builder.validate_state(states[0],manifest);require(states[0]['collection_ready']and states[0]['lease_count']==10,'Actual reference authority')
                    marker_at=now;next_burst=now+2;report['phase']={'marker':MARKER,'observed_wall_seconds':now-begin,'state':states[0]};save(output/'report.json',report)
                if next_burst is not None and now>=next_burst:
                    for row in source_pins:
                        require(sha(row['path'])==row['sha256'],'Diagnostic source changed before any suspension')
                    sample=sampler.sample_owned_process(owner,sample_count=5,interval_seconds=.15,max_pause_seconds=.1,max_frames=40,module_maps=module_maps)
                    require(sample['status']=='sampled'and len(sample['samples'])==5
                            and sample['balanced_suspends']and sample['all_threads_resumed']and sample['memory_writes']==0
                            and all(sample['counters'][key]==5 for key in('suspend_attempts','successful_suspends','resume_attempts','successful_resumes')),
                            'Completed live sampler burst identity/resume gate')
                    game_sites=[site for context in sample['samples']for site in context['stack']
                                if (site.get('module')or'').casefold()=='qagamex86.dll'and site.get('symbol')
                                and site.get('executable_CODE')is True]
                    sample['resolved_GAME_sites']=len(game_sites)
                    file=output/f'burst-{len(report["bursts"])+1}.json';save(file,sample)
                    report['bursts'].append({'path':str(file),'sha256':sha(file),'bytes':file.stat().st_size,'observed_wall_seconds':time.perf_counter()-begin})
                    report['actual_context_samples']+=len(sample['samples']);save(output/'report.json',report)
                    if len(report['bursts'])==3:stop_reason='diagnostic_capture_complete';break
                    next_burst=time.perf_counter()+12
                time.sleep(.2)
            if stop_reason is None:stop_reason='natural_exit'
    except BaseException as error:
        failure=type(error).__name__+': '+str(error);stop_reason='diagnostic_error'
        if hasattr(error,'receipt'):report['sampler_failure']=error.receipt
    finally:
        if process and process.poll()is None:process.kill();process.wait()
        if process:
            report['process']={'pid':process.pid,'exit_code':process.returncode,'stop_reason':stop_reason,'wall_seconds':time.perf_counter()-begin}
        if handle:
            try:
                created,exited,system,user=(wintypes.FILETIME()for _ in range(4));memory=MemoryCounters();memory.cb=ctypes.sizeof(memory)
                if not kernel.GetProcessTimes(handle,ctypes.byref(created),ctypes.byref(exited),ctypes.byref(system),ctypes.byref(user)):raise ctypes.WinError(ctypes.get_last_error())
                if not psapi.GetProcessMemoryInfo(handle,ctypes.byref(memory),memory.cb):raise ctypes.WinError(ctypes.get_last_error())
                sec=lambda value:((value.dwHighDateTime<<32)|value.dwLowDateTime)/1e7
                report['process'].update(cpu_seconds=sec(system)+sec(user),kernel_cpu_seconds=sec(system),user_cpu_seconds=sec(user),peak_working_set_bytes=memory.PeakWorkingSetSize,peak_pagefile_bytes=memory.PeakPagefileUsage)
            finally:kernel.CloseHandle(handle)
        report['status']='capture_pending_verification'if stop_reason=='diagnostic_capture_complete'and failure is None else'diagnostic_incomplete'
        if failure:report['failure']=failure
        console=console_log_path(profile)
        report['console']={'path':str(console),'sha256':sha(console)if console.exists()else None}
        save(output/'report.json',report)
    # Validate current frozen artifacts after the owned child has been reaped.
    require(frozen_inputs()[3]==bridge,'Frozen GAME/source bridge changed during diagnosis')
    for row in source_pins:require(sha(row['path'])==row['sha256'],'Diagnostic source changed during execution')
    for row in runtime_pins:require(sha(row['source'])==sha(runtime/row['name'])==row['sha256'],'Runtime bytes changed')
    require(resources==[{'name':path.name,'bytes':path.stat().st_size,'sha256':sha(path)}for path in pk3],'Original assets changed')
    require(not (output/'stderr.log').read_bytes(),'Unexpected sanitizer/native stderr')
    require(report['status']=='capture_pending_verification'and report['actual_context_samples']>=5,'Live diagnostic capture incomplete: '+str(failure))
    verified_bursts=[json.loads(Path(row['path']).read_text())for row in report['bursts']]
    require(sum(bool(row['resolved_GAME_sites'])for row in verified_bursts)>=2,
            'At least two live graph bursts must resolve actual executable GAME code')
    report['resolved_GAME_sites']=sum(row['resolved_GAME_sites']for row in verified_bursts)
    report['post_run_input_verification']=True;report['status']='captured';save(output/'report.json',report)
    print(json.dumps({'status':report['status'],'output':str(output),'samples':report['actual_context_samples'],'process':report['process'],'full_E0035_acceptance':False},indent=2))


if __name__=='__main__':main()
