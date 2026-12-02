"""Match accepted CGAME joints and post-cull surface records to the archived retail sampling windows."""
from pathlib import Path
import argparse,collections,gzip,hashlib,json,math,re,struct
from bisect import bisect_right
JOINT=struct.Struct('<qI10i18f64s')
SCENE=struct.Struct('<q11I2i13f')
HEAD=struct.Struct('<Iiiiq')
BONES=['bip01 l foot','bip01 r foot','bip01 head']
SLOTS={'Ambrose':224,'Murphy':222,'Lawrence':220,'Foley':199}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def opened(p):
    return gzip.open(p,'rb') if p.suffix=='.gz' else p.open('rb')
def rows(src):
    with opened(src) as f:raw=f.read()
    assert len(raw)%JOINT.size==0
    for a in JOINT.iter_unpack(raw):
        q,tid,actor,gen,tick,t,wire,h,b,s,ta,tb=a[:12]
        frac,ph,w=a[12:15]
        yield dict(qpc=q,tid=tid,actor=actor,generation=gen,tick=tick,render_ms=t,wire=wire,handle=h,bones=b,source=s,snap_ms=[ta,tb],
            alpha=frac,phase=ph,weight=w,origin=a[15:18],angles=a[18:21],joints=dict(zip(BONES,[a[21:24],a[24:27],a[27:30]])),clip=a[30].split(b'\0',1)[0].decode())
def hardware(src,joints):
    grouped=collections.defaultdict(list)
    for row in joints:grouped[row['tid']].append(row)
    for l in grouped.values():l.sort(key=lambda s:s['qpc'])
    timestamps={tid:[r['qpc'] for r in l] for tid,l in grouped.items()};pending={};surface=collections.Counter();accepted=0
    with opened(src) as f:
        version,count,cap,stride,hz=HEAD.unpack(f.read(HEAD.size))
        assert version==1 and 0<count<=cap and stride==SCENE.size and hz>0
        for a in SCENE.iter_unpack(f.read(count*stride)):
            q,serial,tid,edge,wire,slot,gen,tick,model,b,scene,signature,t,detail,*axes=a
            if edge==2 and tid in grouped:pending[tid]=(q,serial)
            elif edge==4 and detail and tid in pending:
                start,first=pending.pop(tid);assert first==serial
                ix=bisect_right(timestamps[tid],start-1)
                if ix<len(timestamps[tid]) and timestamps[tid][ix]<=q:
                    r=grouped[tid][ix]
                    assert (slot,gen,wire,tick,model,b,t)==tuple(r[k] for k in ('actor','generation','wire','tick','handle','bones','render_ms'))
                    assert tuple(r['origin'])==tuple(axes[:3]) and tuple(r['angles'])==tuple(axes[3:6])
                    assert 'serial' not in r
                    r.update(serial=serial,state_digest=signature);accepted+=1
            elif edge==3 and detail>0:surface[serial]+=detail
    assert accepted==len(joints),(accepted,len(joints))
    for r in joints:r['surface_count']=surface[r['serial']]
    return dict(total_records=count,hz=hz,joints_linked=accepted,joints_with_surfaces=sum(r['surface_count']>0 for r in joints))
def offsets(ref,x):
    j0=ref['bone_local_xyz']
    by={n:[z-y for z,y in zip(x['joints'][n],j0[n])] for n in BONES}
    return dict(by_joint_xyz=by,max_abs_component=max(abs(k) for v in by.values() for k in v),world_distance=math.dist(ref['display_origin'],x['origin']))
