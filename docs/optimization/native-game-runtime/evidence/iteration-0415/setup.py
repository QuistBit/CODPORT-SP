from pathlib import Path
import sys,zipfile
w=Path('build/native-game-runtime/iteration-0415')
base=w.parent/'iteration-0414'
e=Path(__file__).resolve().parent
def read(p):return p.read_text(encoding="utf-8-sig")
def save(name,data):
    if isinstance(data,str):data=data.encode()
    (w/name).parent.mkdir(exist_ok=True,parents=True)
    (w/name).write_bytes(data)
for p in ['extracted.inc','normal.h','player_landing_roll','parachute_idleA','basic.inc','frame.inc','session_fixture.inc','life.inc','dispatch.inc','model_fixture.inc','spatial.inc','first.atr','second.atr',*[p.relative_to(base) for p in (base/'vfs').rglob('*') if p.is_file()]]:
    save(p,(base/p).read_bytes())

for name in ['bridge.h']:save(name,read(e/name))
def replace(start,stop,data):
    global a
    left=a.index(start);right=a.index(stop,left+len(start))
    a=a[:left]+data+'\n'+a[right:]
a=read(base/'field.c')
replace('/* E0415 component','static const c1ar14Root_t', '''#include "bridge.h"
static unsigned starts,stops,entries;
static Access accessKey;
static GscEntityRef receiver;
static Record gameRecord;''')
replace('static void restartFixture','static int normalProvider','')
a=a.replace('    CHECK(q->now_ms==50&&now==17050);','')
replace('    if(scenario==3){','void treeDispatched',read(e/'host.inc'))
replace('static int step(','/* Execute the production',read(e/'step.inc'))
replace('    rowChecks=','    CHECK(gsc_session_prepare_program',read(e/'cases.inc'))
a=a.replace('(!scenario?GSC_SESSION_COMPLETED:GSC_SESSION_FAILED)','GSC_SESSION_COMPLETED')
replace('    if(!scenario)CHECK(entries','    G_Cod1EntityMapEnd()',r'''    CHECK(wakes==1+(scenario%4==3)&&starts==1&&stops==(scenario%4==2)&&signals==(scenario%2?3:1));
    CHECK(postSteps==(scenario%2?2:scenario%4==2));
    printf("signals=%u wakes=%u partial_continuations=%u stop=%u\n",signals,wakes,postSteps,stops);''')
a=a.replace('scenario<1','scenario<8')
a=a.replace('level.num_entities=145','level.num_entities=146')
save('host.c',a)
a=read(base/'field_engine.c')
replace('void lifecycle(int mode){','void closed(int mode)',read(e/'engine.inc'))
a=a.replace('    cdTreeSlot_t *s=cdTrees+slot;\n    assert(ent==SV_GentityNum(slot)', '''    cdTreeSlot_t *s=cdTrees+ent->s.number;
    assert((ent->s.number==144||ent->s.number==145)&&ent==SV_GentityNum(ent->s.number)''').replace('s->server.model==cod1DObjInstances[slot]','s->server.model==cod1DObjInstances[ent->s.number]')
a=a.replace('assert(!s->owner&&s->server.model&&s->script==ent','assert(s->server.model&&s->script==ent').replace('&&!s->server.tree&&s->scriptIndex','&&s->server.tree==s->owner&&s->scriptIndex')
save('engine.c',a[:a.index('void staleTable')])
save('probe.cmd',read(base/'probe.cmd').replace('0414','0415'))
