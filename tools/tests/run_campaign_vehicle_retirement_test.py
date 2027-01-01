"""Vehicle deletion, sound owners and retirement after a script handoff."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
CHECK = r"""
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum {qtrue=1,qfalse=0};
enum {MAX_GENTITIES=32,TR_STATIONARY=0,ET_GENERAL=0,COD1_VEHICLE_NET_MARKER=679};
enum {MAX_CLIENTS=2,ENTITYNUM_WORLD=30,GT_SINGLE_PLAYER=1,COD1_DOBJ_VERSION=7,COD1_DOBJ_OK=1};
typedef float vec3_t[3];
typedef struct {uint64_t runtime;} cod1PlaySpace_t;
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {uint64_t epoch;unsigned slot,generation;uint64_t lease;} cod1SpatialActorKey_t;
typedef struct {unsigned version,bytes;cod1SpatialActorKey_t key;} cod1DObjFree_t;
typedef struct {GscEntityRef owner;uint64_t serial;int(*current)(const GscEntityRef*,uint64_t);} GscEntityExecutionCertificate;
typedef struct {GscEntityRef entity;int now_ms;uint64_t vehicle_program;} GscDeleteTransactionRequest;
typedef struct {
 void *context;int (*current)(void*);int (*notify_death)(void*,char*,size_t);
 int (*handoff)(void*,const GscEntityExecutionCertificate*);
} GscDeleteTransactionServices;
typedef struct {int (*invoke)(void*,const GscDeleteTransactionRequest*,const GscDeleteTransactionServices*,char*,size_t);} TestFallback;
typedef struct ent {
 int inuse,health,neverFree,freetime;
 int takedamage,client,aiCharacter,item,freeAfterEvent,nextthink;
 void*think;
 const char *team,*classname,*tagName,*target,*targetname,*message,*spawnitem,*track;
 struct ent *teamchain,*teammaster,*tagParent;
 struct {int bmodel,contents,linkcount,linked;float absmin[3],absmax[3],mins[3],maxs[3],currentOrigin[3],currentAngles[3];}r;
 struct {int solid,loopSound,modelindex,density,eType;struct {int trType;}pos,apos;}s;
} gentity_t;
typedef struct {
 int present,committed,freeing,deleteAttempted,childLinked[2];
 int broken,dobj,modelIndex;
 uint64_t serial,program,treeRevision;
 cod1PlaySpace_t treeSpace;
 uint64_t treeCursor;
 struct {unsigned boneCount;uint64_t topologySerial;}topology;
 char model[128];
 GscEntityRef owner,children[2],target;
 struct {int targetEntity,soundEntities[2];}record;
} GscVehicleRow;
static gentity_t g_entities[32];
typedef struct {
 GscEntityRef owner;
 struct {struct {char text[32];}classname,target,targetname,message,spawnitem,track;}stored;
}cod1EntityNativeStaticRecord_t;
static cod1EntityNativeStaticRecord_t cod1EntityNativeStatic[32];
static GscVehicleRow gscVehicles[32];
static struct {int num_entities,time,spawning,restarted;} level={32,12345};
static struct {int integer;} g_gametype={GT_SINGLE_PLAYER};
static int gscVehicleBusy,cod1EntityReady=1,cod1EntityActive=1;
static uint64_t gscVehicleBankEpoch=1,cod1EntityEpoch=1;
static unsigned cod1ScriptReservation[32],cod1EntityGeneration[32];
static int gscVehicleCancelled,failed,links,frees,children;
static int events,releases,handoffs,blocked,fault,ordinary;
static int G_Cod1MapEntities(void){return 1;}
static uint64_t G_Cod1EntityMapEpoch(void){return 1;}
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){
 return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r->epoch==1&&r->slot<32&&r->generation==cod1EntityGeneration[r->slot]&&g_entities[r->slot].inuse;}
