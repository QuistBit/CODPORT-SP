"""Verify retained inputs, six passages and a small clock-only inference."""
import hashlib
import json
from pathlib import Path
import re
import sys

if not __debug__:
    raise RuntimeError("Enable assertions")
it, log = map(Path, sys.argv[1:])
pins = json.loads(Path(__file__).with_name('inputs.json').read_bytes())
files = {}
for name, digest in pins.items():
    path = (log if name == 'console.log' else it/name if name == 'intervals.json'
            else it/'candidate-src/src/game/gsc_host'/name)
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest, name
    files[name] = data
summary = json.loads(files['intervals.json'])
assert summary['sha256'] == pins['console.log']
assert {g['owner']['slot'] for g in summary['groups']} == {536,537}

expected = {
    18200:(341,914,6,1,'3f7ffff3',[3269,3270,3272,3273,3278]),
    20700:(391,913,7,2,'3f7ffffa',[3376,3377,3379,3380,3385]),
    24700:(471,912,8,3,'3f7ffff5',[3548,3549,3550,3551,3553]),
}
records = {t:[] for t in expected}
for line, raw in enumerate(files['console.log'].splitlines(),1):
    m = re.search(rb'\[(?:E0641 )?(X01|EVENT|QUEUE|CONTROL|FAIL)\] (.*)', raw)
    if not m:
        continue
    r = dict(re.findall(r'(\w+)=(\S+)', m[2].decode('ascii')))
    t = int(r['t'])
    if t in records and r.get('slot')=='178':
        records[t].append((line,m[1].decode(),r))

for t,(frame,node,row,reg,old,lines) in expected.items():
    pairs = records[t]
    terminal = t==24700
    assert [i for i,k,r in pairs]==lines
    assert [k for i,k,r in pairs]==['EVENT','X01','EVENT' if terminal else 'QUEUE',
                                      'X01','FAIL' if terminal else 'CONTROL']
    first,a,middle,b,last = [r for i,k,r in pairs]
    for j,c in enumerate([a,b]):
        assert [int(c[k]) for k in ('epoch','birth','lease','tree')]==[1]*4
        assert [int(c[k]) for k in ('frame','node','source','row','pass','resume','index')]==[
            frame,node,node,row,j,1-j,0]
        assert c['old']==old and c['from']==(old if not j else '3f800000')
        assert c['to']=='3f800000' and c['dt']=='3d4ccccd'
    assert a['count']=='1' and int(a['leaf'])==node and int(a['reg'])==reg
    assert first['payload']=='end' and first['wakes']=='3' and first['status']=='1'
    assert b['used']==b['dt'] and b['leaf']==b['payload']=='0'
    assert int(b['count'])==terminal
    if terminal:
        assert b['queued']=='0' and (b['reg'],b['token'])==(a['reg'],a['token'])
        assert b['cur']==b['next']=='5'
        assert (middle['payload'],middle['wakes'],middle['status'])==('end','0','1')
        assert (last['phase'],last['select'])==('prefix','21')
    else:
        assert int(b['queued'])==int(middle['old'])==node and int(middle['frame'])==frame
        assert b['reg']==b['token']=='0' and b['cur']==b['next']=='-1'
        assert last['change']=='1' and int(last['frame'])==frame
    print(t,frame,node,'pass1 count',b['count'],'phase 1 -> 1')

# Abstract guard test, no game code. Perturb one unobserved scalar at a time.
def tail(game_delta, next_note, face_identity, snapshot_identity):
    return not game_delta and not next_note and face_identity==snapshot_identity
assert tail(0,0,1,1)
for variant in ((1,0,1,1),(0,1,1,1),(0,0,1,2)):
    assert not tail(*variant)
print('PASS: 11 input hashes, 15 records, 4 abstract guard cases')
