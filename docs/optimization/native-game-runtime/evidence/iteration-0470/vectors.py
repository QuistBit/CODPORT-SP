from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0470')
rows=[]
for r in json.loads((w/'REFERENCE.json').read_bytes())['cases']:
    prev=r['before']
    for c in r['calls']:
        curr=c['after']
        if 'drained' in c['events']:
            assert len(prev['queue'])==2 and not curr['queue'] and curr['pending']==curr['actual']
            row=[17000+c['delta'],prev['base_time']]
            for field in ('actual','pending'):row+=[len(prev[field]),*prev[field]]
            row+=[1,*prev['queue'],len(c['service'])]
            for event in c['service']:row+=event
            row+=[curr['base_time'],len(curr['actual']),*curr['actual']]
            rows.append(' '.join(map(str,row)))
        prev=curr
data=(str(len(rows))+'\n'+'\n'.join(rows)+'\n').encode()
p=w/'vectors.txt'
if __name__=='verify':assert p.read_bytes()==data
else:p.write_bytes(data)
