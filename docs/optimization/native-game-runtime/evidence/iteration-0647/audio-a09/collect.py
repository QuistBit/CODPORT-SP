"""Verify numbered A09 records before using the strict A08 interval matcher."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,sys
from delta import prior,old
old('receive.py')
spec=importlib.util.spec_from_file_location('receive',prior/'receive.py')
a08=importlib.util.module_from_spec(spec)
spec.loader.exec_module(a08)
need=a08.need
prefix=re.compile(rb'\[(A06 CG|A06 G|A07)\] ([A-Z]+) n=([0-9]{1,20}) j=([0-9]{1,3}) total=([0-9]{1,3}) lost=([0-9]{1,10}) ')
def receive(data,owner=178,complete=False):
    result={'sha256':hashlib.sha256(data).hexdigest(),'status':'UNVERIFIED'}
    states={}
    cleaned=[]
    frame=None
    stop=None
    refreshes=0
    try:
        for line in data.splitlines(keepends=True):
            if b'[A06' in line or b'[A07' in line:
                m=prefix.search(line)
                need(m is not None,'missing sequence fields or overflow')
                channel,kind=m[1].decode(),m[2].decode()
                n,j,total,lost=map(int,m.groups()[2:])
                need(not lost and 0<n<2**64 and 1<=j<=total<=(16 if channel=='A07' else 128),'invalid batch or reported loss')
                last=states.get(channel)
                if last:
                    need(n==last['last']+1,'missing, duplicated or reordered observer record')
                if not last or last['index']==last['size']:
                    need(j==1,'missing batch prefix')
                else:
                    need(j==last['index']+1 and total==last['size'],'batch changed')
                states[channel]=dict(first=last['first'] if last else n,last=n,index=j,size=total)
                line=line[:m.start()]+b'['+m[1]+b'] '+m[2]+b' '+line[m.end():]
                if channel=='A06 CG' and kind in ('UPDATE','REFRESH','STOP'):
                    a=re.search(rb' f=([0-9]{1,20}) ',line)
                    need(a is not None and 0<int(a[1])<2**64,'missing frame')
                    f=int(a[1])
                    if kind=='UPDATE':
                        need(frame is None,'multiple updates')
                        frame=f
                    else:
                        need(frame is not None and stop is None and f==frame+1,'missing or reordered REFRESH')
                        frame=f
                        if kind=='STOP':stop=f
                        else:refreshes+=1
            cleaned.append(line)
        need(set(states)=={'A06 G','A06 CG','A07'} and stop is not None,'incomplete observer set')
        need(all(s['index']==s['size'] for s in states.values()),'missing batch suffix')
        core=a08.receive(b''.join(cleaned),owner,complete)
        result.update({k:v for k,v in core.items() if k!='sha256'})
        result.update(refreshes=refreshes,channels=states)
    except ValueError as exc:
        result['reason']=str(exc)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('capture',type=Path)
    p.add_argument('--owner',type=int,default=178)
    p.add_argument('--complete',action='store_true')
    a=p.parse_args()
    result=receive(a.capture.read_bytes(),a.owner,a.complete)
    print(json.dumps(result,sort_keys=True))
    sys.exit(0 if result['status']=='CONSISTENT_OVERLAP' else 2)
