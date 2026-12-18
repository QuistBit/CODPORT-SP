"""Verify one complete M67 run and the two independent touch lists."""
import re
import sys
import json
from pathlib import Path


def require(ok,where):
    if not ok:raise ValueError(where)


def dimensions():
    lines=[x for x in Path(__file__).with_name('observe.inc').read_text().splitlines() if 'G_Printf("[M67]' in x]
    def width(x):
        fmt=x.split('"')[1].replace('\\n','\r\n')
        return len(re.sub(r'%llu|%08x|%x|%d|%u',lambda m:'9'*{'%llu':20,'%08x':8,'%x':8,'%d':11,'%u':10}[m[0]],fmt))
    row,end=map(width,lines)
    require(max(row,end)<512 and 128*row+2*end<65536,'size')
    return row,end,128*row+2*end


def check(lines):
    expected='i k t f s c m j time n a e mask tr pv'.split()
    fields={'time':[10]*2,'e':[10,10,10,10,16],'mask':[16]*3,'tr':[16]*3,'pv':[16]*6}
    summaries=[]
    phase=spawn=move=step=cmd=sub=delivered=seen=0
    touches=[];core=None;out=[];pending=[];append=0;last=(-1,-1);sources={}
    for line in lines:
        if not line.startswith('[M67]'):continue
        kv=[x.split('=',1) for x in line.split()[1:]]
        d=dict(kv)
        require(len(kv)==len(d) and len(line)<512 and len(summaries)<2,'duplicates or size')
        if 'end' in d:
            require(list(d)=='end f h epoch player rows issue grant'.split(),'summary')
            require(int(d['end'])==len(summaries) and int(d['rows'])==seen and d['issue']==d['grant']=='0','bad end')
            require(not (phase or spawn or sub or core is not None),'partial')
            require(int(d['epoch'])>0 and int(d['player'])>0,'lease')
            if summaries:
                q=summaries[0]
                require(d['epoch']==q['epoch'] and d['player']==q['player'] and int(d['f'])==int(q['f'])+1,'owner or frame')
            require((int(d['f']),int(d['h']))>=last,'summary time')
            last=(int(d['f']),int(d['h']))
            summaries.append(d)
            continue
        require(list(d)==expected,'schema')
        for k in expected:
            if k not in fields:d[k]=int(d[k]);continue
            v=d[k].split(',')
            require(len(v)==len(fields[k]),k)
            d[k]=[int(y,b) for y,b in zip(v,fields[k])]
        seen+=1
        require(d['i']==seen<=128,'order')
        k,a,n=d['k'],d['a'],d['n']
        e=tuple(d['e'][:4]);slot=e[0]
        require((d['f'],d['t'])>=last,'clock')
        last=(d['f'],d['t'])
        require(0<=n<=32 and d['mask'][2]&~d['mask'][1]==0,'count or mask')
        if k in (15,16,18,19,20,21):require(d['tr'][0]&1,'trace')
        if e[2]:require(1<=e[2]<=32 and e[1] and e[3],'actor identity')
        if k==1:require(not spawn and not phase,'spawn');spawn=1
        if k in (3,4):require(not phase,'command');cmd+=1;step=0
        if k==5:require(not phase and cmd,'start');phase=1;move+=1;step=0;touches=[]
        if k==12:require(phase==1 and not sub,'step');sub=1;step+=1
        require([spawn,cmd,move,step]==[d[x] for x in ('s','c','m','j')],'binding')
        if k==2:require(spawn and not phase,'return');spawn=0
        elif k in (1,3,4,5):pass
        elif k==6:require(phase==1 and not sub and step and n==len(touches),'pm');phase=2
        elif k==7:require(phase==2 and n==len(touches),'begin impacts');phase=3;delivered=0
        elif k in (8,9,10):
            require(phase==3 and a==(delivered if k==8 else delivered-1) and 0<=a<len(touches),'impact index')
            require(touches[a][0]==e,'impact identity')
            if k==8:
                delivered+=1
                out.append(dict(move=move,step=step,entity=e,source=touches[a][1],native=sources.get(touches[a][1]),impact=seen,callbacks=[]))
            else:out[-1]['callbacks'].append(k)
        elif k==11:
            require(phase==3 and delivered==len(touches) and delivered==n,'missing impacts')
            phase=0
        else:
            require(phase==1 and sub and 12<=k<=23,'source')
            if k==13:require(n==0,'reset');touches=[]
            if k==22:require(core is None and not pending,'nested native');core=[]
            if k==21:
                require(core is not None and a==len(core),'native index')
                if slot!=2046 and len(core)<32 and slot not in [q[0][0] for q in core]:core.append((e,seen))
                require(len(core)==n,'native count')
            if k==23:
                require(core is not None and a==len(core),'native return')
                pending=core;core=None
            if k in (15,16,17):
                if k==17:
                    require(bool(pending),'native export')
                    peer,origin=pending.pop(0)
                    require(peer==e,'native identity')
                    sources[seen]=origin
                require(a==len(touches),'old count')
                if slot!=2046 and a<32 and slot not in [q[0][0] for q in touches]:
                    touches.append((e,seen));append+=1
                require(n==len(touches),'new count')
            if k==14:require(not pending and core is None and n==len(touches),'step end');sub=0
    require(len(summaries)==2 and seen and any(x.startswith('[M67] i=1 k=1 ') for x in lines),'missing spawn or cut')
    return dict(rows=seen,commands=cmd,moves=move,appends=append,delivered=out,ends=summaries,limits=dimensions())


if __name__=='__main__':
    lines=Path(sys.argv[1]).read_text(encoding='utf8',errors='replace').splitlines()
    print(json.dumps(check(lines),indent=2))
