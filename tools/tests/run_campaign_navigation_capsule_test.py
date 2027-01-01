"""Test direct actor capsules, including the paired travel solve and reentrant boundaries."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
src = ROOT / "src"
ov = ROOT / "tools/source-revisions/campaign/src"
g = ov / "game"
world = g / "g_cod1_navigation_world.inc"
cm = src / "qcommon/cm_v59.c"
sp = ov / "server/sv_cod1_spatial.inc"
host = g / "gsc_host/g_cod1_entity_host.c"
loco = g / "gsc_host/g_cod1_actor_locomotion_resources.inc"
step = src / "game/gsc_host/g_cod1_actor_path_step.inc"
PROBE = r"""
/* Synthetic external boundaries for actual GAME movement import, view and
 * SV capsule dispatch. These tests never substitute gameplay production. */
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <limits.h>
#include <float.h>
#include <stdarg.h>
#include "g_local.h"
#include "bg_cod1_actor_move_api.h"
#include "cod1_capsule_read.h"
#include "cod1_world_contact.h"
#include "g_cod1_mesh_contact.h"
gentity_t g_entities[MAX_GENTITIES];
enum { BASE, FIRST, OLD, PREDICTION, ENTITY, ENTITY_BAD, DIAG, FLUSH, CHANGE, REFUSE,
 FAILED, REBOUND, PAUSE, COUNT, EPOCH, LOST, CANCEL, TAMPER, MOUNTED, STALE, MUTATE,
 NO_MODEL, WRONG_SIZE, AFTER, TARGET_ERROR, FRESH_TICK, BAD_PASS, SECOND, RESET_DLL,
 FENCE, INACTIVE, IGNORED, TARGET_NO_MASK, CLIPPED, BAD_RESULT, INTRO,
 INSET, INSET_LIMIT, INSET_MESH, INSET_ENTITY, INSET_LONG, INSET_PLANE, INSET_MASK, INSET_SOLID, INSET_NAN, END_CASES };
static int mode,calls,replays,captures,queries,targets,ownerChecks,events,legacy,qualified,body,original;
static int epoch=41,g_cod1MapEntities=1,cod1PathWorldPhase;
level_locals_t level;
static struct {uint64_t serial,receipt,epoch;int now,count,busy,cancelled;unsigned mask;} cod1NavigationWorld;
#define G_Cod1EntityMapEpoch() epoch
#define G_Cod1EntityStorageProtected(p,n) 0
#define Cod1PathWorldOverlap(p,n,q,m) ((p)==(void*)(q))
#define G_Printf(...) abort()
enum {C1NW_CAPTURE,C1NW_CURRENT};
static int C1NW_Visit(int*i,unsigned mask,int phase,uint64_t*checked){
 *i=0;
 if(phase==C1NW_CAPTURE){captures++;original=body;return 1;}
 replays++;return original==body;
}
@NAV@
static int codWorld=1,codContext=1,diagWasEnabled;
static struct { int integer; }diag,*cod1Diag=&diag;
@CM@
/* Select a provider boundary per actual trace. No artificial
 * callback runs between the C1APMove ground and slide queries. */
enum { START_RETRY=END_CASES+1, BUMP_THEN_FAIL, WATCH0, WATCH1, CONTACT, PEER };
static int travel,initial,following,firstMask,secondMask;
static void boundary(void){
 if(!travel)return;
 mode=calls==1?initial:calls==2?following:following==BUMP_THEN_FAIL?MUTATE:BASE;
 diag.integer=mode==DIAG||mode==CHANGE;
 diagWasEnabled=mode==FLUSH;
 cod1Diag=mode==INACTIVE?NULL:&diag;
}
static int sv_numworldSectors=1;
static int sv_worldSectors;

typedef struct {int count,slots[2];uint32_t mask;const float*mins,*maxs;} cod1SpatialArea_t;
typedef struct {int active,hasDObj,flags;float areaMins[3],areaMaxs[3];} SceneEntry;
static SceneEntry cod1SpatialActors[2];
static sharedEntity_t entities[MAX_GENTITIES];
static playerState_t players[MAX_CLIENTS];
static struct {sharedEntity_t*gentities;playerState_t*gameClients;int gentitySize,gameClientSize;}
 sv={entities,players,sizeof(sharedEntity_t),sizeof(playerState_t)};
