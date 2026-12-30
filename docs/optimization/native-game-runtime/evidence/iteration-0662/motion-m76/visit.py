"""M76. Correlate a single E0659/X52/M67 visit. No dispatch or map replay."""
from pathlib import Path
import hashlib, json, math, runpy, struct, sys

work = Path(__file__).resolve().parent.parent
file = work/'motion-m72'/'contacts.py'
if hashlib.sha256(file.read_text(encoding='utf8').encode()).hexdigest() != '700f6c106ab8ab612c0bf02123fbb48ff180254cfff1b719494ce29e01cd3cf0':
    raise ValueError('M72 version')
m = runpy.run_path(str(file))
fields, need = m['fields'], m['need']


def word(s):
    return float(m['m70']['word'](s)[0])


def xyz(s):
    return [float(q[0]) for q in m['m70']['vector'](s)]


def f(x):
    return struct.unpack('>f',struct.pack('>f',x))[0]


def gate(plan, inp, res):
    # ActorSightRequired, not an ENGINE visibility trace.
    limit, fog, fov = word(inp['limit']), word(res['fog']), word(inp['fov'])
    if int(plan['enemy']) or int(plan['favorite']):
        fov = 0
    x,y,z = [b-a for a,b in zip(xyz(res['eye']),xyz(res['end']))]
    dx,dy,dz = f(x),f(y),f(z)
    sq = f((z*dz+dy*dy)+dx*dx)
    a,b,c = xyz(res['forward'])
    dot = (dz*c+dy*b)+dx*a
    need(math.isfinite(sq),'distance overflow')
    if limit and (sq>limit or sq>fog):
        return 'limit_or_fog'
    if fov and (dot<0 or sq*fov*fov>dot*dot):
        return 'outside_fov'
    return 'requires_trace'


