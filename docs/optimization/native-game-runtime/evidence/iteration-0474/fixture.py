from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0474')
ev=Path('docs/optimization/native-game-runtime/evidence')
base=ev/'iteration-0463'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
def get(name):
    raw=(base/name).read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((base/'MANIFEST.json').read_bytes())['files'][name]
    return raw
for name in ['session_probe.c','inspect.c']:put(name,get(name))
p=get('probe.c').decode()
shared=p[:p.index('static int gscTestBusy')]+p[p.index('static uint64_t cod1EntityEpoch'):p.index('void G_Printf')]
shared+=p[p.index('GscRuntime *runtime_for_probe'):p.index('static GscCombatEventTicket capture')]
shared+=p[p.index('static int field('):p.index('static void compare')]
put('shared.inc',shared.encode())
put('footer.inc',p[p.index('#include "gsc_postcohort_private.h"'):].encode())
prior=w.parent/'iteration-0463'
raw=(prior/'session_fixture.inc').read_bytes()
mapping=json.loads((prior/'plain-inputs.json').read_bytes())
assert pin(raw)==next(v for k,v in mapping.items() if k.endswith('/session_fixture.inc'))
assert pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())==json.loads((base/'BUILD_INPUTS.json').read_bytes())['components']['plain']['inputs']
put('session_fixture.inc',raw)
rows=json.loads((w/'REFERENCE.json').read_bytes())['cases']
lines=[str(len(rows))]
for r in rows:
    fields=[*r['trajectory'],*r['current'],*r['published'],int('link:0x2004e68f' in r['calls'])]
    lines.append(' '.join(map(str,fields)))
put('outer.txt',('\n'.join(lines)+'\n').encode())
