"""Read-only E0649 evidence checker. The output contains aggregate facts only."""
import hashlib
import json
from pathlib import Path
import re
import sys

if not __debug__:
    raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
console_sha='265c8ce9588dd3e97fe60c4e077d712e9d23f9765308da17c9b11aa4bdfb931b'
N='n j total lost id e a g s inc'
C='n j total lost t id e a g s live inc f x y c'
schema={'A06 G':C,'A06 CG':C,
        'A07':N+' alias res slot cookie old pin rev start last ok dma dev0 paint0 dev begin end clock count',
        'A01 STOP':'owner gen seq floor packet matched before after ok cookie overlap drop valid device clock start previous',
        'E0606 SAMPLE':'time owner gen state active audible',
        'E0607 STOP':'time owner gen ok active audible newer',
        'E0607 RETIRE':'time owner gen state active audible'}
G,C,D='A06 G','A06 CG','A07'


def digest(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())


def parse(data):
    assert data.endswith(b'\n')
    rows=[]
    for i,line in enumerate(data.splitlines(),1):
        m=list(re.finditer(rb'\[(?:A0[1678]|E0606 SAMPLE|E0607 (?:STOP|RETIRE))',line))
        if not m:
            continue
        assert len(m)==1,'interleaved'
        name,sep,text=line[m[0].start()+1:].decode('ascii').partition('] ')
        assert sep and name in schema,'unknown record'
        parts=text.split()
        action=parts.pop(0) if name in (G,C,D) else name
        keys=schema[name].split()
        assert len(parts)==len(keys),'cut record'
        r={}
        for k,field in zip(keys,parts):
            label,_,value=field.partition('=')
            assert label==k and re.fullmatch(r'-?\d{1,20}',value)
            r[k]=int(value)
        if r.get('owner',178)==178:
            rows.append(dict(line=i,channel=name,tag=action,**r))
    return rows


def match(r,**values):
    assert all(r[k]==v for k,v in values.items()),'field disagreement at '+str(r['line'])


def batches(rows,name,sizes):
    seq=[r for r in rows if r['channel']==name]
    assert len(seq)==sum(sizes),'wrong count'
    pos=0
    for size in sizes:
        for j in range(1,size+1):
            match(seq[pos],n=pos+1,j=j,total=size,lost=0,id=178,e=2,a=1,g=1,inc=2 if name==G else 3)
            pos+=1
    return seq


def server(rows):
    g=batches(rows,G,[2,4,4,2,3,2])
    match(g[0],tag='COMMIT',s=0,t=8200,f=3,x=0,y=0,c=53,live=1)
    match(g[12],tag='COMMIT',s=0,t=18200,f=4,x=3,y=53,c=0,live=0)
    links={}
    for s,i,t,reply in [(5,1,8200,8400),(6,5,8450,8800),(7,9,8850,9100),(8,14,18200,18400)]:
        live=int(s!=8)
        if s!=5:
            match(g[i-1],tag='PRIOR',s=s-1,t=t,f=3,x=s-1,y=0,c=1,live=1)
        match(g[i],tag='SEND',t=t,s=s,f=3,x=s,y=0 if s==5 else 3,c=0 if live else 2,live=live)
        match(g[i+1],tag='REPLY',t=reply,s=s,f=3,x=s,y=s,c=1,live=live)
        match(g[i+2],tag='REPORT',t=reply,s=s,f=3,x=s,y=1,c=1,live=live)
        links[s]=(g[i]['line'],g[i+1]['line'])
    return links


def client(rows,links):
    c=batches(rows,C,[3,1,4,1,4]+[1]*104+[3])
    samples=[r for r in rows if r['tag']=='E0606 SAMPLE']
    assert len(samples)==3
    assert all(a['t']<=b['t'] for a,b in zip(c,c[1:]))
    for s,i,f,t in [(5,0,99,8191),(6,4,101,8593),(7,9,103,8995),(8,117,208,18178)]:
        live=int(s!=8)
        prev=s-1 if s!=5 else 0
        match(c[i],tag='QUEUE',s=s,t=t,live=live,f=f-1,x=prev,y=s+1,c=0)
        match(c[i+1],tag='UPDATE' if live else 'STOP',s=s if live else prev,
              t=t,live=1,f=f,x=s,y=prev,c=live)
        extra=int(s in (6,7))
        if extra:
            match(c[i+2],tag='COMPARE',t=t,s=prev,f=f,x=s,y=0,c=31,live=1)
        ack=c[i+2+extra]
        match(ack,tag='ACK',t=t,s=s,f=f,x=s+2,y=0,c=1,live=live)
        assert links[s][0]<c[i]['line']<ack['line']<links[s][1]
        if live:
            sample=samples[s-5]
            match(sample,time=t,gen=1,state=1,active=1,audible=1)
            assert links[s][0]<sample['line']<c[i]['line']
    for i,f,s in [(3,100,5),(8,102,6)]+[(13+x,104+x,7) for x in range(104)]:
        match(c[i],tag='REFRESH',s=s,f=f,x=s,y=s,c=1,live=1)
    return c,samples


