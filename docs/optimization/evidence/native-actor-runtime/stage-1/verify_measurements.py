"""Recalculate the published Training tick, render, occupancy, memory and stage distributions."""
import csv,gzip,json,math,statistics,sys
from pathlib import Path
def metric(vals):
    s=sorted(vals)
    return len(s),round(statistics.fmean(s),5),round(s[math.ceil(.95*len(s))-1],5),round(s[math.ceil(.99*len(s))-1],5),round(s[-1],5)
def check(record,vals):
    got=metric(vals);want=tuple(record[k] for k in ('n','mean','p95','p99','max'))
    assert got==want,(got,want)
    if 'threshold' in record:assert sum(v>record['threshold'] for v in vals)==record['over']
def table(root,name):
    with gzip.open(root/name,'rt',newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def verify(root,name):
    r=json.loads((root/(name+'.json')).read_text())
    tick=table(root,name+'-ticks.csv.gz');cpu=table(root,name+'-cpu.csv.gz') if (root/(name+'-cpu.csv.gz')).exists() else []
    stamps=table(root,name+'-qpc.csv.gz');memory=table(root,name+'-memory.csv.gz');stages=table(root,name+'-stages.csv.gz')
    trace=[];q=0;hz=r['qpc_frequency']
    for e in stamps:
        q+=int(e['delta_qpc']);trace.append((q,int(e['thread']),int(e['event']),int(e['argument'])))
    assert len(trace)==r['trace_records'] and len(memory)==r['memory_samples']
    starts={};lat={2:[],4:[],7:[],11:[]}
    for q,tid,tag,arg in trace:
        if tag==1:continue
        if tag in [2,4,7,9,11]:starts[tid,7 if tag==9 else tag]=q
        else:
            key={3:2,5:4,8:7,10:7,12:11}[tag]
            if (tid,key) in starts:lat[key].append((starts.pop((tid,key)),q,arg))
    assert r['sv_spawn_ms']==[round((stop-start)*(1000/hz),3) for start,stop,arg in lat[11]]
    a0=lat[11][0][0];b0=lat[11][1][0] if len(lat[11])>1 else trace[-1][0]+1
    spans=sorted((span for key in [2,4] for span in lat[key] if a0<=span[0]<=span[1]<b0),key=lambda span:span[1])
    for where,diag in r['intervals'].items():
        a,b=diag['logical_ms'];rows=[row for row in tick if row['map']=='training' and row['active']=='1' and a<=int(row['time'])<=b]
        check(diag['server_active_ms'],[float(v['total_us'])/1000 for v in rows])
        check(diag['server_with_idle_ms'],[float(v['total_us'])/1000+float(v['idle_us'])/1000 for v in rows])
        check(diag['publication_ms'],[float(v['publish_us'])/1000 for v in rows])
        assert sum(int(v['split']) for v in rows)==diag['split']
        for stage,z in diag['inclusive_stages'].items():
            chosen=[s for s in stages if s['map']=='training' and s['stage']==stage and a<=int(s['first'])<=int(s['last'])<=b]
            n=sum(int(s['ticks']) for s in chosen)
            assert n==z['ticks'] and round(sum(1000*int(s['sum_ticks'])/int(s['hz']) for s in chosen)/n,5)==z['mean']
            assert round(max(1000*int(s['max_tick_ticks'])/int(s['hz']) for s in chosen),5)==z['max']
        start=next(s[0] for s in spans if s[2]>=a);end=next(s[1] for s in spans if s[2]>=b)
        ms=1000/hz
        swaps=[q for q,tid,tag,arg in trace if tag==1 and start<=q<=end]
        check(diag['render_frametime_ms'],[(rb-ra)*ms for ra,rb in zip(swaps,swaps[1:])])
        check(diag['continuous_sv_entry_ms'],[(y-x)*ms for k in [2,4] for x,y,arg in lat[k] if start<=x<=y<=end])
        check(diag['main_thread_segment_ms'],[(y-x)*ms for x,y,arg in lat[7] if start<=x<=y<=end])
        mem=[m for m in memory if start/hz<=int(m['qpc_ns'])/1e9<=end/hz]
        for key,col in [('working_set','working_set'),('private','private_usage')]:check(diag['sampled_memory_mib'][key],[int(m[col])/1048576 for m in mem])
        if cpu:
            data=[m for m in cpu if start/hz<=int(m['qpc_ns'])/1e9<=end/hz]
            def delta(col):return int(data[-1][col])-int(data[0][col])
            total=delta('system_kernel_incl_idle')+delta('system_user');busy=total-delta('system_idle');game=delta('game_kernel')+delta('game_user')
            assert diag['sampled_cpu_percent_of_machine']=={k:round(100*v/total,2) for k,v in [('overall',busy),('game',game),('rest',busy-game)]}
    print(name, 'OK',len(tick),'tick rows,',len(trace),'QPC events,',len(memory),'memory samples')
if __name__=='__main__':
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
    for mode in ['control','candidate']:verify(root,mode)
