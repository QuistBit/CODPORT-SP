"""Check the real BSP script_model constructor and its navigation mask contract."""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

from campaign_bsp_census import campaign_index, entity_rows
from run_campaign_vehicle_event_test import ROOT, CAMPAIGN

GAME = CAMPAIGN / "src/game"

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <float.h>
#include <stdint.h>
#include <fcntl.h>
#include <io.h>
#include "g_local.h"
#include "bg_cod1_script_entity.h"
#define COD1_GSC_TEST_WIP 1

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
typedef struct {uint64_t epoch;uint32_t slot,generation;} GscEntityRef;
static GscEntityRef owner={7,19,4};
static int g_cod1MapEntities=1, g_cod1ScriptModelCacheRetired, g_cod1ScriptScaleRejected;
static int g_cod1ScriptModelCount, g_cod1ScriptModelUnassigned;
static char g_cod1ScriptModelPaths[MAX_MODELS][MAX_QPATH];
static unsigned g_cod1ScriptModelCacheEpoch=3;
static const char *vector, *uniform;
static int fault;
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
    return r->epoch==owner.epoch&&r->slot==owner.slot&&r->generation==owner.generation;
}
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*out){
    if(e!=g_entities+owner.slot)return 0;*out=owner;return 1;
}
static int G_Cod1PlacedModelThreadRole(const GscEntityRef*r){assert(G_Cod1EntitySameAllocation(r));return 1;}
qboolean G_SpawnString(const char*k,const char*d,char**out){
    const char*value=!strcmp(k,"modelscale_vec")?vector:uniform;
    *out=(char*)(value?value:d);return value?qtrue:qfalse;
}
static int G_Cod1ScriptModelIndex(const char*model){
    assert(model&&strlen(model)<MAX_QPATH);strcpy(g_cod1ScriptModelPaths[9],model);
    return fault==3?0:9;
}
void G_SetOrigin(gentity_t*e,vec3_t v){VectorCopy(v,e->r.currentOrigin);}
void G_SetAngle(gentity_t*e,vec3_t v){VectorCopy(v,e->r.currentAngles);}
void trap_LinkEntity(gentity_t*e){
    e->r.linked=qtrue;
    if(fault==1)++owner.generation;
    if(fault==2)e->s.angles2[1]+=1;
}
/* Real model path */
static void create(const char*name,const char*v,const char*u,int mode){
    gentity_t*e=g_entities+owner.slot;
    memset(e,0,sizeof(*e));memset(cod1PathEntities+owner.slot,0,sizeof(C1PathEntityRecord));
    C1PathEntityRecord*r=cod1PathEntities+owner.slot;
    r->kind=7;r->birth=2;r->entity=owner;vector=v;uniform=u;fault=mode;
    level.spawning=qtrue;e->model=(char*)name;e->classname="script_model";
    if(mode==4)e->spawnflags=1;
    SP_cod1_script_model(e);
    level.spawning=qfalse;
}
static void valid(const float expected[3]){
    gentity_t*e=g_entities+owner.slot;
    C1PathEntityRecord*r=cod1PathEntities+owner.slot;
    assert(r->present&&r->birth==3&&Cod1PathEntityModelCurrent(&owner));
    assert(!memcmp(e->s.angles2,expected,12)&&!memcmp(r->modelState.angles2,expected,12));
    assert(Cod1ModelExcluded(r,e,0x0281c011u)&&Cod1ModelExcluded(r,e,0x00820011u));
    assert(!Cod1ModelExcluded(r,e,0x80)&&!Cod1ModelExcluded(r,e,0x2000));
    e->r.contents=8;assert(!Cod1ModelExcluded(r,e,0x00820011u)&&!Cod1PathEntityModelCurrent(&owner));e->r.contents=0;
    ++owner.generation;assert(!Cod1PathEntityModelCurrent(&owner));--owner.generation;
    ++g_cod1ScriptModelCacheEpoch;assert(!Cod1PathEntityModelCurrent(&owner));--g_cod1ScriptModelCacheEpoch;
    e->s.angles2[0]*=2;assert(!Cod1PathEntityModelCurrent(&owner));
}
static const char*word(char text[128]){
    unsigned n;assert(fread(&n,4,1,stdin)==1&&n<128);
    assert(fread(text,1,n,stdin)==n);text[n]=0;return n?text:NULL;
}
int main(void){
    const float vec[3]={2,2,1.5f},one[3]={1,1,1};
    const char*bad[]={"1 2","1 2 3 x","NaN 1 1","1 0 1","1 1 -1","1 1 inf"};
    unsigned n,i,scaled=0;
    create("xmodel/test","2 2 1.5","3",0);valid(vec);
    for(i=0;i<sizeof(bad)/sizeof(*bad);i++){
        create("xmodel/test",bad[i],"2",0);assert(!Cod1PathEntityModelCurrent(&owner));
    }
    for(i=1;i<=4;i++){create("xmodel/test",NULL,"2",i);assert(!Cod1PathEntityModelCurrent(&owner));}
    _setmode(_fileno(stdin),_O_BINARY);
    assert(fread(&n,4,1,stdin)==1);
    for(i=0;i<n;++i){
        char path[128],v[128],u[128];float want[3];
        const char*name=word(path);const char*vs=word(v);const char*us=word(u);
        assert(fread(want,4,3,stdin)==3);create(name,vs,us,0);valid(want);
        if(memcmp(want,one,12))++scaled;
    }
    assert(fgetc(stdin)==EOF);
    puts("PASS scale precedence, stale model, generation and link changes, invalid scale, excluded and matching masks");
    if(n)printf("PASS %u installed script models including %u with non-unit scales\n",n,scaled);
    return 0;
}
"""


def corpus(paths):
    if not paths:
        return bytes(4)
    maps, lookup = campaign_index(paths)
    rows = []
    for name in maps:
        for _, fields in entity_rows(lookup, name):
            if fields.get(b"classname", b"").lower() != b"script_model":
                continue
            assert not int(fields.get(b"spawnflags", b"0"))
            vector = fields.get(b"modelscale_vec", b"")
            uniform = fields.get(b"modelscale", b"")
            scale = vector.split() if vector else [uniform or b"1"] * 3
            row = b"".join(struct.pack("<I", len(s)) + s for s in (fields[b"model"], vector, uniform))
            rows.append(row + struct.pack("<fff", *map(float, scale)))
    return struct.pack("<I", len(rows)) + b"".join(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("archives", type=Path, nargs="*")
    args = parser.parse_args()
    host = (GAME / "g_cod1_path_entity_registry.inc").read_text(encoding="utf-8")
    spawn = (GAME / "g_cod1_mapspawn.h").read_text(encoding="utf-8")

    def function(text, key):
        start = text.index(key)
        return text[start:text.index("\n}", start) + 2]

    code = [host[host.index("typedef struct {"):host.index("static int Cod1PathProjectionActive(")]]
    code += [function(host, key) for key in ("static C1PathEntityRecord*Cod1PathEntityPending(",
            "static void Cod1PathEntityModelBorn(", "static int Cod1PathEntityModelCurrent(",
            "static int Cod1ModelExcluded(")]
    code.append(function(spawn, "static void SP_cod1_script_model("))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "models.c").write_text(CHECK.replace("/* Real model path */", "\n".join(code)), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/D_CRT_SECURE_NO_WARNINGS",
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "models.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "models.exe"], input=corpus(args.archives), check=True, cwd=path)


if __name__ == "__main__":
    main()