def visit(data):
    lines = [l.strip() for l in data]
    last = -1
    def take(name):
        nonlocal last
        found = [i for i,l in enumerate(lines) if l.startswith(name+' ')]
        need(len(found)==1 and found[0]>last, name)
        last=found[0]
        d=fields(lines[last])
        need(d.get('grant')=='0','grant')
        return d
    start=take('[X42] start')
    aim=take('[M48]')
    actor=take('[E0659] actor')
    plan=take('[E0659] plan')
    inp=take('[E0659] input')
    need(start['h']==aim['t']==actor['h']==plan['h']==inp['h']=='1150' and
         start['f']==aim['frame']=='19' and start['p']==aim['prev']=='1100','initial visit')
    need(start['epoch']==aim['epoch'] and start['slot']==aim['outer']==aim['slot']==actor['slot']
         and int(aim['gen'])>0 and aim['serial']==actor['serial'] and
         aim['valid']==aim['role']=='1' and aim['status']=='7','observer')
    need(actor['count']=='1' and plan['slot']=='0' and int(plan['gen'])>0 and
         int(plan['serial'])>0 and plan['serial']!=actor['serial'],'player')
    xyz(inp['body']); xyz(inp['target']); xyz(inp['ps'])
    if any(l.startswith('[E0659] refused ') for l in lines):
        need(not any(l.startswith(('[M67]','[E0659] result ')) for l in lines),'conflicting result')
        refusal=[l for l in lines if l.startswith('[E0659] refused ')]
        need(len(refusal)==1 and not any(l.startswith(('[M65] ','[M66] ')) for l in lines),'refusal scope')
        seal=take('[E0659] held')
        reason=fields(refusal[0])
        need(lines.index(next(l for l in lines if l.startswith('[E0659] input ')))<lines.index(refusal[0])<last and seal['slot']==actor['slot']==reason['observer'] and
             reason['target']==plan['slot'] and seal['h']==reason['now']==start['h'] and
             seal['f']==start['f'] and seal['rc']=='-15','refusal binding')
        return dict(status='sight_refused',trace_required='entry would require an ENGINE trace:' in refusal[0],
                    contacts=None,visibility=None)
    res=take('[E0659] result')
    reason=gate(plan,inp,res)
    need(res['h']==res['stamp']==start['h'] and reason!='requires_trace' and res['issued']=='0'
         and res['queries']==actor['queries']==res['observed'],'query count or requirement')
    passed=int(0.0>=word(inp['threshold']))
    need(int(res['visible'])==passed,'projected threshold')
    summary=dict(status='projection_only',reason=reason,projected_visible=passed,
                 chosen=int(res['chosen']),visibility=None,contacts=None)
    if not any(l.startswith('[M67]') for l in lines):
        if any(l.startswith('[M59] ') for l in lines):
            partial=take('[M59]')
            need(partial['sample']!='1' or partial['end']!='1','missing M67 stream')
        need(not any(l.startswith(('[M65] ','[M66] ')) for l in lines),'missing cut')
        seal=take('[E0659] held')
        need(seal['rc']==seal['after']==seal['start']=='1' and seal['miss']=='0' and
             seal['slot']==actor['slot'] and seal['h']==start['h'] and seal['f']==start['f'],'visit guard')
        return summary
    link=take('[M59]')
    need(link['chosen']==res['chosen'] and link['order']=='1234' and
         link['dispatch']=='unconfirmed' and link['history']=='unknown','projected order')
    held=link['physical']=='held'
    need(held==(link['provider']=='2' and link['joined']=='1' and link['x52']=='1'),'X52')
    need(link['physical'] in ('held','unavailable') and (link['contactRc']=='49')==held,'contact scope')
    if held:
        need(link['targetSerial']==plan['serial'] and link['rowTime']==res['stamp'] and
             int(plan['life'])>0 and link['index']=='allDistant' and link['far']==link['noNear']=='1' and
             int(link['sources'])==int(link['actors'])>0 and link['blocks']=='0' and link['miss']=='1' and
             res['chosen']==res['visible']=='0','held handoff')
        need(actor['team']=='1' and plan['team']=='2' and res['delayed']=='1' and
             res['score']=='-2147483647','M60 miss context')
        dx,dy,_=[f(b-a) for a,b in zip(xyz(inp['body']),xyz(inp['target']))]
        pxy=f(dx*dx+dy*dy)
        need(pxy==word(link['pxy']) and pxy>=1406.25,'player distance')
    take('[M66]')
    take('[M65]')
    joined=m['report'](lines)
    need(joined['prefix'] is not None,'prefix')
    seal=take('[E0659] held')
    finish=take('[X42] finish')
    need(finish['h']==start['h'] and finish['f']==start['f'] and finish['p']==start['p'] and
         finish['slot']==actor['slot'] and finish['visits']==finish['inuse']=='1','frame completion')
    cut=next(i for i,l in enumerate(lines) if l.startswith('[M67] end=0 '))
    need(next(i for i,l in enumerate(lines) if i>cut and l.startswith('[M67] '))>last,'second cut')
    geo=m['m70']['partition'](lines)
    rows=[fields(l) for l in lines if l.startswith('[M67] i=')]
    identity=[int(actor['slot']),int(aim['gen']),joined['prefix']['observer'][1],int(actor['serial'])]
    for i,r in enumerate(rows):
        if r['k']=='12':
            need(i+1<len(rows) and rows[i+1]['k']=='13','missing reset')
        if r['k']=='13':
            need(i and rows[i-1]['k']=='12','extra reset')
    windows={}
    for name in ('earlier','first','late_first','next'):
        section=joined[name]
        count=section['impact_pairs']
        events=[]
        for move in section['moves']:
            for p in move['impacts']:
                if p['peer'][0]==identity[0]:
                    if name in ('earlier','first'):
                        need(p['peer']==identity,'observer generation')
                    events.append(dict(**p,same_identity=p['peer']==identity,
                                       c=move['c'],m=move['m'],cmd_i=move['last_command_i']))
        windows[name]=dict(all_pairs=count,slot_pairs=events if count is not None else None)
    sample=geo['first']['last_ps']
    ps_match=None if sample is None else sample['origin'].lower()==inp['ps'].lower()
    summary.update(status='correlated',contacts=windows,observer=identity,
                   player_at_plan=[int(plan['gen']),int(plan['serial'])],
                   noCompletion=joined['prefix']['noCompletion'],x52_held=held,
                   contactRc=int(link['contactRc']),first_pm_ps_equal=ps_match,
                   target_ps_equal=inp['target'].lower()==inp['ps'].lower())
    return summary


if __name__=='__main__':
    data=Path(sys.argv[1]).read_text(encoding='utf8', errors='replace').splitlines()
    print(json.dumps(visit(data),indent=2))
