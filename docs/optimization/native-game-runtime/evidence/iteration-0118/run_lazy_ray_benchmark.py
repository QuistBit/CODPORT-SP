"""Alternating owned-process CPU/wall benchmark for actual ray geometry only.
Not full GAME, original execution, actor scaling or a server tick benchmark.
Build lazy_ray_probe.c against the rejected candidate header first.
"""
from pathlib import Path
import argparse,sys,json,statistics,platform,os,datetime,hashlib
ROOT=Path(__file__).resolve().parents[5];sys.path.insert(0,str(ROOT/'tools/tests'))
import run_gsc_float32_randomfloat_test as process
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--exe',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);a=p.parse_args();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
exe=a.exe.resolve();rows=[];summary=[];result={'scope':'Production geometry kernels only; no GAME/trace/owner/actors/tick or original binary','environment':{'platform':platform.platform(),'cpu_name':'Common KVM processor','logical_CPUs':os.cpu_count(),'utc_start':datetime.datetime.now(datetime.timezone.utc).isoformat(),'VPS_hypervisor_steal':'Not measured; process CPU and elapsed wall recorded separately','process_CPU_clock':'Windows GetProcessTimes, 100ns units with scheduler quantization'},'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'rounds':4,'order_each_round':['control','candidate','candidate','control'],'rows':rows,'summary':summary,'status':'running'}
try:
 for rays,loops in [(1,400000),(8,200000),(31,200000)]:
  for repeat in range(4):
   for index,variant in enumerate(['control','candidate','candidate','control']):
    row=process.measure([str(exe),variant,str(rays),str(loops)],d,f'n{rays}-r{repeat}-s{index}-{variant}',process.windows_api(),60)
    assert row['exit_code']==0 and row['owned_child_reaped']and not row['timed_out']
    assert not Path(row['stderr']).read_bytes()
    value=json.loads(Path(row['stdout']).read_text());assert value['variant']==variant and value['rays']==rays and value['iterations']==loops and value['cpu_ns']>0
    rows.append({'repeat':repeat,'index':index,'measurement':value,'supervisor':row})
  samples=[q for q in rows if q['measurement']['rays']==rays];assert len({q['measurement']['checksum']for q in samples})==1
  group={'rays':rays,'iterations_per_run':loops,'runs_per_variant':8}
  for variant in ['control','candidate']:
   data=[q for q in samples if q['measurement']['variant']==variant];cpu=[q['measurement']['cpu_ns']/loops for q in data];wall=[q['measurement']['wall_ns']/loops for q in data]
   group[variant]={'CPU_ns_per_operation_median':statistics.median(cpu),'CPU_ns_per_operation_min':min(cpu),'CPU_ns_per_operation_max':max(cpu),'wall_ns_per_operation_median':statistics.median(wall),'peak_working_set_bytes_max':max(q['supervisor']['peak_working_set_bytes']for q in data),'peak_pagefile_bytes_max':max(q['supervisor']['peak_pagefile_bytes']for q in data)}
  group['CPU_median_change_percent']=(group['candidate']['CPU_ns_per_operation_median']/group['control']['CPU_ns_per_operation_median']-1)*100
  group['wall_median_change_percent']=(group['candidate']['wall_ns_per_operation_median']/group['control']['wall_ns_per_operation_median']-1)*100
  summary.append(group);print(json.dumps(group),flush=True)
 result['status']='passed';result['functional_checksums_match']=True
finally:(d/'benchmark.json').write_text(json.dumps(result,indent=2)+'\n')
