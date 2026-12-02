"""Replay the published QPC, engine ticks, memory, CPU and stage distributions."""
import argparse,csv,gzip,json,math,statistics
from pathlib import Path
from slice_intervals import HEADER,RECORD,parse,measure,dist

def tables(path):
    with gzip.open(path,'rt',encoding='utf-8',newline='') as f: return list(csv.DictReader(f))

def load_trace(path,hz):
    rows=tables(path);raw=bytearray(HEADER.pack(2,len(rows),524288,20,hz));q=0
    for r in rows:
        q+=int(r['delta_qpc'])
        raw.extend(RECORD.pack(q,int(r['thread']),int(r['event']),int(r['argument'])))
    return parse(raw)

def match(got,expected):
    if isinstance(got,dict):
        assert set(got)==set(expected),(set(got)-set(expected),set(expected)-set(got))
        for k,v in got.items():match(v,expected[k])
    elif isinstance(got,list):
        assert len(got)==len(expected)
        for a,b in zip(got,expected):match(a,b)
    elif isinstance(got,(float,int)) and not isinstance(got,bool):
        assert math.isclose(got,expected,abs_tol=.0000051,rel_tol=1e-9),(got,expected)
    else:assert got==expected,(got,expected)

def compact(expected,series):
    d=dist(series)
    for k in ('n','mean','p95','p99','max'):match(expected[k],d[k])
    if 'over' in expected:assert expected['over']==sum(x>expected['threshold'] for x in series)

def verify(folder,label):
    data=json.loads((folder/(label+'.json')).read_bytes());hz=data['qpc_frequency']
    decoded=load_trace(folder/(label+'-qpc.csv.gz'),hz)
    tableset={k:tables(folder/(label+'-'+k+'.csv.gz')) for k in ('ticks','memory','stages','cpu')}
    for key,interval in data['intervals'].items():
        a,z=interval['logical_ms']
        expected=json.loads(json.dumps(measure(decoded,0,a,z)))
        match(interval['qpc_v2'],expected)
        rows=[s for s in tableset['ticks'] if s['map']=='training' and s['active']=='1' and a<=int(s['time'])<=z]
        times=[int(v['time']) for v in rows]
        assert times==list(range(a,z+1,50))
        if 'engine_tick_profile' in interval:
            assert interval['engine_tick_profile']['partial_calls']==sum(int(v['partial_calls']) for v in rows)
            compact(interval['engine_tick_profile']['longest_segment_ms'],[float(v['max_segment_us'])*.001 for v in rows])
        for field,raw in [('server_active_ms','total_us'),('publication_ms','publish_us')]:
            compact(interval[field],[float(v[raw])*.001 for v in rows])
        compact(interval['server_with_idle_ms'],[(float(v['total_us'])+float(v['idle_us']))*.001 for v in rows])
        for stage,stats in interval['inclusive_stages'].items():
            selected=[v for v in tableset['stages'] if v['map']=='training' and v['stage']==stage and a<=int(v['first'])<=int(v['last'])<=z]
            n=sum(int(v['ticks']) for v in selected);assert n==stats['ticks']
            match(stats['mean'],sum(int(v['sum_ticks'])*1000/int(v['hz']) for v in selected)/n)
            match(stats['max'],max(int(v['max_tick_ticks'])*1000/int(v['hz']) for v in selected))
        lo,hi=expected['qpc']
        def window(name):
            return [r for r in tableset[name] if lo/hz<=int(r['qpc_ns'])/1e9<=hi/hz]
        for k,col in [('working_set','working_set'),('private','private_usage')]:
            compact(interval['sampled_memory_mib'][k],[int(v[col])/1048576 for v in window('memory')])
        cpu=window('cpu')
        delta=lambda k:int(cpu[-1][k])-int(cpu[0][k])
        total=delta('system_kernel_incl_idle')+delta('system_user');busy=total-delta('system_idle')
        game=delta('game_kernel')+delta('game_user')
        assert interval['sampled_cpu_percent_of_machine']=={k:round(100*v/total,2) for k,v in [('overall',busy),('game',game),('rest',busy-game)]}
        print(label,key,len(rows),'active ticks and',expected['full_trace_records'],'QPC records verified')
    return data

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('archive',type=Path)
    parser.add_argument('--single',choices=('control','candidate','predecessor'))
    args=parser.parse_args()
    if args.single:
        verify(args.archive,args.single)
        raise SystemExit(0)
    a=verify(args.archive,'control');b=verify(args.archive,'candidate')
    assert a['modules']==b['modules']
    assert a['settings_stage6']['sv_framerate_smoothing']==0 and b['settings_stage6']['sv_framerate_smoothing']==1
    if (args.archive/'predecessor.json').is_file():verify(args.archive,'predecessor')
    if (args.archive/'presentation.json').is_file():
        from slice_presentation import report
        actual=json.loads(json.dumps(report(args.archive,'candidate')))
        assert actual==json.loads((args.archive/'presentation.json').read_bytes())
        print('Host frames, draw opportunities and asynchronous swap returns verified')