#define SV_GentityNum(slot) (entities+(slot))
#define CM_HasV59() 1
#define CS_TableReady() 1
#define CS_Passes(p) ((p)[0]==72&&(p)[1]==ENTITYNUM_NONE)
#define CS_WorldTraceValid(r,m) 1
#define CS_LocationTarget(...) (abort(),0)
#define VectorCompare(a,b) (!memcmp(a,b,12))
vec3_t vec3_origin={0};
#define CS_PointMissesArea(...) (abort(),0)
#define CS_Ignored(x,y,z) (mode==IGNORED)
#define CS_Contents(x,y,z) (*(z)=mode==TARGET_NO_MASK?0:1,COD1_SPATIAL_OK)
#define Com_Printf(...) (events++)
#define CS_TargetTrace(t,slot,...) Target(t,slot)
static int Target(trace_t*t,int slot){
 targets++;
 if(mode==ENTITY_BAD)body++;
 memset(t,0,sizeof(*t));t->fraction=travel?1.0f:0.25f;
 if(mode==TARGET_ERROR)return COD1_SPATIAL_STALE;
 return COD1_SPATIAL_OK;
}
static int CS_Area_r(int sec,cod1SpatialArea_t*a,int skip){
 if(mode==ENTITY||mode==ENTITY_BAD||mode==TARGET_ERROR||mode==TARGET_NO_MASK||mode==IGNORED)
  {a->count=1;a->slots[0]=1;}
 return COD1_SPATIAL_OK;
}
static int CM_Cod1NativeWorldTrace(trace_t*t,const float*start,const float*end,const float*mins,const float*maxs,int mask,int capsule){
 assert(capsule);queries++;memset(t,0,sizeof(*t));
 t->fraction=mode==CLIPPED?0:1;t->entityNum=ENTITYNUM_NONE;
 if(travel){
  assert(queries==calls&&queries<=3);
  if(queries==1)firstMask=mask;
  if(queries==2)secondMask=mask;
  memcpy(t->endpos,end,12);
  if(mode==START_RETRY||mode==BUMP_THEN_FAIL){
   t->fraction=0;t->startsolid=1;t->entityNum=ENTITYNUM_WORLD;
   t->contents=mask&0x2000000;memcpy(t->endpos,start,12);
  }else if(end[2]<start[2]){
   t->fraction=(start[2]-15)/(start[2]-end[2]);t->endpos[2]=15;
   t->plane.normal[2]=1;t->entityNum=ENTITYNUM_WORLD;
  }
 }
 if(cod1Diag&&cod1Diag->integer){events++;if(mode==CHANGE)body++;}
 if(mode==FLUSH)diagWasEnabled=0;
 if(mode==FAILED)return 0;
 if(mode==PAUSE)cod1PathWorldPhase=3;
 if(mode==COUNT)level.num_entities++;
 if(mode==EPOCH)epoch++;
 if(mode==CANCEL)cod1NavigationWorld.cancelled=1;
 if(mode==FRESH_TICK)level.time+=50;
 if(mode==BAD_RESULT)t->entityNum=ENTITYNUM_NONE+1;
 if(mode==FENCE){diag.integer=1;body++;}
 if(mode==LOST)G_Cod1NavigationWorldEnd(cod1NavigationWorld.receipt);
 return 1;
}
@FINITE@
@SERVER@
@ENTRY@
static int QDECL mockSyscall(int which,...){
 va_list args;
 const cod1SpatialTraceQuery_t *in;
 trace_t *out;
 va_start(args,which);in=va_arg(args,const cod1SpatialTraceQuery_t*);out=va_arg(args,trace_t*);va_end(args);
 int status;assert(which==G_COD1_NAVIGATION_CAPSULE);calls++;qualified++;
 boundary();
 status=SV_Cod1NavigationCapsule(in,out);
  if(mode>=INSET&&mode<END_CASES){
   assert(status==COD1_CAPSULE_READ_WORLD);
   out->entityNum=mode==INSET_ENTITY?10:mode==INSET_MESH?MAX_CLIENTS+1:ENTITYNUM_WORLD;
   if(mode==INSET_MESH)status=COD1_SPATIAL_OK;
   out->fraction=mode==INSET_LIMIT?-C1_V59_MESH_EPSILON:-6.81621e-8f;
   if(mode==INSET_LONG)out->fraction=nextafterf(-C1_V59_MESH_EPSILON,-1.f);
   out->endpos[2]=15.00002f;
   out->contents=mode==INSET_MASK?4:1;
   out->plane.normal[2]=mode==INSET_PLANE?0:.999f;
   out->allsolid=mode==INSET_SOLID;
   if(mode==INSET_NAN)out->plane.dist=NAN;
  }
 if(mode==REBOUND){cod1CapsuleReads=0;body++;}
 if(mode==TAMPER)((cod1SpatialTraceQuery_t*)in)->start[1]++;
 return status;
}
@DLL@
int trap_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t*in,trace_t*out){
 legacy++;calls++;boundary();
 if(mode==MUTATE||mode==SECOND||mode==INTRO)body++;
 return SV_Cod1SpatialCapsuleTrace(in,out);
}
typedef struct {unsigned actorIndex;struct {unsigned slot;}entity;}cod1ActorLease_t;
typedef struct {struct {struct {cod1ActorLease_t lease;}owner;}clock;}MapOwner;
typedef struct {MapOwner*owner;uint64_t world;struct{unsigned char image[264];float origin[3];}fields;
 float gravity;unsigned flags;struct{uint64_t serial;}contact;}C1MapMovement;
