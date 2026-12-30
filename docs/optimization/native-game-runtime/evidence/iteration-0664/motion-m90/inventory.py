"""Audit E0665 read sites, cross-check exact measured phase counts."""
import re
import sys
import subprocess
from pathlib import Path
from collections import Counter
import json
from stage import digest, m89, source, FRAME

if not __debug__:
    raise RuntimeError('Assertions required')
src = m89['SRC']
assert subprocess.check_output(['git', 'rev-parse', m89['BASE']+':src']).decode().strip() == src
raw = Path(sys.argv[1]).read_bytes()
assert digest(raw) == '3932fb2487cd934fc72338e3288f0daee5a3fe3d676b68eb409c721cc0be3b23'
c = json.loads(raw)
assert c['valid_input'] and c['A40']['complete_emission']
profile = Path(sys.argv[2]).read_bytes()
assert digest(profile) == '0b0b9947484262c7bd70058f49fd3f5f243047debc1a194b6b90b7ac4d044362'
start = 'static int GscTestNativeFrameAdvance('
body = profile.decode().split(start)[1]
body = body.replace('GscVehicleSessionAdvance(now,advanced,expired,','GscVehicleSessionAdvance(now,advanced,')
assert [x.strip() for x in body.splitlines() if x.strip().startswith(('A29Lane=', 'profilePart.source42='))] == [
    'A29Lane=gscFrameCursor.nativeStage==NATIVE_EXCLUSIVE?3:2;', 'A29Lane=0;', 'profilePart.source42=(unsigned)stageAtStart;']
assert [x for x in body.splitlines() if not x.strip().startswith(('A29Lane=', 'profilePart.source42='))] == source(FRAME).decode().split(start)[1].splitlines()
rows = c['records']['native']
assert len(rows) == len(c['A42']['rows']) == 421
grid = []
for r, h in zip(rows, c['A42']['rows']):
    assert (r['first'], r['last']) == (h['first'], h['last'])
    assert r['calls'] == r['ticks'] and not (r['paused'] or r['failed'])
    assert len(h['stages']) == 7 and 'triggers' in h['stages']
    assert all(v['calls'] == r['ticks'] and not (v['paused'] or v['failed']) for v in h['stages'].values())
    grid.extend([r['first'] + 50*i for i in range(r['ticks'])])
    assert grid[-1] == r['last']
assert grid == list(range(1000,106001,50))
print('native/trigger visits', len(grid), 'paired reads on normal success', 2*len(grid))
refs = subprocess.check_output(['git','grep','-nE',r'gsc_session_snapshot[[:space:]]*\(',src,'--','game']).decode().splitlines()
assert len(refs)==56
rx = re.compile(r'(?m)^[ \t]*(?:(?:static|inline|extern|const|unsigned|struct|__inline)[ \t]+)*\w+[ \t*]+(\w+)\s*\([^{};]*\)\s*\{')
totals = Counter()
for name in sorted(set(l.split(':')[1] for l in refs)):
    if name in ('game/cod1_gsc/gsc_session.c','game/cod1_gsc/gsc_session.h'):
        continue
    text = source('src/'+name).decode('utf8')
    text = re.sub(r'(?s)/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                  lambda m: '\n'*m.group().count('\n'), text)
    for m in re.finditer(r'\bgsc_session_snapshot\s*\([^,]+,\s*&(\w+)\s*\)',text):
        fn = list(rx.finditer(text[:m.start()]))[-1]
        depth = 1
        for brace in re.finditer('[{}]',text[fn.end():]):
            depth += 1 if brace.group()=='{' else -1
            if depth==0:
                break
        assert depth==0
        body = text[fn.end():fn.end()+brace.start()]
        lineno = text.count('\n',0,m.start())+1
        fields = set(re.findall(r'\b'+m[1]+r'\.(\w+(?:\[0\])?)',body))
        if fn[1]=='GscTestInitPhase':
            fields = {'session_id','state'} if lineno==1947 else {'session_id','state','busy','has_program','has_runtime'}
            if lineno==1310:
                assert 'GscTestEarlyConsume(&snapshot' in body
        if fn[1]=='GscTestNativeFrameAdvance':
            fields = {'session_id','busy','error[0]'} | ({'state'} if lineno==172 else {'last_host_ms','origin_host_ms','logical_ms'})
        assert fields
        unsupported = fields - {'session_id','state','busy','error[0]','origin_host_ms','last_host_ms','logical_ms'}
        result = 'FULL' if unsupported else 'M89' if fn[1]=='G_Cod1GscActorReadPhase' else 'M90' if fn[1]=='GscTestNativeFrameAdvance' else 'fields'
        totals[result] += 1
        print(result,Path(name).name+':'+str(lineno),fn[1],','.join(sorted(fields)))
assert sum(totals.values())==54
print(dict(totals))