def engine(rows,links,c,samples):
    dma=batches(rows,D,[2]*194)
    assert all(r['slot']==0 and r['alias']==2 and r['res']==123 for r in dma)
    def publish(i,s,cookie,old,start,last,rev):
        for j,tag in enumerate(('PIN','PUBLISH')):
            match(dma[i+j],tag=tag,s=s,cookie=cookie,old=cookie if j else old,pin=cookie,
                  start=start,last=last,rev=rev,ok=1 if j else -1,dma=0,dev0=0,paint0=0,
                  dev=0,begin=0,end=0,clock=0,count=0)
    for k in range(3):
        publish(2*k,5+k,1,int(k!=0),232448,232448+22050*k,29)
        assert links[5+k][0]<dma[2*k]['line']<dma[2*k+1]['line']<samples[k]['line']
    revisit=[]
    gaps=[]
    start=232448
    last_frame=103
    prior_end=276548
    prior_dev=0
    for cookie in range(1,97):
        i=6+(cookie-1)*4
        m,d=dma[i:i+2]
        match(m,tag='MIX',cookie=cookie,s=7,old=cookie,pin=0,rev=28+cookie,
              start=start,last=m['paint0'],dma=1,ok=1,count=4096,clock=m['begin'])
        match(d,tag='DROP',cookie=cookie,s=7,old=0,pin=0,rev=m['rev']+1,
              start=start,last=m['last'],ok=1,clock=0,count=0)
        assert all(m[k]==d[k] for k in 'dma dev0 paint0 dev begin end'.split())
        assert prior_dev<=m['dev0']<=m['dev'] and m['clock']==m['dev']+1102
        assert m['clock']<m['last'] and m['last']>=prior_end and m['clock']+m['count']<=m['end']
        gaps.append(m['last']-m['clock'])
        if m['clock']>=start:
            revisit.append(cookie)
        prior_end=m['end']
        prior_dev=m['dev']
        before=[r for r in c if r['line']<m['line']][-1]
        after=next(r for r in c if r['line']>d['line'])
        assert before['f']>=last_frame
        assert before['s']==7 and before['tag'] in ('ACK','REFRESH')
        if cookie==1:
            assert before['f']==103
        else:
            assert (m['dev0']-prior_device,m['paint0']-prior_limit) in {
                (0,0),(11025,11025),(22050,22050),(10363,11025)}
        prior_device=m['dev']
        prior_limit=m['end']
        assert not any(m['line']<r['line']<d['line'] for r in c)
        if cookie<96:
            start=m['end']
            publish(i+2,7,cookie+1,0,start,start,d['rev'])
            assert dma[i+3]['line']<after['line']
            match(after,tag='REFRESH',f=before['f']+1,s=7)
            last_frame=after['f']
        else:
            assert links[8][0]<m['line']
            match(after,tag='QUEUE',s=8,f=207)
    witnesses=[r for r in rows if r['channel'] in ('A01 STOP','E0607 STOP','E0607 RETIRE')]
    assert len(witnesses)==3,'missing terminal witness'
    a,st,end=witnesses
    match(a,tag='A01 STOP',gen=1,seq=7,floor=1,packet=1,matched=1,before=0,after=0,ok=0,
          cookie=96,overlap=1,drop=1,valid=1,device=m['dev'],clock=m['clock'],start=start,previous=m['last'])
    match(st,tag='E0607 STOP',time=18178,gen=1,ok=0,active=1,audible=1,newer=1)
    match(end,tag='E0607 RETIRE',time=18178,gen=1,state=1,active=0,audible=0)
    assert d['line']<a['line']<st['line']<end['line']<after['line']
    return dict(drops=len(gaps),revisit_cookies=revisit,before_start=len(gaps)-len(revisit),
                overlap_range=[min(gaps),max(gaps)],repins=len(gaps)-1)


