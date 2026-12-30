"""Independent stage comparison. No input generation and no change to M103."""
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

REV = '6f6fb90292e7eacb4079e243cd036807c41bdff9'
NAMES = 'rifle smg frag-approach frag-rack frag-two frag-position frag-one charge charge exit exit'.split()


def need(ok, what):
    if not ok:
        raise ValueError(what)


def archived(n):
    def read(name):
        return subprocess.check_output(['git','show',REV+':docs/optimization/native-game-runtime/evidence/'
                                        'iteration-%04d/'%n+name])
    path = 'candidate/ENTRY.json'
    b = read(path)
    need(dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())==
         json.loads(read('MANIFEST.json'))['files'][path], 'entry pin')
    return json.loads(b)


def ordered(values, label):
    need(values and all(type(v) is int and v>0 for v in values)
         and all(x<y for x,y in zip(values,values[1:])), label)


def progression(e):
    # Interleave driver stages and continuation records by their common counter.
    stages = e['stages']
    orders = e['orders']
    ordered([o['order'] for o in orders], 'order IDs')
    ids = {o['order']:o for o in orders}
    pos = stages[0][2]
    i = pending = 0
    mode = 'observe' if 1 in ids else 'rifle'
    need(e['course_driver_exit']==0 or 1 in ids, 'course continuation')
    autos = []
    for n in range(1,len(stages)+len(orders)+1):
        if n in ids:
            o = ids[n]
            need(not pending and mode=='observe' and o['seq']==pos, 'batch prefix')
            need(o['pin']==e['artifacts']['continuations/order-%03d.json'%n], 'batch receipt')
            pending,mode = len(o['inputs']),o['then']
            continue
        label,rc,start,stop = stages[i]
        i += 1
        need(start==pos<stop and label+'.log' in e['artifacts'], 'stage boundary')
        pos = stop
        if pending:
            need(label=='input-%03d'%n and rc==0, 'input stage')
            pending -= 1
        else:
            j = len(autos)
            need(j<len(NAMES) and mode==NAMES[j] and label=='auto-%03d-%s'%(n,mode),'automatic order')
            need(rc in ((1,4) if j==10 else (1,) if j in (7,9) else (0,)), 'automatic exit')
            autos.append((start,stop,rc))
            mode = 'observe' if rc else NAMES[j+1]
    need(len(autos)==11 and not pending and i==len(stages) and
         autos[0][0]==e['controls'] and autos[-1][1]==pos==e['posted'], 'route extent')
    return autos


