"""MSVC x86. Verify SP selection before snapshot pose publication.

Extract the actual server link, unlink and visibility loops. Collision leaves,
client area and PVS bytes are inputs. Frame serialization and rendering are
separate checks in run_render_script_pose.py.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

from run_actor_eye_query_test import function
from run_campaign_server_queue_test import active, stage


HOST = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "server.h"
#include "bg_cod1_vehicle_compass14.h"

server_t sv;
serverStatic_t svs;
vec3_t vec3_origin;
static cvar_t type;
cvar_t *sv_gametype = &type;
static int queries, leafCount, leaves[3], areas[3], clusters[3];
static byte pvs[1];
static qboolean v59;

void QDECL Com_Printf(const char *fmt, ...){ (void)fmt; abort(); }
void QDECL Com_DPrintf(const char *fmt, ...){ (void)fmt; abort(); }
void QDECL Com_Error(int code, const char *fmt, ...){ (void)code; (void)fmt; abort(); }
static void SV_Cod1LocationInvalidate(void){}
static void SV_Cod1SpatialDropSlot(int i){ assert(i == MAX_CLIENTS); }
qboolean SV_Cod1UnmountedSnapshotCurrent(const sharedEntity_t *ent){
    assert(ent->r.svFlags & SVF_NOCLIENT);
    return qfalse;
}
qboolean CM_HasV59(void){ return v59; }
int CM_PointLeafnum(const vec3_t eye){ (void)eye; return 0; }
int CM_LeafCluster(int i){ assert(i >= 0 && i < 3); return clusters[i]; }
int CM_LeafArea(int i){ assert(i >= 0 && i < 3); return areas[i]; }
int CM_WriteAreaBits(byte *bits, int area){ assert(!area); bits[0] = 1; return 1; }
byte *CM_ClusterPVS(int n){ assert(n == 0); return pvs; }
qboolean CM_AreasConnected(int a, int b){
    ++queries;
    return a == 0 && b == 0 ? qtrue : qfalse;
}
int CM_BoxLeafnums(const vec3_t lo, const vec3_t hi, int *out, int max, int *last){
    assert(lo[2] < hi[2] && leafCount <= max);
    *last = 0;
    for(int i = 0; i < leafCount; ++i){
        out[i] = leaves[i];
        if(clusters[leaves[i]] != -1) *last = leaves[i];
    }
    return leafCount;
}
"""


TEST = r"""
static sharedEntity_t ents[MAX_CLIENTS + 1];
static sharedEntity_t *const model = ents + MAX_CLIENTS;
static clientSnapshot_t frame;
static snapshotEntityNumbers_t list;

static void collect(qboolean local, int expected, int areaChecks) {
    sharedEntity_t before;
    memcpy(&before, model, sizeof(before));
    ++sv.snapshotCounter;
    memset(&list, 0, sizeof(list));
    queries = 0;
    SV_AddEntitiesVisibleFromPoint(vec3_origin, &frame, &list, qfalse, local);
    assert(list.numSnapshotEntities == expected && queries == areaChecks);
    assert(!expected || list.snapshotEntities[0] == MAX_CLIENTS);
    assert(!memcmp(&before, model, sizeof(before)));
}

int main(void){
    sv.state = SS_GAME;
    svs.time = 750;
    sv.gentities = ents;
    sv.gentitySize = sizeof(*model);
    sv.num_entities = MAX_CLIENTS + 1;
    sv_worldSectors[0].axis = -1;
    type.integer = GT_SINGLE_PLAYER;
    v59 = qtrue;
    model->s.number = MAX_CLIENTS;
    model->s.eType = ET_GENERAL;
    model->s.density = COD1_SCRIPT_MODEL_NET_MARKER;
    model->s.modelindex = 7;
    model->r.currentOrigin[2] = 4096;
    model->r.svFlags = SVF_USE_CURRENT_ORIGIN;
    svEntity_t *link = SV_SvEntityForGentity(model);

    /* No touched leaves differs from a valid link in clusterless leaves. */
    SV_LinkEntityArea(model, NULL, NULL);
    assert(!model->r.linked);
    collect(qtrue, 0, 0);
    leaves[0] = 1;
    leafCount = 1;
    clusters[1] = areas[1] = -1;
    SV_LinkEntityArea(model, NULL, NULL);
    assert(model->r.linked && !link->numClusters && link->areanum == -1);
    collect(qtrue, 1, 0);
    SV_AddEntitiesVisibleFromPoint(vec3_origin, &frame, &list, qtrue, qtrue);
    assert(list.numSnapshotEntities == 1 && !queries);
    model->s.eFlags |= EF_NODRAW;
    collect(qtrue, 1, 0);
    model->s.eFlags &= ~EF_NODRAW;

    /* Script vehicles use the same rule, without also inventing a distant marker. */
    model->s.density = COD1_VEHICLE_NET_MARKER;
    model->s.effect2Time = model->s.effect3Time = 1;
    model->s.otherEntityNum2 = C1VCM14_FLAG;
    model->r.eventTime = svs.time;
    collect(qtrue, 1, 0);
    assert(!list.tankCount && !(model->s.eFlags & EF_NODRAW));
    model->r.eventTime = 0;
    collect(qfalse, 0, 2);
    v59 = qfalse;
    collect(qtrue, 0, 2);
    type.integer = GT_SINGLE_PLAYER + 1;
    v59 = qtrue;
    collect(qtrue, 0, 2);
    type.integer = GT_SINGLE_PLAYER;

    model->r.svFlags = SVF_NOCLIENT;
    collect(qtrue, 0, 0);
    model->r.svFlags = SVF_SINGLECLIENT;
    model->r.singleClient = 1;
    collect(qtrue, 0, 0);
    model->r.svFlags = SVF_NOTSINGLECLIENT;
    model->r.singleClient = 0;
    collect(qtrue, 0, 0);
    model->r.svFlags = SVF_VISDUMMY;
    collect(qtrue, 0, 2);
    model->r.svFlags = SVF_VISDUMMY_MULTIPLE;
    collect(qtrue, 0, 2);
    model->r.svFlags = SVF_PORTAL;
    collect(qtrue, 0, 2);
    model->r.svFlags = 0;
    ents[0].s.eFlags = EF_VIEWING_CAMERA;
    collect(qtrue, 0, 0);
    ents[0].s.eFlags = 0;

    /* Leaving the sky: one real cluster restores area and PVS requirements. */
    leaves[1] = 2;
    leafCount = 2;
    areas[2] = 4;
    clusters[2] = 2;
    pvs[0] = 4;
    model->r.currentOrigin[2] = 50;
    SV_LinkEntityArea(model, NULL, NULL);
    assert(model->r.linked && link->numClusters == 1 && link->clusternums[0] == 2);
    collect(qtrue, 0, 2);
    assert(list.tankCount == 1);
    areas[2] = 0;
    SV_LinkEntityArea(model, NULL, NULL);
    pvs[0] = 0;
    collect(qtrue, 0, 1);
    assert(list.tankCount == 1);
    pvs[0] = 4;
    collect(qtrue, 1, 1);
    assert(!list.tankCount);
    SV_UnlinkEntity(model);
    collect(qtrue, 0, 0);
    puts("SP snapshot selection: clusterless, guards, PVS transition and unlink passed");
    return 0;
}
"""


