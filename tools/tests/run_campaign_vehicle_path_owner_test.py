"""Exercise late vehicle allocation -> GAME path owner -> target-only SERVER sight."""
from pathlib import Path
import argparse
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "tools/source-revisions/campaign/src"

FIXTURE = r"""
#include <assert.h>
#include <limits.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>
#include "g_cod1_node_startup.h"
#include "cod1_spatial.h"

enum {MAX_GENTITIES=32,ENTITYNUM_WORLD=30,SVF_CAPSULE=512,C1_NODE_PLACING=4};
typedef float vec3_t[3];
#define VectorCopy(a,b) memcpy((b),(a),sizeof(vec3_t))
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {int busy;} GscSession;
typedef struct {uint64_t sessionId,registryEpoch;unsigned count;int scripts;} C1NPPrepared;
typedef struct {uint64_t incarnation;} cod1NavigationResource_t;
typedef struct {uint64_t receipt,revision;int time,valid;unsigned flags;} cod1PathContact_t;
typedef struct {unsigned count,linkCount;C1DPNode*nodes;C1DPLink*links;C1DPRecord*blockRecords;
 C1DPOwner*owners;unsigned ownerCount;} C1DPGraphCandidate;
typedef struct {int linked,contents,bmodel,svFlags;vec3_t currentOrigin,currentAngles,mins,maxs,absmin,absmax;} entityShared_t;
typedef struct {struct {int number,eType,modelindex;} s;entityShared_t r;const char*classname;} gentity_t;
typedef gentity_t sharedEntity_t;
typedef struct {struct {uint64_t serial;} lease;unsigned flags,contents;int linked;} cod1ActorPathView_t;
typedef struct {GscEntityRef entity;int present,kind,projected;unsigned flags,nativeContents;entityShared_t shape;} C1PathEntityRecord;
typedef struct {GscEntityRef entity;uint64_t operation,program;} GscVehicleSpawnTicket;
typedef struct {GscEntityRef owner;uint64_t serial,program;int committed,firstThink,nextThink;} GscVehicleRow;

static struct {int time;} level={3500};
static struct {int num_entities;} sv={MAX_GENTITIES};
static GscSession session={1},*gscTestSession=&session;
static uint64_t gscTestId=10,cod1GraphReceipt=11,cod1GraphTopologyRevision=1,cod1NodeRetiredResource;
static cod1NavigationResource_t cod1GraphResource={2},cod1NodeResource={2};
static C1NPPrepared prepared={10,20,2,1},*cod1GraphPrepared=&prepared;
static C1DPNode nodes[2]={{0,1,1,{-40,0,0}},{1,1,1,{40,0,0}}};
static C1DPLink links[2]={{1,0,0,{42,12}},{0,0,0,{18,7}}};
static C1DPRecord records[C1NS_POOL_COUNT];
static C1DPGraphCandidate graph={2,2,nodes,links,records,NULL,4},*cod1GraphStaged=&graph;
static GscEntityRef cod1PathOwnerRefs[MAX_GENTITIES],live[MAX_GENTITIES];
static gentity_t g_entities[MAX_GENTITIES];
static C1PathEntityRecord cod1PathEntities[MAX_GENTITIES];
static struct {int active;unsigned flags,contents;cod1SpatialActorKey_t key;} cod1SpatialActors[MAX_GENTITIES];
static GscVehicleRow vehicle;
static int cod1GraphBusy,cod1GraphCancelled,cod1GraphPublished=1,cod1GraphWorld,cod1PathWorldPhase;
static int gscVehicleBusy,failGrow,failTrace,retireTrace,loseLease,traces,slot,helper;
static char error[256];

static int same(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return r&&r->epoch&&r->generation&&r->slot<ENTITYNUM_WORLD&&same(r,live+r->slot);
}
static int gsc_session_running_path_graph(GscSession*s,uint64_t id,uint64_t receipt){
 return s==gscTestSession&&s->busy&&id==10&&receipt==11;
}
static int Cod1NodePreparedOwner(uint64_t e){return e==20;}
static int Cod1GraphResourceCurrent(const cod1NavigationResource_t*r){return r->incarnation==cod1NodeResource.incarnation;}
static void Cod1GraphTopologyChanged(void){assert(cod1GraphBusy);cod1GraphTopologyRevision++;}
static void Cod1GraphRelease(void){assert(0);}
static int current(void*p){return p==&session&&!loseLease;}
static int GscVehiclePrepared(GscVehicleRow*r){return r==&vehicle&&G_Cod1EntitySameAllocation(&r->owner);}
static GscVehicleRow*GscVehicleFind(const GscEntityRef*r){return same(r,&vehicle.owner)?&vehicle:NULL;}
static int GscVehicleDestroy(GscVehicleRow*r,int freeOwner){assert(0);return 0;}
#define GscVehiclePrivate(p,n) 0
#define C1V14_Overlap(p,n,q,k) 0
#define GscTestError(e,n,s) snprintf(e,n,"%s",s)
/* vehicle contents */
static int G_Cod1VehiclePathState(const GscEntityRef*r,int masked){
 if(masked||!same(&vehicle.owner,r)||!vehicle.committed||!GscVehiclePrepared(&vehicle))return 0;
 return helper?2:1;
}
#define Cod1PlacementMasked(r) 0
#define Cod1PathEntityOverlap(out,n) 0
#define G_Cod1ActorPathRead(r,a) 0
#define Cod1PathEntityTurretCurrent(r) 0
#define Cod1DoorCurrent(r) 0
#define G_Cod1PathTriggerMultipleCurrent(r) 0
#define G_Cod1PathTriggerHurtCurrent(r) 0
#define G_Cod1SpawnPointCurrent(r) 0
#define Cod1InfoPointCurrent(r) 0
#define Cod1PathEntityModelCurrent(r) 0
#define Cod1HealthCurrent(r) 0
#define Cod1PathProjectionRecord(r) 0
#define Cod1PathProjectionActive(r,c) 0
/* typed path owner */
#define CS_TableReady() 1
#define CM_HasV59() 1
#define SV_GentityNum(i) (g_entities+(i))
#define CS_KeyValid(k) 0
#define CS_KeyEqual(a,b) 0
#define CS_StateValid(i,e) 0
#define CS_ModelLaneCurrent(i) 0
#define CM_NumInlineModels() 1
#define CM_Cod1PathInlineSight(...) 0
static int CS_Finite(const float*a){return isfinite(a[0])&&isfinite(a[1])&&isfinite(a[2]);}
static int CS_Bounds(const float*a,const float*b){return CS_Finite(a)&&CS_Finite(b)&&a[0]<=b[0]&&a[1]<=b[1]&&a[2]<=b[2];}
/* server contents */
#include "sv_cod1_path_sight.inc"
static int trap_Cod1PathSight(const cod1PathSightQuery_t*q,int*hit){
 int status;assert(q->slot==(unsigned)slot);
 ++traces;
 if(failTrace==traces)return COD1_SPATIAL_STALE;
 status=SV_Cod1PathSight(q,hit);
 if(retireTrace==traces)live[q->slot].generation++;
 return status;
}
#include "g_cod1_path_sight.inc"

static void *grow(void*p,size_t n){return failGrow?NULL:realloc(p,n);}
#define realloc grow
/* graph birth through connect */
#undef realloc
#include "g_cod1_node_disconnectpaths.inc"
/* vehicle finish */

static GscEntityRef spawn(unsigned which,unsigned generation,int usable){
 gentity_t*e=g_entities+which;GscEntityRef ref={3,which,generation};
 slot=which;live[which]=ref;
 memset(e,0,sizeof(*e));e->s.number=which;e->r.linked=1;
 e->r.contents=GscVehicleContents(usable);e->classname="script_vehicle";
 memset(&vehicle,0,sizeof(vehicle));vehicle.owner=ref;vehicle.serial=76;vehicle.program=88;
 return ref;
}
static int commit(GscEntityRef ref){
 GscVehicleSpawnTicket ticket={ref,76,88};int ok;
 ok=GscVehicleFinish(NULL,&ticket,1,error,sizeof(error),current,&session);
 assert(vehicle.committed==ok);
 if(ok)assert(vehicle.firstThink&&vehicle.nextThink==level.time+50);
 return ok;
}
static int disconnect(GscEntityRef ref){
 traces=0;slot=ref.slot;memset(error,0,sizeof(error));
 return G_Cod1NodeGraphDisconnectPaths(&session,10,&ref,level.time,error,sizeof(error),current,&session);
}
static int connect(GscEntityRef ref){
 return G_Cod1NodeGraphConnectPaths(&session,10,&ref,error,sizeof(error),current,&session);
}
int main(void){
 unsigned i;
 GscEntityRef ref,old={3,2,4},other={3,1,1};
 C1PathEntityRecord*r;
 C1DPOwner held,*prior;
 cod1PathContact_t contact;
 uint64_t revision;
 C1DPLink saved[2];
 assert(C1NS_PoolInit(records,C1NS_POOL_COUNT));
 graph.owners=calloc(graph.ownerCount,sizeof(*graph.owners));assert(graph.owners);
 for(i=0;i<graph.ownerCount;i++)graph.owners[i].entity=(uint16_t)i;
 assert(!(GscVehicleContents(0)&COD1_SPATIAL_FLOOR_MASK));
 assert(!(GscVehicleContents(1)&COD1_SPATIAL_FLOOR_MASK));
 /* Startup is still acquired by the original full pass. */
 cod1GraphPublished=0;ref=spawn(3,1,0);assert(commit(ref));assert(!cod1PathOwnerRefs[3].epoch);
 cod1GraphPublished=1;
 /* A reused BSP model slot also carries an obsolete projection. */
 cod1PathOwnerRefs[2]=old;graph.owners[2].flags=0x5000;graph.owners[2].time=700;
 r=cod1PathEntities+2;r->entity=old;r->present=1;r->kind=7;r->projected=1;
 ref=spawn(2,7,0);
 vehicle.committed=1;assert(!disconnect(ref)&&traces==0);vehicle.committed=0;
 assert(commit(ref)&&same(cod1PathOwnerRefs+2,&ref));
 assert(graph.owners[2].flags==0x1000&&!graph.owners[2].time);
 assert(!connect(old)&&!disconnect(old)&&!G_Cod1NodeGraphContact(&old).valid);
 assert(!G_Cod1NodeGraphVehicleBirth(&session,10,&ref));
 /* The first script call sees the moved hull, never the path node or helper. */
 g_entities[2].r.currentOrigin[0]=82;
 memcpy(saved,links,sizeof(links));
 assert(disconnect(ref)&&traces>0);
 assert(!memcmp(saved,links,sizeof(links))&&!graph.owners[2].head);
 contact=G_Cod1NodeGraphContact(&ref);
 assert(contact.valid&&!contact.flags&&contact.time==3500);
 assert(connect(ref));
 contact=G_Cod1NodeGraphContact(&ref);
 assert(contact.valid&&contact.flags==0x4000&&contact.time==3500);
 held=graph.owners[2];revision=cod1GraphTopologyRevision;level.time=3550;
 failTrace=1;assert(!disconnect(ref)&&traces==1);failTrace=0;
 assert(!memcmp(&held,graph.owners+2,sizeof(held))&&revision==cod1GraphTopologyRevision);
 cod1SpatialActors[2].active=1;assert(!disconnect(ref));cod1SpatialActors[2].active=0;
 loseLease=1;assert(!disconnect(ref)&&!traces);loseLease=0;
 assert(!memcmp(&held,graph.owners+2,sizeof(held))&&revision==cod1GraphTopologyRevision);
 assert(disconnect(ref)&&graph.owners[2].time==3550);
 held=graph.owners[2];revision=cod1GraphTopologyRevision;
 retireTrace=1;assert(!disconnect(ref));retireTrace=0;
 assert(!memcmp(&held,graph.owners+2,sizeof(held))&&revision==cod1GraphTopologyRevision);
 assert(!G_Cod1NodeGraphContact(&ref).valid);
 /* A gap in the new slot range is initialized without changing old rows. */
 ref=spawn(6,1,1);prior=graph.owners;
 failGrow=1;assert(!commit(ref));failGrow=0;
 assert(graph.owners==prior&&graph.ownerCount==4&&!cod1PathOwnerRefs[6].epoch);
 assert(commit(ref)&&graph.ownerCount==7);
 assert(!memcmp(&held,graph.owners+2,sizeof(held)));
 for(i=4;i<6;i++)assert(graph.owners[i].entity==i&&!graph.owners[i].flags&&!cod1PathOwnerRefs[i].epoch);
 assert(connect(ref)&&disconnect(ref)&&traces>0);
 ref=spawn(4,1,0);helper=1;assert(!commit(ref));helper=0;
 session.busy=0;assert(!commit(ref));session.busy=1;
 cod1GraphBusy=1;assert(!commit(ref));cod1GraphBusy=0;
 cod1NodeResource.incarnation=3;assert(!commit(ref));cod1NodeResource.incarnation=2;
 cod1PathOwnerRefs[4]=(GscEntityRef){9,4,1};assert(!commit(ref));
 cod1PathOwnerRefs[4]=(GscEntityRef){3,4,2};assert(!commit(ref));
 cod1PathOwnerRefs[4]=(GscEntityRef){0};assert(commit(ref));
 /* A true solid must still block both directed edges. Fail the second
  * trace after one scratch mutation, then reconnect and repeat. */
 live[1]=cod1PathOwnerRefs[1]=other;
 r=cod1PathEntities+1;r->present=1;r->entity=other;r->flags=0x3000;
 graph.owners[1].flags=0x3000;
 g_entities[1].s.number=1;g_entities[1].r.contents=1;g_entities[1].r.linked=1;
 for(i=0;i<3;i++){
  g_entities[1].r.absmin[i]=g_entities[1].r.mins[i]=i==2?20:-4;
  g_entities[1].r.absmax[i]=g_entities[1].r.maxs[i]=i==2?70:4;
 }
 failTrace=2;assert(!disconnect(other)&&traces==2);failTrace=0;
 assert(!graph.owners[1].head&&!memcmp(saved,links,sizeof(links))&&records[0].next==1);
 assert(disconnect(other)&&traces==2&&graph.owners[1].head);
 assert(links[0].blockers==1&&links[1].blockers==1&&!nodes[0].active&&!nodes[1].active);
 assert(connect(other)&&!graph.owners[1].head&&!memcmp(saved,links,sizeof(links)));
 assert(disconnect(other));held=graph.owners[1];
 ref=spawn(1,2,0);assert(!commit(ref));
 assert(same(&other,cod1PathOwnerRefs+1)&&!memcmp(&held,graph.owners+1,sizeof(held)));
 free(graph.owners);
 puts("PASS late vehicle birth, generation, growth, moved hull, connect/disconnect, rollback and solid links");
 return 0;
}
"""


