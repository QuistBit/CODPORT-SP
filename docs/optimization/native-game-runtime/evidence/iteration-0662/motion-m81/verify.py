"""M81: one read-only preflight and optional single-run P1 report."""
import argparse, hashlib, json, runpy
from pathlib import Path

root=Path(__file__).resolve().parent.parent


def need(ok,key):
    if not ok:
        raise ValueError(key)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def pinned(name,digest):
    p=root/name
    need(sha(p.read_bytes().replace(b'\r\n',b'\n'))==digest, name)
    return p


stage=pinned('motion-m67/stage.py','68cd1d36abf86d4e4bb5ea0d8cfc41a8abae752fa7ab376516b774d16c719b8f')
pins=json.loads(pinned('motion-m67/receipt.json','66efb1ab3f35c1345f8950eadaadab6bb964d3cb59e342a65ae51760fadc5676').read_bytes())
touch=runpy.run_path(str(pinned('motion-m77/touch.py','3de85e68be5e81489fabf8c96eae10bf100c2c6c716e5019f32ff359c94c6644')))
v=touch['v']
fields=v['fields']
m=v['m']
geo=m['m70']
windows=('earlier','first','late_first','next')


def preflight(game,xwork,overlay=None):
    out=runpy.run_path(str(stage))['candidate'](game,xwork)
    for k,data in out.items():
        if overlay is not None:
            need((overlay/k).read_bytes()==data.encode('utf8'),'overlay '+k)
    return dict(counts={k:len(x) for k,x in pins.items()},staged_bytes_checked=overlay is not None,
                volumes=runpy.run_path(str(stage.with_name('check.py')))['dimensions']())


def inspect(lines):
    lines=[x.strip() for x in lines]
    answer=v['visit'](lines)
    if answer['status']!='correlated':
        return dict(complete=False,visit=answer)
    calls=touch['audit'](lines)
    points=geo['partition'](lines)
    chain=m['report'](lines)
    def row(prefix):
        return next(fields(l) for l in lines if l.startswith(prefix+' '))
    start,aim,plan,stamp=[row(k) for k in ('[X42] start','[M48]','[E0659] plan','[M66]')]
    slot,gen,ai,serial=answer['observer']
    need(slot==178 and serial>0 and int(start['session'])>0 and int(plan['life'])>0,'P1 owner')
    need(aim['ai']=='1' and int(aim['stamp'])>0,'AI or visit stamp')
    need(tuple(points['next_cut'])==(20,1200),'P1 next tick')
    earlier=True
    all_masks=eligible=reads=0
    evidence={k:[] for k in windows}
    capacity={k:[] for k in windows}
    for l in lines:
        if not l.startswith('[M67] '):
            continue
        r=fields(l)
        if 'end' in r:
            earlier=False
            continue
        k,i,t,frame=[int(r[z]) for z in ('k','i','t','f')]
        group=('first' if frame==19 else 'earlier') if earlier else ('late_first' if frame==19 else 'next')
        u,g,j,s,_=r['e'].split(',')
        u,g,j,s=map(int,(u,g,j,s))
        mask,actors,hit=[int(x,16) for x in r['mask'].split(',')]
        need(all(0<=x<=0xffffffff for x in (mask,actors,hit,g)) and 0<=s<2**64,'unsigned')
        if k in (1,2):
            need(earlier,'missing spawn before first cut')
        if k in (3,4) and earlier:
            reads+=int(bool(int(r['a']))==(k==4))
        if k==5 and earlier:
            all_masks|=actors
            eligible|=hit
        if k in (15,16,17,21) and int(r['n'])==32:
            capacity[group].append(i)
        if u in (-1,2046,2047):
            need(not(g or j or s),'sentinel identity')
        else:
            need(0<=u<2046 and (not j or (u and g and s)),'peer identity')
            if u==slot and k in (8,9,10,15,16,17,18,19,20,21):
                same=(g,j,s)==(gen,ai,serial)
                if j and earlier:
                    need(same,'early observer mismatch')
                if j and k!=21:
                    need(actors&(1<<(j-1)),'actor absent from pose')
                evidence[group].append(dict(i=i,k=k,t=t,peer=[u,g,j,s],
                    same_lease=same if g and j and s else None,
                    eligible=bool(hit&(1<<(j-1))) if j and k!=21 else None))
    h=lambda key:int(stamp[key],16)
    need(h('ever')==all_masks and h('eligible')==eligible,'M66 aggregate masks')
    need(h('intersect')&~h('linked')==0 and h('linked')&~h('actors')==0,'M66 linked')
    need(int(stamp['moves'])<=int(stamp['real'])<=reads,'M66 ClientThink_real')
    output={}
    for k in windows:
        moves=chain[k]['moves']
        output[k]=dict(commands=chain[k]['commands'],moves=moves,positions=points[k]['moves'],
            observed_pm=bool(moves),slot_events=evidence[k],full_lists=capacity[k],
            impact_pairs=chain[k]['impact_pairs'])
    return dict(complete=True,visit=answer,touch=calls,player=chain['player'],
                player_life_at_plan=int(plan['life']),windows=output)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('game',type=Path)
    p.add_argument('xwork',type=Path)
    p.add_argument('--overlay',type=Path)
    p.add_argument('--log',type=Path)
    a=p.parse_args()
    res={'preflight':preflight(a.game,a.xwork,a.overlay)}
    if a.log:
        raw=a.log.read_bytes()
        res.update(log_sha256=sha(raw),**inspect(raw.decode('utf8',errors='replace').splitlines()))
    print(json.dumps(res,indent=2))
    if a.log and not res['complete']:
        raise SystemExit(2)
