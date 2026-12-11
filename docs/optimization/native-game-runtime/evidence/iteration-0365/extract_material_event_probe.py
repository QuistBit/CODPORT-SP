"""Extract the already compiled material-event boundaries for the wire witness."""
from pathlib import Path
import shutil

stage=Path(__file__).resolve().parent
repo=Path.cwd()
evidence=repo/"docs/optimization/native-game-runtime/evidence"
previous=evidence/"iteration-0364"
extract=previous/"extract_grenade_move_probe.py"
exec(compile(extract.read_text(encoding="utf-8"),str(extract),"exec"),{"__file__":str(__file__)})

shutil.copyfile(previous/"native_grenade_move_cases.inc",stage/"native_grenade_move_cases.inc")
src=stage/"candidate-src/src"
client=(src/"cgame/cg_cod1_impacts.h").read_text(encoding="utf-8")
a=client.index("void CG_Cod1MaterialImpact(")
b=client.index("void CG_Cod1ImpactInfo_f(",a)
(stage/"material_client_receive.inc").write_text(client[a:b],encoding="utf-8",newline="\n")
event=(src/"cgame/cg_event.c").read_text(encoding="utf-8")
assert "case EV_COD1_MATERIAL_IMPACT:\n        CG_Cod1MaterialImpact(es);\n        break;" in event
game=(src/"game/g_utils.c").read_text(encoding="utf-8")
a=game.index("void G_SetOrigin(")
b=game.index("\n}\n",a)+3
(stage/"material_game_origin.inc").write_text(game[a:b]+"\n",encoding="utf-8",newline="\n")

probe=stage/"location_game_probe.c"
text=probe.read_text(encoding="utf-8")
def splice(old,new):
    global text
    assert text.count(old)==1,old
    text=text.replace(old,new,1)

splice('#include "g_cod1_entity_host.h"',
       '#include "g_cod1_entity_host.h"\n#include "candidate-src/src/qcommon/qcommon.h"')
splice("static GscEntityRef live,targetRef;","static GscEntityRef live,targetRef,packetRef;")
splice("if (!ref || !ref->epoch || (ref->slot!=live.slot && ref->slot!=targetRef.slot))",
       "if (!ref || !ref->epoch || (ref->slot!=live.slot && ref->slot!=targetRef.slot && ref->slot!=packetRef.slot))")
splice("current=ref->slot==live.slot ? &live : &targetRef;",
       "current=ref->slot==live.slot ? &live : ref->slot==targetRef.slot ? &targetRef : &packetRef;")
splice("int G_Cod1EntityCapture(const gentity_t *entity,GscEntityRef *out) {",
       """int G_Cod1EntityCapture(const gentity_t *entity,GscEntityRef *out) {
    if (packetRef.epoch && entity==g_entities+packetRef.slot) {
        *out=packetRef;
        return 1;
    }""")
splice('#include "native_grenade_move_cases.inc"',
       '#include "native_grenade_move_cases.inc"\n#include "material_event_cases.inc"')
splice("    syscall=observe;","    syscall=observe;\n    if (argc==2 && !strcmp(argv[1],\"--material\")) {\n"
       "        MaterialTest();\n        return 0;\n    }")
probe.write_text(text,encoding="utf-8",newline="\n")

cases=stage/"native_grenade_move_cases.inc"
body=cases.read_text(encoding="utf-8")
old="void trap_LinkEntity(gentity_t *entity) {\n    assert(entity==g_entities+SLOT);"
assert body.count(old)==1
body=body.replace(old,"""static void MoveEventLink(gentity_t *);
void trap_LinkEntity(gentity_t *entity) {
    if (entity!=g_entities+SLOT) {
        MoveEventLink(entity);
        return;
    }""")
cases.write_text(body,encoding="utf-8",newline="\n")
