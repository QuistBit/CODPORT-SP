"""Fixed E0664 receipt. No command, no game state changes."""
import itertools
import json
import math
from pathlib import Path
import runpy
import sys

x = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'x76/verify.py'))
read, require, ordered, vec = (x[k] for k in ('read','require','ordered','vec'))


def source(game, overlay, receipt):
    x['sources'](game, overlay, receipt)
    files = json.loads(receipt.read_bytes())['overlay']
    for name, digest in files.items():
        read(overlay / name, digest)
    code = (overlay / 'gsc_host/g_cod1_entity_host.c').read_text('utf-8')
    ordered(code, 'M59Update M59Expire(', 'now-pre->since[i]', 'age>=300', 'age>=pre->wait',
            'if(pre->since[i]||u.post.cache)u.changed|=1u<<i;',
            'u.post.since[i]=0;u.post.cache=0;', 'b->binding=a->observationTargets[j].serial',
            'b->planes.cache=s->observation58', 'x->blocks=b->blocks|(u.expired?128u:0u)',
            'x->effects|=1;', 'x->effects|=2;', 'if(!b->binding)x->effects|=4;',
            'x->effects|=8;', 'x->effects|=16;', 'x->stable=1;',
            'if(rc==1&&x&&x->stable&&!x->blocks&&!x->chosen)', 'result=M61Take(',
            'else if(x->blocks||x->chosen)x->sourceRc=47;')
    return len(files)


def sample(text):
    rows = []
    for line in text.splitlines():
        if line.startswith(('[E0659] ', '[X42] start ', '[X42] finish ', '[M59] ', '[M67] end=')):
            tag, *items = line.split()
            if '=' not in items[0]:
                tag += items.pop(0)
            fields = dict(pair.split('=', 1) for pair in items)
            require(len(fields)==len(items) and fields['grant']=='0', tag)
            rows.append((tag, fields))
    require([tag for tag,_ in rows] == ['[X42]start','[E0659]actor','[E0659]plan',
            '[E0659]input','[E0659]result','[M59]','[M67]','[E0659]held','[X42]finish','[M67]'], 'order')
    start,a,p,i,r,m,u,h,finish,v = [d for _,d in rows]
    require(all(d['h']=='1150' for _,d in rows[:-1]) and
            all(d['slot']=='178' and d['f']=='19' for d in (start,m,h,finish)) and
            a['slot']=='178' and a['count']==finish['visits']==h['start']==h['rc']==h['after']=='1',
            'observer')
    require(p['slot']==p['cached']==p['enemy']==p['favorite']=='0' and
            u['epoch']==v['epoch']==start['epoch']=='1' and finish['inuse']=='1' and
            u['player']==v['player']==p['serial']=='2' and u['rows']==v['rows']=='22' and
            u['issue']==v['issue']==u['end']=='0' and u['f']=='19' and
            v['end']=='1' and v['h']=='1200' and v['f']=='20', 'boundary')
    require(m['sample']==m['end']==m['miss']=='1' and m['order']=='1234' and
            m['contactRc']=='47' and m['x52']==m['provider']==m['joined']==m['chosen']=='0' and
            r['issued']==r['visible']==r['queries']==r['observed']==r['chosen']=='0' and
            r['stamp']=='1150', 'consumer')
    require([int(m[k],16) for k in ('blocks','expired','changed','fx')]==[128,15,0,7], 'effects')
    eye, forward, end = [vec(r[k]) for k in ('eye','forward','end')]
    target = vec(i['target'])
    target[2] = x['f'](target[2]+vec(i['height'])[0])
    require(vec(i['lean'])==[0.] and target==end and forward[2]==0 and
            abs(math.hypot(*forward)-1)<1e-6, 'endpoint')
    result = x['gate'](eye,forward,end,vec(i['limit'])[0],vec(r['fog'])[0],vec(i['fov'])[0])
    require(result[0]=='angle' and result[2]<0,'gate')
    return result


def expire(now, since, friendly, wait, cache):
    post = list(since)
    expired = changed = 0
    for j,t in enumerate(since):
        age = ((now-t+2**31) % 2**32)-2**31
        if (friendly[j] and age>=300) or age>=wait:
            expired |= 1<<j
            if t or cache:
                changed |= 1<<j
            post[j] = cache = 0
    return expired, changed, tuple(post), cache


def controls(text):
    n = hits = 0
    for since in itertools.product((0,1,851,1151),repeat=4):
        for friendly in itertools.product((0,1),repeat=4):
            for wait,cache in itertools.product((0,1150,1151,5000), (0,1)):
                e,c,after,new = expire(1150,since,friendly,wait,cache)
                require(not(c & ~e) and (c==0)==((since,cache)==(after,new)), 'state delta')
                if (e,c)==(15,0):
                    require(not any(since) and not cache,'false identity')
                    hits += 1
                n += 1
    require(hits>0 and expire(1,(2**32-299,)*4,(1,)*4,5000,0)[:2]==(15,15), 'wrap')
    for old,new in (('fx=7 ','fx=6 '), ('changed=0 fx','changed=1 fx'), ('x52=0 ','x52=1 '),
                    ('[M67] end=1','[missing]'), ('[M67] end=0','[M67] end=1'),
                    ('cached=0 grant','cached=1 grant')):
        require(old in text, 'fixture')
        try:
            sample(text.replace(old,new))
        except ValueError:
            continue
        raise ValueError(old)
    return n,hits


if __name__ == '__main__':
    game, overlay, receipt, log = map(Path,sys.argv[1:])
    text = read(log,'07f867e5488041c1563bbcb8fdc224222e1a4294cb65861ec4e8a360e4ab40c6')
    print(source(game,overlay,receipt), sample(text), controls(text))
