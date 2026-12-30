from pathlib import Path
import json,re,hashlib,sys,subprocess
from statistics import median
w=Path('build/native-game-runtime/iteration-0528').resolve()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p):return json.loads(p.read_bytes())
def write(p,t):
    b=(json.dumps(t,indent=2,sort_keys=True)+'\n').encode()
    if __name__=='verify' or p.exists():assert b==p.read_bytes(),p
    else:p.write_bytes(b)
order=[527,528,528,527]
records=[]
for n,version in enumerate(order):
    key=f'series{version}'
    p=w/key
    stem=f'read{n}'
    target=p/(stem+'.txt')
    episode=[]
    if not target.exists() and __name__!='verify':
        assert not (p/(stem+'-clips.json')).exists()
        with target.open("xb")as f:
            cmd=[sys.executable,'-B','cost_vfs.py','plain',sys.argv[1],stem]
            code=subprocess.run(cmd,cwd=p,stdout=f,stderr=subprocess.STDOUT).returncode
        if code:
            print(target.read_bytes().decode(errors='replace')[-600:])
            raise RuntimeError((stem,version,code))
    raw=target.read_bytes()
    lines=raw.decode('ascii').splitlines()
    assert len(lines)==25 and lines[-1]=='PASS 8',lines[-2:]
    for k in range(8):
        text,status,cost=lines[3*k:3*k+3]
        assert text.startswith('R243 ACTOR_FLOAT_SESSION_BOUND ')
        group=[1,2,7,32][k%4]
        assert status==f'vm={k//4} case={k%4} name=group{group} rc=1 state=3 reason=',status
        assert cost.startswith('cost actors=')
        x={k:int(v)for k,v in re.findall(r'(\w+)=(\d+)',cost)}
        assert x['calls']==16000 and x['actors']==group and x['user']+x['kernel']>0
        assert x['hz']>0 and x['ticks']>0
        x.update(vm=k//4,thread_us=(x['user']+x['kernel'])/10/x['calls'],
            process_us=(x['process_user']+x['process_kernel'])/10/x['calls'],
            wall_us=1e6*x['ticks']/x['hz']/x['calls'])
        episode.append(x)
    clips=read(p/(stem+'-clips.json'))
    assert clips==dict(read(w.parent/'iteration-0527/plain-clips.json'),cases=8)
    records.append(dict(version=version,sequence=n,raw=pin(raw),binary=pin((p/'plain/test.exe').read_bytes()),clips=clips,cost=episode))
    if __name__=='__main__':print('episode',n,version,'thread CPU us per call',*[round(x['thread_us'],3) for x in episode],flush=True)
rows=[]
for k in range(8):
    a,d,e,b=[r['cost'][k] for r in records]
    assert all(t['vm']==a['vm'] and t['actors']==a['actors'] for t in (b,d,e))
    def summary(t,u):
        return {key:median([t[key],u[key]]) for key in ('thread_us','process_us','wall_us','user','kernel','process_user','process_kernel','peak')}
    before=summary(a,b);after=summary(d,e)
    row=dict(vm=a['vm'],actors=a['actors'],before=before,after=after,
        ratio=[d['thread_us']/a['thread_us'],e['thread_us']/b['thread_us']])
    rows.append(row)
data=dict(order=order,samples=records,summary=rows,warmup=128,calls=16000,raw_unit='100ns CPU, QPC wall, bytes peak working set at end',clock='GetThreadTimes/GetProcessTimes/QPC',
    scope='Controlled all-opposing cohorts. From first timed provider entry through final provider exit. Includes intervening script dispatch and checks. No asset I/O, no actual map, no renderer, no original CPU comparison.')
write(w/'COST.json',data)
