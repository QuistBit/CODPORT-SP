"""Exercise spatial mask selection between a GAME move and spatial relink."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#define VectorCompare(a,b) (!memcmp(a,b,12))
enum { ENTITYNUM_WORLD=6,SVF_NOCLIENT=1,SVF_BOT=2,SVF_CASTAI=4 };
enum { COD1_SPATIAL_OK=1,COD1_SPATIAL_INVALID=-1,COD1_SPATIAL_STALE=-4 };
typedef float vec3_t[3];
typedef struct { uint64_t epoch,lease;uint32_t slot,generation; } cod1SpatialActorKey_t;
typedef struct {struct {int number;} s;struct {
    int linked,bmodel,svFlags,contents;
    vec3_t currentOrigin,currentAngles,mins,maxs;
}r;} sharedEntity_t;
@STATE@
static struct {int num_entities;} sv={5};
static cod1SpatialActorState_t cod1SpatialActors[6];
static uint64_t cod1SpatialEpoch=7;
static int model=1,calls;
static int CS_ModelLaneCurrent(int slot){assert(slot==3);++calls;return model;}
@FUNCTIONS@
int main(void){
    sharedEntity_t ent={0},other={0};
    cod1SpatialActorState_t *a=cod1SpatialActors+3;
    uint32_t mask=0x211,contents=0,body=0x4000;
    ent.s.number=3;ent.r.contents=0x10;
    assert(CS_AreaContents(3,&ent,mask,&contents)==1 && contents==0x10);
    ent.r.svFlags=SVF_NOCLIENT;ent.r.linked=1;
    a->active=1;a->entity=&ent;a->contents=body;
    a->key.epoch=7;a->key.slot=3;a->key.generation=1;a->key.lease=27;
    assert(CS_AreaContents(3,&ent,body,&contents)==1 && contents==body && calls==1);
    ent.r.currentOrigin[0]=42;ent.r.currentAngles[1]=80;
    assert(CS_AreaContents(3,&ent,mask,&contents)==1 && !(contents&mask) && calls==1);
    assert(CS_AreaContents(3,&ent,body|mask,&contents)==COD1_SPATIAL_STALE);
    assert(CS_Contents(3,&ent,&contents)==COD1_SPATIAL_STALE);
    other=ent;
    assert(CS_AreaContents(3,&other,mask,&contents)==COD1_SPATIAL_STALE);
    assert(CS_AreaContents(-1,&ent,mask,&contents)==COD1_SPATIAL_INVALID);
    assert(CS_AreaContents(5,&ent,mask,&contents)==COD1_SPATIAL_INVALID);
    assert(CS_AreaContents(2,&ent,mask,&contents)==COD1_SPATIAL_INVALID);
    for(int i=0;i<9;i++){
        sharedEntity_t previous=ent;
        cod1SpatialActorState_t saved=*a;
        switch(i){
            case 0:a->key.epoch++;break;
            case 1:a->key.lease=0;break;
            case 2:a->key.slot++;break;
            case 3:a->key.generation=0;break;
            case 4:ent.r.bmodel=1;break;
            case 5:ent.r.linked=0;break;
            case 6:ent.r.svFlags|=SVF_BOT;break;
            case 7:ent.r.maxs[2]++;break;
            case 8:ent.r.mins[0]--;break;
        }
        assert(CS_AreaContents(3,&ent,mask,&contents)==COD1_SPATIAL_STALE);
        ent=previous;*a=saved;
    }
    memcpy(a->origin,ent.r.currentOrigin,12);memcpy(a->angles,ent.r.currentAngles,12);
    model=0;
    assert(CS_AreaContents(3,&ent,body,&contents)==COD1_SPATIAL_STALE&&calls==2);
    model=1;
    assert(CS_AreaContents(3,&ent,body,&contents)==1&&contents==body&&calls==3);
    puts("PASS spatial selection, excluded actor before relink, included pose, model, identity and hull");
    return 0;
}
"""

def source():
    text = (GAME.parent / "server/sv_cod1_spatial.inc").read_text(encoding="utf-8")
    start = text.index("typedef struct {")
    end = text.index("} cod1SpatialActorState_t;", start)
    state = text[start:end] + "} cod1SpatialActorState_t;"
    functions = []
    for name in ("CS_KeyValid", "CS_StateShape", "CS_StateValid", "CS_Contents", "CS_AreaContents"):
        start = text.index("static int " + name + "(")
        functions.append(text[start:text.index("\n}", start)+2])
    return FIXTURE.replace("@STATE@", state).replace("@FUNCTIONS@", "\n".join(functions))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "area.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"),
                        *flags, "area.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "area.exe"], cwd=path, check=True)

if __name__ == "__main__":
    main()
