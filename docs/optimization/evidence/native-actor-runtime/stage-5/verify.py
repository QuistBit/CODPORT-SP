"""Recompute the Stage 5 evidence from checked-in primary observations."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import runpy
import statistics

ROOT=Path(__file__).resolve().parent
def read(path):return json.loads(path.read_bytes())
def check_bench():
    folder=ROOT/'vm-benchmark'
    with gzip.open(folder/'ticks.csv.gz','rt',newline='') as f:
        groups={}
        for row in csv.DictReader(f):
            key=int(row['round']),row['arm']
            group=groups.setdefault(key,[])
            assert int(row['tick'])==len(group)
            group.append(float(row['scheduler_ms']))
    rounds=read(folder/'rounds.json');summary=read(folder/'summary.json')
    assert len(groups)==len(rounds)==64
    for row in rounds:
        group=groups[(row['round'],row['arm'])]
        assert len(group)==240 and abs(sum(group)-row['total'])<1e-7
        sorted_group=sorted(group)
        for field,index in [('p50',120),('p95',227),('maximum',-1)]:
            assert abs(sorted_group[index]-row[field])<1e-8
    for name,before,after in [('old-stack_to_new-stack','old-stack','new-stack'),
                              ('old-classic_to_new-classic','old-classic','new-classic'),
                              ('new-classic_to_new-stack','new-classic','new-stack')]:
        deltas=[100*(sum(groups[i,after])/sum(groups[i,before])-1) for i in range(1,17)]
        rec=summary[name]
        assert abs(statistics.median(deltas)-rec['median_paired_pct'])<1e-6
        assert sum(x<0 for x in deltas)==rec['pairs_faster']
    print('64 benchmark runs, 15360 scheduler samples, three paired comparisons')

def main():
    rows=(ROOT/'SHA256SUMS').read_text().splitlines()
    for row in rows:
        digest,relative=row.split('  ',1)
        assert hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()==digest,relative
    print(f'{len(rows)} evidence SHA-256 digests')
    check_bench()
    module=runpy.run_path(str(ROOT.parent/'stage-1/verify_measurements.py'))
    records=ROOT/'paired'
    previous=ROOT.parent/'stage-4/presentation/paired/control.json'
    canonical=hashlib.sha256(previous.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    assert canonical==read(records/'build.json')['predecessor_canonical_lf_sha256']
    module['verify'](ROOT.parent/'stage-4/presentation/paired','control')
    for tag in ('control','candidate'):module['verify'](records,tag)
    profile=runpy.run_path(str(ROOT/'profile/analyze.py'))
    with gzip.open(ROOT/'profile/per-tick.csv.gz','rt',newline='') as inp:
        actual=profile['summarize'](inp,read(ROOT/'profile/bounds.json'))
    assert actual==read(ROOT/'profile/summary.json')
    print('sampled VM scope partition, costs, counters and frame memory verified')
if __name__=='__main__':main()
