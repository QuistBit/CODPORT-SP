"""Read a local Training interval. Never emit raw console lines."""
from pathlib import Path
import argparse,sys,re,hashlib,json
from collections import Counter
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'audio-a31'))
import counts
q=counts.q
r=q.r
a=q.a
names={141:'Davis',220:'Lawrence',221:'Mantarro',222:'Murphy',223:'Elder',224:'Ambrose',225:'Cline'}
keys=(15,16,17,21,24)
tags=[b'[A27]',b'[A28S]',b'[A28C]',b'[A29]',b'[A30G]',b'[A30C]']
def owner_lines():
    return {k:dict(gen=None,placed=[],route={},ladder=[],dive=[],faults=[]) for k in names}
def route(lines):
    owners=owner_lines()
    click=[];held=None;requests=[];samples=[];fail=[];latest=0;bad=[]
    starts=[];pending={};maxseq=0;seqholes=[];first=None;end=None
    for i,b in lines:
        if first is None:first=i
        end=i
        s=b.decode('ascii','replace').strip()
        if s.startswith('Server: '):starts.append((i,s=='Server: training'))
        if s.startswith('[E0337 UI] stock pregame click start=1 pause=0 catcher=0'):click.append(i)
        if s.startswith(('ERROR:', '[GSC R77] frame failed:', '[native frame]','[R227] sound completion failed:', '[E0330 ROUTE] refused')):fail.append(i)
        m=re.match(r'^\[(Training|\w+ (?:route|dive))\] (.*?)owner=(\d+)/(\d+) ',s)
        if m and int(m[3]) in names:
            slot,gen=int(m[3]),int(m[4])
            v=owners[slot];name=names[slot];mark=m[1];desc=m[2].strip()
            if mark=='Training' and not (desc.endswith(' placed') or desc.endswith(' at ladder_down Begin')):continue
            if (mark=='Training' and not desc.startswith(name+' ')) or (mark!='Training' and not mark.startswith(name+' ')):
                v['faults'].append([i,'identity']);continue
            if not v['gen']:v['gen']=gen
            if not gen or gen!=v['gen']:v['faults'].append([i,'generation']);continue
            if mark=='Training':
                v['placed' if desc.endswith(' placed') else 'ladder'].append(i)
            elif mark.endswith('dive'):
                if desc in ('start','gravity on','landed'):v['dive'].append([i,desc])
            else:
                hit=re.search(r'tick=(\d+) moving=0 blocked=0 arrived=1 notified=(\d+) ',s)
                if hit:
                    tick,k=map(int,hit.groups())
                    if k in v['route']:v['faults'].append([i,'repeat_arrival'])
                    else:v['route'][k]=[i,tick]
                    latest=max(latest,tick)
        if s.startswith('[E0330 ROUTE] ') or s.startswith('[E0334 STANCE] request'):
            sm=re.search(r'\bseq=(\d+) time=(\d+)',s)
            if sm:
                seq,ts=map(int,sm.groups());latest=max(latest,ts)
                if ' release ' not in s:
                    if seq!=maxseq+1:seqholes.append([i,maxseq,seq])
                    maxseq=seq
                if ' press ' in s:
                    if held is not None:bad.append(i)
                    held=seq
                elif ' release ' in s:
                    if held!=seq:bad.append(i)
                    held=None
                elif ' request ' in s:
                    button=re.search(r'button=([CNT])\b',s)
                    if button:requests.append(dict(seq=seq,time=ts,button=button[1],line=i,after=[]))
                elif ' sample ' in s:
                    st=re.search(r'snap=(\d+) cmd=(\d+)',s)
                    if st:
                        snap,cmd=map(int,st.groups())
                        if seq not in pending or pending[seq][0]!=snap:bad.append(i);continue
                        _,mode=pending.pop(seq)
                        item=dict(seq=seq,snap=snap,time=ts,cmd=cmd,mode=mode,line=i,held=held)
                        samples.append(item)
                        if requests:
                            v=requests[-1]
                            desired={'C':'crouch','N':'prone','T':'stand'}[v['button']]
                            if not v.get('observed') and snap>=v['time']:
                                if len(v['after'])<3:v['after'].append(item)
                                if mode==desired:v['observed']=item
        m=re.match(r'^\[E0334 STANCE\] sample seq=(\d+) snap=(\d+) mode=(\w+)',s)
        if m:
            if int(m[1]) in pending:bad.append(i)
            pending[int(m[1])]=(int(m[2]),m[3])
    final=[]
    for slot,x in owners.items():
        events=x['route']
        if not all(k in events for k in keys) or len(x['placed'])!=1 or len(x['ladder'])!=1:continue
        ticks=[events[k][1] for k in keys];points=[events[k][0] for k in keys]
        if (ticks!=sorted(set(ticks)) or points!=sorted(points) or x['placed'][0]>=points[0]
            or not points[-2]<x['ladder'][0]<points[-1]):x['faults'].append([points[-1],'order'])
        if [d[1] for d in x['dive']]!=['start','gravity on','landed']*3:x['faults'].append([points[0],'dive'])
        if not x['faults']:final.append(events[24])
    last=max((x[1] for x in final),default=None) if len(final)==7 else None
    tail=[]
    if last:
        for s in samples:
            if s['line']>max(x[0] for x in final) and s['held'] is None and s['snap']>=last+500 and (not tail or s['snap']>tail[-1]['snap']):
                tail.append(s)
                if len(tail)==2:break
    map_ok=len(starts)==1 and starts[0][1]
    clean=map_ok and not fail and last is not None
    return dict(first=first,last=end,training=map_ok,owners=owners,last24=last,tail=tail,
        course_complete=clean,sampled_tail=clean and len(tail)==2 and not bad and not seqholes and held is None and not pending,
        click=click,player_requests=requests,match_failures=bad,unmatched_samples=len(pending),
        held=held,sequence_gaps=seqholes,samples=len(samples),last_observed_time=latest,errors=fail)
