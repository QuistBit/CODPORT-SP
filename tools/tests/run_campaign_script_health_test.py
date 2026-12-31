"""Exercise immediate script health placement, owner, script pose, model and deletion."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_health_model_test as placed
from run_campaign_health_model_test import GAME, SRC, function, source

CALLBACKS = r"""
#include <math.h>
#define G_Cod1ItemLifecycleOwns(r) (fault==25)
#define G_Cod1PathWeaponPickupCurrent(r) 0
#define G_Cod1PathWeaponUnlinked(r,b) (assert(0),0)
#define G_Cod1ActorPresenceRead(r,a,e,n) ((void)(e),*(a)=fault==26,1)
#define Cod1HealthSelectedCurrent(...) 0
#define G_Cod1MapEntities() 1
#define EntityDeleteOwnerAllowed(r) G_Cod1EntitySameAllocation(r)
#define ScriptItemBody(r) 0
#define G_Cod1SoundBlendCurrent(r) 0
#define EntityVisibilityEligible(e) 0
#define EntityDeleteTriggerEligible(r,e) 0
#define DeleteSpawnerCurrent(...) (assert(0),0)
#define DeleteTriggerDetached(...) (assert(0),0)
#define G_Cod1TurretFactoryDeleteStage(...) (assert(0),0)
static struct {
 int trigger,stage,scriptHealth,placedWeapon;
 uint64_t spawnerIntake,factoryGun;
 gentity_t runtimeBody;
} cod1DeleteFreeFence;
#define G_Cod1GscNativeCampaignActive() 1
int Q_stricmpn(const char *a,const char *b,int n){return _strnicmp(a,b,n);}
#include "bg_cod1_weapondef.h"
/* The compiled rows lie above all 48 mounted weapon definitions. */
#define CW_Count() 48
#define CW_Get(i) (assert(0),(const cwDef_t*)NULL)
#define CW_FieldIndex(k) (assert(0),0)
#define CW_Number(d,k) (assert(0),0)
#define CW_String(d,k) (assert(0),"")
#include "bg_cod1_item_precache.h"
typedef struct {cod1ItemDescriptor_t descriptor;int itemIndex;} Cod1LiveItem;
static int traces,links,items;
static vec3_t point={120,400,10};
vmCvar_t g_gametype;
void RegisterItem(gitem_t *item){
 assert(item==bg_itemlist+1||item==bg_itemlist+2||item==bg_itemlist+3);
 ++items;
}
static int published;
static char firstModel[MAX_QPATH];
void trap_SetConfigstring(int index,const char *name){
 assert(index==CS_MODELS+1&&name&&*name&&strlen(name)<sizeof(firstModel));
 strcpy(firstModel,name);++published;
}
void trap_GetConfigstring(int id,char *out,int n){
 if(id==CS_MODELS+1&&expected!=1){assert(n>MAX_QPATH);strcpy(out,firstModel);return;}
 /* Invalidate the initially accepted slot during or after linking. */
 if((fault==27&&queries==1)||(fault==37&&queries==2)){
  assert(id==CS_MODELS+expected&&n>MAX_QPATH);
  ++queries;strcpy(out,"xmodel/changed");return;
 }
 fixtureConfig(id,out,n);
}
#define G_Error(...) abort()
int trap_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t *q,trace_t *tr){
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(q->contentsMask==0x411u&&q->passEntity[0]==SLOT&&q->passEntity[1]==ENTITYNUM_NONE);
 assert(q->mins[0]==-1&&q->mins[1]==-1&&q->mins[2]==0);
 assert(q->maxs[0]==1&&q->maxs[1]==1&&q->maxs[2]==2);
 assert(q->start[2]==point[2]-15*traces&&q->end[2]==point[2]-4096);
 ++traces;
 memset(tr,0,sizeof(*tr));tr->fraction=.1f;tr->entityNum=ENTITYNUM_WORLD;
 VectorCopy(point,tr->endpos);tr->endpos[2]=0;tr->plane.normal[2]=1;
 if(fault==28)tr->allsolid=1;
 if(fault==29)++cod1EntityGeneration[SLOT];
 if(fault==30&&traces==1)tr->startsolid=1;
 if(fault==31)tr->startsolid=1;
 return COD1_SPATIAL_OK;
}
void trap_LinkEntity(gentity_t *e){
 assert(e==g_entities+SLOT);
 ++links;e->r.linked=qtrue;++e->r.linkcount;
 if(fault==32)++e->s.modelindex;
 if(fault==33)++cod1EntityGeneration[SLOT];
 if(fault==34)e->r.linked=0;
 if(fault==35)e->r.currentAngles[0]++;
 if(fault==36)assert(!G_Cod1ScriptHealthPose(&ref,point,0));
}
void G_FreeEntity(gentity_t *e){assert(fault==31&&traces==2);e->inuse=0;}
void Touch_Item(gentity_t *e,gentity_t *o,trace_t *t){assert(0);}
@RESOLVE@
#define G_FindConfigstringIndex(...) (assert(0),0)
#define trap_Trace(result,...) do{memset(result,0,sizeof(*(result)));abort();}while(0)
#define G_Printf(...) ((void)0)
#define RespawnItem NULL
#include "g_cod1_health_fence.inc"
"""
RUN = r"""
static Cod1LiveItem row;
static gentity_t *fresh(int size){
 gentity_t *e=g_entities+SLOT;
 level.time=5000;level.num_entities=SLOT+1;level.spawning=0;level.restarted=0;
 cod1EntityEpoch=19;cod1EntityGeneration[SLOT]+=3;cod1ScriptReservation[SLOT]=0;
 cod1ActorByEntity[SLOT]=cod1SentientByEntity[SLOT]=0;cod1EntityRetired[SLOT]=0;
 entityHost.validate=EntityValidate;
 cod1ActorPrefixHost.map_certificate=(GscMapExecutionCertificate){77,mapCurrent};
 fault=queries=checks=actors=traces=items=links=published=0;firstModel[0]=0;expected=67-size;
 g_gametype.integer=GT_SINGLE_PLAYER;
 memset(e,0,sizeof(*e));e->s.number=SLOT;e->inuse=1;e->classname=names[size];
 e->scriptStatus.scriptEventIndex=-1;
 assert(G_Cod1EntityCapture(e,&ref));
 assert(!G_Cod1ScriptHealthOwner(&ref));
 memset(bg_itemlist,0,sizeof(bg_itemlist));
 bg_itemlist[size+1].classname=names[size];bg_itemlist[size+1].giType=IT_HEALTH;
 assert(ScriptHealthClass(e->classname,&row)==1);
 assert(row.itemIndex==size+1&&row.descriptor.index==67+size&&row.descriptor.type==3);
 assert(!row.descriptor.dynamic&&!strcmp(row.descriptor.models[0],paths[size]));
 return e;
}
static int install(int flags){
 return G_Cod1ScriptHealthInstall(&ref,bg_itemlist+row.itemIndex,expected,point,flags);
}
int main(void){
 int count=0,failures=0;
 vec3_t angles={0,196,0},moved={130,240,41},bad={0,NAN,0};
 for(int s=0;s<3;s++){
  for(int flags=0;flags<=1;flags++){
   /* Initial gap at 1, populated slots above it, including the last slot. */
   for(int k=0;k<3;k++){
    gentity_t *e=fresh(s);
    expected=k==0?1:k==1?67-s:MAX_MODELS-1;
    assert(install(flags)&&G_Cod1ScriptHealthBody(&ref));
    assert(!published&&!firstModel[0]&&e->s.modelindex2==expected&&queries==3);
   }
   for(int angle=0;angle<360;angle++){
    GscStringCastValue value;
    gentity_t *e=fresh(s);
    assert(install(flags)&&G_Cod1ScriptHealthBody(&ref));
    assert(items==1&&traces==1-flags&&links==1&&e->s.eType==ET_ITEM);
    assert(e->s.modelindex==s+1&&e->s.modelindex2==expected);
    assert(e->r.currentOrigin[2]==(flags?10:0)&&!e->think&&!e->nextthink);
    assert(e->touch==Touch_Item_Auto&&e->use==Use_Item);
    assert(G_Cod1ScriptHealthOwner(&ref)&&EntityDeleteEligible(&ref));
    assert(!G_Cod1BspHealthThreadCurrent(&ref,ref.generation));
    assert(!G_Cod1ScriptHealthPose(&ref,bad,1)&&links==1);
    angles[1]=(float)angle;
    assert(G_Cod1ScriptHealthPose(&ref,angles,1)&&links==2);
    assert(!memcmp(e->s.apos.trBase,angles,12)&&!memcmp(e->r.currentAngles,angles,12));
    assert(G_Cod1ScriptHealthPose(&ref,moved,0)&&links==3);
    assert(!memcmp(e->r.currentOrigin,moved,12)&&!memcmp(e->s.pos.trBase,moved,12));
    e->scriptStatusCurrent=e->scriptStatus;
    assert(G_Cod1ScriptHealthBody(&ref)&&Cod1HealthCurrent(&ref));
    assert(Cod1CampaignFieldRead(NULL,&ref,"model",&value,NULL,0));
    assert(!strcmp(value.string,paths[s])&&EntityDeleteEligible(&ref));
    cod1DeleteFreeFence.stage=0;cod1DeleteFreeFence.scriptHealth=1;
    memcpy(&cod1DeleteFreeFence.runtimeBody,e,sizeof(*e));
    assert(!DeleteTransactionOrdinaryGuard(&ref,0));
    e->r.linked=qfalse;
    assert(!G_Cod1ScriptHealthBody(&ref)&&!EntityDeleteEligible(&ref));
    assert(DeleteTransactionOrdinaryGuard(&ref,0)&&!cod1DeleteFreeFence.stage);
    assert(DeleteTransactionOrdinaryGuard(&ref,1)&&cod1DeleteFreeFence.stage==1);
    e->s.modelindex++;assert(!DeleteTransactionOrdinaryGuard(&ref,1));e->s.modelindex--;
    e->r.linkcount++;assert(!DeleteTransactionOrdinaryGuard(&ref,1));e->r.linkcount--;
    cod1DeleteFreeFence.runtimeBody.r.linked=qfalse;
    assert(!DeleteTransactionOrdinaryGuard(&ref,1));
    cod1DeleteFreeFence.runtimeBody.r.linked=qtrue;
    ++cod1EntityGeneration[SLOT];assert(!DeleteTransactionOrdinaryGuard(&ref,1));--cod1EntityGeneration[SLOT];
    cod1HealthReadBusy=1;assert(!DeleteTransactionOrdinaryGuard(&ref,1));cod1HealthReadBusy=0;
    assert(DeleteTransactionOrdinaryGuard(&ref,1)&&cod1DeleteFreeFence.stage==2);
    assert(!DeleteTransactionOrdinaryGuard(&ref,0));
    e->r.linked=qtrue;
    ++e->s.modelindex;
    assert(!G_Cod1ScriptHealthBody(&ref)&&!Cod1HealthCurrent(&ref)&&!EntityDeleteEligible(&ref));
    assert(!G_Cod1ScriptHealthPose(&ref,moved,0)&&links==3);
    ++cod1EntityGeneration[SLOT];
    assert(!G_Cod1ScriptHealthOwner(&ref)&&!G_Cod1ScriptHealthBody(&ref));
    ++count;
   }
  }
  /* A free-standing legacy entity with the same class and an existing
   * modelindex2 is not a script kit. Keep its dense registration. */
  for(int mode=0;mode<2;mode++){
   gentity_t *plain=fresh(s);
   g_gametype.integer=mode?GT_WOLF:GT_SINGLE_PLAYER;
   plain->item=bg_itemlist+s+1;plain->model=paths[s];plain->s.modelindex2=expected;
   plain->spawnflags=1;FinishSpawningItem(plain);
   assert(plain->s.modelindex2==1&&links==1&&published==1&&!strcmp(firstModel,paths[s]));
   assert(G_ModelIndex(paths[s])==1&&published==1);
  }
  for(int f=4;f<=37;f++){
   if(f!=4&&f!=5&&f!=6&&f!=9&&f!=11&&f!=12&&f!=13&&f!=14&&f!=17&&f!=20&&f<25)continue;
   fresh(s);fault=f;
   if(f==30){assert(install(0)&&traces==2);continue;}
   if(f==36){assert(install(0)&&G_Cod1ScriptHealthPose(&ref,angles,1));continue;}
   assert(!install(0)&&!published);++failures;
  }
  for(int f=32;f<=35;f++){
   fresh(s);assert(install(0));fault=f;
   assert(!G_Cod1ScriptHealthPose(&ref,angles,1)&&!G_Cod1ScriptHealthBody(&ref));
   ++failures;
  }
  fresh(s);level.spawning=1;assert(!install(0));
  fresh(s);assert(!install(2));
  fresh(s);expected=0;assert(!install(0));
  fresh(s);bg_itemlist[1].classname=names[s];bg_itemlist[1].giType=IT_WEAPON;
  assert(!ScriptHealthClass(names[s],&row));
  setup(s,42,0);
  assert(!G_Cod1BspHealthThreadCurrent(&ref,ref.generation));
  setup(s,42,1);
  assert(!G_Cod1ScriptHealthOwner(&ref)&&!G_Cod1ScriptHealthPose(&ref,angles,1));
  assert(G_Cod1BspHealthThreadCurrent(&ref,ref.generation));
  assert(!G_Cod1BspHealthThreadCurrent(&ref,0));
  assert(!G_Cod1BspHealthThreadCurrent(&ref,ref.generation+1));
  cod1HealthMasks[SLOT].pickup=1;assert(!G_Cod1BspHealthThreadCurrent(&ref,ref.generation));
  cod1HealthMasks[SLOT].pickup=0;cod1HealthReadBusy=1;
  assert(!G_Cod1BspHealthThreadCurrent(&ref,ref.generation));cod1HealthReadBusy=0;
  g_entities[SLOT].r.linked=qfalse;assert(!G_Cod1BspHealthThreadCurrent(&ref,ref.generation));
  g_entities[SLOT].r.linked=qtrue;g_entities[SLOT].s.modelindex2++;
  assert(!G_Cod1BspHealthThreadCurrent(&ref,ref.generation));
  g_entities[SLOT].s.modelindex2--;assert(G_Cod1BspHealthThreadCurrent(&ref,ref.generation));
  ++cod1EntityGeneration[SLOT];assert(!G_Cod1BspHealthThreadCurrent(&ref,ref.generation));
 }
 assert(ScriptHealthClass("weapon_mp40",&row)==-1&&ScriptHealthClass("item_health_extra",&row)==-1);
 printf("PASS immediate health placement, rotation, motion, model, two-stage deletion %d, callback faults %d\n",count,failures);
 return 0;
}
"""


def build():
    text = placed.build().split("static void readField(")[0]
    text = text.replace("void FinishSpawningItem(gentity_t *e){}", "")
    health = source("g_cod1_health_mask.inc")
    utils = source("g_utils.c")
    return "\n".join([
        text.replace("void trap_GetConfigstring(int id,char *out,int n){",
                     "static void fixtureConfig(int id,char *out,int n){"),
        CALLBACKS.replace("@RESOLVE@", function(utils,"int G_FindConfigstringIndex( const char *name,")+
                          "\n"+function(utils,"int G_ModelIndex( char *name )")),
        function(health, "static int Cod1HealthCurrentRun("),
        function(health, "static int Cod1HealthCurrent("),
        function(health, "int G_Cod1BspHealthStatus("),
        function(health, "int G_Cod1BspHealthPickup("),
        function(utils, "void G_SetOrigin( gentity_t *ent,"),
        function(utils, "void G_SetAngle( gentity_t *ent,"),
        function(source("g_items.c"), "void FinishSpawningItem( gentity_t *ent ) {"),
        source("g_cod1_script_health.inc"),
        function(source("gsc_host/g_cod1_item_lifecycle.inc"), "static int ScriptHealthClass("),
        function(source("gsc_host/g_cod1_entity_delete.inc"), "static int EntityDeleteEligible("),
        function(source("gsc_host/g_cod1_entity_delete_transaction.inc"), "static int DeleteTransactionOrdinaryCurrent("),
        function(source("gsc_host/g_cod1_entity_delete_transaction.inc"), "static int DeleteTransactionOrdinaryGuard("),
        RUN,
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    includes = ["/I"+str(base / folder) for base in (GAME, SRC)
                for folder in ("", "gsc_host", "cod1_gsc")]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "health.c").write_text(build(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, *includes,
                        "health.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "health.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
