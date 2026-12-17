"""Read one GAME log. Never assign EVENT across another X01 packet."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
from collections import defaultdict

OWNER = 'slot epoch birth lease tree'.split()
CALL = 't frame slot epoch birth lease tree pass queued dt used resume count'.split()
ROW = 'index node source row reg token old from to cur next leaf payload'.split()
HEX = 'dt used old from to'.split()
EVENT = re.compile(r't=(-?\d+) slot=(\d+) payload=(.*?) status=(-?\d+) wakes=(-?\d+)')
ONE = '3f800000'


def parse(body):
    parts = body.split()
    if [v.partition('=')[0] for v in parts] != CALL + ROW:
        raise ValueError('fields')
    row = {}
    for part in parts:
        key, value = part.split('=', 1)
        if key in HEX:
            if not re.fullmatch('[a-fA-F0-9]{8}', value):
                raise ValueError(key)
            number, = struct.unpack('>f', bytes.fromhex(value))
            if not 0 <= number < float('inf') or (key not in ('dt','used') and number > 1):
                raise ValueError(key)
            row[key] = value.lower()
        else:
            signed = key in ('t','cur','next')
            bits = 64 if key in ('frame','epoch','birth','lease','tree','row','reg') else 32
            if not re.fullmatch(r'-?\d+' if signed else r'\d+', value) or len(value)>20:
                raise ValueError(key)
            n = int(value)
            if not (-2**31 <= n < 2**31 if signed else 0 <= n < 2**bits):
                raise ValueError(key)
            row[key] = n
    if row['resume'] > 1 or row['count'] > 256 or row['index'] >= max(row['count'],1):
        raise ValueError('packet')
    if not row['count'] and (row['leaf'] or row['payload']):
        raise ValueError('quiet')
    return row


def classify(calls, issues):
    if issues:
        return 'ambiguous'
    if any(c['count']>1 for c in calls):
        return 'multi_index'
    if len(calls)!=2:
        return 'other_pass_count'
    a,b=calls
    x,y=a['rows'][0],b['rows'][0]
    if not all(x[k] for k in ('node','source','row','reg','token')) or not all(a[k] for k in OWNER[1:]):
        return 'incomplete_identity'
    if any(x[k]!=y[k] for k in ('source','node','row','old')) or a['dt']!=b['dt']:
        return 'changed_row_or_clock'
    if not (a['count']==1 and x['leaf'] and x['payload'] and x['from']!=ONE and x['to']==ONE
            and a['events'][0]['payload']=='end'):
        return 'other_first'
    if not b['count']:
        return ('quiet_unregistered' if b['queued']==x['node'] and not y['reg'] and not y['token']
                else 'quiet_other')
    if (x['reg'],x['token'])!=(y['reg'],y['token']):
        return 'changed_registration'
    if y['from']==y['to']==ONE and not y['leaf'] and not y['payload'] and b['events'][0]['payload']=='end':
        return 'leaf_then_terminal'
    return 'other_second'


def analyze(lines, tag='E0641'):
    markers = re.compile(r'\[(X01|'+re.escape(tag)+r' (?:EVENT|QUEUE))\]')
    groups=defaultdict(list)
    pending=[]
    problems=[]
    queues=[]
    last=None
    sequence=0
    for line, raw in enumerate(lines,1):
        hits=list(markers.finditer(raw))
        if not hits:
            if '[X01' not in raw and '['+tag+' EVENT' not in raw:
                continue
        if len(hits)!=1:
            problems.append([line,'broken_or_multiple_markers'])
            pending.clear()
            last=None
            continue
        kind=hits[0][1]
        body=raw[hits[0].end():].strip()
        if kind.endswith('QUEUE'):
            if re.search(r'\bslot=53[67]\b',body):
                queues.append(dict(line=line,fields=dict(re.findall(r'(\w+)=(-?\d+)',body))))
            continue
        if kind.endswith('EVENT'):
            last=None
            m=EVENT.fullmatch(body)
            if not m or any(len(m[i])>11 for i in (1,2,4,5)):
                problems.append([line,'bad_event'])
                pending.clear()
                continue
            pending.append(dict(line=line,t=int(m[1]),slot=int(m[2]),payload=m[3],status=int(m[4]),wakes=int(m[5])))
            continue
        try:
            row=parse(body)
        except ValueError as exc:
            problems.append([line,'bad_x01',str(exc)])
            pending.clear()
            last=None
            continue
        key=tuple(row[k] for k in ['t','frame']+OWNER)
        header={k:row[k] for k in CALL}
        if not row['index'] or not last or last['header']!=header:
            sequence+=1
            if any(e['slot'] in (536,537) and e['slot']!=row['slot'] for e in pending):
                problems.append([line,'orphan_event',[e['line'] for e in pending]])
            last=dict(header=header,rows=[],events=pending,sequence=sequence)
            groups[key].append(last)
            pending=[]
        last['rows'].append(dict(line=line,**{k:row[k] for k in ROW}))
    if pending:
        problems.append([pending[0]['line'],'unpaired_tail',len(pending)])
    output=[]
    by_tick=defaultdict(list)
    for key,packets in groups.items():
        t,frame,slot,*_=key
        if slot not in (536,537):
            continue
        issues=[]
        calls=[]
        for i,p in enumerate(packets):
            h,rows,events=p['header'],p['rows'],p['events']
            if i and p['sequence']!=packets[i-1]['sequence']+1:
                issues.append('interleaved_packets')
            if h['pass']!=i or h['resume']!=int(i+1<len(packets)):
                issues.append('pass_or_resume_gap')
            if [x['index'] for x in rows]!=list(range(max(1,h['count']))):
                issues.append('index_gap')
            if len(events)!=h['count'] or any((e['t'],e['slot'],e['status'])!=(t,slot,1) or e['wakes']<0 for e in events):
                issues.append('event_gap_or_mismatch')
            if calls and (events or rows)[0]['line']<=calls[-1]['rows'][-1]['line']:
                issues.append('order')
            calls.append(dict(**h,sequence=p['sequence'],rows=rows,events=events))
        record=dict(t=t,frame=frame,owner=dict(zip(OWNER,key[2:])),calls=calls,issues=issues)
        by_tick[t,slot].append(record)
        output.append(record)
    for records in by_tick.values():
        for record in records:
            if len(records)>1:
                record['issues'].append('multiple_owners_or_frames')
            if problems:
                record['issues'].append('stream_gap')
            record['classification']=classify(record['calls'],record['issues'])
    pairs=[g['calls'][0]['rows'][0]['line'] for g in output
           if g['owner']['slot']==536 and g['classification']=='leaf_then_terminal']
    return dict(tag=tag,problems=problems,groups=output,queue_context=queues,
                paired_536_first_lines=pairs,observed=bool(pairs))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log',type=Path)
    parser.add_argument('--tag',default='E0641')
    args=parser.parse_args()
    digest=hashlib.sha256()
    def stream():
        with args.log.open('rb') as f:
            for raw in f:
                digest.update(raw)
                yield raw.decode('utf-8','replace')
    report=analyze(stream(),args.tag)
    report['sha256']=digest.hexdigest()
    print(json.dumps(report,indent=2))
    raise SystemExit(2 if report['problems'] or any(g['issues'] for g in report['groups']) else
                     0 if report['observed'] else 1)
