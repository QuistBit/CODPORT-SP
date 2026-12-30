"""Read only completed evidence. Verify one observed 178 cycle, never whole-session losslessness."""
import hashlib
import json
from pathlib import Path
import sys

prior = Path(__file__).resolve().parent.parent/'audio-a09'
sys.path.insert(0,str(prior))
from collect import prefix, receive, need

markers = {'game_loop':b'[A06 G]', 'cg_loop':b'[A06 CG]', 'dma_loop':b'[A07]',
           'cgame':b'CL_InitCGame:'}


def pin(data):
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())


def cycle(data, timeline, owner, trial):
    need(data.endswith(b'\n'), 'unfinished retained log')
    need(owner['pid']>0 and int(owner['creation_filetime'])>0, 'bad owner')
    need(timeline[0]==dict(pid=owner['pid'],creation=owner['creation_filetime'],trial=trial),
         'different process or trial')
    need('pending' in timeline[-1], 'unfinished timeline')
    seen = set()
    length = 0
    for row in timeline[1:-1]:
        event = row['event']
        need(event not in seen and length<=row['length']<=len(data),'timeline regression')
        length = row['length']
        need(pin(data[:length])['sha256']==row['sha256'],'prefix mismatch')
        if event in markers:
            need(data[:length].find(markers[event])==row['offset']>=0,'wrong first appearance')
        seen.add(event)
    need(set(markers)<=seen and not seen.intersection(timeline[-1]['pending']),'missing witness')
    need(data.count(markers['cgame'])==1 and data.index(markers['cgame'])<data.index(markers['cg_loop']),
         'unconfirmed client lifetime')
    groups = {k:[] for k in ('A06 G','A06 CG','A07')}
    for line_no,line in enumerate(data.splitlines(),1):
        m = prefix.search(line)
        if m:
            channel,kind = m[1].decode(),m[2].decode()
            group = groups[channel]
            need(int(m[3])==len(group)+1,'prefix or interior gap')
            group.append((kind,line_no))
    for channel,first,last in [('A06 G','COMMIT','REPORT'),('A06 CG','QUEUE','ACK'),
                               ('A07','PIN','DROP')]:
        group = groups[channel]
        need(group and group[0][0]==first and group[-1][0]==last,'missing endpoint '+channel)
    g,c,e = groups.values()
    need(e[-1][1]<c[-1][1]<g[-1][1],'unconfirmed closing order')
    result = receive(data,178,complete=True)
    need(result['status']=='CONSISTENT_OVERLAP',result.get('reason','unmatched cycle'))
    counts = {'A06 G':9,'A06 CG':6+result['refreshes'],'A07':4}
    need(all(result['channels'][k]['last']==n for k,n in counts.items()),'unexpected endpoint count')
    return dict(cycle='OBSERVED_CLOSED', full_session='UNVERIFIED', owner=178,
                sequence=result['sequence'], retirement=result['retirement'], cookie=result['cookie'],
                refreshes=result['refreshes'], observed=counts, console=pin(data),
                endpoints={k:[group[0][1],group[-1][1]] for k,group in groups.items()})


def review(console,retained,timeline,report,pair):
    need(pin(console)==retained['console.log'] and pin(report)==retained['report.json'],
         'changed retained inputs')
    r = json.loads(report)
    need(r['status']=='executed' and r['process']['owned_child_reaped'],'unclosed process')
    need(r['source_head']==pair['parent'] and r['experiment']==pair['experiment'] and
         r['diagnostic_scope']['candidate_sources']==pair['candidate'],'wrong experiment')
    inputs = {x['name']:{k:x[k] for k in ('bytes','sha256')} for x in r['runtime_inputs']}
    need(len(r['runtime_inputs'])==len(inputs)==4 and inputs==pair['artifacts'],'wrong quartet')
    return cycle(console,timeline,r['owner'],pair['trial'])


if __name__=='__main__':
    try:
        log, retained, startup, report, pair = map(Path,sys.argv[1:])
        answer = review(log.read_bytes(),json.loads(retained.read_bytes()),
                        list(map(json.loads,startup.read_bytes().splitlines())),
                        report.read_bytes(),json.loads(pair.read_bytes()))
    except (ValueError,TypeError,KeyError,IndexError,OSError) as exc:
        print(json.dumps(dict(cycle='UNVERIFIED',full_session='UNVERIFIED',reason=type(exc).__name__)))
        sys.exit(2)
    print(json.dumps(answer,sort_keys=True))
