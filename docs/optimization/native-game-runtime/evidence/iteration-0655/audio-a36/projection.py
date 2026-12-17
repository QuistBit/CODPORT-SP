"""Complement the accepted A34 JSON with its original, immutable interval."""
from account import *
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'audio-a28'))
import join as j

def verify_interval(d,stream):
    lo=d['course']['first'];hi=d['course']['last']
    assert 1<=lo<=hi
    digest=hashlib.sha256();lines=[];end=None
    for i,b in enumerate(stream,1):
        if i<lo:continue
        if i>hi:break
        digest.update(b);end=i
        if any(tag in b for tag in (b'[A27]',b'[A28S]',b'[A28C]')):
            assert b.endswith(b'\n') and len(b)<4096 and len(lines)<2310
            lines.append(b)
    assert end==hi and digest.hexdigest()==d['interval_sha256']
    linked=j.join(lines,slots)
    assert [v['words'] for v in linked['commands']]==[c['words'] for c in d['core']]
    return j.block(lines,b'[A28S]')[1],j.block(lines,b'[A28C]')[1]

def bounds(c):
    f,g,count,diff=c[25],c[26],c[29],c[30]
    if c[20]!=2:return [count,count]
    one=0x3f800000
    if not diff:return [0,0] if f==one else [count,count]
    # Adjacent changes can have at most two incident edges per positive sample.
    pos=(f!=one)+(g!=one)
    zero=2-pos
    return [max(pos,(diff+pos+1)//2),count-zero]

def attach(result,d,stream):
    server,client=verify_interval(d,stream)
    projections={};last={};byowner=defaultdict(list)
    for s in server:
        slot,gen,tick,config,mask=s[:5]
        assert gen==d['course']['owners'][str(slot)]['gen']
        earlier=last.get(slot)
        active={}
        for i,k in enumerate(ids):
            if mask&(1<<i):
                v=dict(phase_bits=s[i+6],weight_bits=s[i+13])
                if earlier and earlier[3]==config and earlier[4]&(1<<i):
                    v['prior_tick']=earlier[2]
                    v['phase_decreased']=(s[i+6]&0x7fffffff)<(earlier[i+6]&0x7fffffff)
                active[k]=v
        last[slot]=s
        cores=[n for n in range(s[31],s[32]+1) if n and d['core'][n-1]['slot']==slot]
        p=dict(tick=tick,config=config,active=active,cores=cores,views=[])
        projections[slot,tick]=p;byowner[slot].append(p)
    inserted=set();paired=0;total=0
    for c in client:
        slot,tick=c[0],c[2]
        role,peer,snap,first,last=c[20:25]
        n=c[29];total+=n
        key=slot,first,last
        if key in inserted:paired+=n
        else:inserted.add(key)
        limits=bounds(c)
        assert 0<=limits[0]<=limits[1]<=n
        projections[slot,tick]['views'].append(dict(role=role,other=peer,snapshot=snap,frames=[first,last],
            submissions=n,positive_interpolation_range=limits,fraction_changes=c[30],same_fraction_and_pose_hash=c[33]))
    assert total-paired==d['insertions']['tracked_inserts'] and paired==d['insertions']['paired_blends']
    for slot,v in result['owners'].items():
        v['projection_history']=byowner[slot]
        for g in v['groups']:
            if not g['mask']:continue
            p=projections[slot,g['tick']]
            assert p['cores']==g['cores']
            g['active_ordinals']=sorted(p['active'])
            g['endpoint_positive_range']=[sum(z['positive_interpolation_range'][i] for z in p['views']) for i in range(2)]
        for row in v['chains']:
            if not row.get('mask'):continue
            p=projections[slot,row['publish']]
            assert row['core'] in p['cores']
            row['target_at_publish']={n:p['active'].get(n) if n in ids else 'not_in_mask_domain' for n in row.get('targets',[row['leaf']])}
            row['shared_publication']=len(p['cores'])>1
    result['observer_lower_bound']=dict(A27_wire_copies=3*sum(bool(p['cores']) for p in projections.values()),
        A28_game_copies=3*len(server),A28_cgame_copies=3*total,
        bytes=760*(sum(bool(p['cores']) for p in projections.values())+len(server)+total))

if __name__=='__main__':
    args=sys.argv[1:];assert 1<=len(args)<=2
    raw=Path(args[0]).read_bytes();d=json.loads(raw);result=analyse(d)
    if len(args)==2:
        with Path(args[1]).open('rb') as f:attach(result,d,f)
    result['input_sha256']=hashlib.sha256(raw).hexdigest()
    print(json.dumps(result))
