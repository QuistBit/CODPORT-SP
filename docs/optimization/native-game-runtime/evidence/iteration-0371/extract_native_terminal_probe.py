"""Build the GAME flight and terminal witness using the paired ENGINE codec."""
from pathlib import Path
import shutil

stage=Path(__file__).resolve().parent
game=stage/"candidate-src/src/game"
evidence=Path.cwd()/"docs/optimization/native-game-runtime/evidence"
earlier=evidence/"iteration-0369"
extract=earlier/"extract_native_bounce_probe.py"
exec(compile(extract.read_text(encoding="utf-8"),str(extract),"exec"),{"__file__":str(__file__)})
shutil.copyfile(earlier/"native_bounce_cases.inc",stage/"native_bounce_cases.inc")

math=(game/"q_math.c").read_text(encoding="utf-8")
bodies=stage/"bounce_dependencies.inc"
text=bodies.read_text(encoding="utf-8")
for name in ("void ByteToDir(", "vec_t VectorNormalize("):
    a=math.index(name)
    b=math.index("\n}\n",a)+3
    text+="\n"+math[a:b]
bodies.write_text(text+"\nvec3_t vec3_origin={0};\n",encoding="utf-8",newline="\n")
utils=(game/"g_utils.c").read_text(encoding="utf-8")
a=utils.index("void G_AddEvent(")
b=utils.index("\n}\n",a)+3
add=utils[a:b].replace("void G_AddEvent(","static void OriginalAddEvent(",1)
(stage/"terminal_game_event.inc").write_text(add,encoding="utf-8",newline="\n")
actor=(game/"gsc_host/g_cod1_actor_grenade.inc").read_text(encoding="utf-8")
bodies=actor[actor.index("static int ActorGrenadeObserverCurrent("):]
for name in ("G_Cod1ActorGrenadeClearObserved","G_Cod1ActorGrenadeHasBounceObservers"):
    bodies=bodies.replace(name,"Test"+name)
(stage/"terminal_actor_observer.inc").write_text(bodies,encoding="utf-8",newline="\n")
p=stage/"location_game_probe.c"
text=p.read_text(encoding="utf-8")
client=(stage/"candidate-src/src/cgame/cg_cod1_grenade_feedback.h").read_text(encoding="utf-8")
a=client.index("void CG_Cod1GrenadeTerminal(")
b=client.index("\n}\n",a)+3
(stage/"terminal_client_receive.inc").write_text(client[a:b],encoding="utf-8",newline="\n")
assert """case EV_COD1_GRENADE_TERMINAL:
        CG_Cod1GrenadeTerminal(es,position);
        break;""" in (stage/"candidate-src/src/cgame/cg_event.c").read_text(encoding="utf-8")


def replace(old,new):
    global text
    assert text.count(old)==1,old
    text=text.replace(old,new,1)


replace('#include "g_cod1_entity_host.h"','#include "g_cod1_entity_host.h"\n#include "candidate-src/src/qcommon/qcommon.h"')
replace('#include "candidate-src/src/game/g_cod1_native_grenade_bounce.inc"',
        '#include "candidate-src/src/game/g_cod1_native_grenade_bounce.inc"\n'
        '#include "candidate-src/src/game/g_cod1_native_grenade_terminal.inc"\n'
        '#include "candidate-src/src/game/g_cod1_native_grenade_step.inc"')
replace("static GscEntityRef live,targetRef;","""static GscEntityRef live,targetRef,launcherRef;
static qboolean terminalWitness;
static int TerminalReply(const cod1LocationTraceRequest_t *,cod1LocationTraceResult_t *);
static void TerminalObservePoint(void);
static void TerminalObserveLink(gentity_t *);""")
replace("if (!ref || !ref->epoch || (ref->slot!=live.slot && ref->slot!=targetRef.slot))",
        "if (!ref || !ref->epoch || (ref->slot!=live.slot && ref->slot!=targetRef.slot && ref->slot!=launcherRef.slot))")
replace("current=ref->slot==live.slot ? &live : &targetRef;",
        "current=ref->slot==live.slot ? &live : ref->slot==targetRef.slot ? &targetRef : &launcherRef;")
replace("    if (moveWitness) MoveObserveMedium();","    if (terminalWitness) TerminalObservePoint();\n    if (moveWitness) MoveObserveMedium();")
replace("    if (moveWitness) return MoveReply(request,out);",
        "    if (terminalWitness) return TerminalReply(request,out);\n    if (moveWitness) return MoveReply(request,out);")
replace('#include "native_bounce_cases.inc"',
        '#include "native_bounce_cases.inc"\n#include "native_terminal_cases.inc"')
replace("    syscall=observe;",
        '    syscall=observe;\n    if (argc==2 && !strcmp(argv[1],"--terminal")) {\n'
        '        TerminalTest();\n        return 0;\n    }')
p.write_text(text,encoding="utf-8",newline="\n")
p=stage/"native_grenade_move_cases.inc"
body=p.read_text(encoding="utf-8")
old="void trap_LinkEntity(gentity_t *entity) {\n    assert(entity==g_entities+SLOT);"
assert body.count(old)==1
p.write_text(body.replace(old,"""void trap_LinkEntity(gentity_t *entity) {
    if (terminalWitness) {
        TerminalObserveLink(entity);
        return;
    }
    assert(entity==g_entities+SLOT);""",1),encoding="utf-8",newline="\n")
p=stage/"native_bounce_cases.inc"
body=p.read_text(encoding="utf-8")
a=body.index("gentity_t *G_Spawn(void)")
p.write_text(body[:a],encoding="utf-8",newline="\n")