static int G_Cod1EntityDeleteRetiredIdentity(const GscEntityRef*r,const void*l){return !l&&r->generation==cod1EntityGeneration[r->slot]&&!g_entities[r->slot].inuse;}
static int ActorOwnerAllowed(const GscEntityRef*r,int player){return !blocked&&!player&&G_Cod1EntitySameAllocation(r);}
static int GscVehiclePrepared(GscVehicleRow*r){return r->present&&G_Cod1EntitySameAllocation(&r->owner);}
static int current(void*u){return !failed;}
static int fallback(void*u,const GscDeleteTransactionRequest*q,const GscDeleteTransactionServices*a,char*s,size_t n){++ordinary;return 0;}
static const TestFallback *G_Cod1EntityDeleteTransactionHost(void){static TestFallback host={fallback};return &host;}
static int gsc_session_vehicle_transfer_begin(const GscDeleteTransactionRequest*q,const GscDeleteTransactionServices*s){return q->vehicle_program==5&&s->handoff;}
static void GscTestError(char*s,size_t n,const char*m){if(n)snprintf(s,n,"%s",m);}
static int C1V14_Overlap(const void*a,size_t na,const void*b,size_t nb){
 uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;return a&&b&&na&&nb&&(x<=y?y-x<na:x-y<nb);
}
static int GscVehiclePrivate(const void*p,size_t n){return C1V14_Overlap(p,n,g_entities,sizeof(g_entities));}
static int G_Cod1VehicleHandoffCurrent(const GscEntityRef*);
static int trap_Cod1DObjFree(cod1DObjFree_t*q){
 assert(q->version==COD1_DOBJ_VERSION&&q->bytes==sizeof(*q));
 assert(q->key.slot==4&&q->key.epoch==1&&q->key.generation==2&&q->key.lease==12);
 assert(!g_entities[4].r.linked&&g_entities[4].inuse);
 ++releases;
 if(fault==6)return 0;
 if(fault==7)failed=1;
 if(fault==10)++cod1ScriptReservation[4];
 if(fault==11)++level.num_entities;
 if(fault==12)g_entities[27].tagParent=g_entities+4;
 if(fault==13)cod1EntityReady=0;
 if(fault==14)blocked=1;
 return COD1_DOBJ_OK;
}
static void trap_LinkEntity(gentity_t*e){
 assert(g_entities[4].health==0&&frees==0);
 ++links;e->r.linked=qtrue;++e->r.linkcount;
 for(int k=0;k<3;k++){
  e->r.absmin[k]=e->r.currentOrigin[k]+e->r.mins[k]-1;
  e->r.absmax[k]=e->r.currentOrigin[k]+e->r.maxs[k]+1;
 }
}
static void G_FreeEntity(gentity_t*);
/* Seat ownership is exercised against both real hosts in vehicle_seat. */
static void GscVehicleForgetDriver(GscVehicleRow*r,const GscEntityRef*ref){}
@ROUTINES@
static void G_FreeEntity(gentity_t*e){
 GscVehicleDeleteLease*l=&gscVehicleDelete;
 const GscEntityRef*ref=l->refs+l->helper;
 assert((l->helper?links==children:!links)&&e==g_entities+ref->slot);
 if(!G_Cod1VehicleFreePhase(ref,0))return;
 e->r.linked=qfalse;
 if(fault==5)++e->health;
 if(!G_Cod1VehicleFreePhase(ref,1)||!GscVehicleDeleteBeforeFree(ref))return;
 if(!l->helper){
  cod1EntityNativeStaticRecord_t*record=cod1EntityNativeStatic+ref->slot;
  assert(e->target==record->stored.target.text&&e->targetname);
  NativeStaticClearNames(record,e);assert(!e->target&&e->targetname);
  assert(!G_Cod1VehicleFreePhase(ref,2)); /* still published */
  memset(record,0,sizeof(*record));
  e->target=cod1EntityNativeStatic[5].stored.target.text;
  assert(!G_Cod1VehicleFreePhase(ref,2));e->target=NULL;
  e->targetname=NULL;assert(!G_Cod1VehicleFreePhase(ref,2));
  e->targetname=l->bodies[0].targetname;
  ++e->health;assert(!G_Cod1VehicleFreePhase(ref,2));--e->health;
  assert(!G_Cod1EntityNativeDetachedMatch(&(GscEntityRef){1,4,3},l->bodies));
 }
 ++frees;
 assert(G_Cod1VehicleFreePhase(ref,2));
 memset(e,0,sizeof(*e));e->classname="freed";e->freetime=l->time;
 assert(G_Cod1VehicleFreePhase(ref,3));
}
static void retained(void){
 GscEntityRef ref={1,4,2};
 GscVehicleBodyReceipt*b=gscVehicleBodies+ref.slot;
 GscVehicleRow row={0},*r=&row;
 gentity_t*e=g_entities+ref.slot;
 for(int flags=0;flags<=1;flags++)for(int masked=0;masked<=1;masked++){
  memset(b,0,sizeof(*b));memset(e,0,sizeof(*e));
  b->owner=ref;b->serial=12;b->topology=81;b->published=1;
  e->inuse=e->r.linked=1;e->classname="script_vehicle_corpse";
  e->s.density=COD1_VEHICLE_NET_MARKER;e->s.modelindex=b->modelIndex=124;
  e->r.contents=GscVehicleContents(flags);e->r.mins[0]=-40;e->r.maxs[2]=80;
  e->r.currentOrigin[0]=1390;e->r.currentAngles[1]=142;
  @HULL@
  if(masked)e->r.contents=0;
  assert(GscVehicleRetainedHull(&ref,masked)&&!GscVehicleRetainedHull(&ref,!masked));
#define BAD(field) do{++(field);assert(!GscVehicleRetainedHull(&ref,masked));--(field);}while(0)
  BAD(b->owner.generation);BAD(b->owner.slot);BAD(b->freeing);BAD(b->contents);
  BAD(e->r.contents);BAD(e->r.bmodel);BAD(e->client);BAD(e->aiCharacter);BAD(e->item);
  BAD(e->health);BAD(e->takedamage);BAD(e->neverFree);BAD(e->freeAfterEvent);
  e->think=e;assert(!GscVehicleRetainedHull(&ref,masked));e->think=NULL;
  BAD(e->nextthink);BAD(e->s.density);BAD(e->s.eType);BAD(e->s.loopSound);BAD(e->s.modelindex);
  BAD(e->s.pos.trType);BAD(e->s.apos.trType);BAD(e->r.mins[0]);BAD(e->r.maxs[2]);
  BAD(e->r.currentOrigin[0]);BAD(e->r.currentAngles[1]);
#undef BAD
  b->published=0;assert(!GscVehicleRetainedHull(&ref,masked));b->published=1;
  e->r.linked=0;assert(!GscVehicleRetainedHull(&ref,masked));e->r.linked=1;
  b->serial=0;assert(!GscVehicleRetainedHull(&ref,masked));b->serial=12;
  e->classname="script_vehicle";assert(!GscVehicleRetainedHull(&ref,masked));
 }
 memset(b,0,sizeof(*b));
 puts("PASS published vehicle wrecks keep their collision shape, both placement masks and slot reuse");
}
static int notify(void*context,char*error,size_t bytes){
 GscDeleteTransactionRequest*q=context;
 assert(EntityValidate(NULL,&q->entity)&&g_entities[4].r.linked&&!releases);
 ++events;
 if(q->vehicle_program){
  assert(q->entity.generation==2&&GscVehicleNotifyOwner(&q->entity,12));
 }else{
  assert(q->entity.generation==3&&G_Cod1VehicleScriptBody(&q->entity));
  switch(fault){
   case 1:++cod1ScriptReservation[4];break;
   case 2:++q->now_ms;break;
   case 3:++gscVehicleBodies[4].serial;break;
   case 4:return 0;
   case 8:assert(!GscVehicleDelete(NULL,q,gscVehicleDelete.borrowed,NULL,0));break;
   case 9:g_entities[27].tagParent=g_entities+4;break;
  }
 }
 return 1;
}
static int handoff(void*context,const GscEntityExecutionCertificate*p){
 GscDeleteTransactionRequest*q=context;
 assert(!EntityValidate(NULL,&q->entity)&&GscVehicleRef(&q->entity,&p->owner)&&p->serial==12);
 ++handoffs;return p->current(&p->owner,p->serial);
}
static void deleteWreck(void){
 GscEntityRef physical={1,4,2},script={1,4,3};
 gentity_t*e=g_entities+4;
 GscVehicleBodyReceipt*b=gscVehicleBodies+4;
 GscVehicleRow*r=gscVehicles,other;
 for(int mask=0;mask<=1;++mask)for(int mode=0;mode<=14;++mode){
  GscDeleteTransactionRequest q={physical,12345,5};
  GscDeleteTransactionServices api={&q,current,notify,handoff};
  memset(gscVehicles,0,sizeof(gscVehicles));memset(g_entities,0,sizeof(g_entities));
  memset(gscVehicleBodies,0,sizeof(gscVehicleBodies));
  memset(cod1ScriptReservation,0,sizeof(cod1ScriptReservation));
  level.num_entities=MAX_GENTITIES;cod1EntityReady=1;
  releases=events=handoffs=fault=ordinary=failed=frees=links=children=blocked=0;
  r->owner=physical;r->present=r->committed=r->dobj=1;r->serial=12;r->program=5;
  r->topology.topologySerial=81;r->topology.boneCount=9;r->treeRevision=17;
  e->inuse=e->r.linked=e->takedamage=1;e->classname="script_vehicle";e->health=-999;
  e->s.density=COD1_VEHICLE_NET_MARKER;e->s.modelindex=r->modelIndex=124;
  e->r.contents=GscVehicleContents(mask);e->r.mins[0]=-40;e->r.maxs[2]=80;
  e->r.currentOrigin[0]=1390;e->r.currentAngles[1]=142;
  cod1EntityNativeStatic[4].owner=physical;
  e->target=cod1EntityNativeStatic[4].stored.target.text;e->targetname="unowned";
  g_entities[27].inuse=1;
  assert(GscVehicleDelete(NULL,&q,&api,NULL,0)&&!r->present&&!releases&&!frees);
  assert(events==1&&handoffs==1&&G_Cod1VehicleScriptBody(&script)&&!EntityValidate(NULL,&physical));
  assert(GscVehicleRetainedHull(&physical,0));
  /* The controller slot now belongs to a different vehicle. */
  r->present=r->committed=r->dobj=1;r->serial=14;r->owner=(GscEntityRef){1,13,2};
  g_entities[13].inuse=1;other=*r;
  gscVehicles[1].present=1;gscVehicles[1].target=physical;gscVehicles[1].record.targetEntity=4;
  gscVehicles[2]=gscVehicles[1];gscVehicles[2].target=script;
  q.entity=script;api.handoff=NULL;
  assert(!GscVehicleDelete(NULL,&q,&api,NULL,0));q.vehicle_program=0;
  q.entity=physical;assert(!GscVehicleDelete(NULL,&q,&api,NULL,0));q.entity=script;
#define REJECT(field) do{++(field);assert(!GscVehicleDelete(NULL,&q,&api,NULL,0));--(field);}while(0)
  REJECT(q.entity.generation);REJECT(q.entity.epoch);REJECT(cod1EntityGeneration[4]);
  REJECT(cod1ScriptReservation[4]);REJECT(blocked);REJECT(b->owner.generation);REJECT(b->owner.slot);
  REJECT(b->freeing);REJECT(b->contents);REJECT(e->r.currentOrigin[0]);REJECT(e->health);
  REJECT(e->neverFree);REJECT(e->s.modelindex);REJECT(level.spawning);REJECT(gscVehicleBankEpoch);
#undef REJECT
  g_entities[27].tagParent=e;assert(!GscVehicleDelete(NULL,&q,&api,NULL,0));g_entities[27].tagParent=NULL;
  b->published=0;assert(!GscVehicleDelete(NULL,&q,&api,NULL,0));b->published=1;
  e->r.linked=0;assert(!GscVehicleDelete(NULL,&q,&api,NULL,0));e->r.linked=1;
  assert(!frees&&!releases&&events==1&&handoffs==1);
  fault=mode;ordinary=0;
  assert(GscVehicleDelete(NULL,&q,&api,NULL,0)==!mode);
  assert(!ordinary&&events==2&&handoffs==1&&!memcmp(&other,r,sizeof(other)));
  if(mode){
   assert(e->inuse&&!frees&&releases==(mode==6||mode==7||mode>=10));
   if(mode==4)assert(!GscVehicleDelete(NULL,&q,&api,NULL,0)&&events==2);
   if(mode==7||mode>=10)assert(!b->serial);
  }else{
   assert(!e->inuse&&!b->serial&&frees==1&&releases==1&&!EntityValidate(NULL,&script));
   assert(gscVehicles[1].record.targetEntity==2047&&gscVehicles[2].record.targetEntity==4);
   assert(!GscVehicleDelete(NULL,&q,&api,NULL,0)&&events==2&&releases==1);
   assert(cod1ScriptReservation[4]==3);
  }
 }
 memset(gscVehicleBodies,0,sizeof(gscVehicleBodies));
 cod1EntityReady=1;blocked=0;
 puts("PASS detached vehicle script identity, reused row, exact DObj and 28 callback failures");
}
int main(void){
 for(int i=0;i<32;++i)cod1EntityGeneration[i]=2;
 retained();
 int count=0;
 int healths[]={-1,0,1,100,700};
 GscVehicleDeleteLease*l=&gscVehicleDelete;
 for(int h=0;h<5;h++)for(int mask=0;mask<4;mask++)for(int convert=0;convert<=1;convert++){
  GscVehicleRow*r=gscVehicles;
  memset(gscVehicles,0,sizeof(gscVehicles));memset(g_entities,0,sizeof(g_entities));memset(l,0,sizeof(*l));
  gscVehicleBusy=1;l->active=1;l->row=r;l->time=12345;l->request.vehicle_program=convert;
  l->input=&l->request;l->borrowed=&l->api;l->api.current=current;
  r->owner=(GscEntityRef){1,4,2};r->present=r->committed=1;
  r->dobj=1;r->serial=12;
  l->refs[0]=r->owner;
  r->record.targetEntity=2047;
  links=frees=children=0;
  g_entities[4].health=healths[h];g_entities[4].inuse=g_entities[4].r.linked=qtrue;
  cod1EntityNativeStatic[4].owner=r->owner;
  g_entities[4].target=cod1EntityNativeStatic[4].stored.target.text;
  g_entities[4].targetname="unowned";
  l->bodies[0]=g_entities[4];
  for(int i=0;i<2;i++){
   r->record.soundEntities[i]=2047;
   if(!(mask&(1<<i)))continue;
   ++children;unsigned n=i+5;
   r->record.soundEntities[i]=n;r->children[i]=l->refs[i+1]=(GscEntityRef){1,n,2};
   g_entities[n].inuse=qtrue;g_entities[n].r.currentOrigin[i]=8.0f;
   l->bodies[i+1]=g_entities[n];
   gscVehicles[n].present=1;gscVehicles[n].target=r->children[i];gscVehicles[n].record.targetEntity=n;
  }
  gscVehicles[1].present=1;gscVehicles[1].target=r->owner;gscVehicles[1].record.targetEntity=4;
  gscVehicles[2]=gscVehicles[1];++gscVehicles[2].target.generation;
  g_entities[28].inuse=1;g_entities[28].tagParent=g_entities+4;
  assert(!GscVehicleDeleteTopology(r));g_entities[28].tagParent=NULL;
  assert(GscVehicleDeleteTopology(r));l->expected=*r;
  failed=1;assert(!GscVehicleDeleteHelpers(l)&&!links&&!frees&&g_entities[4].health==healths[h]);failed=0;
  if(convert){
   assert(GscVehicleDeleteHelpers(l)&&g_entities[4].health==0&&g_entities[4].inuse);
   assert(g_entities[4].target==cod1EntityNativeStatic[4].stored.target.text);
   assert(gscVehicles[1].record.targetEntity==4&&r->present);
  }else{
   G_FreeEntity(g_entities+4);
   assert(!r->present&&l->phase[0]==4&&!g_entities[4].inuse&&gscVehicles[1].record.targetEntity==2047);
  }
  assert(gscVehicles[2].record.targetEntity==4&&gscVehicles[2].target.generation==3);
  assert(links==children&&frees==children+!convert&&!gscVehicleCancelled);
  for(unsigned i=0;i<2;i++)if(mask&(1<<i))
   assert(l->phase[i+1]==4&&gscVehicles[i+5].record.targetEntity==2047&&!g_entities[i+5].inuse);
  ++count;
 }
 printf("PASS %d vehicle frees and handoffs, live health, sound owners and target generations\n",count);
 memset(l,0,sizeof(*l));gscVehicleBusy=0;
 deleteWreck();
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    delete = (HOST / "g_cod1_vehicle_delete.inc").read_text(encoding="utf-8")
    host = (HOST / "g_cod1_vehicle_host.inc").read_text(encoding="utf-8")
    entity = (HOST / "g_cod1_entity_host.c").read_text(encoding="utf-8")
    native = (HOST / "g_cod1_entity_native_static.inc").read_text(encoding="utf-8")

    def routine(text, name):
        start = text.index(name)
        return text[start:text.index("\n}", start) + 2]

    code = CHECK.replace("@ROUTINES@", "\n".join([
        host[host.index("typedef struct {", host.index("/* The vehicle pool can be reused")):
             host.index("static int GscVehicleNotifyOwner(")],
        routine(host, "static int GscVehicleBodyMatches("),
        routine(host, "int G_Cod1VehicleBodyPublished("),
        routine(host, "static int GscVehicleReturnedBody("),
        routine(host, "static int GscVehicleReleaseBody("),
        entity[entity.index("int G_Cod1VehicleEntityHandoff("):entity.index("/* GAME 41EC0")],
        *(next(line for line in host.splitlines() if name in line)
          for name in ("static cod1SpatialActorKey_t GscVehicleKey(",
                       "static GscVehicleRow*GscVehicleFind(", "static int GscVehicleSameRow(")),
        routine(host, "static int GscVehicleContents("),
        routine(host, "static int GscVehicleRetainedHull("),
        routine(host, "static GscVehicleRow *GscVehicleRetireReferences("),
        routine(native, "static void NativeStaticClearNames("),
        routine(native, "int G_Cod1EntityNativeDetachedMatch("),
        delete[:delete.index("/* An existing named child")],
        delete[delete.index("static int GscVehicleTransfer("):]]))
    code = code.replace("@HULL@", delete[delete.index("b->contents=e->r.contents;"):delete.index("l->detached=*b;")])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "cases.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "cases.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "cases.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