def source():
    def read(name):
        return active(Path("src") / name).read_text(encoding="latin1")

    game = read("server/sv_game.c")
    world = read("server/sv_world.c")
    snap = read("server/sv_snapshot.c")
    math = read("game/q_math.c")
    # The signature carries two older, commented argument lists with braces.
    selection = snap.index("static void SV_AddEntitiesVisibleFromPoint(")
    return "\n".join((
        HOST,
        function(math, "vec_t VectorLength("),
        function(math, "int VectorCompare("),
        function(math, "float RadiusFromBounds("),
        function(game, "sharedEntity_t *SV_GentityNum("),
        function(game, "svEntity_t  *SV_SvEntityForGentity("),
        world[world.index("typedef struct worldSector_s"):world.index("int sv_numworldSectors;")],
        function(world, "void SV_UnlinkEntity("),
        world[world.index("#define MAX_TOTAL_ENT_LEAFS"):world.index("static void SV_LinkEntityArea(")],
        function(world, "static void SV_LinkEntityArea("),
        snap[snap.index("\n#define MAX_SNAPSHOT_ENTITIES"):snap.index("} snapshotEntityNumbers_t;") + len("} snapshotEntityNumbers_t;")],
        function(snap, "static void SV_AddEntToSnapshot("),
        snap[selection:snap.index("\n}\n", selection) + 2],
        TEST,
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    cc = Path(shutil.which("cl.exe"))
    with tempfile.TemporaryDirectory(prefix="sp_snapshot_") as name:
        work = Path(name)
        stage(work)
        for header in ("bg_cod1_script_entity.h", "bg_cod1_vehicle_compass14.h"):
            shutil.copyfile(active(Path("src/game") / header), work / header)
        (work / "test.c").write_bytes(source().encode("latin1"))
        if args.asan:
            dll = "clang_rt.asan_dynamic-i386.dll"
            shutil.copyfile(cc.parent / dll, work / dll)
        cmd = [str(cc), "/nologo", "/W3", "/we4013", "/wd4505", "/O2", "/MT", "/Gy",
               "/Oy-", "/fp:strict", "/std:c11", "/DWIN32", "/D_CRT_SECURE_NO_WARNINGS",
               "/Isrc/server", *(["/fsanitize=address", "/Zi"] if args.asan else []),
               "test.c", "/Fe:test.exe", "/link", "/OPT:REF", "/stack:8388608"]
        subprocess.run(cmd, check=True, cwd=work, timeout=120)
        subprocess.run([str(work / "test.exe")], cwd=work, check=True, timeout=30)


if __name__ == "__main__":
    main()