def check(rows):
    assert all(a['line']<b['line'] for a,b in zip(rows,rows[1:]))
    links=server(rows)
    c,samples=client(rows,links)
    result=engine(rows,links,c,samples)
    result.update(counts={k:sum(r['channel']==k for r in rows) for k in (G,C,D)},
                  refreshes=sum(r['tag']=='REFRESH' for r in c),session_complete='UNVERIFIED')
    return result

def evidence(build):
    work=build/'native-game-runtime/iteration-0647'
    run=build/'native-campaign-runtime/e0649-placed-loop'
    pinned=json.loads((here/'pins.json').read_bytes())
    files={name:(work/name).read_bytes() for name in
           ('PAIR.json','GAME_A06.json','A10.json','plan.txt','startup.jsonl')}
    files['console.log']=(run/'profile/main/console.log').read_bytes()
    files['report.json']=(run/'report.json').read_bytes()
    assert {k:digest(v) for k,v in files.items()}==pinned
    data=files['console.log']
    assert pinned['console.log']['sha256']==console_sha
    pair,game,audio,r=[json.loads(files[k]) for k in ('PAIR.json','GAME_A06.json','A10.json','report.json')]
    assert pair['game']==game and pair['audio']==audio
    assert pair['abi']==game['abi']==[86,61] and pair['protocol']==game['protocol']==61
    assert game['audio_build']['added']=='/DCODPORT_A06=1'
    assert audio['bindings']==494 and not any(audio['return_codes'].values())
    quartet=dict(audio['unchanged'])
    quartet['qagamex86.dll']=game['artifacts']['qagamex86.dll']
    assert pair['artifacts']==quartet and len(quartet)==len(r['runtime_inputs'])==4
    assert {x['name'] for x in r['runtime_inputs']}==set(quartet)
    for row in r['runtime_inputs']:
        assert quartet[row['name']]=={k:row[k] for k in ('bytes','sha256')}
    dlls={'qagamex86.dll','cgamex86.dll','uix86.dll'}
    for name in dlls:
        assert digest((run/'runtime'/name).read_bytes())==quartet[name]
    assert r['status']=='executed' and r['experiment']==pair['experiment']=='E0649'
    assert r['source_head']==pair['parent'] and r['diagnostic_scope']['candidate_sources']==pair['candidate']
    assert r['termination_reason']=='owned supervisor request'
    assert r['process']['owned_child_reaped'] and r['process']['terminated'] and r['process']['exit_code']==1
    assert r['command'][-2:]==['+spmap','pathfinder'] and r['command'].count('+spmap')==1
    assert r['settings']['s_e0331Pcm']==r['settings']['ui_e0337ClickPregame']=='1'
    assert all(r[k] is True for k in ('original_assets_unchanged','original_runtime_unchanged',
                                       'runtime_unchanged','steam_inputs_unchanged','mesa_inputs_unchanged'))
    plan=list(map(json.loads,files['plan.txt'].decode('utf-8-sig').splitlines()))
    assert [s['status'] for s in plan]==['launched']+['running']*7+['executed']
    assert plan[-1]['report']['sha256']==pinned['report.json']['sha256'] and plan[-1]['process']==r['process']
    assert all(s['owner']==r['owner'] for s in plan[:-1])
    loaded=False
    for sample in plan[1:-1]:
        mods={x['module']:x['sha256'] for x in sample['loaded_modules']['modules']}
        for name in dlls.intersection(mods):
            assert mods[name]==quartet[name]['sha256']
        loaded |= dlls<=mods.keys()
    assert loaded
    timeline=list(map(json.loads,files['startup.jsonl'].splitlines()))
    assert timeline[0]==dict(pid=r['owner']['pid'],creation=r['owner']['creation_filetime'],trial=run.name)
    assert 'pending' in timeline[-1] and pair['trial']==run.name
    markers={'game_loop':b'[A06 G]','cg_loop':b'[A06 CG]','dma_loop':b'[A07]',
             'shutdown':b'----- Server Shutdown -----','cgame':b'CL_InitCGame:'}
    length=0
    for event in timeline[1:-1]:
        assert length<=event['length']<=len(data)
        length=event['length']
        assert digest(data[:length])['sha256']==event['sha256']
        if event['event'] in markers:
            token=markers.pop(event['event'])
            assert data[:length].find(token)==event['offset']>=0
    assert not markers and data.count(b'CL_InitCGame:')==data.count(b'----- Server Shutdown -----')==1
    assert data.rfind(b'[A06 G]')<data.index(b'----- Server Shutdown -----')
    return parse(data)


if __name__=='__main__':
    print(json.dumps(check(evidence(Path(sys.argv[1]))),sort_keys=True))