def fixture():
    def section(path, left, right):
        text = (SRC / path).read_text(encoding="utf-8")
        start = text.index(left)
        return text[start:text.index(right, start)]

    vehicle = "game/gsc_host/g_cod1_vehicle_host.inc"
    source = FIXTURE
    for key, path, start, end in (
        ("vehicle contents", vehicle, "static int GscVehicleContents(", "static int GscVehicleDriverCurrent("),
        ("typed path owner", "game/g_cod1_path_entity_registry.inc", "static int Cod1PathRecordOwns(",
         "cod1PathContact_t G_Cod1PathPhysicalContact("),
        ("server contents", "server/sv_cod1_spatial.inc", "static int CS_Contents(", "typedef struct {"),
        ("graph birth through connect", "game/g_cod1_node_graph_stage.inc",
         "int G_Cod1NodeGraphVehicleBirth(", '#include "g_cod1_node_disconnectpaths.inc"'),
        ("vehicle finish", vehicle, "static int GscVehicleFinish(", "static int GscVehiclePrepare("),
    ):
        marker = f"/* {key} */"
        assert source.count(marker) == 1
        source = source.replace(marker, section(path, start, end))
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "late.c").write_text(fixture(), encoding="utf-8")
        includes = ["/I" + str(base / part) for base in (SRC, ROOT / "src") for part in ("game", "server")]
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        *includes, *flags, "late.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "late.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
