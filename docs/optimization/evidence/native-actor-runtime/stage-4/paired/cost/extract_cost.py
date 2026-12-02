"""Select complete sampled frames by the same QPC bounds as the quiet pair."""
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
import csv
import gzip
import io
import json
import re
import runpy
import shutil
import struct
import sys


def save(path,value):
    path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf8')


def records(path):
    with path.open('rb') as src:
        version,n,cap,stride,hz=struct.unpack('<Iiiiq',src.read(24))
        assert version==1 and 0<n<cap
        return n,stride,hz,src.read(n*stride)


def package(capture,destination):
    here=Path(__file__).resolve().parent
    repo=here.parents[6]
    destination.mkdir(exist_ok=True,parents=True)
    previous=here.parents[2]/'stage-3/paired/cost'
    sys.path.insert(0,str(repo/'tools/tests'))
    import analyze_actor_audit
    log=capture/'profile/main/rtcwconsole.log'
    lines=log.read_bytes().decode('latin1').splitlines()
    pending=[];anchors={}
    for line in lines:
        if re.fullmatch(r'z:\s+(here\.|got2carbine)',line):pending.append(line.split()[-1])
        v=re.search(r'SOUND_SENT alias=(training_foley_obstacle0[69]) ',line)
        if v:pending.append(v[1])
        if line.startswith('[GSC_TICK] map=training active=1'):
            logical=int(re.search(r'\btime=(\d+)',line)[1])
            for name in pending:anchors[name]=logical
            pending.clear()
    assert not pending and len(anchors)==4,anchors
    lo=anchors['here.'];hi=anchors['got2carbine']
    n,size,hz,data=records(capture/'timestamps.bin')
    assert size==20
    starts={};ends=[];frames={};full={};spawns=[]
    for q,tid,event,arg in struct.iter_unpack('<qIii',data):
        if event in (2,4):starts[tid,event]=q
        if event in (3,5) and (tid,event-1) in starts:
            ends.append((q,starts.pop((tid,event-1)),arg))
        if event==11:spawns.append(q)
        if event==7:frames[tid,arg]=q
        if event==10 and (tid,arg) in frames:full[tid,arg]=(frames.pop((tid,arg)),q)
    assert len(spawns)==1,spawns
    ends=sorted(x for x in ends if x[1]>=spawns[0])
    endclock=[e[0] for e in ends]
    low=next(x[1] for x in ends if x[2]>=lo);high=next(x[0] for x in ends if x[2]>=hi)
    valid={key:(a,b,ends[bisect_right(endclock,a)-1][2]) for key,(a,b) in full.items()
           if key[1]%8==0 and low<=a<=b<=high}
    assert valid
    text=io.StringIO(newline='');writer=csv.writer(text)
    writer.writerow(('thread','frame','start_qpc','end_qpc','logical'))
    for (tid,frame),(a,b,tick) in sorted(valid.items()):writer.writerow((tid,frame,a,b,tick))
    (destination/'sample-frames.csv.gz').write_bytes(gzip.compress(text.getvalue().encode(),mtime=0))
    ns,stride,hz2,raw=records(capture/'shared-cost.bin');assert stride==32 and hz==hz2
    event=struct.Struct('<qIiiiii');kept=bytearray()
    for r in event.iter_unpack(raw):
        if (r[1],r[2]) in valid:kept.extend(event.pack(*r))
    n=len(kept)//stride
    with (destination/'sample-events.bin.gz').open('wb') as out,gzip.GzipFile(filename='',fileobj=out,mode='wb',mtime=0) as gz:
        gz.write(struct.pack('<Iiiiq',1,n,n,stride,hz));gz.write(kept)
    save(destination/'course.json',dict(markers=anchors,course_qpc=[low,high],route_logical=[lo,hi],
        wire_and_ladders=[anchors['training_foley_obstacle06'],anchors['training_foley_obstacle09']],
        raw_record_counts=dict(host=ns,host_selected=n,quiet_trace=len(data)//size),
        logical_at_frame_start='latest completed SV_Frame or continuation end, QPC inclusive'))
    # Numeric codes are fixed by the published source of this observer.
    if (here/'codes.json').resolve()!=(destination/'codes.json').resolve():
        shutil.copyfile(here/'codes.json',destination/'codes.json')
    save(destination/'self-time.json',runpy.run_path(str(here/'self_time.py'))['analyze'](destination))
    runpy.run_path(str(previous/'extract_intervals.py'))['extract'](log,destination)
    game=analyze_actor_audit.analyze(destination/'candidate-cost.log.gz',show_partition=True)
    save(destination/'game-actor-self.json',game)
    return n


if __name__=='__main__':
    print(package(*(Path(p).resolve() for p in sys.argv[1:])))