def verify(e):
    t,w,route = e['training'],e['weapons'],e['route']
    need(all(e[k] is True for k in ('whole_training','gate_completed','course_completed','range_passed'))
         and e['range_driver_exit']==0 and e['course_driver_exit'] in (0,1)
         and e['process']['exit_code']==0 and not e['process']['terminated']
         and e['failure'] is None and e['control_failure'] is None, 'incomplete')
    need(e['maps']==['training','us_intro','pathfinder'] and e['process']['owned_child_reaped'], 'world order')
    need(t['done']==11 and len(t['completed'])==11 and t['pending_press'] is None
         and t['status']=='us_intro' and e['sv_fps']==20, 'completion')
    a = progression(e)
    g = {i:t['completed'][str(i)] for i in range(1,12)}
    for k in (0,1):
        ordered([v[k] for v in g.values()],'goal order')
    for i,r in g.items():
        need(len(r)==9 and r[1]%50==0, 'sample')
        if i<=5:
            x = route['phases'][i]
            need(r[:2]==[x['seq'],x['tick']] and x['state'][:i+1]==[3]*i+[4], 'early goals')
        if i>=5:
            need(w['done'][str(i)]==r[:3] and r[6:]==[r[2]]*3, 'goal weapon')
    changes = w['changes']
    ordered([v[0] for v in changes], 'switch order')
    def weapon(q):
        return next(v[1] for v in reversed(changes) if v[0]<=q)
    for i in range(5,12):
        need(weapon(g[i][0])==g[i][2], 'switch history')
    final = route['final']
    need(final['seq']==e['controls'] and final['weapon']==g[5][2]==36 and
         final['state']==0 and all(final['inventory'][k]==36 for k in ('selected','predicted','command')) and
         final['inventory']['owned']==1 and final['clip']==g[5][4]==9 and
         len(route['rounds'])==12 and g[5][0]<=final['seq']<g[6][0], 'carbine')
    for i,target,slots,j in ((6,42,'36,42',0),(7,12,'12,42',1),(8,42,'12,42',1)):
        s,r = t['slots'][str(i)],t['ready'][str(i)]
        need(a[j][0]<s[0]<r[0]<g[i][0]<=a[j][1] and
             g[i-1][0]<s[0] and g[i-1][1]<s[1]<r[1]<g[i][1], 'player order')
        need(s[5]==r[5]==g[i][5]==slots and s[6]==s[8]==target and
             weapon(s[0])==s[2] and weapon(r[0])==g[i][2]==r[2]==target
             and r[3]==0 and r[4]>0 and r[6:]==[target]*3, 'ready weapon')
    need([v[1] for v in w['items']]==[172,155], 'item roles')
    for idx,num in enumerate((6,7)):
        need(g[num-1][0]<w['items'][idx][0]<w['attack_to_drop'][str(num)][0][0], 'item position')
    for num,button in ((6,'H'),(8,'H')):
        need(any(v==button and g[num-1][0]<int(q)<=t['slots'][str(num)][0]
                 for q,v in w['requests'].items()), 'switch request')
    counts = []
    for i in range(6,10):
        shots = w['attack_to_drop'][str(i)]
        prev = t['ready'][str(i)][0] if i<9 else g[8][0]
        for q,p in shots:
            need(prev<q<=p<=g[i][0] and weapon(q)==g[i][2], 'attack range')
            prev = p
        need(shots, 'empty attack stage')
        counts.append(len(shots))
    pickups = w['pickups']
    ordered([v[0] for v in pickups],'grenade pickup order')
    need(len(pickups)>=3 and len({tuple(v[1:]) for v in pickups})==len(pickups)
         and g[8][0]<pickups[0][0] and pickups[2][0]<w['attack_to_drop']['9'][0][0]
         and pickups[-1][0]<=g[9][0], 'grenade supply')
    need(g[9][2]==14 and a[7][1]<g[9][0]<=a[8][0] and
         a[8][0]<g[10][0]<=a[8][1] and a[10][0]<g[11][0]<=a[10][1], 'recovery gates')
    take,plant,out,d,retreat,total = w['charge']
    need(a[8][0]<take<plant<out<g[10][0] and math.isfinite(d) and d>450.01
         and 0<retreat<total and total>=10000, 'charge')
    left = e['consumed']['X']-12-sum(counts)
    need(left>=0, 'unaccounted attacks')
    need([v[1] for v in changes if v[0]<=g[9][0]]==[36,42,36,12,42,14], 'weapon progression')
    need(all(r[4]>=0 for r in g.values()), 'clip')
    x = e['transfer']
    lines = x['lines']
    ordered(w['terminal_lines'],'terminal')
    need(w['terminal_lines']==[lines[k] for k in ('fade','victory','queued','server_intro')] and
         g[11][0]<=x['seq']==t['last_seq']==t['last'][0]==sum(e['consumed'].values()) and
         g[11][1]<=x['snap']==t['last'][1] and t['line']==lines['server_intro'], 'last reply')
    tail = e['posted']-t['last_seq']
    need((tail==0 and e['last_unanswered_sample'] is None and a[-1][2]==4) or
         (tail==1 and e['last_unanswered_sample']==e['posted'] and a[-1][2]==1), 'unanswered')
    need(e['all_posted']['bytes']==5*e['posted'] and len(e['all_posted']['sha256'])==64, 'stream pin')
    if e['clean_handover']:
        need(not tail and e['replay']['count']==e['guard']['matched_prefix']==0
             and e['guard']['intro']==dict(steps=0,paired=0,samples=0,requests=0)
             and e['guard']['training']['steps']==t['last_seq']
             and e['guard']['completions']==e['guard']['after_last_marker']==20 and x['status']=='first_wake', 'clean claim')
    return dict(orders=len(e['orders']),before_rifle=sum(o['seq']<e['controls'] for o in e['orders']),
                auto_steps=[end-start for start,end,_ in a], final_rc=a[-1][2],unanswered=tail,
                goal_seq_ms_weapon_clip=[[v[0],v[1],v[2],v[4]] for v in list(g.values())[4:]],
                attacks_6_9=counts,other_attacks=left,replay=e['replay']['count'],
                clean_reported=e['clean_handover'],elapsed_5_11_ms=g[11][1]-g[5][1])


def compare(base,other):
    first,second = verify(base),verify(other)
    need(base['artifacts']['console.log']['sha256']!=other['artifacts']['console.log']['sha256']
         and base['artifacts']['report.json']['sha256']!=other['artifacts']['report.json']['sha256'], 'duplicate')
    same = base['all_posted']==other['all_posted']
    if same:
        need(base['posted']==other['posted'] and base['consumed']==other['consumed'], 'stream conflict')
    return dict(shared_stages=NAMES, runs=[first,second],
                identical_posted=same,
                full_M103_acceptance='not evaluated')


if __name__ == '__main__':
    try:
        need(len(sys.argv)<=2, 'at most one candidate ENTRY')
        extra = json.loads(Path(sys.argv[1]).read_bytes()) if len(sys.argv)==2 else archived(664)
        result = compare(archived(665),extra)
        print(json.dumps(result,separators=(',',':')))
        if len(sys.argv)==2 and (not extra['clean_handover'] or not result['identical_posted']):
            sys.exit(2)
    except (ValueError,TypeError,KeyError,IndexError,StopIteration,OSError) as exc:
        sys.exit('no shared result: '+str(exc))
