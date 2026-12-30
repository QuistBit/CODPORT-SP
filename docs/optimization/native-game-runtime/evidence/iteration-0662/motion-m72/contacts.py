"""Read one M67 text stream. No cross-run joins or game operations."""
from pathlib import Path
import hashlib
import json
import runpy
import sys

prior = Path(__file__).resolve().parent.parent/'motion-m70'/'geometry.py'
if hashlib.sha256(prior.read_text(encoding='utf8').encode()).hexdigest() != '7b552aeeaa598d3ce691b2ed3a04f60a8d0ef0bd85b16b6149b2574dee6f98f4':
    raise ValueError('M70 version')
m70 = runpy.run_path(str(prior))


def need(ok, what):
    if not ok:
        raise ValueError(what)


def fields(line):
    pairs = [part.split('=',1) for part in line.split() if '=' in part]
    out = dict(pairs)
    need(len(out) == len(pairs), 'duplicate key')
    return out


def prefix(lines, cut, rows, end):
    tags = ('[X42] start ', '[E0659] actor ', '[E0659] plan ', '[M59] ', '[M66] ', '[M65] ')
    matches = [[(i, fields(l)) for i,l in enumerate(lines) if l.startswith(tag)] for tag in tags]
    if not any(matches) and not any(l.startswith('[E0659] held ') for l in lines):
        return None
    need(all(len(m)==1 for m in matches), 'incomplete or repeated prefix')
    pos = [m[0][0] for m in matches]
    first = next(i for i,l in enumerate(lines) if l.startswith('[M67] '))
    need(pos == sorted(pos) and pos[-1] < first < cut, 'prefix order')
    held = [(i,fields(l)) for i,l in enumerate(lines) if l.startswith('[E0659] held ')]
    second = next(i for i,l in enumerate(lines) if i>cut and l.startswith('[M67] '))
    need(len(held)==1 and cut<held[0][0]<second, 'visit close')
    seal = held[0][1]
    start, actor, plan, visit, b, a = [m[0][1] for m in matches]
    for r in (start, actor, plan, visit, b, a, seal):
        need(r['grant']=='0' and r.get('h',r.get('now'))==end['h'], 'scope')
        if r not in (actor, plan):
            need(r['f']==end['f'], 'frame')
    need(seal['start']==seal['rc']==seal['after']=='1' and seal['miss']=='0', 'held')
    need(seal['slot']==start['slot']==actor['slot']==visit['slot']==b['slot']==a['slot'], 'observer')
    need(start['epoch']==a['epoch']==end['epoch'] and plan['slot']=='0' and
         int(plan['gen'])>0 and plan['serial']==end['player'] and a['player']=='1', 'player')
    need(0<int(b['ai1'])<=32 and int(actor['serial'])>0 and actor['serial']!=plan['serial'], 'actor')
    need(visit['sample']==visit['end']=='1' and a['issue']==b['issue']=='0', 'visit')
    need(a['retire']==a['during']=='0' and a['history']=='unknown', 'history')
    def select(k):
        return [r for r in rows if r['k']==k]
    reads, pm, back = select(3), select(5), select(6)
    need(len(reads)==int(b['reads']) and len(pm)==len(back)==int(a['pm'])==int(a['returned'])
         ==int(a['impact'])==int(b['moves'])==int(b['ends']), 'PM counts')
    need(len(select(8))==int(a['unique']) and len(select(9))+len(select(10))<=int(a['callback'])
         <=len(select(9))+len(select(10))+2*int(a['trigger']),
         'impact counts')
    if reads:
        r = reads[0]
        need(b['user']==f"{r['t']},{r['a']},{r['time']}", 'first read')
    if pm:
        r, s = pm[0], back[0]
        need(b['pm'].split(',')[:5]==[str(r['t']), *r['time'].split(','), str(r['a']),
             r['mask'].split(',')[0]] and b['returned']==s['time'].split(',')[1]+','+str(s['n']),
             'first movement')
        need([int(x,16) for x in r['mask'].split(',')[1:]]==
             [int(b[k],16) for k in ('actors','intersect')], 'actor masks')
    need(sum(r['n']==32 for r in back)==int(b['full']), 'capacity')
    actor_contacts = [r for r in select(8) if int(r['e'].split(',')[2])]
    need(len(actor_contacts)<=int(a['pairs'])<=len(actor_contacts)+int(a['trigger']), 'actor pairs')
    for r in actor_contacts:
        slot,gen,ai,serial,_ = r['e'].split(',')
        if slot==actor['slot']:
            need((ai,serial)==(b['ai1'],actor['serial']), 'observer pair')
    return dict(player_gen_at_plan=int(plan['gen']), life_at_plan=plan['life'],
                observer=[int(actor['slot']),int(b['ai1']),int(actor['serial'])],
                noCompletion=int(a['noCompletion']), actor_pairs_including_triggers=int(a['pairs']),
                history=a['history'])


