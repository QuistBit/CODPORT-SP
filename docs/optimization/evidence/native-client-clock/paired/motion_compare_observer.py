"""Compare the passive published-camera sequence and the swap debugger during the same key windows."""
import csv,gzip,json,math,statistics
from pathlib import Path
here=Path(__file__).resolve().parent


def quant(values):
    if not values:return None
    values=sorted(values)
    return dict(count=len(values),median=round(statistics.median(values),5),
                p95=round(values[math.ceil(.95*len(values))-1],5),max=round(values[-1],5))


def compare(base):
    result={}
    for folder in ('retail','retail-passive'):
        p=base/folder
        with gzip.open(p/'camera.csv.gz','rt') as h:camera=list(csv.DictReader(h))
        if folder=='retail':
            with gzip.open(p/'frames.csv.gz','rt') as h:frames=list(csv.DictReader(h))
        curves={}
        for w in json.loads((p/'windows.json').read_text()):
            contains=lambda t:w['start_ns']<=t<w['end_ns']
            unique={}
            for r in camera:
                t=(int(r['qpc_in_ns'])+int(r['qpc_out_ns']))//2
                if contains(t):unique.setdefault(int(r['cg_ms']),t)
            times=list(unique.values())
            item=dict(changed_views=len(unique),camera_observation_interval_ms=quant([(b-a)/1e6 for a,b in zip(times,times[1:])]))
            if folder=='retail':
                rows=[r for r in frames if contains(int(r['present_ns']))]
                keys={int(r['cg_ms']) for r in rows}
                item.update(swap_returns=len(rows),swap_views_seen_by_passive=len(keys&set(unique)),
                    handler_read_ms=quant([(int(r['read_end_ns'])-int(r['present_ns']))/1e6 for r in rows]),
                    swap_intervals_ms=quant([(int(b['present_ns'])-int(a['present_ns']))/1e6 for a,b in zip(rows,rows[1:])]))
            curves[w['name']]=item
        result[folder]=curves
    return result
if __name__=='__main__':print(json.dumps(compare(here),indent=2))
