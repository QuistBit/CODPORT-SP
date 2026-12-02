"""Independently bind the selected original/port pose comparisons to post-cull scene submissions."""
from pathlib import Path
import argparse
import gzip
import json
import struct
from verify import ROW,load

JOINT=struct.Struct('<qI10i18f64s')


def compare(trace,joints,matching):
    scene,hz=load(trace)
    result=json.loads(matching.read_text(encoding='utf8'))
    wanted={}
    missing=[]
    for i,case in enumerate(result['cases']):
        selected=case['selected']
        if selected is None:missing.append(i);continue
        wanted[selected['qpc']]=selected
    opener=gzip.open if joints.suffix=='.gz' else open
    with opener(joints,'rb') as source:data=source.read()
    assert len(data)%JOINT.size==0
    actual={row[0]:row for row in JOINT.iter_unpack(data) if row[0] in wanted}
    assert actual.keys()==wanted.keys()
    serials={r['serial'] for r in wanted.values()}
    timelines={k:[] for k in serials}
    for row in ROW.iter_unpack(scene):
        if row[1] in timelines:timelines[row[1]].append(row)
    checked=[]
    for q,selected in wanted.items():
        joint=actual[q]
        jq,tid,actor,gen,tick,rt,wire,handle,bones,source,a,b,*tail=joint
        rows=timelines[selected['serial']]
        enqueue,=[r for r in rows if r[3]==2];returned,=[r for r in rows if r[3]==4]
        visible=[r for r in rows if r[3]==3]
        assert enqueue[0]<=q<=returned[0] and returned[13]==1
        assert (enqueue[2],enqueue[4],enqueue[5],enqueue[6],enqueue[7],enqueue[8],enqueue[9],enqueue[12])==(tid,wire,actor,gen,tick,handle,bones,rt)
        assert tuple(tail[3:9])==enqueue[14:20]
        assert visible and all(r[10]==enqueue[10] and r[11]==enqueue[11] and r[13]>0 for r in visible)
        checked.append(dict(joint_qpc=q,thread=tid,serial=selected['serial'],wire=wire,slot=actor,
          generation=gen,tick=tick,render_time=rt,enqueue_qpc=enqueue[0],return_qpc=returned[0],
          scene=enqueue[10],pose_digest=enqueue[11],post_cull_surfaces=sum(r[13] for r in visible)))
    return dict(qpc_frequency=hz,cases=len(result['cases']),
                selected=len(checked),missing_case_indices=missing,matching=checked)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('trace','joints','matching','output'):p.add_argument(n,type=Path)
    a=p.parse_args();report=compare(a.trace,a.joints,a.matching)
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(report['selected'],report['missing_case_indices'])
