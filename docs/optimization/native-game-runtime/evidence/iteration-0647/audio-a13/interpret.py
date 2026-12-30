"""Interpret an already retained A12 cycle. No access to running processes."""
from pathlib import Path
import json
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'audio-a12'))
from cycle import need, prefix, review


def interpret(console,retained,timeline,report,pair):
    closed = review(console,retained,timeline,report,pair)
    groups = {'A06 G':[], 'A06 CG':[], 'A07':[]}
    for line in console.splitlines():
        m = prefix.search(line)
        if m:
            fields = dict(item.split('=',1) for item in line[m.end():].decode('ascii').split())
            groups[m[1].decode()].append((m[2].decode(),{k:int(v) for k,v in fields.items()}))
    g,c,e = groups.values()
    pin,pub,mix,drop = [r for _,r in e]
    # A07_Take snapshots the pair before printing. Adjacent serial numbers
    # alone cannot show they were in the same captured batch.
    batches = [tuple(map(int,m.groups()[3:5])) for line in console.splitlines()
               if (m:=prefix.search(line)) and m[1]==b'A07']
    need(batches==[(1,2),(2,2),(1,2),(2,2)],'unexpected engine batch split')
    slot = pin['slot']
    need(0<=slot<32 or 45<=slot<77,'outside loaded pools')
    need(pin['rev']==pub['rev']<=mix['rev'],'lane revision discontinuity')
    need(pin['last']==pub['last']==pin['start']>=0,'fresh publication mismatch')
    need(all(r['clock']==r['count']==0 for r in (pin,pub,drop)),'non-mix payload')
    need(all(0<=r['t']<2**31 for rows in (g,c) for _,r in rows),'invalid local time')
    for rows in (g,c):
        times = [r['t'] for _,r in rows]
        need(times==sorted(times),'local clock rollback')
    replies = [r for tag,r in g if tag=='REPLY']
    reports = [r for tag,r in g if tag=='REPORT']
    need([r['t'] for r in replies]==[r['t'] for r in reports],'report timestamp')
    q,u,ack,t,st,end = [r for tag,r in c if tag!='REFRESH']
    need(u['t']==ack['t'] and st['t']==end['t'],'client ACK timestamp')
    need(ack['y']==end['y']==0,'client ACK payload')
    need(all(r['f']<=t['f'] for tag,r in c if tag=='REFRESH'),'stop queue frame')
    need(q['f']+1==u['f'] and t['f']+1==st['f'],'not immediate next loop frame')
    a01 = [line for line in console.splitlines() if b'[A01 STOP]' in line and
           re.search(rb'\bowner=178\b',line)]
    need(len(a01)==1 and re.search(rb'\boverlap=1\b',a01[0]),'unexpected overlap count')
    stop_line = console.splitlines().index(a01[0])+1
    need(closed['endpoints']['A07'][1]<stop_line,'drop not printed before A01 STOP')
    result = dict(closed)
    result.update(
        selected_lane={k:pin[k] for k in ('id','g','a','e','inc','alias','res','slot','cookie','s')},
        slot_pool='3D' if slot<32 else '2D',
        paint=dict(phase='BEFORE_START' if mix['clock']<mix['start'] else 'REVISIT',
                   start=mix['start'],clock=mix['clock'],previous=mix['last'],
                   count=mix['count'],device=mix['dev']),
        cg=dict(update_frame=u['f'],stop_queue_frame=t['f'],stop_frame=st['f'],
                stop_queue_ms=t['t'],stop_ms=st['t'],ack_ms=end['t']),
        game=dict(stop_reply_ms=replies[-1]['t'],stop_report_ms=reports[-1]['t']),
        observed='MIX_DROP_BEFORE_DIRECT_STOP_RECEIPT',
        full_voice_key='UNOBSERVED', audible_output='UNOBSERVED',
        other_lanes='UNOBSERVED', physical_stop_latency='UNOBSERVED')
    return result


if __name__=='__main__':
    try:
        log, retained, startup, report, pair = map(Path,sys.argv[1:])
        answer = interpret(log.read_bytes(),json.loads(retained.read_bytes()),
                           list(map(json.loads,startup.read_bytes().splitlines())),
                           report.read_bytes(),json.loads(pair.read_bytes()))
    except (ValueError,TypeError,KeyError,IndexError,OSError) as exc:
        print(json.dumps(dict(observed='UNVERIFIED',reason=type(exc).__name__)))
        sys.exit(2)
    print(json.dumps(answer,sort_keys=True))
