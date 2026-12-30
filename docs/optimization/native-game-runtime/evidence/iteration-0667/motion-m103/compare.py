"""Compare closed, trusted Training summaries. Never reads a raw console or runs a driver."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

REV = '6f6fb90292e7eacb4079e243cd036807c41bdff9'
EV = 'docs/optimization/native-game-runtime/evidence/iteration-0665/'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def pin(b):
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def sealed(p):
    need(type(p['bytes']) is int and p['bytes'] > 0 and
         re.fullmatch('[a-f0-9]{64}', p['sha256']), 'pin')
    return p['sha256']


def baseline():
    def read(name):
        return subprocess.check_output(['git', 'show', REV+':'+EV+name])
    manifest = json.loads(read('MANIFEST.json'))['files']
    def fetch(name):
        b = read(name)
        need(pin(b) == manifest[name], 'baseline pin')
        return json.loads(b)
    return fetch('candidate/ENTRY.json'), fetch('SUPPLEMENT.json')


def rising(xs, name):
    need(all(type(i) is int and i > 0 for i in xs) and
         all(a < b for a,b in zip(xs,xs[1:])), name)


def complete(e, extra):
    art, tr, guard, end = e['artifacts'], e['training'], e['guard'], e['transfer']
    need(art['console.log'] == extra['sha'] and extra['trial'].strip(), 'trial binding')
    ids = [sealed(art[k]) for k in ('console.log','report.json')]
    need(all(type(v) is int and v>=0 for v in e['consumed'].values()), 'consumption')
    need(e['process']['exit_code'] == 0 and e['process']['owned_child_reaped'] is True
         and e['process']['terminated'] is False and e['failure'] is None
         and e['control_failure'] is None, 'incomplete process')
    need(all(e[k] is True for k in ('whole_training','course_completed','gate_completed',
                                    'range_passed','clean_handover')), 'partial route')
    need(e['maps'] == ['training','us_intro','pathfinder'] and tr['status'] == 'us_intro'
         and e['menu']['keys'] == ['TAB','ENTER'] and e['sv_fps'] == 20, 'world sequence')
    p = e['posted']
    counts = guard['training']
    need(p == counts['steps'] == sum(counts[k] for k in ('paired','samples','requests'))
         == sum(e['consumed'].values()) == tr['last_seq'] == tr['last'][0] == end['seq']
         and e['consumed']['P'] == counts['samples'] and e['all_posted']['bytes'] == 5*p
         and e['control_sequence']['bytes'] == 5*e['controls'] and
         tr['pending_press'] is None and e['last_unanswered_sample'] is None, 'queue tail')
    for key in ('control_sequence','all_posted'):
        sealed(e[key])
    need(tr['done'] == 11 and set(tr['completed']) == set(map(str,range(1,12))), '11 objectives')
    goals = [tr['completed'][str(i)] for i in range(1,12)]
    rising([g[0] for g in goals], 'goal order')
    rising([e['origin']]+[g[1] for g in goals], 'goal time')
    need(all(g[1]%50 == 0 for g in goals) and goals[-1][0] <= p and
         goals[-1][1] <= tr['last'][1] == end['snap'], 'last snapshot')
    phases = e['route']['phases']
    need(len(phases)==6 and e['route']['final']['seq']==e['controls'], 'early route')
    for i,g in enumerate(goals,1):
        need(len(g)==9, 'goal sample')
        if i<=5:
            x = phases[i]
            need([x['seq'],x['tick']]==g[:2] and x['state'][:i]==[3]*i
                 and x['state'][i]==4, 'early transition')
        if i>=5:
            need(e['weapons']['done'][str(i)]==g[:3], 'late transition')
    lines = end['lines']
    rising([lines[k] for k in ('started_training','fade','victory','queued','server_intro',
                                 'started_intro','voice','wake')]+[e['shutdown_line']], 'handover order')
    need(e['weapons']['terminal_lines']==[lines[k] for k in ('fade','victory','queued','server_intro')]
         and e['server_starts'][:2]==[[lines['started_'+w],end['started_'+w]] for w in ('training','intro')],
         'transition records')
    need(tr['line']==lines['server_intro'] and end['status']=='first_wake' and end['woken']>0
         and end['started_training']==e['origin'] and end['started_intro']>end['snap']
         and end['started_intro']<=end['voice_tick']<=end['wake_tick'], 'first response')
    t = guard['times']
    need(guard['completions']==guard['after_last_marker']==20 and
         guard['intro']==dict(steps=0,samples=0,requests=0,paired=0) and
         guard['matched_prefix']==e['replay']['count']==0 and guard['last_control_line'] is None and
         end['wake_tick']<=t['last_wake']<=t['fade']<=t['queue']==e['queue_pathfinder'], 'briefing')
    return ids, goals


def batches(e):
    seq = e['orders'][0]['seq']
    need([v['order'] for v in e['orders']]==[1,6,16,18,22,25,27,30], 'order IDs')
    need(e['training']['completed']['4'][0] <= seq < e['controls']
         and e['training']['completed']['5'][0]<=e['controls'], 'course prefix')
    need(e['course_driver_exit']==1 and e['range_driver_exit']==0 and len(e['stages'])==26, 'course exit')
    actions, stages, bounds, stops = [], [], [], []
    cursor = 0
    for i,row in enumerate(e['orders']):
        n = row['order']
        limit = e['orders'][i+1]['order'] if i<7 else 35
        need(row['seq']==seq and row['pin']==e['artifacts']['continuations/order-%03d.json'%n], 'prefix')
        sealed(row['pin'])
        actions.append([n,row['then'],row['inputs']])
        for j in range(n+1,limit):
            label,rc,start,finish = e['stages'][cursor]
            need(start==seq<finish and (not rc or j==limit-1), 'continuity')
            sealed(e['artifacts'][label+'.log'])
            need(label.split('-')[1]=='%03d'%j, 'stage index')
            stages.append([label,rc])
            if rc:
                stops.append([label,rc])
            seq = finish
            cursor += 1
        bounds.append([row['seq'],seq])
    need(seq==e['posted'] and cursor==26 and stops==e['controller_interruptions']==
         [['auto-015-charge',1],['auto-029-exit',1],['auto-034-exit',4]], 'controller boundary')
    need(e['stages'][4][-1]==e['controls'], 'range prefix')
    return actions, stages, bounds


def ninth(e, extra, same_stream):
    g = e['grenade_observation']
    m = extra['m100']
    rows = m['seq_snap_weapon_clip_obj9_obj10']
    rising([v[0] for v in rows], 'ninth rows')
    rising([v[1] for v in rows], 'ninth times')
    table = {v[0]:v for v in rows}
    seq, tick, weapon, _, clip = e['training']['completed']['9'][:5]
    need(table[seq][1:]==[tick,weapon,clip,3,4] and table[seq-1][-2:]==[4,1], 'ninth bracket')
    need(all(len(v)==6 and v[1]%50==0 and v[-2:]==([4,1] if v[0]<seq else [3,4]) for v in rows),
         'ninth samples')
    first = m['first9completeLine']
    blasts = m['blast_line_slot_gen_damage_wake_before']
    rising([r[0] for r in blasts], 'blast order')
    need([v[:5] for v in blasts]==g['reports'] and
         all(v[5] is (v[0]<first) for v in blasts), 'blast evidence')
    need(len({(v[1],v[2]) for v in blasts if v[5]})==g['distinct_blast_targets_before_snapshot'],
         'blast count')
    rising([g['last_active'],g['completed'],first,e['transfer']['lines']['fade']], 'goal lines')
    q = g.get('extra_attack_seq',1224 if same_stream else None)
    need(not same_stream or q==1224, 'identical queue index')
    need(type(q) is int and e['orders'][5]['seq']<q<e['orders'][6]['seq'], 'batch 25 attack')
    release,spent = table[q],table[q+1]
    need(release[2:4]==[14,1] and spent[2:4]==[14,0], 'extra spend')
    change = next(c for c in e['weapons']['changes'] if c[0]>q)
    need(change[0]>q+1 and table[change[0]][2]==change[1]!=14, 'next weapon')
    attack = g.get('extra_attack_line',g.get('after_objective_attack'))
    rising([attack,g['spent'],g['changed'],e['transfer']['lines']['fade']], 'throw lines')
    post = first < attack
    need(first not in (attack,g['spent'],g['changed']) and post == (seq<q) and (first<g['spent'])==(seq<q+1)
         and (first<g['changed'])==(seq<change[0]), 'throw order conflict')
    if g.get('after_objective_attack') is not None:
        need(post and g['after_objective_attack']==attack, 'contradictory attack tag')
    return dict(last_active_ms=table[seq-1][1], first_done_ms=tick,
                window_ms=tick-table[seq-1][1], extra_after_confirmation=post,
                release_seq=q, release_minus_done_ms=release[1]-tick,
                spent_minus_release_ms=spent[1]-release[1],
                switch_minus_done_ms=table[change[0]][1]-tick,
                blast_reports_before=sum(v[5] for v in blasts))


def compare(base, candidate):
    old, aux = base
    new, extra = candidate
    ids, a = complete(old,aux)
    others, b = complete(new,extra)
    need(aux['trial']!=extra['trial'] and not set(ids)&set(others), 'duplicate trial')
    x,y = batches(old),batches(new)
    need(x[:2]==y[:2], 'batch contents or stage order')
    exact = old['all_posted']==new['all_posted']
    if exact:
        need(old['consumed']==new['consumed'] and old['guard']['training']==new['guard']['training'],
             'queue totals disagree')
        if old['controls']==new['controls']:
            need(old['control_sequence']==new['control_sequence'], 'control prefix digest')
    old9 = ninth(old,aux,True)
    new9 = ninth(new,extra,exact)
    return dict(eight_batches=True, same_modules=old['inputs']==new['inputs'], same_queue=exact, same_stage_bounds=old['stages']==new['stages'],
                batch_prefix_end=y[2], changed_bounds=[r[0] for l,r in zip(old['stages'],new['stages']) if l[2:]!=r[2:]],
                goals_seq_ms_delta=[[v[0]-u[0],v[1]-u[1]] for u,v in zip(a,b)],
                ninth=[old9,new9], transfer_ms_delta={k:new['transfer'][k]-old['transfer'][k]
                   for k in ('snap','started_intro','voice_tick','wake_tick')},
                queue_pathfinder_ms_delta=new['queue_pathfinder']-old['queue_pathfinder'])


def main():
    if len(sys.argv)!=3:
        raise SystemExit('compare.py ENTRY.json SUPPLEMENT.json')
    try:
        blobs = [Path(p).read_bytes() for p in sys.argv[1:]]
        result = compare(baseline(),[json.loads(b) for b in blobs])
        print(json.dumps(dict(inputs=list(map(pin,blobs)),**result),ensure_ascii=False))
        return 0 if result['same_queue'] and result['ninth'][1]['extra_after_confirmation'] else 2
    except (ValueError,TypeError,KeyError,IndexError,StopIteration,OSError,subprocess.CalledProcessError) as err:
        print(json.dumps(dict(rejected=type(err).__name__,reason=str(err) if type(err) is ValueError else 'missing or malformed evidence')))
        return 1


if __name__ == '__main__':
    sys.exit(main())