typedef struct {struct {float world[3];unsigned physics;}motion;C1APMovement move;
 unsigned flags,ground;int changed;} C1PredictionStep;
enum { COD1_ACTOR_CAPACITY=32 };
static struct {struct{int mounted;}turretMount;struct{uint64_t serial;}avoidance77c;}cod1Actors[COD1_ACTOR_CAPACITY];
static int ActorMapMovementCurrent(void*ctx){ownerChecks++;return mode!=REFUSE&&!(mode==AFTER&&ownerChecks==2);}
static int prediction(void*ctx){ownerChecks++;if(mode==INTRO)body++;return 1;}
@MASK@
@CALL@
@ACTOR@
static struct{int base;}cod1TurretWatches[2];
@TRAVEL@
static int query(void*ctx,const float*a,const float*b,const float*lo,const float*hi,int pass,uint32_t mask,C1APTrace*out){
 C1MapMovement *c=ctx;
 int (*f)(void*)=mode==PREDICTION||mode==MUTATE||mode==INTRO?prediction:ActorMapMovementCurrent;
 return ActorCapsuleMoveTrace(&c->world,72,ActorPredictionMask(c->fields.image+16),f,c,a,b,lo,hi,pass,mask,out,NULL);
}
static void run(int scenario,unsigned ownerMask){
 MapOwner owner={0};C1MapMovement c={0};
 float a[3]={10,12,15},b[3]={10,12,13},lo[3]={-12,-12,0},hi[3]={12,12,50};
 C1APTrace tr={0},old;
 int ok,expected;
 mode=scenario;epoch=41;level.time=700;level.num_entities=80;
 if(mode==INSET_MESH){
  gentity_t*mesh=g_entities+MAX_CLIENTS+1;level.num_entities=MAX_CLIENTS+2;
  mesh->inuse=mesh->r.linked=mesh->r.bmodel=qtrue;
  mesh->s.number=MAX_CLIENTS+1;mesh->s.modelindex=5;mesh->r.contents=1;
 }
 calls=replays=captures=queries=targets=ownerChecks=events=legacy=qualified=body=original=0;
 cod1PathWorldPhase=cod1NavigationWorld.cancelled=cod1NavigationWorld.busy=0;
 cod1NavigationWorld.receipt=0;diagWasEnabled=mode==FLUSH;cod1Diag=mode==INACTIVE?NULL:&diag;
 diag.integer=mode==DIAG||mode==CHANGE;
 memset(cod1Actors,0,sizeof(cod1Actors));cod1Actors[0].turretMount.mounted=mode==MOUNTED;
 owner.clock.owner.lease.entity.slot=72;c.owner=&owner;
 C1APSetU(c.fields.image+16,0x64,ownerMask);
 cod1CapsuleReads=0;cod1ModelReads=mode!=NO_MODEL;
 if(mode!=OLD){
  int accepted=G_Cod1AcceptCapsuleReads(COD1_SPATIAL_VERSION,sizeof(cod1SpatialTraceQuery_t)+(mode==WRONG_SIZE),sizeof(trace_t));
  assert(accepted==(mode==WRONG_SIZE?-1:COD1_CAPSULE_READ_API));
 }
 if(mode==RESET_DLL)dllEntry(mockSyscall);
 if(mode==STALE){assert(G_Cod1NavigationWorldBegin(ownerMask,&c.world));body++;}
 old=tr;
 ok=C1APQueryHull(query,&c,a,b,lo,hi,mode==BAD_PASS?71:72,ownerMask,&tr);
 expected=!(mode==ENTITY_BAD||mode==CHANGE||mode==REFUSE||mode==FAILED||mode==REBOUND||
  mode==PAUSE||mode==COUNT||mode==EPOCH||mode==LOST||mode==CANCEL||mode==TAMPER||
  mode==STALE||mode==MUTATE||mode==AFTER||mode==TARGET_ERROR||mode==FRESH_TICK||
   mode==BAD_PASS||mode==FENCE||mode==BAD_RESULT||mode==INTRO||mode>=INSET_ENTITY);
  if(mode==INSET||mode==INSET_LIMIT)
   assert(ok&&tr.fraction==0&&tr.entity==2046&&tr.end[2]==15.00002f&&tr.normal[2]==.999f&&!tr.startsolid);
  if(mode==INSET_MESH)assert(ok&&tr.fraction==0&&tr.entity==MAX_CLIENTS+1&&tr.end[2]==15.00002f&&tr.normal[2]==.999f);
 if(ok!=expected){fprintf(stderr,"unexpected verdict %d case %d checks %d\n",ok,mode,replays);abort();}
 if(!ok)assert(!memcmp(&tr,&old,sizeof(old)));
 if(mode==BAD_PASS){assert(!calls&&!ownerChecks&&!captures);return;}
 assert(captures==1);
 if(mode==REFUSE)assert(!calls&&!queries&&ownerChecks==1);
 else assert(calls==1&&queries==1);
 if(mode==OLD||mode==RESET_DLL||mode==PREDICTION||mode==MOUNTED||mode==STALE||mode==MUTATE||mode==NO_MODEL||mode==WRONG_SIZE||mode==INTRO)
  assert(legacy==1&&qualified==0);
 else if(mode!=REFUSE)assert(qualified==1&&!legacy);
 if(mode==ENTITY||mode==ENTITY_BAD||mode==TARGET_ERROR)assert(targets==1);else assert(!targets);
 if(mode==ENTITY)assert(tr.entity==1&&tr.fraction==.25f);
 if(mode==DIAG||mode==CHANGE||mode==TARGET_ERROR)assert(events==1);else assert(!events);
 switch(mode){
 case OLD:case RESET_DLL:case PREDICTION:case MOUNTED:case STALE:case MUTATE:case NO_MODEL:case WRONG_SIZE:
 case INTRO:case ENTITY:case ENTITY_BAD:case DIAG:case CHANGE:case FLUSH:case REBOUND:case INACTIVE:case FENCE:case INSET_MESH:
  assert(replays==2);break;
 default:assert(replays==1);
 }
 if(mode==SECOND){
  old=tr;assert(!C1APQueryHull(query,&c,a,b,lo,hi,72,ownerMask,&tr));
  assert(!memcmp(&tr,&old,sizeof(old))&&calls==2&&queries==2&&replays==2&&legacy==1&&qualified==1);
 }
 if(c.world)G_Cod1NavigationWorldEnd(c.world);
}
static void aliases(void){
 union { cod1SpatialTraceQuery_t input;trace_t result; }same={0};
 trace_t out={0};cod1SpatialTraceQuery_t q={0};
 assert(SV_Cod1NavigationCapsule(&same.input,&same.result)==COD1_SPATIAL_INVALID);
 assert(SV_Cod1NavigationCapsule(&same.input,(trace_t*)((char*)&same+4))==COD1_SPATIAL_INVALID);
 assert(SV_Cod1NavigationCapsule((const cod1SpatialTraceQuery_t*)sv.gentities,&out)==COD1_SPATIAL_INVALID);
 assert(SV_Cod1NavigationCapsule(&q,(trace_t*)sv.gameClients)==COD1_SPATIAL_INVALID);
 assert(SV_Cod1NavigationCapsule(&q,(trace_t*)cod1SpatialActors)==COD1_SPATIAL_INVALID);
 assert(SV_Cod1NavigationCapsule(&q,(trace_t*)&sv)==COD1_SPATIAL_INVALID);
 assert(SV_Cod1NavigationCapsule(NULL,&out)==COD1_SPATIAL_INVALID);
 assert(SV_Cod1NavigationCapsule(&q,NULL)==COD1_SPATIAL_INVALID);
 assert(CS_ReadOverlaps((void*)(UINTPTR_MAX-3),5,&out,sizeof(out)));
 assert(CS_ReadOverlaps(&q,8,(char*)&q+7,2));
 assert(CS_ReadOverlaps((char*)&q+7,2,&q,8));
 assert(!CS_ReadOverlaps(&q,8,(char*)&q+8,2));
 assert(!queries&&!calls);
}
static C1APMovement pairReference;
static void pair(unsigned mask,int first,int second,int accept,int traces,int imports,int visits){
 MapOwner owner={0};C1MapMovement c={0};
 C1PredictionStep s={0};
 C1APMovement old;
 unsigned char life[C1AP_BYTES]={0};
 int ok;
 travel=1;initial=first;following=second;mode=BASE;firstMask=secondMask=0;
 calls=replays=captures=queries=targets=ownerChecks=events=legacy=qualified=body=original=0;
 epoch=41;level.time=700;level.num_entities=80;
 cod1PathWorldPhase=cod1NavigationWorld.cancelled=cod1NavigationWorld.busy=0;
 cod1NavigationWorld.receipt=0;diagWasEnabled=diag.integer=0;cod1Diag=&diag;
 memset(cod1Actors,0,sizeof(cod1Actors));cod1Actors->turretMount.mounted=first==MOUNTED;
 owner.clock.owner.lease.entity.slot=72;c.owner=&owner;c.gravity=800;
 c.contact.serial=first==CONTACT;cod1Actors->avoidance77c.serial=first==PEER;
 cod1TurretWatches[0].base=first==WATCH0;cod1TurretWatches[1].base=first==WATCH1;
 c.fields.origin[0]=10;c.fields.origin[1]=12;c.fields.origin[2]=15;
 C1APSetU(c.fields.image+16,0x64,mask);
 C1APSetS(life,0x18,2046);C1APSetU(life,0x3c,72);C1APSetU(life,0x48,50);
 C1APSetU(life,0x64,mask);C1APSetF(life,0x4c,-12);C1APSetF(life,0x50,-12);
 C1APSetF(life,0x58,12);C1APSetF(life,0x5c,12);C1APSetF(life,0x60,50);
 s.motion.world[0]=4;s.motion.physics=1;
 cod1ModelReads=1;cod1CapsuleReads=0;
 if(first!=OLD)assert(G_Cod1AcceptCapsuleReads(COD1_SPATIAL_VERSION,sizeof(cod1SpatialTraceQuery_t),
                       sizeof(trace_t))==COD1_CAPSULE_READ_API);
 if(first==STALE){assert(G_Cod1NavigationWorldBegin(mask,&c.world));body++;}
 old=s.move;ok=ActorMapTravelSolve(&c,&s,life);
 if(ok!=accept||calls!=traces||queries!=traces||qualified!=imports||replays!=visits){
  fprintf(stderr,"travel %d/%d mask %x, accept %d calls %d queries %d imports %d visits %d\\n",
       first,second,mask,ok,calls,queries,qualified,replays);abort();
 }
 assert(captures==1&&qualified+legacy==calls&&firstMask==(int)mask);
 if(traces>=2)assert(secondMask==(int)(first==START_RETRY?mask&~0x2000000u:mask));
 if(first==ENTITY||second==ENTITY||second==ENTITY_BAD||second==TARGET_ERROR)assert(targets==1);
 if(first==DIAG||second==DIAG||second==CHANGE)assert(events==1);
 if(!ok)assert(!memcmp(&s.move,&old,sizeof(old)));
 else{
  assert(ownerChecks==2+calls&&s.ground==2046&&!s.changed&&s.move.result==1&&s.move.counter==1);
  assert(C1APF(s.move.physics,0)==14&&C1APF(s.move.physics,8)==15);
  if(first==OLD)pairReference=s.move;
  else if(first!=START_RETRY)assert(!memcmp(&pairReference,&s.move,sizeof(pairReference)));
 }
 if(first==BASE&&second==BASE){
  /* Re-enter the solve on the very same receipt. An altered row
   * must fail ordinary replay before any movement can be published. */
  old=s.move;body++;
  assert(!ActorMapTravelSolve(&c,&s,life));
  assert(legacy==1&&calls==3&&replays==2&&!memcmp(&s.move,&old,sizeof(old)));
 }
 if(c.world)G_Cod1NavigationWorldEnd(c.world);
 travel=0;
}
static void pairs(unsigned mask){
 /* Geometry and all 364 bytes of the solver result match a legacy engine. */
 pair(mask,OLD,BASE,1,2,0,3);
 pair(mask,BASE,BASE,1,2,2,1);
 pair(mask,MOUNTED,BASE,1,2,0,3);
 for(int i=WATCH0;i<=PEER;i++)pair(mask,i,BASE,1,2,1,2);
 pair(mask,STALE,BASE,0,1,0,2);
 pair(mask,START_RETRY,BASE,1,3,1,3);
 pair(mask,BASE,BUMP_THEN_FAIL,0,3,2,2);
 int fallback[]={ENTITY,DIAG,FLUSH,INACTIVE};
 for(unsigned i=0;i<sizeof(fallback)/sizeof(*fallback);i++){
  pair(mask,fallback[i],BASE,1,2,1,3);
  pair(mask,BASE,fallback[i],1,2,2,2);
 }
 int mutation[]={CHANGE,ENTITY_BAD,REBOUND,FENCE};
 for(unsigned i=0;i<sizeof(mutation)/sizeof(*mutation);i++)pair(mask,BASE,mutation[i],0,2,2,2);
 int failure[]={REFUSE,COUNT,EPOCH,PAUSE,LOST,CANCEL,TAMPER,FRESH_TICK,BAD_RESULT,FAILED,TARGET_ERROR};
 for(unsigned i=0;i<sizeof(failure)/sizeof(*failure);i++)pair(mask,BASE,failure[i],0,2,2,1);
}
int main(void){
 dllEntry(mockSyscall);
 aliases();
 assert(G_Cod1AcceptCapsuleReads(COD1_SPATIAL_VERSION+1,sizeof(cod1SpatialTraceQuery_t),sizeof(trace_t))==-1);
 assert(G_Cod1AcceptCapsuleReads(COD1_SPATIAL_VERSION,sizeof(cod1SpatialTraceQuery_t),sizeof(trace_t)-1)==-1);
 for(int j=0;j<2;j++)for(int i=1;i<END_CASES;i++)run(i,j?0x2820011:0x820011);
 pairs(0x820011);pairs(0x2820011);
 puts("PASS real C1APMove, both masks, adjacent travel, legacy replay, retry, dynamic and stale inputs");
 printf("PASS %d navigation capsule cases\n",2*(END_CASES-1));return 0;
}
"""


def replace(text, key, value):
    assert text.count(key) == 1
    return text.replace(key, value)


def chunk(text,start,stop):
 i=text.index(start)
 return text[i:text.index(stop,i+len(start))]
def routine(text,start):
 i=text.index(start);return text[i:text.index('\n}',i)+2]
def probe(m):
 code=PROBE
 for key,body in {
  'NAV':chunk(m[world],'void G_Cod1NavigationWorldEnd(', '#include "g_cod1_contact_world.inc"'),
  'CM':routine(m[cm],'int CM_Cod1CapsuleReadAvailable('),
  'FINITE':chunk(m[sp],'static int CS_Finite(', 'static int CS_Passes('),
  'SERVER':chunk(m[sp],'static int CS_QueryTrace(', '/* R113 reuses'),
  'ENTRY':chunk(m[g/'g_syscalls.c'],'static int ( QDECL * syscall )','/* A module loaded by an older engine'),
  'DLL':'\n'.join(routine(m[g/'g_syscalls.c'], name) for name in
                  ('int G_Cod1AcceptCapsuleReads(', 'int G_Cod1CapsuleReadsActive(',
                   'int trap_Cod1NavigationCapsule(')),
  'MASK':routine(m[loco],'static unsigned ActorPredictionMask('),
  'CALL':routine(m[host],'static int ActorMapFirstCapsule(int(*current)'),
  'ACTOR':routine(m[loco],'static int ActorCapsuleMoveTrace('),
   'TRAVEL':routine(m[step],'static int ActorMapMovementTrace(')+'\n'+chunk(m[step],'typedef struct {C1MapMovement*move;uint64_t adjacent;}', '/* A step can touch'),
 }.items():code=replace(code,'@'+key+'@',body)
 return code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    files = (world, cm, sp, host, loco, step, g / "g_syscalls.c")
    code = probe({p: p.read_text(encoding="utf-8") for p in files})
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "test.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/TC", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/DGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", *flags,
                        "/I", g, "/I", src / "game", "/I", src / "qcommon",
                        "test.c", "/link", "/incremental:no", "/stack:8388608"], cwd=folder, check=True)
        subprocess.run([folder / "test.exe"], cwd=folder, check=True)


if __name__ == "__main__":
    main()
