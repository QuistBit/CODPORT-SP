"""Run vector OrientMode in both GSC VMs and match GAME orientation cells."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, stage


DRIVER = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "gsc_fixture.c"
#include "gsc_map_ordinary_source.h"
#include "bg_cod1_actor_immediate14.h"

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static GscRuntime *testRuntime;
static GscAnimationCatalog *rig;
static int cert(uint64_t e){return e==51;}
static GscMapExecutionCertificate map={51,cert};
static GscEntityRef ref={51,17,6};
static int checks,writes,ensureCurrent,mutation;
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 *f=1;*e=ref;return 1;
}
static int writepos(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){abort();return 0;}
static int valid(void*u,const GscEntityRef*e){return e&&!memcmp(e,&ref,sizeof(ref));}
static int running(void*u){return 1;}
static int onfog(void*u,const GscFogEvent*g){abort();return 0;}
static int presenceRead(void*u,const GscEntityRef*e,uint64_t*serial,char*err,size_t cap){
 if(!valid(u,e))return 0;
 *serial=99;return 1;
}
static int presenceCurrent(void*u,const GscEntityRef*e,uint64_t serial){
 return valid(u,e)&&serial==99;
}
static GscActorPresenceHost presence={NULL,presenceRead,presenceCurrent};
static int actorCheck(void*u,const GscEntityRef*e,uint64_t id,int t,char*err,size_t cap,int(*f)(void*),void*c){
 GscActorCatalogView v=R232MapValidationData(testRuntime,rig,map,e,f,c,&presence,99,NULL);
 ++checks;
 return v.source&&v.instance==id&&v.space&&presenceCurrent(u,e,99)&&!t&&f(c);
}
static int treeInvoke(void*u,const GscEntityTreeRequest*q,char*err,size_t n,GscEntityTreeCurrent f,void*c){
 abort();return 0;
}
static int query(void*u,const GscNodeQueryRequest*q,GscNodeRef*o,size_t n,size_t*t,char*e,size_t z,int(*f)(void*),void*c){abort();return 0;}
static int node(void*u,const GscNodeRef*q,int t,int*b,char*e,size_t z,int(*f)(void*),void*c){abort();return 0;}
static int readnode(void*u,const GscNodeRef*q,const char*k,int t,GscNodeFieldValue*v,char*e,size_t z,int(*f)(void*),void*c){abort();return 0;}

#define COD1_ACTOR_CAPACITY 1
typedef struct {GscEntityRef entity;unsigned actorIndex;uint64_t serial;} cod1ActorLease_t;
typedef struct C1ActorMapCommand C1ActorMapCommand;
typedef struct {int (*current)(void*);void*ctx;const GscActorAnimationRequest*q;} Current;
typedef struct {uint64_t epoch,early,id,program;} cod1ActorBankOwner_t;
typedef int C1ActorPoseRead,C1MapClipRead;
typedef struct {unsigned parent,children;} TestDef;
typedef struct {uint64_t revision,serverPoseRevision;void*slots;unsigned count;TestDef *defs;} c1XAnimTree_t;
typedef struct {int entered,invalid,currentSource;uint64_t actorSerial,lastSelectionFrame,
 selectionSerial,runtime,catalog;} cod1ActorScriptedController_t;
typedef struct {struct {struct {uint32_t cell0134;} allocation;} defaults;
 cod1ActorScriptedController_t scriptedController;uint64_t serial;struct {uint64_t frame;} mapPath;
 struct {struct {uint32_t zeroCells[9];} actor;} nativeData;
 int desiredAngleUnavailable; uint32_t desiredAngle148,orientAngles138[3];} cod1ActorRecord_t;
typedef struct {int state;} gentity_t;
typedef struct {int used,nodes,notify,names;uint64_t runtime,catalog;cod1ActorLease_t lease;} C1GARecord;
static struct {int time,spawning,restarted,previousTime;} level;
typedef struct {uint64_t frame;int tick,done,open,count,nextNote;} C1FaceFrame;
static C1FaceFrame cod1FaceFrames[1];
static struct {int busy,cancelled;} cod1GenericOperation;
static int cod1EntityReady=1;
static uint64_t cod1EntityEpoch=51,cod1GenericEpoch=51;
static gentity_t g_entities[18];
static cod1ActorRecord_t cod1Actors[1];
static C1GARecord cod1GenericActors[1];
static int deathCase,deathOwned,outgoing;
static int ActorClockLease(const GscEntityRef*e,cod1ActorLease_t*out){
 memset(out,0,sizeof(*out));out->entity=*e;out->serial=99;
 return valid(NULL,e);
}
#define ActorGoalLease(e,l) (!deathCase&&ActorClockLease(e,l))
#define ActorMapDeathSource(a) ((a)==cod1Actors&&deathOwned&&!outgoing)
#define ActorMapCustomDeathPose(l,a) ((a)==cod1Actors&&deathOwned&&outgoing&&(l)->serial==(a)->serial)
#define G_Cod1ActorReserveSettled() (deathCase!=4)
#define ActorMapPendingCommand(a,q) 0
typedef int C1AC14Node;
#define ActorMapPendingCoverRead(e,name,l) (outgoing==2&&!strcmp(name,"node")&&ActorClockLease(e,l))
#define ActorClaimRead(l,t,n) ((void)(n),deathOwned&&(l)->serial==cod1Actors->serial)
#define ActorGoalBuffers(...) 1
#define ActorImmediatePrivate(...) 0
#define ActorControllerForeignMutationAllowed() 1
#define ActorMapAvailable() 1
/* One implicit root and one declared leaf in this fixture. */
enum { C1GA_COUNT=2 };
static int bankCase,cod1PlacedBankBusy,banksValid;
static uint64_t cod1GenericReceipt,cod1TurretAnimationReceipt,cod1GenericMapPeer,cod1GenericLookRevision;
static struct { int ready;uint64_t generation; } cod1MapTrees={1,5};
static struct { int count; } cod1GenericTopology={C1GA_COUNT};
static struct { int busy;uint64_t epoch,revision; } cod1LocoResources={0,51,3},cod1ScriptedResources,cod1FaceResources;
static cod1ActorBankOwner_t cod1GenericMapOwner;
static c1XAnimTree_t testTree={1,1,&testTree,C1GA_COUNT,NULL};
static GscAnimationCatalogEntry cod1GenericNames[C1GA_COUNT];
#define ActorMapTreeForLease(l) (&testTree)
#define C1AGO14_Matches(...) 1
#define ActorScriptedReady(epoch) ((epoch)==51)
#define TurretAnimationBanks() banksValid
#define ActorMapClipRead(...) (abort(),0)
static int checkAgain(void*);
static GscActorCatalogView G_Cod1MapReceiverView(const cod1ActorBankOwner_t*b,const GscEntityRef*e,
 uint64_t runtime,int now,int(*current)(void*),void*ctx,int finish,uint64_t serial){
 Current*k=ctx;
 assert(current==checkAgain&&finish==2&&runtime==k->q->runtime_identity&&now==0&&e==&k->q->entity);
 return R232MapValidationData(testRuntime,rig,map,e,k->current,k->ctx,&presence,serial,k->q);
}
/* map owners */
#define ActorProneInvoke(...) (abort(),0)
#define ActorScriptedInvoke(...) (abort(),0)
#define ActorGenericInvoke(...) (abort(),0)
#define ActorGenericBinding(...) (abort(),0)
#define ActorStoreAimNodes(...) abort()
/* immediate */
static int checkAgain(void*ctx){
 Current*k=ctx;
 if(!k->current(k->ctx))return 0;
 if(++ensureCurrent==2){
  if(mutation==1)((GscActorAnimationRequest*)k->q)->scalar_bits[2]^=1;
  if(mutation==2)g_entities[17].state++;
  if(mutation==3)return 0;
  if(deathCase==3)deathOwned=0;
  if(bankCase==3)++cod1GenericMapOwner.early;
  if(bankCase==4)++cod1MapTrees.generation;
  if(bankCase==5)++testTree.serverPoseRevision;
  if(bankCase==6)cod1GenericMapPeer=cod1TurretAnimationReceipt=7;
  if(bankCase==7)banksValid=0;
  if(bankCase==8)++cod1LocoResources.revision;
  if(bankCase==9)cod1GenericOperation.busy=1;
  if(bankCase==13)++testTree.revision;
  if(bankCase==14)++cod1GenericMapOwner.program;
  if(bankCase==15)++cod1EntityEpoch;
 }
 return 1;
}
static int actorEdit(void*u,const GscActorAnimationRequest*q,char*err,size_t cap,int(*f)(void*),void*c){
 GscActorCatalogView v=R232MapValidationData(testRuntime,rig,map,&q->entity,f,c,&presence,99,q);
 Current current={f,c,q};
 assert(v.instance==q->runtime_identity&&v.space==q->catalog_identity&&f(c)&&valid(NULL,&q->entity));
 assert(!q->now_ms&&checks==writes+1);
 ++writes;ensureCurrent=0;
 C1ActorMapCommand m={0};
 cod1EntityEpoch=51;cod1GenericEpoch=bankCase?0:51;cod1GenericOperation.busy=0;banksValid=1;
 cod1GenericMapPeer=cod1TurretAnimationReceipt=(!bankCase||bankCase==2||bankCase==7||bankCase==13)?17:0;
 cod1GenericMapOwner=(cod1ActorBankOwner_t){51,8,2,v.program};
 m.q=q;m.current=checkAgain;m.ctx=&current;m.bank=cod1GenericMapOwner;m.view=v;
 assert(ActorClockLease(&q->entity,&m.lease));
 if(deathCase){
  cod1ActorRecord_t*a=cod1Actors;
  a->serial=m.lease.serial;a->mapPath.frame=1618;
  a->scriptedController=(cod1ActorScriptedController_t){1,0,GSC_MAP_DEATH,a->serial,1618,32,
      q->runtime_identity,q->catalog_identity};
  if(outgoing==2)a->scriptedController.currentSource=1;
  else if(outgoing==1){
   a->scriptedController.currentSource=GSC_MAP_CUSTOM;
   cod1FaceFrames->frame=1618;cod1FaceFrames->done=1;
  }
  deathOwned=deathCase!=2;
  if(deathCase==5)++a->scriptedController.actorSerial;
  if(deathCase==6)++a->mapPath.frame;
 }
 m.peer=cod1GenericMapPeer;m.generation=cod1MapTrees.generation;m.loco=cod1LocoResources.revision;
 m.revision=testTree.revision;m.pose=testTree.serverPoseRevision;m.slots=(uintptr_t)testTree.slots;
 if(bankCase==10)m.ctx=NULL;
 if(bankCase==11)++m.lease.serial;
 if(bankCase==12)++m.view.space;
 return ActorImmediateInvokeCore(NULL,q,err,cap,checkAgain,&current,0,bankCase?&m:NULL);
}
static void run(int stack,int scenario){
 GscEntityHost entities={NULL,lookup,writepos,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscEntityTreeHost host={NULL,treeInvoke};
 GscActorAnimationHost h={NULL,actorCheck,actorEdit};
 GscNodeQueryHost nodes={NULL,query,node,readnode};
 GscMapAnimationNames names={0};
 GscMapAnimationNamespaceSelection resources={0};
 GscProgram*g=gsc_program_create_with_dynamic_randomfloat();
 char error[512]={0},script[1024];
 const char *atr="idle\n";
 const char*other[]={"face default","face current","face angle","face enemy","face motion","face angle"};
 const char *input[]={"(1,1,1)","(40,8,2)-(40,18,2)","(0,0,1)","(0,0,0)",
                      "7",NULL,"(1,1,1)","(1,1,1)","(1,1,1)","(1,0,0),17",
                      NULL,NULL,"135",NULL,NULL,"(1,1,1)"};
 cod1ActorRecord_t*a=cod1Actors;
 C1AIRecord*record=cod1ActorImmediate;
 int ok;
#define MUST(x) do{if(!(x)){fprintf(stderr,"%d stack=%d scenario=%d checks=%d calls=%d %s %s\n",__LINE__,stack,scenario,checks,writes,error,testRuntime?gsc_runtime_error(testRuntime):"");abort();}}while(0)
 mutation=scenario>=6&&scenario<=8?scenario-5:0;
 checks=writes=0;
 memset(a,0,sizeof(*a));memset(record,0,sizeof(*record));
 a->orientAngles138[1]=0x42b40000;
 a->desiredAngle148=0x42340000;
 strcpy(names.names[0],"generic_human");names.count=1;
 rig=gsc_animation_catalog_parse("generic_human",atr,strlen(atr),error,sizeof(error));
 resources.map_certificate=map;resources.catalogs[0]=rig;
 MUST(g&&rig&&gsc_program_select_anim_data(g)&&gsc_program_select_map_animation_namespace(g,&names)&&
      gsc_program_select_entity_tree(g)&&gsc_program_select_map_actor_animations(g)&&
      gsc_program_select_node_queries(g)&&gsc_program_select_actor_presence(g)&&
      gsc_program_select_vector_arithmetic(g)&&
      R243ProgramSelectFlaggedAll(g)&&gsc_program_select_r233_flagged_all_restart(g));
 snprintf(script,sizeof(script),"#using_animtree(\"generic_human\");"
  "main(){e=getent(\"one\",\"targetname\");e shared\\face::apply();}");
 MUST(gsc_module_compile(g,"caller",script,error,sizeof(error)));
 snprintf(script,sizeof(script),"apply(){self OrientMode(\"%s\"%s%s);}",
          scenario<10?"face direction":other[scenario-10],
          input[scenario]?",":"",input[scenario]?input[scenario]:"");
 MUST(gsc_module_compile(g,"shared/face",script,error,sizeof(error))&&
      gsc_program_link_with_dynamic_randomfloat(g,"caller",error,sizeof(error)));
 testRuntime=gsc_runtime_new_with_dynamic_randomfloat(g,onfog,NULL,&entities,&access,&controls,
      NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
      NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
      NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 MUST(testRuntime&&gsc_runtime_select_anim_data(testRuntime,&map)&&
      gsc_runtime_select_map_animation_namespace(testRuntime,&resources)&&gsc_runtime_select_entity_tree(testRuntime,&host)&&
      gsc_runtime_select_node_queries(testRuntime,&nodes)&&gsc_runtime_select_actor_presence(testRuntime,&presence)&&
      gsc_runtime_select_map_actor_animations(testRuntime,&h)&&R243RuntimeSelectFlaggedAll(testRuntime)&&
      gsc_runtime_select_vector_arithmetic(testRuntime)&&
      gsc_runtime_select_r233_flagged_all_restart(testRuntime));
 if(stack)MUST(gsc_runtime_select_stack_vm(testRuntime,error,sizeof(error)));
 ok=gsc_start_with_map(testRuntime,&map,running,NULL);
 MUST(checks==1&&writes==1&&!cod1ActorImmediateOperation.busy&&!cod1ActorImmediateOperation.stage);
 if(mutation||bankCase>=3||(deathCase&&(deathCase!=1||scenario!=12))){
  MUST(!ok&&!a->defaults.allocation.cell0134&&!record->known144&&!record->knownAngle);
  MUST(!a->orientAngles138[0]&&a->orientAngles138[1]==0x42b40000&&!a->orientAngles138[2]);
 }else if(scenario>=10){
  const int modes[]={0,1,1,3,2,1};
  /* Pending SET 6 keeps the outgoing override until the locomotion
   * switch clears it. Once death is selected it never turns back on. */
  MUST(a->defaults.allocation.cell0134==((deathCase&&!outgoing)?0:modes[scenario-10])&&
       record->known144&&!record->cell0144);
  if(scenario==15){
   MUST(!ok&&!record->knownAngle&&strstr(gsc_runtime_error(testRuntime),"GetFloat(1)"));
  }else{
   float values[3];memcpy(values,a->orientAngles138,12);
   MUST(ok&&record->knownAngle&&values[0]==0&&values[1]==(scenario==12?135:90));
   MUST(values[2]==(scenario==11?45:scenario==12?135:0));
  }
 }else{
  MUST(a->defaults.allocation.cell0134==1&&record->known144&&!record->cell0144);
  if(scenario==4||scenario==5){
   MUST(!ok&&!record->knownAngle&&strstr(gsc_runtime_error(testRuntime),"GetVector(1)"));
   MUST(a->orientAngles138[1]==0x42b40000);
  }else{
   const float pitch[]={324.73388671875f,0,270,90};
   const float yaw[]={45,270,0,0};
   float angles[3];
   memcpy(angles,a->orientAngles138,12);
   MUST(ok&&record->knownAngle&&record->lease.serial==99&&record->runtime&&record->catalog);
   MUST(angles[0]==(scenario==9?0:pitch[scenario])&&angles[1]==(scenario==9?0:yaw[scenario])&&angles[1]==angles[2]);
   MUST(record->cell0138==a->orientAngles138[0]&&record->cell013c==a->orientAngles138[1]&&record->cell0140==a->orientAngles138[2]);
  }
 }
 gsc_runtime_free(testRuntime);testRuntime=NULL;
 gsc_program_free(g);gsc_animation_catalog_free(rig);
#undef MUST
}
static void emitDirection(FILE*out,const float v[3]){
 uint32_t bits[3],result[5];
 memcpy(bits,v,12);
 assert(C1AI14_OrientDirection(bits,result));
 assert(fwrite(result,sizeof(result),1,out)==1);
}
int main(void){
 static const float axes[]={0.f,-0.f,1.f,-1.f,.125f,-.125f,2.f,-3.f,.5f,-.5f,1024.f,-1024.f,.001f,-.001f,768.25f,-8191.75f};
 uint32_t state=0x4652414d;
 FILE*out=fopen("directions.bin","wb");
 assert(out);
 for(int i=0;i<16;i++)for(int j=0;j<16;j++)for(int k=0;k<16;k++){
  const float v[]={axes[i],axes[j],axes[k]};emitDirection(out,v);
 }
 for(int j=0;j<28672;j++){
  float v[3];
  for(int k=0;k<3;k++){
   state=1664525u*state+1013904223u;
   v[k]=((int)(state&0xffffff)-8388608)/2048.f;
  }
  if(!(j&15))v[j%3]=0;
  emitDirection(out,v);
 }
 assert(!fclose(out));
 for(int k=0;k<3;k++){
  uint32_t bits[3]={0},cells[5]={1,2,3,4,5};
  bits[k]=0x7f800000u;
  assert(!C1AI14_OrientDirection(bits,cells)&&cells[4]==5);
  bits[k]=0x7fc00000u;
  assert(!C1AI14_OrientDirection(bits,cells)&&cells[4]==5);
 }
 for(int stack=0;stack<2;++stack)for(int j=0;j<16;j++)run(stack,j);
 for(bankCase=1;bankCase<=15;bankCase++)for(int stack=0;stack<2;stack++)run(stack,11);
 bankCase=1;
 /* Death MAIN, outgoing custom pose and outgoing crouch at a claimed node. */
 for(outgoing=0;outgoing<3;outgoing++)
 for(deathCase=1;deathCase<=6;deathCase++)for(int stack=0;stack<2;stack++){
  run(stack,12);
  if(deathCase==1)for(int mode=10;mode<15;mode++)if(mode!=12)run(stack,mode);
 }
 puts("PASS 32 OrientMode VM calls, 4 placed face current commands, 26 stale refusals, 40 pending and selected death commands");
 return 0;
}
"""


