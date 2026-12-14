from pathlib import Path
import json
root=Path(__file__).parent
rows=json.loads((root/'REFERENCE.json').read_bytes())['cases']
with (root/'vectors.txt').open('w',newline='\n') as f:
    print(len(rows),file=f)
    for r in rows:
        a,b=r['before'],r['after']
        v=[17000+r['delta'],a['clock'][0],int(r['entry']),144,r['mode'],r['attached'],r['mask'],*r['origin'],r['yaw'],*a['cells'],*b['cells'],*r['controller']['cells'],*b['clock'],int('link' in r['calls']),int('tag' in r['calls']),len(r['traces'])]
        assert b['contents']==(0x04000000 if 'link' in r['calls'] else a['contents'])
        for t in r['traces']:
            v.extend(sum(t['q'],[])+[144,t['mask']]+t['response'])
        print(*v,file=f)
