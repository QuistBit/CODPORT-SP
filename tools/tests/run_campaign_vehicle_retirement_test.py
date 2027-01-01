"""GAME 3E830 and 3E940. Live vehicle deletion and its two sound owners."""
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
typedef float vec3_t[3];
typedef struct {uint64_t runtime;} cod1PlaySpace_t;
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct ent {
 int inuse,health,neverFree,freetime;
 int takedamage,client,aiCharacter,item,freeAfterEvent,think,nextthink;
 const char *team,*classname,*tagName,*target,*targetname,*message,*spawnitem,*track;
 struct ent *teamchain,*teammaster,*tagParent;
 struct {int bmodel,contents,linkcount,linked;float absmin[3],absmax[3],mins[3],maxs[3],currentOrigin[3],currentAngles[3];}r;
 struct {int solid,loopSound,modelindex,density,eType;struct {int trType;}pos,apos;}s;
} gentity_t;
typedef struct {
 int present,committed,freeing,deleteAttempted,childLinked[2];
 cod1PlaySpace_t treeSpace;
 uint64_t treeCursor;
 struct {unsigned boneCount;}topology;
 char model[128];
 GscEntityRef owner,children[2],target;
 struct {int targetEntity,soundEntities[2];}record;
} GscVehicleRow;
typedef struct {
 GscVehicleRow *row,expected;
 GscEntityRef refs[3];gentity_t bodies[3];
 int phase[3],helper,resources,checking,active,time;
 struct {uint64_t vehicle_program;}request;
} GscVehicleDeleteLease;
static gentity_t g_entities[32];
typedef struct {
 GscEntityRef owner;
 struct {struct {char text[32];}classname,target,targetname,message,spawnitem,track;}stored;
}cod1EntityNativeStaticRecord_t;
static cod1EntityNativeStaticRecord_t cod1EntityNativeStatic[32];
static GscVehicleRow gscVehicles[32];
static GscVehicleDeleteLease gscVehicleDelete;
static struct {int num_entities;} level={32};
static int gscVehicleCancelled,failed,links,frees,children;
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){
 return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r->epoch==1&&r->generation==2&&g_entities[r->slot].inuse;}
static int G_Cod1EntityDeleteRetiredIdentity(const GscEntityRef*r,const void*l){return !l&&!g_entities[r->slot].inuse;}
static int GscVehiclePrepared(GscVehicleRow*r){return r->present&&G_Cod1EntitySameAllocation(&r->owner);}
static int GscVehicleDeleteCurrent(void){
 GscVehicleDeleteLease*l=&gscVehicleDelete;
 if(failed||memcmp(&l->expected,l->row,sizeof(l->expected)))return 0;
 for(unsigned i=0;i<3;i++)if(l->refs[i].epoch&&memcmp(l->bodies+i,g_entities+l->refs[i].slot,sizeof(gentity_t)))return 0;
 return 1;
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
 assert((l->helper?links==children:!links)&&e==g_entities+ref->slot&&G_Cod1VehicleFreePhase(ref,0));
 e->r.linked=qfalse;assert(G_Cod1VehicleFreePhase(ref,1));
 if(!l->helper){assert(GscVehicleDeleteHelpers(l));l->resources=1;}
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
  BAD(e->health);BAD(e->takedamage);BAD(e->neverFree);BAD(e->freeAfterEvent);BAD(e->think);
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
int main(void){
 retained();
 int count=0;
 int healths[]={-1,0,1,100,700};
 GscVehicleDeleteLease*l=&gscVehicleDelete;
 for(int h=0;h<5;h++)for(int mask=0;mask<4;mask++)for(int convert=0;convert<=1;convert++){
  GscVehicleRow*r=gscVehicles;
  memset(gscVehicles,0,sizeof(gscVehicles));memset(g_entities,0,sizeof(g_entities));memset(l,0,sizeof(*l));
  l->active=1;l->row=r;l->time=12345;l->request.vehicle_program=convert;
  r->owner=(GscEntityRef){1,4,2};r->present=r->committed=1;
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
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    delete = (HOST / "g_cod1_vehicle_delete.inc").read_text(encoding="utf-8")
    host = (HOST / "g_cod1_vehicle_host.inc").read_text(encoding="utf-8")
    native = (HOST / "g_cod1_entity_native_static.inc").read_text(encoding="utf-8")

    def routine(text, name):
        start = text.index(name)
        return text[start:text.index("\n}", start) + 2]

    code = CHECK.replace("@ROUTINES@", "\n".join([
        host[host.index("typedef struct {", host.index("/* The vehicle pool can be reused")):
             host.index("static int GscVehicleNotifyOwner(")],
        routine(host, "static int GscVehicleBodyMatches("),
        routine(host, "int G_Cod1VehicleBodyPublished("),
        routine(host, "static int GscVehicleContents("),
        routine(host, "static int GscVehicleRetainedHull("),
        routine(host, "static GscVehicleRow *GscVehicleRetireReferences("),
        next(line for line in delete.splitlines() if line.startswith("static int GscVehicleDeleteSlot(")),
        routine(native, "static void NativeStaticClearNames("),
        routine(native, "int G_Cod1EntityNativeDetachedMatch("),
        routine(delete, "int G_Cod1VehicleFreePhase("),
        routine(delete, "static int GscVehicleDeleteHelpers("),
        routine(delete, "static int GscVehicleDeleteTopology(")]))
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
