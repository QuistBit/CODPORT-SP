from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0452')
rows=json.loads((w/'original.json').read_bytes())
lines=iter((w/'plain.txt').read_text().splitlines())
summary={}
for k,row in enumerate(rows):
    for lane,side in [('raw','server'),('legacy','server'),('client','client'),('typed','client')]:
        entry=summary.setdefault(lane,dict(original=0,transforms=0,sequence=[],hit=[]))
        expected=row[side]
        slots=[e[1] for e in expected['events'] if e[0]=='transform']
        idx,tag,f,h,a,s,*calls=next(lines).split()
        assert int(idx)==k and tag==lane
        entry['original']+=len(slots)
        entry['transforms']+=len(calls)
        if list(map(int,calls))!=slots:entry['sequence'].append(row['name'])
        if [float(f),int(h),int(a),int(s)]!=expected['hit']:entry['hit'].append(row['name'])
assert next(lines)=='PASS' and next(lines,None)==None
assert summary=={
    'raw':dict(original=21,transforms=21,sequence=['sector_miss','allsolid'],hit=['sector_miss']),
    'legacy':dict(original=21,transforms=23,sequence=['fit','native_actor','sector_miss','allsolid'],hit=['native_actor','sector_miss']),
    'client':dict(original=21,transforms=35,sequence=['support','fit','full','corpse','native_actor','coarse_body','inline_bit','worldbit'],hit=['corpse','native_actor','coarse_body','inline_bit','worldbit']),
    'typed':dict(original=21,transforms=21,sequence=[],hit=[])}
assert rows[13]['server']['hit']==[.25,9,0,1] and rows[13]['client']['hit']==[.25,9,0,0]
assert rows[5]['server']['hit'][1]==rows[6]['server']['hit'][1]==2047 and rows[7]['server']['hit'][1]==6
assert len(rows)==18
maps=json.loads((w/'world.json').read_bytes())
measure=json.loads((w/'observed.json').read_bytes())
assert len(maps)==33 and len(measure)==7
assert not any(x['surfaces']['lifted'] or x['brushes']['occupancy'] or x['surfaces']['occupancy'] for x in maps.values())
for key,entry in maps.items():
    n=sum(v for _,v in entry['brushes']['lifted'])
    if n:assert key in measure
    if key in measure:assert measure[key]['queries']==4*n
totals={key:sum(row[key] for row in measure.values()) for key in next(iter(measure.values()))}
assert totals==dict(world=27,inline=79,support_diff=97,hull_diff=85,support_hits=97,hull_hits=85,queries=424),totals
print('raw, legacy, client, typed',*[entry['transforms'] for entry in summary.values()])
print(totals)