def report(lines):
    lines = [l.strip() for l in lines]
    buckets = m70['partition'](lines)
    checked = m70['verify'](lines)
    left, right = checked['ends']
    out = dict(player=[int(left['epoch']),0,int(left['player'])],
               cuts=[buckets['first_cut'],buckets['next_cut']])
    groups = {k:dict(commands=[], moves=[], final_entries=None, impact_pairs=None, callback_sites=None)
              for k in ('earlier','first','late_first','next')}
    rows = []
    cmd = current = None
    after = False
    by_impact = {x['impact']:x for x in checked['delivered']}
    for index,line in enumerate(lines):
        if not line.startswith('[M67]'):
            continue
        r = fields(line)
        if 'end' in r:
            if not after:
                out['prefix'] = prefix(lines,index,rows,left)
                after = True
            continue
        for key in 'i k t f c m j s n a'.split():
            r[key] = int(r[key])
        rows.append(r)
        k, i = r['k'], r['i']
        same = (r['f'],r['t'])==buckets['first_cut']
        window = ('late_first' if same else 'next') if after else ('first' if same else 'earlier')
        g = groups[window]
        if k in (3,4):
            cmd = dict(i=i, kind=k, frame=r['f'], t=r['t'], c=r['c'], spawn=r['s'],
                       time=r['time'], sync=r['a'], window=window, moves=[])
            cmd['dispatch_context'] = (not r['a'] if k==3 else
                  bool(r['a']) and int(r['time'].split(',')[0])==r['t'])
            g['commands'].append(cmd)
        if k==5:
            need(cmd and cmd['c']==r['c'], 'unbound move')
            need(cmd['i']==i-1 and not cmd['moves'] and cmd['dispatch_context'],
                 'non-dispatching command')
            cmd['moves'].append(r['m'])
            current = dict(m=r['m'], start=i, frame=r['f'], t=r['t'], spawn=r['s'],
                           last_command_i=cmd['i'], c=r['c'], pm_time=r['time'],
                           same_context=(cmd['window'],cmd['frame'],cmd['spawn'])
                                        ==(window,r['f'],r['s']),
                           attempts=[], impacts=[], resets=[], traces=[], native=[])
            need(current['same_context'], 'command scope')
            g['moves'].append(current)
        if k in (1,2,3,4):
            continue
        need(r['s']==current['spawn'], 'spawn state')
        peer = list(map(int,r['e'].split(',')[:4]))
        if k in (8,9,10):
            need(0<peer[0]<2046, 'invalid peer')
        if k in (18,19,20,21,15,16,17):
            event = dict(i=i, k=k, j=r['j'], peer=peer)
            if k in (18,19,20):
                current['traces'].append(event)
            else:
                event.update(before=r['a'], after=r['n'])
                (current['native'] if k==21 else current['attempts']).append(event)
        if k==13:
            current['resets'].append(i)
        if k==6:
            current.update(return_i=i, final_n=r['n'], after_time=r['time'])
        if k in (8,9,10):
            need(r['n']==current['final_n'], 'impact count drift')
            if k==8:
                x = by_impact[i]
                src = rows[x['source']-1]
                need(src['m']==r['m'] and src['c']==r['c'], 'source')
                current['impacts'].append(dict(i=i, peer=peer, source_i=x['source'],
                    source_k=src['k'], source_j=src['j'], native_i=x['native'], callbacks=[]))
            else:
                calls = current['impacts'][-1]['callbacks']
                need(not calls or calls[-1]['k']<k, 'duplicate or reversed callback')
                calls.append(dict(i=i,k=k))
        if k==11:
            current['end_i']=i
    for g in groups.values():
        if g['moves']:
            pairs = [p for m in g['moves'] for p in m['impacts']]
            g.update(final_entries=sum(m['final_n'] for m in g['moves']),
                     impact_pairs=len(pairs), callback_sites=sum(len(p['callbacks']) for p in pairs))
    return dict(**out, **groups)


if __name__=='__main__':
    data=Path(sys.argv[1]).read_text(encoding='utf8', errors='replace').splitlines()
    print(json.dumps(report(data),indent=2))