def produce(ref,trace,scene,log):
    dataset=json.loads(ref.read_bytes())
    references=dataset[0]['state11_ladder_joint_samples']+dataset[2]['foley_positive_locomotion_joint_samples']
    allrows=list(rows(trace));hw=hardware(scene,allrows)
    ticks=[int(t) for t in re.findall(r'\[572 Foley walk wire\] tick=(\d+) owner=199 assignment=2 moving=1 blocked=0 arrived=0 active=1',log.read_text(encoding='utf8',errors='replace'))]
    assert ticks
    options={'foley_assignment_2_logged_active_tick_range':[min(ticks),max(ticks)],'focus_world_y':{'Foley':[-5120,-4720],'cadets':[-5735,-5400]},
        'rule':'Same actor, positive post-cull surface count. Match clip case-insensitively; among matching clips minimize phase error, then absolute weight error, then distance to original displayed origin. If unavailable report alternative with nearest displayed origin. Also report accepted-but-culled candidates. Filter Foley to observed movement for assignment 2. Source observer records one actually positive leaf, prioritizing original requested locomotion/ladder names over other positive leaves. For scripted ladder clips source=2 records the phase and weight passed to actual client C1AB14_Accumulate; these can originate in the published course overlay, not a separately advancing XAnim leaf.'}
    results=[]
    for r in references:
        actor=r['name'];leaf=r['leaves'][0];target=leaf[1].lower();ph=leaf[2];wt=leaf[6]
        eligible=[x for x in allrows if x['actor']==SLOTS[actor] and (actor!='Foley' or min(ticks)<=x['tick']<=max(ticks))]
        def select(items):
            if not items:return None,None
            same=[x for x in items if x['clip'].lower()==target]
            if same:
                def score(x):
                    d=abs(x['phase']-ph)
                    if target in ('unarmed_run_officer','ladder_climbup','ladder_climbdown'):d=min(d,abs(1-d))
                    return d,abs(x['weight']-wt),math.dist(r['display_origin'],x['origin']),x['qpc']
                return min(same,key=score),'same-clip'
            return min(items,key=lambda x:(math.dist(r['display_origin'],x['origin']),x['qpc'])),'different-clip-or-no-identifiable-leaf'
        best,why=select([x for x in eligible if x['surface_count']>0])
        accepted,why2=select(eligible)
        ds=offsets(r,best) if best else None
        results.append(dict(actor=actor,retail=r,selected=best,selection=why,errors=ds,accepted_candidate=accepted,
            accepted_selection=why2,accepted_errors=offsets(r,accepted) if accepted else None,accepted_visible_or_culled_count=len(eligible),post_cull_count=sum(x['surface_count']>0 for x in eligible),
            named_accepted_count=sum(x['clip'].lower()==target for x in eligible),
            named_post_cull_count=sum(x['surface_count']>0 and x['clip'].lower()==target for x in eligible)))
    groups={}
    for r in results:
        if not r['selected']:continue
        k=r['selection'];g=groups.setdefault(k,dict(count=0,max_joint_component=0));g['count']+=1;g['max_joint_component']=max(g['max_joint_component'],r['errors']['max_abs_component'])
    accepted_groups={}
    for r in results:
        if not r['accepted_candidate']:continue
        k=r['accepted_selection'];g=accepted_groups.setdefault(k,dict(count=0,max_joint_component=0))
        g['count']+=1;g['max_joint_component']=max(g['max_joint_component'],r['accepted_errors']['max_abs_component'])
    return dict(input_sha256={p.name:digest(p) for p in (ref,trace,scene,log)},hardware=hw,selection=options,cases=results,groups=groups,accepted_groups=accepted_groups)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('retail','joints','scene','console','out'):p.add_argument(name,type=Path)
    p.add_argument('--verify',type=Path)
    a=p.parse_args();out=produce(a.retail,a.joints,a.scene,a.console);a.out.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
    if a.verify:
        expected=json.loads(a.verify.read_bytes())
        actual=json.loads(a.out.read_bytes())
        for key in ('selection','hardware','cases','groups','accepted_groups'):assert actual[key]==expected[key],key
    print(json.dumps(out['groups']))
    for r in out['cases']:
        s=r['selected'];print(r['actor'],r['retail']['leaves'][0][1],r['selection'],(s['clip'],round(s['phase'],4),round(r['errors']['max_abs_component'],4)) if s else None)

