"""Cross-check published observations without requiring retail binaries or regenerating them."""
from pathlib import Path
import hashlib,json
e=Path(__file__).resolve().parent
def read(n):return json.loads((e/n).read_bytes())
r=read('original.json')
p=read('PORT.json')
assert p['experiment']==r['experiment']=='E0443' and p['candidate']=='E0442'
assert p['tree']['sha256']=='73dbc9545ae7a6e6cd878efebef6f3e75ea3aa5c2673cab01f5b1abd5998c5a1' and p['source_count']==1912
assert len(p['sources'])==14 and sum(len(v['locations']) for v in p['sources'].values())==48
for path,h in r['helpers'].items():
    assert hashlib.sha256(Path(path).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==h,path
d=Path('docs/optimization/native-game-runtime/evidence')
prev=json.loads((d/'iteration-0440/original.json').read_bytes())
assert r['game']==prev['game'] and r['engine']==prev['engine'] and r['samples']==prev['matched_tape']['sha256']
assert r['widths']=={'0x4':8,'0x70':24,'0x364':0,'0x368':0,'0x36c':0}
assert [b['mode'] for b in r['actual_ps']]==[c['mode'] for c in prev['cases']]==[1,1,5,1,5,1,1]
assert all(x['ps_equal'] for x in r['actual_ps'])
assert len(r['message_bits'])==37 and (min(r['message_bits']),max(r['message_bits']))==(228,779)
assert r['summary']==dict(cases=22,snapshot_ok=37,stale_or_invalid=2,movement_calls=20,ring_reads=1342,
    ps_bytes=29664,prediction_copies=59,trap251=15,command_words=66)
rows=r['rows']
by={x['case']:x for x in rows}
assert len(rows)==len(by)==22
assert sum(x['from_GAME'] for x in rows)==2
assert 2*sum(x['refresh'] and not x['from_GAME'] for x in rows)+len(r['actual_ps'])==37
for x in rows:
    assert x['trap251']==int(x['predicted']==1 and not (x['mask']&0x2c000))
    if x['newest']:
        assert x['modeB']==x['predicted'] and x['reads']==67 and x['movement_calls']==1
        assert len(x['ps_copy_sites'])==2+int(x['modeB'] in (1,5))+int(x['cold'])
    else:
        assert x['reads']==1 and x['movement_calls']==0 and not x['ps_copy_sites']
for field,key in [('reads','ring_reads'),('movement_calls','movement_calls'),('trap251','trap251'),('command_words_checked','command_words')]:
    assert sum(x[field] for x in rows)==r['summary'][key]
assert sum(len(x['ps_copy_sites']) for x in rows)==59
assert by['dead']['fraction']==.5 and by['dead']['trap251']==0
assert by['repeat']['refresh']==False and by['repeat']['trap251']==1
assert by['no-latest-after-linked']['trap251']==1
assert by['no-latest-free-baseline']['trap251']==0
assert by['early']['fraction']==-.2 and by['late']['fraction']==1.2
assert by['equal']['fraction']==by['reverse']['fraction']==None
assert by['wrap']['synthetic_angles']==[180,-180,20] and by['exact']['synthetic_angles']==[90,-90,180]
print('E0443 PASS',r['summary'])
