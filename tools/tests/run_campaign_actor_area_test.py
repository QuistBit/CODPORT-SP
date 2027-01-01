"""Check GAME spawn occupancy against the actual ENGINE area walker and Actor bounds."""
import argparse
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "tools/source-revisions/campaign/src"


def section(source, first, after):
    start = source.index(first)
    return source[start:source.index(after, start)]


def probe():
    spatial = (SRC / "server/sv_cod1_spatial.inc").read_text(encoding="utf-8")
    apply = (SRC / "server/sv_cod1_actor_model_apply.inc").read_text(encoding="utf-8")
    spawn = (SRC / "game/gsc_host/g_cod1_actor_spawn_factory.inc").read_text(encoding="utf-8")
    members = section(spatial, "typedef struct {", '#include "sv_cod1_location_trace.h"')
    walker = section(spatial, "static cod1SpatialActorState_t cod1SpatialActors", "/* Exact native two-pass")
    link = section(apply, "static int CS_ModelAreaBounds(", "static int CAM_LinkReady(")
    occupancy = section(spawn, "static int ActorSpawnArea(", "static int ActorSpawnSample(")
    return (TEST.replace("@SV@", members + walker)
            .replace("@LINK@", link).replace("@GAME@", occupancy))


TEST = r"""
#include <assert.h>
#include <float.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "cod1_spatial.h"

enum {MAX_GENTITIES=8,ENTITYNUM_WORLD=6,ENTITYNUM_NONE=7,
      SVF_CAPSULE=8,SVF_NOCLIENT=4,SVF_BOT=2,SVF_CASTAI=1,
      COD1_ACTOR_CAPACITY=2,PM_NORMAL=0,PM_NOCLIP=1,PM_DEAD=3};
typedef float vec3_t[3];
typedef struct {struct {int pm_type;} ps;} Player;
typedef struct {
 struct {int number;} s;
 struct {int linked,bmodel,svFlags,contents;vec3_t mins,maxs,absmin,absmax,currentOrigin,currentAngles;} r;
 Player *client;
 int health;
} sharedEntity_t;
typedef sharedEntity_t gentity_t;
typedef struct svEntity_s {struct svEntity_s *nextEntityInWorldSector;} svEntity_t;
typedef struct worldSector_s {
 int axis;
 float dist;
 svEntity_t *entities;
 struct worldSector_s *children[2];
} worldSector_t;
static struct {sharedEntity_t *gentities;int gentitySize,num_entities;svEntity_t svEntities[MAX_GENTITIES];} sv;
static gentity_t g_entities[MAX_GENTITIES];
static worldSector_t sv_worldSectors[3];
static int sv_numworldSectors=3;
static sharedEntity_t *SV_GentityNum(int i){return g_entities+i;}
static sharedEntity_t *SV_GEntityForSvEntity(svEntity_t *e){return g_entities+(e-sv.svEntities);}
static int CM_HasV59(void){return 1;}
static int VectorCompare(const float*a,const float*b){return a[0]==b[0]&&a[1]==b[1]&&a[2]==b[2];}
static int modelCurrent=1;
static int CS_ModelLaneCurrent(int i){return i==1&&modelCurrent;}
@SV@

/* The model provider owns a live selection with an independent XY envelope. */
typedef struct {vec3_t mins,maxs;} c1mBounds_t;
typedef struct {cod1SpatialActorKey_t key;c1mBounds_t topology;} cod1DObjInstance_t;
static cod1DObjInstance_t model,*cod1DObjInstances[MAX_GENTITIES];
static int C1DT_FirstModelBounds(const c1mBounds_t *m,c1mBounds_t *out){*out=*m;return 1;}
static int CS_FreshBodyModel(int slot,cod1SpatialActorState_t *s){assert(0);return 0;}
@LINK@

typedef struct {unsigned slot;} GscEntityRef;
typedef struct {float origin[3];} Source;
typedef struct {Source *source;} ActorSpawnQuery;
static struct {uint64_t serial;} cod1Actors[COD1_ACTOR_CAPACITY];
static unsigned cod1ActorByEntity[MAX_GENTITIES];
static struct {int num_entities;} level;
static int sessionCurrent=1,leaseCurrent=1;
static int ActorSpawnQueryCurrent(ActorSpawnQuery*q){return sessionCurrent;}
static float C1TeleportFloat(double d){return (float)d;}
static int G_Cod1EntityCapture(const gentity_t *e,GscEntityRef *out){out->slot=e->s.number;return 1;}
static gentity_t *G_Cod1CompletedLocalPlayer(void){return g_entities;}
static int ActorInheritedCertificate(const GscEntityRef *r,uint64_t serial){
 return leaseCurrent&&r->slot==1&&serial==13;
}
#define trap_Cod1SpatialArea SV_Cod1SpatialArea
@GAME@

static void place(float x,float y,float z,unsigned flags){
 const float o[]={x,y,z};
 cod1SpatialActorState_t *a=cod1SpatialActors+1;
 sharedEntity_t *e=g_entities+1;
 memset(a,0,sizeof(*a));memset(e,0,sizeof(*e));
 a->entity=e;a->active=a->hasDObj=1;a->flags=flags;a->contents=COD1_SPATIAL_ACTOR_CONTENTS;
 a->key.epoch=cod1SpatialEpoch=11;a->key.generation=3;a->key.lease=13;a->key.slot=1;
 model.key=a->key;cod1DObjInstances[1]=&model;
 e->s.number=e->r.linked=1;e->r.svFlags=SVF_NOCLIENT;e->health=30;
 for(int k=0;k<3;++k){
  a->origin[k]=e->r.currentOrigin[k]=o[k];
  a->mins[k]=e->r.mins[k]=k==2?0:-15;
  a->maxs[k]=e->r.maxs[k]=k==2?72:15;
  e->r.absmin[k]=o[k]+e->r.mins[k]-1;
  e->r.absmax[k]=o[k]+e->r.maxs[k]+1;
  model.topology.mins[k]=-6;model.topology.maxs[k]=6;
 }
 assert(CS_LinkModelArea(1,a));
}

static int area(int sweep,int capacity,int *count){
 cod1SpatialAreaQuery_t q={COD1_SPATIAL_VERSION,sizeof(q),{-15,-15,0},{15,15,72},COD1_SPATIAL_OCCUPANCY_MASK};
 int status,slots[MAX_GENTITIES]={0};
 if(sweep){
  cod1SpatialArea_t a={0};
  a.mins=q.mins;a.maxs=q.maxs;a.mask=q.contentsMask;
  status=CS_Area_r(sv_worldSectors,&a,ENTITYNUM_NONE);
  *count=a.count;
  if(*count)assert(a.slots[0]==1);
 }else{
  status=SV_Cod1SpatialArea(&q,slots,capacity,count);
  if(status==COD1_SPATIAL_OK&&*count)assert(slots[0]==1);
 }
 return status;
}
static void check(float x,float y,float z,unsigned flags,int hits,int broad){
 int count=-1;
 Source point={{0}};ActorSpawnQuery q={&point};
 place(x,y,z,flags);
 assert(area(0,MAX_GENTITIES,&count)==COD1_SPATIAL_OK&&count==hits);
 assert(ActorSpawnArea(&q)==!hits);
 assert(area(1,MAX_GENTITIES,&count)==COD1_SPATIAL_OK&&count==broad);
}
int main(void){
 int count=-1;
 Source point={{0}};ActorSpawnQuery q={&point};
 const unsigned flag=COD1_SPATIAL_NATIVE_DOBJ_FLAG;
 sv.gentities=g_entities;sv.gentitySize=sizeof(gentity_t);sv.num_entities=level.num_entities=2;
 cod1ActorByEntity[1]=1;cod1Actors[0].serial=13;
 sv_worldSectors[0].axis=0;sv_worldSectors[0].dist=0;
 sv_worldSectors[0].children[0]=sv_worldSectors+1;sv_worldSectors[0].children[1]=sv_worldSectors+2;
 sv_worldSectors[1].axis=sv_worldSectors[2].axis=-1;
 sv_worldSectors[1].entities=sv.svEntities+1;
 /* A running soldier can swap a rifle without relinking. That model
  * transaction checks the stored area bit for bit after the motion link.
  * Rounding z + height before adding the margin crosses an ULP here. */
 place(-488.962921f,2624.12354f,-8.87456226f,flag);
 assert(cod1SpatialActors[1].areaMaxs[2]==(float)((double)g_entities[1].r.currentOrigin[2]+72.0+1.0));
 assert(cod1SpatialActors[1].areaMins[2]==(float)((double)g_entities[1].r.currentOrigin[2]-1.0));
 {
  cod1SpatialActorState_t next=cod1SpatialActors[1];
  vec3_t low,high;
  assert(CS_ModelAreaBounds(&next,&model.topology,low,high));
  assert(VectorCompare(next.areaMins,cod1SpatialActors[1].areaMins));
  assert(VectorCompare(next.areaMaxs,cod1SpatialActors[1].areaMaxs));
  assert(low[0]==next.origin[0]-16 && high[0]==next.origin[0]+16);
  assert(next.areaMins[0]==next.origin[0]-64 && next.areaMaxs[0]==next.origin[0]+64);
  next.hasDObj=0;
  assert(CS_ModelAreaBounds(&next,NULL,low,high));
  assert(VectorCompare(next.areaMins,low)&&VectorCompare(next.areaMaxs,high));
  next.maxs[2]=next.origin[2]=FLT_MAX;
  assert(!CS_ModelAreaBounds(&next,NULL,low,high));
 }
 /* A sector candidate can intersect only the DObj envelope. */
 check(74,50,-65,flag,0,1);
 check(-74,0,0,flag,0,1);
 check(0,79,0,flag,0,1);
 check(0,79.25f,0,flag,0,0);
 /* Exact and adjacent physical faces, including the link epsilon. */
 check(31,31,-73,flag,1,1);
 check(-31,-31,73,flag,1,1);
 check(31.25f,0,0,flag,0,1);
 check(0,-31.25f,0,flag,0,1);
 check(0,0,73.25f,flag,0,0);
 check(0,0,-73.25f,flag,0,0);
 /* A narrow model cannot remove a real hull overlap for service 44. */
 check(25,0,0,0x10,1,0);
 check(25,0,0,0,1,1);
 check(74,0,0,0,0,0);
 /* Preserve the native mask, client-independent health policy and ownership checks. */
 place(0,0,0,flag);
 assert(area(0,0,&count)==COD1_SPATIAL_OVERFLOW&&count==1);
 g_entities[1].health=0;assert(ActorSpawnArea(&q)==1);
 leaseCurrent=0;assert(ActorSpawnArea(&q)==-1);leaseCurrent=1;
 g_entities[1].health=1;assert(ActorSpawnArea(&q)==0);
 sessionCurrent=0;assert(ActorSpawnArea(&q)==-1);sessionCurrent=1;
 place(74,0,0,flag);
 modelCurrent=0;assert(ActorSpawnArea(&q)==-1);modelCurrent=1;
 ++cod1SpatialActors[1].origin[0];assert(ActorSpawnArea(&q)==-1);
 place(0,0,0,flag);
 cod1SpatialActors[1].contents=1;assert(ActorSpawnArea(&q)==1);
 cod1SpatialActors[1].key.generation=0;assert(ActorSpawnArea(&q)==-1);
 puts("Actor linked hulls, DObj envelopes and spawn occupancy passed.");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "area.c").write_text(probe(), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(SRC / "game"), "area.c", "/link", "/incremental:no"],
                       check=True, cwd=path)
        subprocess.run([path / "area.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
