"""Summarize same-request GAME outcomes without importing machine-specific tools."""
import argparse
import gzip
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

line = re.compile(r'^\[DObj shadow\] owner=(\d+)/(\d+) tick=(\d+) tag=(\S+) provider=(\d+) plan=(\d+) ready=(\d+) total=(\d+) new=(\d+) old=(\d+) model=(\d+) world=(-?\d+) max=(\S+)$')

def report(game_log, out):
    modes = []
    providers = Counter()
    tags = Counter()
    owners = Counter()
    shapes = Counter()
    failures = []
    rows = hits = successes = model_rows = total_rows = max_time = 0
    top_error = 0.
    out.mkdir(parents=True,exist_ok=True)
    digest = hashlib.sha256()
    with game_log.open('rb') as source,gzip.open(out/'same-input-tags.log.gz','wt',encoding='ascii',newline='\n') as evidence:
        for raw in source:
            digest.update(raw)
            if raw.startswith(b'[DObj modes]'):
                modes.append(raw.decode('ascii').strip())
                evidence.write(modes[-1]+'\n')
            if not raw.startswith(b'[DObj shadow]'):
                continue
            s = raw.decode('ascii').strip()
            evidence.write(s+'\n')
            match=line.fullmatch(s)
            if match is None:
                raise ValueError(s)
            slot,gen,tick,tag,provider,plan,ready,total,native,dense,model,world,delta=match.groups()
            plan,ready,total,native,dense,model,world=map(int,(plan,ready,total,native,dense,model,world))
            delta=float(delta)
            rows+=1
            tags[tag]+=1
            providers[provider]+=1
            owners[slot+'/'+gen]+=1
            shapes[f'{plan}/{ready}/{total}']+=1
            max_time=max(max_time,int(tick))
            if native and dense:
                hits+=(plan==0)
                successes+=1
                model_rows+=ready
                total_rows+=total
            if native!=1 or dense!=1 or world!=0 or model!=0 or delta!=0 or ready<1 or ready>total:
                if len(failures)<6: failures.append(s)
            top_error=max(top_error,delta)
    assert rows and modes and all(s=='[DObj modes] nativeTree=1 nativeDObj=1' for s in modes)
    ret=dict(source_sha256=digest.hexdigest(),modes=modes,rows=rows,ok_both=successes,repeat_hits=hits,
             max_tick=max_time,tags=tags,providers=providers,owners=owners,plan_ready_full=shapes,
             checked_model_rows=model_rows,dense_reference_full_rows=total_rows,world_max_abs=top_error,
             first_failures=failures)
    (out/'same-input-tags.json').write_text(json.dumps(ret,indent=2)+'\n')
    print(json.dumps(ret,indent=2))
    return not failures and successes==rows

if __name__=='__main__':
    cmd=argparse.ArgumentParser()
    cmd.add_argument('log',type=Path)
    cmd.add_argument('out',type=Path)
    opt=cmd.parse_args()
    raise SystemExit(not report(opt.log,opt.out))
