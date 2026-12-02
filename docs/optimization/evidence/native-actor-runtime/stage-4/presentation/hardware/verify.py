"""Check that the selected CGAME render state reached the scene and survived culling."""
from collections import Counter,defaultdict
from pathlib import Path
import argparse
import gzip
import json
import math
import struct

HEADER=struct.Struct('<Iiiiq')
ROW=struct.Struct('<q11I2i13f')
CADETS={141:'Davis',220:'Lawrence',221:'Mantarro',222:'Murphy',223:'Elder',224:'Ambrose',225:'Cline'}

def load(src):
    with (gzip.open(src,'rb') if src.suffix=='.gz' else src.open('rb')) as stream:
        version,count,cap,stride,hz=HEADER.unpack(stream.read(HEADER.size))
        assert version==1 and 0<count<=cap and stride==ROW.size and hz>0
        data=stream.read(count*stride)
        assert len(data)==count*stride
    return data,hz


def verify(data):
    active={};queued={};accepted=set();rejected=set()
    totals=defaultdict(Counter);seen=defaultdict(set);stamps=defaultdict(dict)
    examples={};world=defaultdict(lambda:[None,None]);surface_ids=set()
    view_submissions=0;surfaces=0
    for raw in ROW.iter_unpack(data):
        q,serial,tid,phase,wire,slot,gen,tick,model,bones,scene,code,render_time,detail,*axes=raw
        assert serial and wire in (25,29) and gen and model and 0<bones<=128 and all(math.isfinite(x) for x in axes)
        assert phase in (1,2,3,4),(serial,phase,detail)
        signature=(wire,slot,gen,tick,model,bones,code,render_time,*axes)
        key=(slot,wire);bucket=totals[key]
        if phase==1:
            assert tid not in active and not scene and serial not in queued
            active[tid]=(serial,signature,q);bucket['attempts']+=1;continue
        if phase in (2,4):
            assert tid in active and active[tid][:2]==(serial,signature) and q>=active[tid][2]
            if phase==2:
                assert scene and detail==1 and serial not in queued
                queued[serial]=(signature,scene,q);bucket['enqueued']+=1;continue
            assert not scene and detail in (0,1) and bool(detail)==(serial in queued)
            (accepted if detail else rejected).add(serial);del active[tid];continue
        assert serial in accepted and queued[serial][:2]==(signature,scene)
        assert q>=queued[serial][2] and detail>0
        bucket['surface_passes']+=1;bucket['draw_surfaces']+=detail;seen[key].add(serial)
        view_submissions+=1;surfaces+=detail;surface_ids.add(serial)
        bucket['first_tick']=min(bucket.get('first_tick',tick),tick);bucket['last_tick']=max(bucket['last_tick'],tick)
        lo,hi=world[key];world[key]=([min(a,b) for a,b in zip(lo,axes[:3])] if lo else list(axes[:3]),
                                 [max(a,b) for a,b in zip(hi,axes[:3])] if hi else list(axes[:3]))
        if key not in examples:examples[key]=dict(serial=serial,actor_tick=tick,render_time=render_time,generation=gen,
             surface_count=detail,bones=bones,handle=model,state_digest=code,world_origin=axes[:3],
             world_angles=axes[3:6],root_local_position=axes[6:9],root_local_quaternion=axes[9:])
    assert not active and accepted==set(queued)
    for key,ids in seen.items():totals[key]['unique_post_cull']=len(ids)
    return dict(attempts=len(accepted)+len(rejected),queued=len(queued),rejected=len(rejected),
        distinct_scene_submissions_post_cull=len(surface_ids),view_submissions_post_cull=view_submissions,
        drawn_surfaces_after_cull=surfaces,cadets={str(s):n for s,n in CADETS.items()},
        coverage=[dict(slot=slot,wire=wire,**dict(b),observed_world_bounds=world.get((slot,wire)),
                    first_post_cull=examples.get((slot,wire))) for (slot,wire),b in sorted(totals.items())])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trace',type=Path);parser.add_argument('--archive',type=Path)
    parser.add_argument('--expect-seven',action='store_true')
    a=parser.parse_args();data,hz=load(a.trace);result=verify(data)
    if a.expect_seven:
        post={r['slot'] for r in result['coverage'] if r.get('unique_post_cull',0)}
        assert set(CADETS)<=post,sorted(set(CADETS)-post)
    if a.archive:
        a.archive.mkdir(parents=True,exist_ok=True)
        n=len(data)//ROW.size
        with (a.archive/'present-scene.bin.gz').open('wb') as dest,gzip.GzipFile(filename='',fileobj=dest,mode='wb',mtime=0) as archive:
            archive.write(HEADER.pack(1,n,n,ROW.size,hz));archive.write(data)
        (a.archive/'scene-result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='coverage'},indent=2))
