#!/usr/bin/env python3
"""From an x86 MSVC developer prompt: python tools/tests/run_render_inline_skip_test.py [--asan].

Exercise real renderer front-end code with synthetic BSP soup/material tables.
No game data, video driver, build outputs or rendering profile are required.
"""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/actor_benchmark"))
from instrument import definition


def frontend():
    chunks = [PRELUDE]
    for path, names in [
        ("game/q_shared.c", "Q_islower Q_strncpyz Q_stricmpn Q_stricmp"),
        ("game/q_math.c", "SetPlaneSignbits VectorCompare"),
        ("renderer/tr_bsp.c", "R_Cod1InlineMaterial"),
        ("renderer/tr_main.c", "R_Cod1FarPlane R_CullLocalBox R_CullLocalPointAndRadius R_CullPointAndRadius "
                               "R_LocalPointToWorld R_AddDrawSurf R_DecomposeSort"),
        ("renderer/tr_model.c", "R_GetModelByHandle"),
        ("renderer/tr_light.c", "R_TransformDlights R_DlightBmodel"),
        ("renderer/tr_world.c", "R_CullTriSurf R_CullGrid R_CullSurface R_DlightFace R_DlightGrid "
                                "R_DlightTrisurf R_DlightSurface R_AddWorldSurface R_BmodelFogNum "
                                "R_RenderTestBrushEmpty R_RenderTestInline R_AddBrushModelSurfaces"),
    ]:
        source = (ROOT / "src" / path).read_text(encoding="utf-8")
        for name in names.split():
            start, *_, end = definition(source, name)
            chunks.append(source[start:end])
    return "\n".join(chunks + [FIXTURE])


PRELUDE = r"""
#ifdef NDEBUG
#error Test assertions must be enabled.
#endif
#include <assert.h>
#include <stdint.h>
#include "tr_local.h"
#include "tr_cod1_range_trace.h"
#include "tr_cod1_range_trace.inc"

trGlobals_t tr;
refimport_t ri;
static world_t s_worldData;
static int s_cod1MaterialSoupCount;
static float cod1CullDistance;
static cvar_t noCull, zero;
cvar_t *r_nocull=&noCull, *r_nocurves=&zero, *r_facePlaneCull=&zero;

void QDECL Com_Error(int level, const char *description, ...) { abort(); }
"""

