"""Replay only the distinct new root inputs and compare to GAME x86."""
from pathlib import Path
import struct
e=Path(__file__).resolve().parent
exec((e/'angles.py').read_text(encoding="utf-8").split('\nfor mode,ov,q in')[0])
base=json.loads((w/'ORIGINAL.json').read_bytes())
assert base['game']==ref['GAME_SHA256']
record=struct.Struct('<25fi6f')
buf=(w/'plain.local').read_bytes()
assert len(buf)==record.size*14
rows=list(record.iter_unpack(buf))
assert rows[10:12]==rows[12:14] and rows[10]!=rows[11]
assert rows[9][0]!=0
for row in rows[9:12]:
    check(6,0,row[:2],row[2:5])
results=[]
for i,(c,t) in enumerate(zip(rows,base['cases']+out+out[1:])):
    q=t['q'] if t['mode']!=7 else (0,0)
    delta=t['delta'] if t['mode']!=7 else (0,0,0)
    wanted=(*q,*delta,t['yaw'],*t['base'],*t['alt'],t['desired'],t['body'][1],*t['look'],t['physics'],*t['local'],*t['world'])
    exact=record.pack(*wanted)==record.pack(*c)
    if not exact:
        for j,(x,y) in enumerate(zip(c,wanted)):
            if struct.pack('<f',x)!=struct.pack('<f',y):print('mismatch',i,j,x,y)
    results.append(exact)
assert len(results)==14 and all(results)
print('PASS 14 motions, 27 output cells each, 3 distinct clip intervals, 2 VM backends')
(w/'MATCH.json').write_bytes((json.dumps(dict(game=base['game'],plans=len(rows),
    output_cells_per_plan=27,identical=True,
    actual_vectors_sha256=hashlib.sha256(buf).hexdigest(),
    resource_cases=[dict(source=s,order=t['events'],offset_nonzero=t['yaw']!=0,mode=t['mode'],physics=t['physics'])
        for s,t in zip(['turn','partial','complete'],out)]),indent=2)+'\n').encode())
