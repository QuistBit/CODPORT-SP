"""Install typed QPC scope wrappers in the isolated x86 observer inputs.

The callback ABI is C1SPPerfEvent(code, +1/-1, actorSlot, actualWireVersion).
An event pair spans the entire original function, including its early exits.
Pass the root containing src and one TU as a forward-slash relative path.
"""
from dataclasses import dataclass
import json
from pathlib import Path
import re


GAME = "src/game/gsc_host/g_cod1_entity_host.c"
ENGINE = "src/server/sv_world.c"
CGAME = "src/cgame/cg_ents.c"
UNITS = (ENGINE, GAME, CGAME)
DYNAMIC = r"""
/* Put after the TU's system headers. The declaration fallback is for the
 * normal GAME/CGAME builds which use opaque Win32 handles. */
#ifndef _WINDOWS_
__declspec(dllimport) void *__stdcall GetModuleHandleA(const char *);
typedef int (__stdcall *SPCostNativeProc)(void);
__declspec(dllimport) SPCostNativeProc __stdcall GetProcAddress(void *,const char *);
#endif
static void SpCostMark(int code,int edge,int actor,int wire) {
    typedef void (__cdecl *spcostFn)(int,int,int,int);
    static spcostFn mark;
    static int looked;
    if(!looked) {
        mark=(spcostFn)GetProcAddress(GetModuleHandleA(0),"C1SPPerfEvent");
        looked=1;
    }
    if(mark)mark(code,edge,actor,wire);
}
"""

@dataclass(frozen=True)
class Target:
    name: str
    typ: str
    args: str
    code: str
    actor: str
    wire: str

def wrap(src, t):
    # Match only the definition. Do not rename the public symbol or its prototypes.
    pattern = re.compile(r"^(?P<storage>static\s+)?"+re.escape(t.typ)+r"\s*"+re.escape(t.name)+
                         r"\s*\((?P<params>[^{};]*)\)\s*\{",re.M)
    hit=list(pattern.finditer(src))
    if len(hit)!=1: raise ValueError(f"Expected one definition of {t.name}, found {len(hit)}")
    m=hit[0];params=m['params'];storage=m['storage'] or "";inner="SpCostInner_"+t.name
    call=f"{inner}({t.args})"
    decl="" if t.typ=="void" else f"{t.typ} value;"
    invoke=call+";" if t.typ=="void" else "value="+call+";"
    end="" if t.typ=="void" else "return value;"
    replacement=f"""static {t.typ} {inner}({params});
{storage}{t.typ} {t.name}({params}) {{
    int spCostCode={t.code},spCostSlot={t.actor},spCostWire={t.wire};
    {decl}
    SpCostMark(spCostCode,1,spCostSlot,spCostWire);
    {invoke}
    SpCostMark(spCostCode,-1,spCostSlot,spCostWire);
    {end}
}}
static {t.typ} {inner}({params}) {{"""
    return src[:m.start()]+replacement+src[m.end():]

def read(path):
    return path.read_bytes().decode("latin1").replace("\r\n","\n")

def patch(root: Path, rel: str):
    rel=Path(rel).as_posix()
    if rel not in UNITS: return []
    root=Path(root)
    tu=read(root/rel)
    if "SpCostMark" in tu: raise ValueError(f"Already instrumented {rel}")
    edits={}
    def target(path, *spec):
        text=edits.get(path)
        if text is None: text=read(root/path)
        for t in spec:text=wrap(text,t)
        edits[path]=text
    oid="(int)o->key.slot"; version="o->version"
    if rel==ENGINE:
        target("src/server/sv_cod1_shared_dobj.inc",
            Target("C1SP_ServerPut","int","o,rows","rows?51:50","o?(int)o->key.slot:-1","o?o->version:-1"))
        tu="extern void __cdecl C1SPPerfEvent(int,int,int,int);\n#define SpCostMark C1SPPerfEvent\n"+tu
    else:
        tu="static void SpCostMark(int,int,int,int);\n"+tu+"\n"+DYNAMIC
    if rel==GAME:
        base="src/game/gsc_host/"
        target(base+"g_cod1_shared_dobj.inc",Target("G_Cod1PublishSharedDObjs","void","transferred","transferred?52:53","-1","-1"))
        target(base+"g_cod1_shared_mg.inc",Target("ActorSharedMGPublish","void","r,x,actor,s,o,transferred","54",oid,version))
        body=(root/(base+"g_cod1_shared_mg_body.inc")).is_file()
        if body:
            target(base+"g_cod1_shared_mg.inc",Target("ActorSharedMGCommit","void","r,x,animation,o,dt,transferred","55",oid,version))
            target(base+"g_cod1_shared_mg_body.inc",Target("ActorSharedBodyPublish","void","index,transfer,transferred","56",
                   "(int)cod1Actors[index].owner.slot","COD1_TURRET_ACTOR_WIRE_VERSION"))
        # The numerical work has no callbacks or early returns in this segment.
        # Its actor/version come from the actual host, even in the pre-v1 layout.
        p=base+"g_cod1_shared_mg.inc";s=edits[p]
        first="    if(body) cache->count=C1SP_MGBodyRows(" if body else "    cache->count=C1SP_MGRows("
        stop="    if(!cache->count) return;"
        if s.count(first)!=1 or s.count(stop)!=1: raise ValueError("MG numerical publication site changed")
        s=s.replace(first,"    SpCostMark(57,1,(int)o->key.slot,o->version);\n"+first)
        edits[p]=s.replace(stop,"    SpCostMark(57,-1,(int)o->key.slot,o->version);\n"+stop)
    if rel==CGAME:
        base="src/cgame/";actor="l->actor.number";wire="l->actor.cod1TurretActorVersion"
        target(base+"cg_cod1_shared_mounted.inc",
            Target("CGSP_MountedRender","void","l,r,a,b,blended,submitted","58",actor,wire),
            Target("CGSP_MountedEndpoint","const cod1TurretActorRenderState_t *","l,r,wire","59",actor,"l->actor.cod1TurretActorVersion"),
            Target("CGSP_MountedSample","int","l,r,object,rows,client,pose","client?60:61",actor,wire))
        target(base+"cg_cod1_shared_unmounted.inc",
            Target("CGSP_UnmountedRender","void","l,r,submitted","62",actor,wire),
            Target("CGSP_UnmountedPose","int","l,r,o,rows,client,pose","client?63:64",actor,wire))
        if (root/(base+"cg_cod1_shared_mg_body.inc")).is_file():
            target(base+"cg_cod1_shared_mg_body.inc",
                Target("CGSP_BodyRender","void","r,actor,gun,submitted","65","actor->number","actor->cod1TurretActorVersion"),
                Target("CGSP_BodySample","int","r,o,rows,client,out","client?66:67",oid,version))
    edits[rel]=tu
    for path,src in edits.items():(root/path).write_bytes(src.encode("latin1"))
    return list(edits)