def source():
    game = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
    registry = (game / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    fields = registry.index("typedef struct {int known144,tick;")
    end = registry.index(";", registry.index("static C1AIRecord cod1ActorImmediate[", fields)) + 1
    host = (game / "g_cod1_actor_immediate_host.inc").read_text(encoding="utf-8")
    placed = (game / "g_cod1_actor_placed_init.inc").read_text(encoding="utf-8")
    handlers = "\n".join((registry[fields:end],
                          placed[placed.index("static int ActorMapDeathFacing("):placed.index("static int ActorMapAnimationLease(")],
                          host[host.index("static struct {int busy,"):host.index("static GscActorAnimationHost")],
                          host[host.index("typedef struct {GscActorAnimationRequest q;"):host.index("static void ActorStoreAimNodes(")],
                          host[host.index("static void ActorStoreFacing("):host.index("static int ActorMapPredictionAngle(")],
                          host[host.index("static int ActorImmediateInvokeCore("):host.index("/* Six-node AIM")]))
    generic = (game / "g_cod1_actor_generic_host.inc").read_text(encoding="utf-8")
    turret = (game / "g_cod1_turret_animation_host.inc").read_text(encoding="utf-8")
    owners = "\n".join((generic[generic.index("static int ActorGenericMapMatches("):generic.index("static int ActorGenericMapCurrent(")],
                        turret[turret.index("static int TurretAnimationMapCurrent("):turret.index("static int TurretAnimationDeclaration(")],
                        placed[placed.index("static int ActorPlacedMapDataBound("):placed.index("extern GscActorCatalogView G_Cod1MapReceiverView(")],
                        placed[placed.index("static int ActorMapReadList("):placed.index("/* Ordinary map SetAnim.")]))
    return DRIVER.replace("/* immediate */", handlers).replace("/* map owners */", owners)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        (path / "orient.c").write_text(source(), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", "/fp:strict", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "orient.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"],
                       cwd=path, check=True)
        subprocess.run([path / "orient.exe"], cwd=path, check=True)
        data = (path / "directions.bin").read_bytes()
        assert len(data) == 32768 * 20
        # GAME 68DEF after vector retrieval, x87 PC53. All five orientation words.
        assert hashlib.sha256(data).hexdigest() == "6fbb299fdb40b7890024c2fe25a85bbc760ed966096102cda8df793f5f049a21"
        print("PASS 32768 GAME direction vectors including vertical and zero, 6 nonfinite refusals")


if __name__ == "__main__":
    main()