FIXTURE = r"""
static cvar_t serial, trace, owner;
static int lookups;
static char logText[8192];
static trRefEntity_t ent;
static model_t model;
static bmodel_t brush;
static drawSurf_t queue[MAX_DRAWSURFS];
static msurface_t surfaces[5]; /* final surface appended after BSP load */
static cod1SurfaceMaterial_t materials[4];
static dshader_t records[5];
static shader_t fallback, normal;
static surfaceType_t skip=SF_SKIP;
static srfTriangles_t geometry[2];
static dlight_t light;

static cvar_t *lookup(const char *key, const char *value, int flags) {
    lookups++;
    if (!strcmp(key,"rt_trace")) return &trace;
    if (!strcmp(key,"rt_serial")) return &serial;
    assert(!strcmp(key,"sv_rtMap"));
    return &owner;
}
static void QDECL report(int level, const char *fmt, ...) {
    va_list ap;
    size_t off=strlen(logText);
    int wrote;
    va_start(ap,fmt);
    wrote=vsnprintf(logText+off,sizeof(logText)-off,fmt,ap);
    va_end(ap);
    assert(wrote>=0 && (size_t)wrote<sizeof(logText)-off);
}
static void prepare(int count) {
    brush.numSurfaces=count;
    serial.modificationCount++;
    tr.viewCount++;
    tr.refdef.numDrawSurfs=0;
    logText[0]=0;
    lookups=0;
}
static void initialize(void) {
    int i;
    ri.Printf=report;
    ri.Cvar_Get=lookup;
    serial.integer=5;
    trace.integer=2;
    owner.string="base";
    noCull.integer=1;
    R_RenderTestInit();

    tr.world=&s_worldData;
    strcpy(tr.world->name,"maps/base.bsp");
    strcpy(tr.world->baseName,"base");
    tr.world->isCod1=qtrue;
    tr.world->shaders=records;
    tr.world->numShaders=5;
    tr.world->surfaces=surfaces;
    tr.world->numsurfaces=5;
    tr.world->cod1SurfaceMaterials=materials;
    s_cod1MaterialSoupCount=4;
    tr.currentEntity=&ent;
    ent.e.entityNum=80;
    ent.e.hModel=1;
    for (i=0;i<3;i++) ent.e.axis[i][i]=tr.or.axis[i][i]=1;
    tr.models[1]=&model;
    tr.numModels=2;
    strcpy(model.name,"*3");
    model.bmodel=&brush;
    brush.firstSurface=surfaces;
    brush.bounds[1][0]=10;
    tr.refdef.drawSurfs=queue;
    tr.numShaders=2;
    tr.defaultShader=tr.shaders[0]=tr.sortedShaders[0]=&fallback;
    strcpy(fallback.name,"<default>");
    tr.shaders[1]=tr.sortedShaders[1]=&normal;
    normal.index=normal.sortedIndex=1;
    strcpy(normal.name,"wood");

    records[1].surfaceFlags=0x40a0;
    records[1].contentFlags=0x20020000;
    records[2].surfaceFlags=SURF_SKIP;
    strcpy(records[1].shader,"textures/common/clipmonster");
    strcpy(records[2].shader,"textures/common/skip");
    strcpy(records[3].shader,"textures/common/metal");
    strcpy(records[4].shader,"textures/test/unresolved");
    for (i=0;i<4;i++) {
        materials[i].materialIndex=i+1;
        materials[i].surfaceFlags=records[i+1].surfaceFlags;
        materials[i].contentFlags=records[i+1].contentFlags;
        surfaces[i].shader=tr.defaultShader;
        if (i<2) {
            materials[i].status=COD1_SURFACE_FLAG_SKIP;
            materials[i].resolvedShaderIndex=-1;
            surfaces[i].data=&skip;
        } else {
            materials[i].status=i==2?COD1_SURFACE_DRAWN:COD1_SURFACE_DEFAULT_SHADER;
            geometry[i-2].surfaceType=SF_TRIANGLES;
            surfaces[i].data=&geometry[i-2].surfaceType;
        }
    }
    surfaces[2].shader=&normal;
}
int main(void) {
    int soup, i;
    const char *name;
    initialize();
    prepare(1);
    R_AddBrushModelSurfaces(&ent);
    assert(!tr.refdef.numDrawSurfs && surfaces[0].viewCount==tr.viewCount);
    assert(strstr(logText,"material=-1 route=brush-skip shader=-"));
    assert(strstr(logText,"stage=brush_skip serial=5 map=maps/base.bsp ent=80 handle=1 model=*3 surface=0"));
    assert(strstr(logText,"material=-1 shader=- default=-1 reason=nodraw"));
    assert(strstr(logText,"soup=0 bspMaterial=1 flags=000040a0 contents=20020000 bspName=textures/common/clipmonster"));
    assert(!strstr(logText,"<default>") && !strstr(logText,"stage=brush_draw"));
    logText[0]=0;
    R_AddBrushModelSurfaces(&ent);
    assert(!logText[0]); /* deduplicate repeated pose, retain distinct revisions */
    prepare(1);
    R_AddBrushModelSurfaces(&ent);
    assert(strstr(logText,"stage=brush_skip"));

    prepare(2);
    R_AddBrushModelSurfaces(&ent);
    assert(!tr.refdef.numDrawSurfs && !strstr(logText,"stage=brush_draw"));
    assert(strstr(logText,"reason=nodraw surfaceCount=2 soup=0 bspMaterial=1"));
    assert(strstr(logText,"reason=skip surfaceCount=2 soup=1 bspMaterial=2"));
    prepare(4);
    tr.refdef.numDrawSurfs=DRAWSURF_MASK;
    tr.refdef.dlights=&light;
    tr.refdef.num_dlights=1;
    light.radius=64;
    R_AddBrushModelSurfaces(&ent);
    assert(tr.refdef.numDrawSurfs==MAX_DRAWSURFS+1);
    assert(queue[DRAWSURF_MASK].surface==surfaces[2].data && queue[0].surface==surfaces[3].data);
    assert((queue[DRAWSURF_MASK].sort&1) && (queue[0].sort&1));
    tr.refdef.num_dlights=0;
    assert(strstr(logText,"material=1 route=brush shader=wood"));
    assert(strstr(logText,"material=0 route=brush shader=<default>"));
    assert(strstr(logText,"material=1 shader=wood default=0 reason=queued surfaceCount=4 soup=2 bspMaterial=3"));
    assert(strstr(logText,"material=0 shader=<default> default=1 reason=queued surfaceCount=4 soup=3 bspMaterial=4"));
    R_AddWorldSurface(&surfaces[2],0);
    assert(tr.refdef.numDrawSurfs==MAX_DRAWSURFS+1);

    /* A culled mixed brush cannot be labeled wholly non-drawable. */
    prepare(3);
    noCull.integer=0;
    for (i=0;i<4;i++) tr.viewParms.frustum[i].dist=-1;
    tr.viewParms.frustum[0].normal[0]=1;
    tr.viewParms.frustum[0].dist=5;
    R_AddBrushModelSurfaces(&ent);
    assert(!tr.refdef.numDrawSurfs && strstr(logText,"route=brush-culled"));
    assert(!strstr(logText,"stage=brush_draw") && strstr(logText,"stage=brush_skip"));
    prepare(1);
    tr.viewParms.frustum[0].dist=20;
    R_AddBrushModelSurfaces(&ent);
    assert(!tr.refdef.numDrawSurfs && strstr(logText,"route=frustum") && !strstr(logText,"stage=brush_skip"));
    noCull.integer=1;
    prepare(0);
    R_AddBrushModelSurfaces(&ent);
    assert(strstr(logText,"route=no-surfaces") && !strstr(logText,"stage=brush_skip"));
    prepare(2);
    owner.string="other";
    R_AddBrushModelSurfaces(&ent);
    assert(!strstr(logText,"stage=brush_skip"));
    owner.string="base";
    prepare(2);
    tr.viewParms.isPortal=qtrue;
    R_AddBrushModelSurfaces(&ent);
    assert(!logText[0]);
    tr.viewParms.isPortal=qfalse;
    prepare(4);
    trace.integer=0;
    R_AddBrushModelSurfaces(&ent);
    assert(tr.refdef.numDrawSurfs==2 && !logText[0] && !lookups);
    prepare(1);
    tr.world->isCod1=qfalse;
    R_AddBrushModelSurfaces(&ent);
    assert(tr.refdef.numDrawSurfs==1 && queue[0].surface==&skip);
    tr.world->isCod1=qtrue;

    assert(!R_Cod1InlineMaterial(surfaces+4,&soup,&name));
    assert(soup==-1 && !strcmp(name,"-"));
    assert(!R_Cod1InlineMaterial((msurface_t *)((char *)surfaces+1),&soup,&name));
    assert(!R_Cod1InlineMaterial(NULL,&soup,&name));
    materials[0].materialIndex=5;
    assert(!R_Cod1InlineMaterial(surfaces,&soup,&name));
    materials[0].materialIndex=-1;
    assert(!R_Cod1InlineMaterial(surfaces,&soup,&name));
    materials[0].materialIndex=1;
    records[1].surfaceFlags=0;
    assert(!R_Cod1InlineMaterial(surfaces,&soup,&name));
    records[1].surfaceFlags=0x40a0;
    records[1].contentFlags=0;
    assert(!R_Cod1InlineMaterial(surfaces,&soup,&name));
    records[1].contentFlags=0x20020000;
    records[1].shader[0]=0;
    assert(!R_Cod1InlineMaterial(surfaces,&soup,&name));
    memset(records[1].shader,'x',sizeof(records[1].shader));
    assert(!R_Cod1InlineMaterial(surfaces,&soup,&name));
    trace.integer=1;
    prepare(1);
    R_AddBrushModelSurfaces(&ent);
    assert(strstr(logText,"reason=unclassified") && strstr(logText,"soup=-1 bspMaterial=-1"));
    puts("CoD inline skip: real queue, mixed fallback, identity, bounds and trace checks ok");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/nologo", "/TC", "/std:c11", "/W3", "/MT", "/O2", "/fp:precise", "/DWIN32", "/D_LIB",
             "/D__USEA3D", "/D__A3D_GEOM", "/D_CRT_SECURE_NO_WARNINGS", "/I"+str(ROOT / "src/renderer")]
    link = []
    if args.asan:
        flags.extend(["/fsanitize=address", "/Z7"])
        link = ["/link", "/DEBUG", "/INCREMENTAL:NO"]
    with tempfile.TemporaryDirectory() as work:
        source = Path(work) / "inline_skip.c"
        source.write_text(frontend(), encoding="utf-8")
        subprocess.run(["cl", *flags, source, *link], cwd=work, check=True)
        subprocess.run([Path(work) / "inline_skip.exe"], cwd=work, check=True)


if __name__ == "__main__":
    main()
