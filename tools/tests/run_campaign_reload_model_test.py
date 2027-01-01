"""Exercise RefillClip's readonly fields while lethal SET 6 awaits the controller.

Use the real map model reader, hidden body, attachment query lease, retained
fields and model unlock. Entity allocation, configstrings and resources are peers.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
BASE = ROOT / "src/game/gsc_host"

CHECK = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define Q_stricmp _stricmp
enum {MAX_GENTITIES=32,ENTITYNUM_WORLD=30,MAX_MODELS=16,MAX_STRING_CHARS=128,CS_MODELS=100,
 COD1_ACTOR_CAPACITY=1,COD1_ACTOR_LEASE_ACTOR=2,COD1_CRITICAL_STATE=8,
 SVF_NOCLIENT=1,SVF_CASTAI=2,SVF_BOT=4,CONTENTS_BODY=16,MASK_PLAYERSOLID=17};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;uint32_t actorIndex,sentientIndex,kind;} cod1ActorLease_t;
typedef struct {int type;char string[64];} GscStringCastValue;
typedef struct {uint64_t epoch;char name[64];unsigned resource;} cod1ActorRegisteredModel_t;
typedef struct {cod1ActorLease_t lease;unsigned modelIndex,reserved,resource;char nativeName[64];} cod1ActorModelRegistration_t;
typedef struct {int weaponPresent,namePresent;char weapon[64],name[64];} cod1ActorScriptStrings_t;
typedef struct {
 int alive,nativeDataInitialized,dataInitialized,initialized,modelBusy,modelMethodBusy;
 GscEntityRef owner;
 unsigned sentientIndex;
 uint64_t serial,damageWorldEpoch;
 int damageStateUnavailable,damageLocation230,damageTaken21c;
 struct {GscEntityRef owner;uint64_t serial;} damageAttacker;
 struct {int currentTop,currentStack[2],mounted;} turretMount;
 struct {int top,stack[2],command_count;struct {int operation,state;}commands[2];} critical;
 struct {struct {int health;}entity;} nativeData;
 struct {int linked,busy;} spatial;
 struct {int busy,active,model;} dobj,motion;
 struct {unsigned lifeWords[32];} defaults;
 struct {uint64_t actorSerial;int entered,invalid;} scriptedController;
 struct {cod1ActorModelRegistration_t registration;} assignedModel;
 cod1ActorScriptStrings_t scriptStrings;
} cod1ActorRecord_t;
typedef struct {unsigned team;} cod1SentientRecord_t;
typedef struct {struct {int linked,bmodel,contents,svFlags;}r;struct {int solid;}s;
 int client,physicsObject,neverFree,clipmask;} gentity_t;
static cod1ActorRecord_t cod1Actors[1];
static cod1SentientRecord_t cod1Sentients[1];
static cod1ActorRegisteredModel_t cod1ActorRegisteredModels[MAX_MODELS];
static unsigned char cod1ActorByEntity[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
static uint64_t cod1ActorEngineSceneBusyEpoch,cod1ActorModelRegistryBusyEpoch,cod1EntityEpoch=5;
static int cod1EntityReady=1;
static gentity_t g_entities[MAX_GENTITIES];
static struct {int time,spawning,restarted;} level;
static GscEntityRef ref;
static cod1ActorLease_t owner;
static int calls,reads,mode,constructor;
static const char name[]="xmodel/test_registered";
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->epoch==5&&r->slot==17&&r->generation==9;}
static int ActorMapAvailable(void){return cod1EntityEpoch==5;}
static int EntityValidate(void*u,const GscEntityRef*r){return G_Cod1EntitySameAllocation(r);}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return l&&G_Cod1EntitySameAllocation(&l->entity)&&!memcmp(l,&owner,sizeof(*l))&&
   cod1ActorByEntity[17]==1&&cod1SentientByEntity[17]==1&&cod1Actors->serial==l->serial;
}
static int ActorOverlap(const void*a,size_t n,const void*b,size_t m){return n&&m&&a==b;}
static int ActorArguments(const void*p,size_t n,void*d,size_t m,char*e,size_t z){return p&&n&&d&&m&&!e&&!z;}
static int G_Cod1EntityStorageProtected(const void*p,size_t n){return 0;}
static void EntityError(char*p,size_t n,const char*m){assert(!p&&!n&&m);}
#define ActorScriptInt32Cell(l,n) 0
#define ActorScriptShort16Cell(l,n) 0
#define ActorScriptByteCell(l,n) 0
static int Cod1PrecacheName(const char*s,int model){return model==1&&!strcmp(s,name);}
static int ActorModelValidateResource(const unsigned*p){return *p==42;}
static void trap_GetConfigstring(unsigned index,char*text,size_t n){
 assert(index==CS_MODELS+7&&n==MAX_STRING_CHARS);
 assert(cod1ActorModelRegistryBusyEpoch==5&&cod1Actors->modelBusy&&cod1Actors->modelMethodBusy);
 ++reads;strcpy(text,mode==4?"xmodel/other":name);
}
static int ActorReadModelFieldConstructor(const GscEntityRef*r,GscStringCastValue*v,char*e,size_t z){
 ++constructor;return 0;
}
@PRODUCTION@
static int current(void*ctx){
 assert(ctx==&ref&&++calls<=2);
 if(calls==1&&mode==1)return 0;
 if(calls==1&&mode==2)++cod1Actors->critical.commands[0].state;
 if(calls==2&&mode==3)++cod1ActorRegisteredModels[7].resource;
 if(calls==2&&mode==5)++cod1Sentients->team;
 if(calls==2&&mode==6)++ref.generation;
 if(calls==2&&mode==7)++cod1Actors->assignedModel.registration.modelIndex;
 if(calls==2&&mode==8)++level.time;
 if(calls==2&&mode==9){
  GscStringCastValue v={0};
  assert(!G_Cod1ActorReadMapModelField(&ref,&v,NULL,0,current,&ref));
 }
 if(calls==1&&mode==10)g_entities[17].r.linked=0;
 if(calls==2&&mode==11)g_entities[17].r.svFlags=0;
 if(calls==2&&mode==12)cod1Actors->critical.command_count=0;
 return 1;
}
static void setup(void){
 cod1ActorRecord_t*a=cod1Actors;
 memset(a,0,sizeof(*a));level.time=900;level.spawning=level.restarted=0;
 calls=reads=mode=constructor=0;cod1ActorEngineSceneBusyEpoch=0;cod1EntityReady=1;
 ref=(GscEntityRef){5,17,9};memset(&owner,0,sizeof(owner));
 owner.entity=ref;owner.kind=COD1_ACTOR_LEASE_ACTOR;owner.serial=11;
 cod1ActorByEntity[17]=cod1SentientByEntity[17]=1;cod1Sentients->team=2;
 a->owner=ref;a->serial=a->scriptedController.actorSerial=owner.serial;
 a->nativeDataInitialized=a->dataInitialized=a->spatial.linked=a->scriptedController.entered=1;
 memset(&g_entities[17],0,sizeof(g_entities[17]));
 g_entities[17].r.linked=1;g_entities[17].r.svFlags=SVF_NOCLIENT;
 a->scriptStrings.weaponPresent=1;strcpy(a->scriptStrings.weapon,"mp40");
 cod1ActorModelRegistration_t*r=&a->assignedModel.registration;
 r->lease=owner;r->modelIndex=7;r->resource=42;strcpy(r->nativeName,name);
 cod1ActorRegisteredModels[7].epoch=5;cod1ActorRegisteredModels[7].resource=42;
 strcpy(cod1ActorRegisteredModels[7].name,name);
 /* A scripted lethal hit in cover, before the next controller visit. */
 a->damageWorldEpoch=5;a->damageTaken21c=400000000;a->damageLocation230=3;
 a->nativeData.entity.health=-999;
 a->turretMount.currentStack[0]=1;a->critical.stack[0]=6;a->critical.command_count=1;
 a->critical.commands[0].operation=1;a->critical.commands[0].state=6;
}
static void check(int success){
 GscStringCastValue v={8,"unchanged"},prior=v;
 cod1ActorRecord_t saved=*cod1Actors;
 assert(G_Cod1ActorReadMapModelField(&ref,&v,NULL,0,current,&ref)==success);
 assert(!r243ActorModelReadActive&&!cod1Actors->modelBusy&&!cod1Actors->modelMethodBusy);
 assert(!cod1ActorModelRegistryBusyEpoch&&!constructor);
 if(success){
  assert(calls==2&&reads==1&&v.type==1&&!strcmp(v.string,name));
  assert(!memcmp(&saved,cod1Actors,sizeof(saved)));
 }else assert(!memcmp(&v,&prior,sizeof(v)));
}
int main(void){
 cod1ActorRecord_t*a=cod1Actors;cod1ActorLease_t lease;GscStringCastValue v={0};
 setup();assert(ActorDeathLifetime(a)&&!ActorPoseLease(&ref,&lease));
 assert(G_Cod1ActorReadRuntimeStringField(&ref,"weapon",&v,NULL,0)&&v.type==1&&!strcmp(v.string,"mp40"));
 assert(!G_Cod1ActorReadModelField(&ref,&v,NULL,0));
 check(1);
 setup();a->critical.top=1;a->critical.stack[1]=COD1_CRITICAL_STATE;check(1);
 setup();a->alive=1;a->nativeData.entity.health=50;a->critical.command_count=0;
 assert(ActorPoseLease(&ref,&lease));check(1);
 a->motion.active=1;g_entities[17].r.contents=CONTENTS_BODY;g_entities[17].clipmask=MASK_PLAYERSOLID;
 calls=reads=0;assert(ActorPoseLease(&ref,&lease));check(1);
 for(int i=1;i<=12;i++){setup();mode=i;check(0);}
#define BAD(expr) do{setup();expr;check(0);}while(0)
 BAD(a->critical.command_count=0);BAD(a->critical.commands[0].state=7);
 BAD(a->critical.commands[0].operation=2);BAD(a->damageWorldEpoch=4);
 BAD(a->turretMount.currentStack[0]=6;a->critical.command_count=0);
 BAD(a->damageTaken21c=0);BAD(a->damageStateUnavailable=1);BAD(a->serial++);
 BAD(a->motion.busy=1);BAD(a->spatial.linked=0);BAD(g_entities[17].r.linked=0);
 BAD(a->motion.active=1);BAD(a->motion.model=1);BAD(a->initialized=1);
 BAD(g_entities[17].r.contents=CONTENTS_BODY);BAD(g_entities[17].s.solid=7);
 BAD(g_entities[17].r.svFlags=0);BAD(g_entities[17].r.svFlags|=SVF_BOT);
 BAD(a->nativeData.entity.health=1);BAD(a->critical.command_count=2);BAD(a->scriptedController.entered=0);
 BAD(a->dobj.busy=1);BAD(a->scriptedController.actorSerial++);BAD(a->scriptedController.invalid=1);
 BAD(a->turretMount.mounted=1);BAD(a->assignedModel.registration.modelIndex=0);
 BAD(a->assignedModel.registration.lease.serial++);BAD(cod1ActorRegisteredModels[7].epoch++);
 BAD(a->assignedModel.registration.modelIndex=MAX_MODELS);BAD(a->assignedModel.registration.resource++);
 BAD(cod1ActorEngineSceneBusyEpoch=5);BAD(level.restarted=1);BAD(ref.generation++);
 BAD(cod1EntityReady=0);BAD(level.spawning=1);
 puts("PASS reload model with pending SET 6, live registration, scoped callbacks and rollback");
 return 0;
}
"""


