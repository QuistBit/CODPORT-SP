"""Offline, conservative matcher for a single uninterrupted resident loop interval."""
import argparse,hashlib,json,re,sys
from pathlib import Path
C='t id e a g s live inc f x y c'
schema={'A06 G':C,'A06 CG':C,
        'A07':'id e a g s inc alias res slot cookie old pin rev start last ok dma dev0 paint0 dev begin end clock count',
        'A01 STOP':'owner gen seq floor packet matched before after ok cookie overlap drop valid device clock start previous',
        'E0606 SAMPLE':'time owner gen state active audible',
        'E0607 STOP':'time owner gen ok active audible newer',
        'E0607 RETIRE':'time owner gen state active audible'}
def need(condition,reason):
    if not condition:raise ValueError(reason)
def receive(data,owner=178,complete=False):
    result={'sha256':hashlib.sha256(data).hexdigest(),'status':'UNVERIFIED','records':0}
    try:
        need(0<=owner<1024 and data.endswith(b'\n'),'invalid owner or truncated tail')
        groups={k:[] for k in schema}
        identity=None
        for line_no,line in enumerate(data.decode('latin1').split('\n'),1):
            line=line.rstrip('\r')
            need('[A08 LOSS]' not in line and '[A08 TRUNCATED]' not in line,'external capture loss')
            found=list(re.finditer(r'\[(?:A0[167]|E0606 SAMPLE|E0607 (?:STOP|RETIRE))',line))
            if not found:continue
            need(len(found)==1,'interleaved lines')
            tag,sep,body=line[found[0].start()+1:].partition('] ')
            need(sep and tag in schema,'invalid tag or cut line')
            fields=body.split()
            need('overflow=' not in body,'buffer overflow')
            event=fields.pop(0) if tag in ('A06 G','A06 CG','A07') and fields else tag
            names=schema[tag].split()
            need(len(fields)==len(names),'field count')
            r={}
            for k,field in zip(names,fields):
                key,sep,v=field.partition('=')
                need(key==k and re.fullmatch(r'-?[0-9]{1,20}',v) and -2**31<=int(v)<2**64,'bad numeric field')
                r[k]=int(v)
            if r.get('owner',r.get('id'))!=owner:
                need('owner' in r,'unexpected filtered owner')
                continue
            if 'id' in r:
                current=(r['e'],r['a'],r['g'])
                need(min(current)>0 and r['inc']>0 and identity in (None,current),'owner or epoch changed')
                identity=current
            groups[tag].append((event,r,line_no))
            result['records']+=1
        def exact(tag,events):
            a=groups[tag]
            need([e for e,r,i in a]==events,'incomplete or ambiguous '+tag)
            return [r for e,r,i in a]
        for tag in ('A06 CG','A06 G','A07'):
            need(len({r['inc'] for e,r,i in groups[tag]})==1,'missing or changed scene')
        g=groups['A06 G']
        need([e for e,r,i in g if e!='COMMIT']==['SEND','REPLY','REPORT','PRIOR','SEND','REPLY','REPORT'],'incomplete server cycle')
        commits=[r for e,r,i in g if e=='COMMIT']
        need([r['live'] for r in commits] ==[1,0],'server command ambiguity')
        start,rep,ap,prior,stop,srep,sap=[r for e,r,i in g if e!='COMMIT']
        s,z=start['s'],stop['s']
        need(0<s<z and start['live']==1 and stop['live']==0 and start['c']==0,'unexpected resend or sequence')
        need(g[0][0]=='COMMIT' and commits[0]['c']>0 and commits[0]['f']==start['f']>0 and stop['f']==start['f'],'commit mismatch')
        need(prior['s']==s and prior['live']==1 and prior['x']==start['x'] and prior['c']==1 and prior['y']==0,'previous delivery mismatch')
        need(stop['c']==2 and stop['y']==start['f'] and stop['x']>start['x']>0,'ambiguous retirement')
        need(commits[1]['c']==0 and commits[1]['x']==start['f'] and commits[1]['f']>start['f'] and
             commits[1]['y']==commits[0]['c'] and all(r['s']==0 for r in commits) and
             [e for e,r,i in g if e not in ('REPORT','REPLY')]==['COMMIT','SEND','COMMIT','PRIOR','SEND'],'stop commit')
        for cmd,a,b in [(start,rep,ap),(stop,srep,sap)]:
            need(all(r[k]==cmd[k] for r in [a,b] for k in ['s','live','x','f']) and
                 a['c']==b['c']==b['y']==1 and a['y']==cmd['s'],'missing or rejected report')
        cg=groups['A06 CG']
        need([e for e,r,i in cg if e!='REFRESH']==['QUEUE','UPDATE','ACK','QUEUE','STOP','ACK'],'pending loss or extra client event')
        q,u,ack,t,st,end=[r for e,r,i in cg if e!='REFRESH']
        need(all(r['s']==s and r['live']==1 for r in (q,u,ack,st)) and t['s']==end['s']==z and t['live']==end['live']==0,'sequence join')
        need(q['c']==t['c']==0 and q['x']<s and t['x']==s and u['x']==s and u['y']==0 and st['x']==z and st['y']==s,'pending identity')
        need(u['c']==ack['c']==end['c']==1 and st['c']==0 and q['f']<u['f']==ack['f']<=t['f']<st['f']==end['f'],'frame or client status')
        need(ack['x']==q['y']+1 and end['x']==t['y']+1,'client revision')
        for e,r,i in cg:
            if e=='REFRESH':
                need(r['s']==r['x']==r['y']==s and r['c']==r['live']==1 and u['f']<r['f']<st['f'],'refresh mismatch')
        pin,pub,mix,drop=exact('A07',['PIN','PUBLISH','MIX','DROP'])
        need(all(r['inc']==u['inc'] and r['s']==s and r['alias']==r['e'] for r in (pin,pub,mix,drop)),'engine scene or sequence')
        need(all(pin[k]==r[k] for k in ('cookie','slot','res','start') for r in (pub,mix,drop)),'lane changed')
        need(pin['old']==drop['old']==mix['pin']==drop['pin']==0 and pin['pin']==pub['pin']==pub['old']==mix['old']==pin['cookie']>0 and pin['res']>0,'lane state')
        need(pin['ok']==-1 and pub['ok']==mix['ok']==drop['ok']==1 and mix['rev']+1==drop['rev'],'drop unconfirmed')
        need(all(mix[k]==drop[k] for k in ('dma','dev0','paint0','dev','begin','end','last')) and
             mix['dma']==1 and 0<=mix['dev0']<=mix['dev']<=mix['begin']<=mix['clock']<mix['last']==mix['paint0'] and
             0<mix['count']<=mix['end']-mix['clock'],'rollback or unbounded mix')
        witnesses={}
        for tag in ('A01 STOP','E0606 SAMPLE','E0607 STOP','E0607 RETIRE'):
            r,=exact(tag,[tag])
            need(r['gen']==identity[2],'generation changed')
            witnesses[tag]=r
        a=witnesses['A01 STOP']
        need(a['seq']==s and a['cookie']==mix['cookie'] and a['device']==mix['dev'] and a['clock']==mix['clock'] and
             a['previous']==mix['last'] and a['start']==mix['start'] and a['overlap']>0 and
             all(a[k]==1 for k in ('floor','packet','matched','drop','valid')) and all(a[k]==0 for k in ('before','after','ok')),'A01 mismatch')
        live=witnesses['E0606 SAMPLE']
        direct=witnesses['E0607 STOP']
        retired=witnesses['E0607 RETIRE']
        need(live['time']==u['t'] and live['active']==live['audible']==live['state']==1 and
             direct['time']==retired['time']==st['t'] and direct['ok']==retired['active']==retired['audible']==0 and
             direct['newer']==direct['active']==direct['audible']==retired['state']==1,'observer mismatch')
        need(groups['A07'][1][2]<groups['E0606 SAMPLE'][0][2]<groups['A07'][2][2]<groups['A01 STOP'][0][2]<
             groups['E0607 STOP'][0][2]<groups['E0607 RETIRE'][0][2],'observer order')
        need(groups['E0606 SAMPLE'][0][2]<cg[0][2] and groups['E0607 RETIRE'][0][2]<cg[-3][2],
             'buffered witness order')
        need(complete,'capture boundaries unconfirmed')
        result.update(status='CONSISTENT_OVERLAP',owner=owner,sequence=s,retirement=z,cookie=mix['cookie'])
    except ValueError as exc:
        result['reason']=str(exc)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('capture',type=Path)
    p.add_argument('--owner',type=int,default=178)
    p.add_argument('--complete',action='store_true')
    args=p.parse_args()
    result=receive(args.capture.read_bytes(),args.owner,args.complete)
    print(json.dumps(result,sort_keys=True))
    sys.exit(0 if result['status']=='CONSISTENT_OVERLAP' else 2)
