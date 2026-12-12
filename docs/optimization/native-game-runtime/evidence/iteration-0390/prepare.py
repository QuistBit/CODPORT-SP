"""Layer on the exact E0390 disposable source tree. No checkout writes."""
from pathlib import Path
import shutil
base=Path('build/native-game-runtime/iteration-0388/candidate-src')
work=Path('build/native-game-runtime/iteration-0390')
target=work/'candidate-src'
e=Path(__file__).resolve().parent
def stage(path,data):
    if path.exists():
        if path.read_bytes()!=data:
            raise SystemExit(f"Preserving different local file {path}")
    else:
        path.write_bytes(data)
if not target.exists():
    shutil.copytree(base,target)
p=Path('src/game/gsc_host')
def edit(name,changes):
    data=(base/p/name).read_bytes()
    sep='\r\n' if b'\r\n' in data else '\n'
    s=data.decode().replace('\r\n','\n')
    for a,b in changes:
        assert s.count(a)==1,a
        s=s.replace(a,b)
    stage(target/p/name,s.replace('\n',sep).encode())
edit('g_cod1_actor_xanim.inc',[
    ('static void ActorXAnimRetire(unsigned index) {','static void ActorReserveRetire(unsigned index);\nstatic void ActorXAnimRetire(unsigned index) {'),
    ('    C1XAnimDestroy(&owner->tree);','    ActorReserveRetire(index);\n    C1XAnimDestroy(&owner->tree);'),
    ('    uint64_t resources;', '    uint64_t resources, reserveFrame;'),
    ('static int ActorXAnimCommitCommand(C1ActorXAnimCommand *edit) {','static int ActorReserveCommitCommand(C1ActorXAnimCommand *edit);\nstatic int ActorXAnimCommitCommand(C1ActorXAnimCommand *edit) {'),
    ('        !C1XAnimApply(&edit->tx)) return 0;', '        !ActorReserveCommitCommand(edit)) return 0;'),
    ('/* Apply retains the ordinal journal', '#include "g_cod1_actor_reserve.inc"\n\n/* Apply retains the ordinal journal')
])
edit('g_cod1_actor_generic_host.inc',[
    ('static int ActorGenericPrivate(const void *p,size_t n) {\n unsigned i;if(', 'static int ActorGenericPrivate(const void *p,size_t n) {\n unsigned i;if(ActorReservePrivate(p,n)||'),
    (' ActorSharedDObjReset();',' ActorReserveClear();\n ActorSharedDObjReset();')
])
edit('g_cod1_actor_face_frame.inc',[
    ('static int ActorXAnimFrameCommit(', (e/'reserve_clock.inc').read_text()+'\nstatic int ActorXAnimFrameCommit(')
])
stage(target/p/'g_cod1_actor_reserve.inc',(e/'g_cod1_actor_reserve.inc').read_text().encode())
def fragment(name,start,end):
    data=(target/p/name).read_text()
    i=data.index(start)
    return data[i:data.index(end,i)]
parts=[fragment('g_cod1_actor_registry.inc','static inline int ActorOverlap','static int ActorArguments'),
       fragment('g_cod1_actor_generic_host.inc','typedef struct {c1afl14State_t flags','#include "g_cod1_actor_pose_read.h"'),
       fragment('g_cod1_actor_notify_names.inc','static const char actorGenericEmptyName','static int ActorGenericNamesEqual'),
       fragment('g_cod1_actor_generic_host.inc','static C1GARecord cod1GenericActors','static c1ago14Prepared_t'),
       fragment('g_cod1_actor_generic_host.inc','static c1agf14Topology_t cod1GenericTopology','static GscAnimationCatalogEntry'),
       fragment('g_cod1_actor_generic_host.inc','static uint64_t cod1GenericEpoch','/* One map-owned bank'),
       '#include "gsc_host/g_cod1_actor_xanim.inc"\n',
       fragment('g_cod1_actor_face_frame.inc','static void ActorXAnimFrameMirror','static int ActorXAnimFrameCommit')]
stage(work/'reserve_bodies.inc',('\n'.join(parts)).encode())
for name in ['reserve_probe.c','build_reserve.cmd']:
    if e!=work.resolve() and (e/name).exists():
        # PowerShell wrote the final line terminator separately in both fixtures.
        stage(work/name,(e/name).read_text().rstrip('\n').encode()+b'\r\n')
