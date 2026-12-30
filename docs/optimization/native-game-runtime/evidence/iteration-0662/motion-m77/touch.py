"""M77. Audit an existing M65/M67 stream. No new GAME hooks."""
from pathlib import Path
import hashlib, json, runpy, sys

base = Path(__file__).resolve().parent.parent/'motion-m76'
path = base/'visit.py'
if hashlib.sha256(path.read_text(encoding='utf8').encode()).hexdigest() != '3bf2a8b8d1f1c11b18abd91635a1c8f1532f7ee974951b5997fe02398f4796bc':
    raise ValueError('M76 version')
v = runpy.run_path(str(path))
need, fields = v['need'], v['fields']


def audit(data):
    lines = [l.strip() for l in data]
    result = v['visit'](lines)
    out = dict(status=result['status'], first_actor_pair=None, windows=None, effect=None)
    if result['status'] != 'correlated':
        return out
    a = next(fields(l) for l in lines if l.startswith('[M65] '))
    get = lambda k: int(a[k])
    births = get('actor') + get('player')
    # M65Start + M65Publish per birth, then M65Player sites 1..10.
    total = 4*get('pm') + get('unique') + get('trigger') + get('callback')
    need(2 <= births <= 33 and get('order') == 2*births + total, 'M65 clock')
    need(0 <= get('noCompletion') <= total, 'M65 completion')
    early = lines[:next(i for i,l in enumerate(lines) if l.startswith('[M67] end=0 '))]
    rows = [fields(l) for l in early if l.startswith('[M67] i=')]
    impacts = [r for r in rows if r['k']=='8' and int(r['e'].split(',')[2])]
    extra = get('pairs') - len(impacts)
    trigger_calls = get('callback') - sum(r['k'] in ('9','10') for r in rows)
    first = list(map(int,a['first'].split(',')))
    at,kind,slot,gen,serial,flags = first
    if not get('pairs'):
        need(not any(first), 'unexpected M65 first pair')
    else:
        need(0<at<=get('order') and 0<slot<2046 and gen>0 and serial>0 and
             0<=flags<=15 and kind in (5,6), 'first identity')
        if slot==result['observer'][0]:
            need((gen,serial)==(result['observer'][1],result['observer'][3]), 'observer lease')
        # Until the first completion all player sites increment noCompletion.
        lo,hi = max(1,at-2*births), min(total,at-4)
        need(lo<=hi and (hi>get('noCompletion') if flags&8 else lo<=get('noCompletion')),
             'life scope')
        if kind==6:
            # G_TouchTriggers tests both pointers, calls hit first.
            need(extra>=1 and flags&3 and trigger_calls>=int(bool(flags&2)), 'trigger scope')
        else:
            need(impacts, 'absent impact')
            pair = impacts[0]
            key = list(map(int,pair['e'].split(',')[:4]))
            need([key[0],key[1],key[3]]==[slot,gen,serial], 'first impact identity')
            i = int(pair['i'])
            bot = (flags&5)==5
            events = sum(5<=int(r['k'])<=11 for r in rows[:i])
            need(max(lo,events)<=min(hi,events+get('trigger')+trigger_calls),
                 'first impact order')
            need((rows[i]['k']=='9')==bot, 'bot dispatch')
            # Only without a prior bot callback is the peer flag still decisive.
            if not bot:
                need((rows[i]['k']=='10')==bool(flags&2), 'peer dispatch')
        out['first_actor_pair']=dict(site=kind,slot=slot,gen=gen,serial=serial,flags=flags,
                                     life=bool(flags&8), order=at)
    windows = {}
    for name,w in result['contacts'].items():
        if w['slot_pairs'] is None:
            windows[name]=None
            continue
        windows[name]=[dict(pair=p['i'], same_lease=p['same_identity'],
                            returned=[c['k'] for c in p['callbacks']])
                       for p in w['slot_pairs']]
    out.update(windows=windows, trigger_calls_before_cut=trigger_calls)
    return out


if __name__=='__main__':
    print(json.dumps(audit(Path(sys.argv[1]).read_text(encoding='utf8',errors='replace').splitlines()),indent=2))