def timer(b):
    out=[]
    for v in b['windows']:
        x=v['raw']
        out.append(dict(first=x[0],last=x[1],requests=x[2],returned=x[3],done=x[4],frames=x[11],
            wall_ms=v['wall_ms'],cpu_ms=v['cpu_ms'],user_ms=v['user_ms'],kernel_ms=v['kernel_ms'],
            quantized_zero=v['cpu_quantized_zero'],probe_wall_ms=v['empty_ms'],probe_cpu_ms=v['empty_cpu_ms'],
            measured_A28_ms=v['observer28_wall_ms'],owners=sorted(v['owners'])))
    return dict(hz=b['hz'],outside=b['outside'],windows=out,wall_ms=sum(t['wall_ms'] for t in out),
        cpu_ms=sum(t['cpu_ms'] for t in out),cpu_zero_windows=sum(t['quantized_zero'] for t in out))
def parse(stream,first=1,last=None,required=a.slots,course_only=False):
    assert first>=1 and (last is None or last>=first)
    tagged=[];positions={};shape={};invalid=[];sha=hashlib.sha256()
    def feed():
        for i,b in enumerate(stream,1):
            if i<first:continue
            if last is not None and i>last:break
            sha.update(b)
            if b'[A' in b:
                labels=[k for k in tags if k in b]
                if labels:
                    assert len(b)<4096 and len(tagged)<6700
                    if len(labels)!=1 or b.count(labels[0])!=1 or not b.endswith(b'\n'):invalid.append(i)
                    k=labels[0];t=k[1:-1].decode();tokens=b.split(k,1)[1].split()
                    typ=tokens[0].decode('ascii','replace') if tokens else '?'
                    if typ not in ('B','R','E'):invalid.append(i)
                    else:
                        shape.setdefault(t,Counter())[typ]+=1
                        if typ!='R':positions.setdefault(t+typ,[]).append(i)
                    tagged.append(b)
            yield i,b
    course=route(feed())
    assert course['first']==first and (last is None or last==course['last'])
    report=dict(interval_sha256=sha.hexdigest(),course=course,blocks=shape,positions=positions,
                ambiguous=invalid,accepted=False,failures=[])
    if course_only:return report
    def inspect(name,fn,*args):
        try:return fn(*args)
        except (AssertionError,KeyError,IndexError,ValueError,TypeError,StopIteration,OverflowError):
            report['failures'].append(name);return None
    for side in 'GC':
        b=inspect('A30'+side,q.bins,tagged,side)
        if b:report['timing_'+side]=timer(b)
    for side in 'SC':
        b=inspect('A28'+side,r.projection.block,tagged,('[A28'+side+']').encode())
        if b:report['projection_'+side]=dict(epoch=b[0],rows=len(b[1]))
    def server():
        ((epoch,raw),)=list(a.frames(tagged))
        report['core']=a.analyse(raw,required)
        return r.analyse(tagged,required)
    sv=inspect('server',server)
    if sv:
        report['provisional_server']={k:sv[k] for k in ('events','summary','wakes','not_selected')}
    for k in (t[1:-1].decode() for t in tags):
        if any(shape.get(k,{}).get(t)!=1 for t in 'BE'):report['failures'].append(k+'_boundary')
    if invalid:report['failures'].append('framing')
    if not report['failures']:
        seq=[positions[k][0] for k in ('A27B','A30GB','A30GE','A29B','A29E','A28SB','A28SE','A27E','A30CB','A30CE','A28CB','A28CE')]
        if seq!=sorted(set(seq)):report['failures'].append('quit_order')
    if report['failures']:return report
    chain=inspect('A27_to_A30',q.receipt,tagged,required)
    inserts=inspect('A31',counts.consume,tagged,required)
    if report['failures']:return report
    report.pop('provisional_server',None)
    report['measurements']=chain
    report['insertions']=inserts
    report['audit']={}
    for s in sorted(required):
        actor=course['owners'][s]
        if actor['gen']!=chain['game']['owners'][s]:report['failures'].append('route_generation_'+str(s))
        events=[e for e in chain['events'] if e['slot']==s]
        def describe(e):
            return dict(seq=e['seq'],tick=e['tick'],method=e['method'],leaf=e['leaf'],core=e['core'],
                verdict=e['verdict'],projection=e.get('projection'),delay=e.get('publish_delay'),
                selected_by_note=e['wake'] is not None,submitted_groups=len(e.get('endpoint_views',[])))
        report['audit'][s]=dict(down=[describe(e) for e in events if e['method']!=9 and e['leaf'] in (229,230,231,273)],
            up=[describe(e) for e in events if e['method']!=9 and e['leaf'] in (275,276)],
            neighbor=[describe(e) for e in events if e['leaf']==274],
            update=[describe(e) for e in events if e['method']==9],
            missing=[m for m in chain['unobserved'] if m['slot']==s])
    if not course['course_complete']:report['failures'].append('course')
    else:
        for side in ('game','cgame'):
            if chain[side]['windows'][-1]['raw'][1]<course['last24']:
                report['failures'].append('short_tail_'+side)
    report['accepted']=not report['failures']
    return report
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('log',type=Path)
    parser.add_argument('--first',type=int,default=1)
    parser.add_argument('--last',type=int)
    parser.add_argument('--course-only',action='store_true')
    args=parser.parse_args()
    with args.log.open('rb') as f:report=parse(f,args.first,args.last,course_only=args.course_only)
    print(json.dumps(report,ensure_ascii=True))
    return 0 if (report['course']['course_complete'] if args.course_only else report['accepted']) else 2
if __name__=='__main__':sys.exit(main())