def function(text, signature):
    start = text.index(signature)
    return text[start:text.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    fields = (HOST / "g_cod1_actor_script_fields.inc").read_text(encoding="utf-8")
    goal = (HOST / "g_cod1_actor_goal.inc").read_text(encoding="utf-8")
    queries = (BASE / "g_cod1_actor_attachment_queries.inc").read_text(encoding="utf-8")
    registry = (HOST / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    models = (HOST / "g_cod1_actor_model_registry.inc").read_text(encoding="utf-8")
    dobj = (HOST / "g_cod1_actor_dobj.inc").read_text(encoding="utf-8")
    code = "\n".join((
        function(registry, "static int ActorDeathLifetime("),
        function(goal, "static int ActorClockLease("),
        function(goal, "static int ActorGoalLease("),
        function(dobj, "static int ActorHiddenTopology("),
        function(dobj, "static int ActorTopologyStageValid("),
        function(fields, "static int ActorScriptLease("),
        function(fields, "static int ActorPoseLease(const GscEntityRef*ref,"),
        function(fields, "static int ActorRetainedFieldOwner("),
        function(fields, "int G_Cod1ActorReadRuntimeStringField("),
        function(queries, "static int ActorAttachmentStage("),
        function(queries, "static int ActorAttachmentOwner("),
        function(models, "static void ActorModelEnd("),
        (HOST / "g_cod1_actor_model_read.inc").read_text(encoding="utf-8"),
    ))
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "reload.c").write_text(CHECK.replace("@PRODUCTION@", code), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/D_CRT_SECURE_NO_WARNINGS", *flags, "reload.c",
                        "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "reload.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
