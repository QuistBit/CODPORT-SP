"""Evaluate the original comparison gates on retained A46/A38 outputs. A failed gate stays failed."""
import runpy,hashlib,sys,json,zipfile
from pathlib import Path
if not __debug__ or not sys.flags.isolated:raise RuntimeError('use python -I -B')
w=Path('build/native-game-runtime/iteration-0658')
here=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def seal(p):return pin(p.read_bytes())
def tool(k,expected):
    p=here/k
    assert pin(p.read_bytes().replace(b'\r\n',b'\n'))['sha256']==expected
    return runpy.run_path(str(p))
def write(path,result):
    raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    if __name__=='__main__' and not (w/path).exists():
        with (w/path).open('xb') as f:f.write(raw)
    assert (w/path).read_bytes()==raw and (here/path).read_bytes().replace(b'\r\n',b'\n')==raw
old=read(here/'REVIEW.json')['inputs']['47']['files']['report.py']
a47=tool('audio-a47/report.py',old['sha256'])
a49=tool('audio-a49/analyze.py','0362b7e0354016ca1274646d60087779de2272652ccd67f89240bc28754333a4')
reader=w/'profile46-v2.pyz'
api=a49['install'](reader)
assert seal(reader)['sha256']==a47['ARCHIVE']==a49['ARCHIVE']
import verify46
with zipfile.ZipFile(reader) as z:
    assert z.read('verify46.py')==(here/'audio-a46/verify46.py').read_bytes().replace(b'\r\n',b'\n')
results=[]
summaries=[]
native=[]
for i,side in enumerate(('baseline','candidate')):
    p=w/side
    entry=read(p/'ENTRY.json')
    for f in ('full38.json','full46.json'):
        assert entry['private_hashes'][f]==seal(p/f)
    r=read(p/'full46.json')
    d=read(p/'full38.json')
    assert entry['side']==side and r['A46']['variant']==i
    assert r['interval']==entry['private_hashes']['console.log']['sha256']==d['interval_sha256']
    s=a47['summarize'](r)
    assert s['profile_request_span_match'] and not s['aim_observed']
    assert set(s['lanes'])=={'frame/pass','update/pass'}
    assert set(r['A46']['generations'])==set(entry['measures']['owners'])
    assert set(r['A46']['groups'])=={lane+'/'+slot+'/pass' for lane in ('frame','update')for slot in r['A46']['generations']}
    for name,x in r['A46']['groups'].items():
        assert x['transactions']==x['all_three'] and x['calls']==x['transactions']*3==x['allocations']==x['inner_ok']
        assert x['requested_bytes']==x['allocations']*66496
        assert x['input_bytes']==x['output_bytes']==x['calls']*(32 if i else 66496)
        assert not any(x[k] for k in ('no_calls','invalid','goal_failed','allocation_failures','sync'))
        if name.startswith('update/'):assert x['transactions']==4
    s['groups']=r['A46']['groups']
    s['order_digest']=r['A46']['order']
    s['totals']={k:sum(row[k] for row in s['lanes'].values()) for k in s['lanes']['frame/pass']}
    assert s['totals']['copied']==s['bytes']
    s['bytes_per_inner']=s['bytes']//s['totals']['calls']
    assert s['bytes_per_inner']==(64 if i else 132992)
    results.append(r)
    summaries.append(s)
    n=a49['report'](api,r,d)
    assert n['measured'] and n['game_span'] and not n['session']['blocked']
    native.append(n)
    print(side,s['totals']['transactions'],s['totals']['calls'],s['bytes'],s['order_digest'],n['session']['completed'])
left,right=(r['A46']for r in results)
assert left['epoch']==right['epoch'] and left['generations']==right['generations']
assert set(left['groups'])==set(right['groups'])
different={}
for name,x in left['groups'].items():
    y=right['groups'][name]
    gap={k:[x[k],y[k]] for k in x if x[k]!=y[k]*(2078 if k in ('input_bytes','output_bytes') else 1)}
    if gap:different[name]=gap
reason=[]
if different:reason.append('group_counts')
if left['order']!=right['order']:reason.append('order_digest')
try:
    paired=verify46.compare(left,right)
except AssertionError:
    assert reason
    verdict=dict(accepted=False,reasons=reason,changed_groups=different,matched_observed_native_work=[],logical_difference=None)
else:
    assert not reason
    out=a49['compare'](*native,results)
    assert out['map_bytes']==paired
    verdict=dict(accepted=True,reasons=[],changed_groups={},**out,logical_difference=paired['logical_difference'])
verdict['native_spans']={}
x,y=(r['spans_nonadditive'] for r in native)
for k in sorted(x.keys()|y.keys()):
    why=[]
    if k not in x or k not in y:why.append('not_in_both')
    elif x[k]['blocked'] or y[k]['blocked']:why.append('incomplete')
    else:
        why.extend(field for field in ('bounds','route_work','native_work') if x[k][field]!=y[k][field])
        if native[0]['session']['immediate']!=native[1]['session']['immediate']:why.append('immediate')
    if not verdict['accepted']:why.append('A46')
    assert (not why)==(k in verdict['matched_observed_native_work'])
    verdict['native_spans'][k]=why
print('comparison',verdict['accepted'],reason,verdict['matched_observed_native_work'])
write('ACCOUNTING.json',dict(archive=seal(reader),runs=summaries,comparison=verdict,
      limit='Only completed calls are normalized. No allocation change. Unmatched inputs give no timing verdict.'))
write('NATIVE.json',dict(reports=native,observed_matches=verdict['matched_observed_native_work']))
