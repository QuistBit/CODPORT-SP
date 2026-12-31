"""Connect enableLinkTo, a second GSC module and real BSP brush publications."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_player_link_test as player
import run_campaign_trigger_motion_test as motion
from run_campaign_player_link_test import ROOT, GAME, span, stage

# The USE role, its constructor and the R243 dispatcher are the production
# implementations. No unrelated receiver can lend a certificate to this test.
UNUSED_RECEIVERS = r"""
typedef struct {uint64_t completion;} cod1PlayerLifetime_t;
static int unavailable(const GscEntityRef*r,uint64_t serial){return 0;}
#define ScriptThreadPlayerRead(...) 0
#define ScriptThreadPlayerCurrent unavailable
#define PlayerNativePlayer(...) 0
#define TrainingRigReceiverCurrent unavailable
#define G_Cod1BspHealthThreadCurrent unavailable
#define ScriptThreadTurretCurrent unavailable
#define G_Cod1SignThreadCurrent unavailable
#define G_Cod1TouchThreadCurrent unavailable
#define G_Cod1VehicleThreadRead(...) 0
#define G_Cod1TurretFactoryThreadRead(...) 0
#define ScriptModelThreadCurrent unavailable
#define G_Cod1PlacedModelThreadCurrent unavailable
#define ScriptBrushThreadCurrent unavailable
#define ActorThreadResolve(...) 0
"""

# Resolve the actual R204 trigger predicates and both component guards.
# Actor and spawner deletion are not reachable from this fixture.
DELETE_PRE = r"""
void G_Cod1NativeDamageTriggerThink(gentity_t *e){abort();}
#define EntityDeleteOwnerAllowed(q) G_Cod1EntitySameAllocation(q)
#define DeleteSpawnerCurrent(...) (abort(),0)
#define EntityDeleteEligible(...) (abort(),0)
#define G_Cod1TurretFactoryNavigation(...) (abort(),0)
#define G_Cod1TurretFactoryDeleteStage(...) (abort(),0)
"""
DELETE_FENCE = r"""
static struct {
 int trigger,stage,scriptHealth,placedWeapon;
 uint64_t spawnerIntake,factoryGun;
 Cod1DeleteTriggerLink triggerLink;
 gentity_t runtimeBody;
} cod1DeleteFreeFence;
#define G_Cod1ScriptHealthUnlinked(r,b) (assert(0),0)
#define G_Cod1PathWeaponUnlinked(r,b) (assert(0),0)
"""
DELETE_TEST = r"""
static void deleteBrush(int attached,int named,int middle){
 gentity_t *e=g_entities+BRUSH,before=*e,old;
 C1EntityLink *edge=cod1EntityLinks+BRUSH,*left=cod1EntityLinks+PEER_A,*right=cod1EntityLinks+PEER_B;
 Cod1DeleteTriggerLink receipt;
 const GscEntityRef ref=brush;
 assert(EntityDeleteTriggerEligible(&ref,e));
 assert(!!edge->parent.epoch==attached&&!!edge->named==named);
 if(middle){
  assert(attached&&cod1EntityLinkHeads[CAR]==BRUSH+1&&!edge->next);
  left->owner=neighborA;left->parent=car;left->next=BRUSH+1;
  right->owner=neighborB;right->parent=car;
  edge->next=PEER_B+1;cod1EntityLinkHeads[CAR]=PEER_A+1;
 }
 memset(&cod1DeleteFreeFence,0,sizeof(cod1DeleteFreeFence));
 assert(DeleteTriggerCapture(&ref,&receipt)&&DeleteTriggerBefore(&ref,&receipt));
 #define PIN(change,revert) do{change;assert(!DeleteTriggerBefore(&ref,&receipt));revert;}while(0)
 PIN(brush.generation++,brush.generation--);
 PIN(cod1EntityLinkBusy=1,cod1EntityLinkBusy=0);
 PIN(edge->triggerDue++,edge->triggerDue--);
 if(attached){
  PIN(car.generation++,car.generation--);
  PIN(edge->parent.generation++,edge->parent.generation--);
  PIN(edge->owner.generation++,edge->owner.generation--);
  PIN(edge->actorSerial=1,edge->actorSerial=0);
  PIN(edge->triggerKind++,edge->triggerKind--);
  PIN(cod1PathEntities[BRUSH].entity.generation++,cod1PathEntities[BRUSH].entity.generation--);
  {float saved=edge->local[9];PIN(edge->local[9]=NAN,edge->local[9]=saved);}
  if(named){
   PIN(cod1LinkTags[BRUSH].index++,cod1LinkTags[BRUSH].index--);
   PIN(cod1LinkTags[BRUSH].model.revision++,cod1LinkTags[BRUSH].model.revision--);
  }
  if(middle){
   PIN(right->next=BRUSH+1,right->next=0);
   PIN(left->next=PEER_B+1,left->next=BRUSH+1);
   PIN(neighborB.generation++,neighborB.generation--);
  }
 }
 #undef PIN
 assert(DeleteTriggerBefore(&ref,&receipt)&&!memcmp(&before,e,sizeof(before)));
 DeleteTriggerFence(&before,&receipt);
 assert(!DeleteTransactionOrdinaryGuard(&ref,0));
 assert(G_Cod1EntityLinksBeforeFree(&ref));
 assert(e->r.linked&&DeleteTriggerDetached(&ref,&receipt));
 e->r.linked=qfalse;old=before;old.r.linked=qfalse;
 assert(!!memcmp(e,&old,sizeof(old))==attached);
 if(attached){
  assert(old.s.pos.trType==TR_INTERPOLATE&&old.s.apos.trType==TR_INTERPOLATE);
  assert(e->s.pos.trType==TR_STATIONARY&&e->s.apos.trType==TR_STATIONARY);
  assert(!memcmp(e->r.currentOrigin,before.r.currentOrigin,sizeof(vec3_t)));
  assert(!memcmp(e->r.currentAngles,before.r.currentAngles,sizeof(vec3_t)));
  assert(!memcmp(e->s.pos.trBase,e->r.currentOrigin,sizeof(vec3_t)));
  assert(!memcmp(e->s.apos.trBase,e->r.currentAngles,sizeof(vec3_t)));
 }
 assert(DeleteTransactionOrdinaryGuard(&ref,0));
 #define REFUSE(change,revert) do{change;assert(!DeleteTransactionOrdinaryGuard(&ref,1));revert;}while(0)
 REFUSE(brush.generation++,brush.generation--);
 REFUSE(edge->owner=ref,memset(edge,0,sizeof(*edge)));
 if(attached){
  REFUSE(car.generation++,car.generation--);
  REFUSE(cod1EntityLinkParents[CAR].generation++,cod1EntityLinkParents[CAR].generation--);
  if(named)REFUSE(cod1LinkTags[BRUSH].name[0]='x',cod1LinkTags[BRUSH].name[0]=0);
  if(middle){
   assert(cod1EntityLinkHeads[CAR]==PEER_A+1&&left->next==PEER_B+1&&!right->next);
   REFUSE(left->next=0,left->next=PEER_B+1);
   REFUSE(right->next=BRUSH+1,right->next=0);
   REFUSE(neighborA.generation++,neighborA.generation--);
   REFUSE(neighborB.generation++,neighborB.generation--);
  }else assert(!cod1EntityLinkHeads[CAR]);
 }
 for(size_t i=0;i<sizeof(*e);++i){
  unsigned char *p=(unsigned char*)e+i;
  REFUSE(*p^=1,*p^=1);
 }
 #undef REFUSE
 assert(!cod1DeleteFreeFence.stage&&DeleteTransactionOrdinaryGuard(&ref,1));
 assert(G_Cod1EntityLinksBeforeFree(&ref));
 assert(DeleteTransactionOrdinaryGuard(&ref,0)&&DeleteTransactionOrdinaryGuard(&ref,1));
 assert(cod1DeleteFreeFence.stage==2&&!DeleteTransactionOrdinaryGuard(&ref,0));
 assert(DeleteTriggerDetached(&ref,&receipt));
}
"""

CHECK = r"""
static void useOwner(void){
 GscEntityExecutionCertificate proof={0},out;
 gentity_t*e=g_entities+BRUSH;
 C1PathEntityRecord*r=cod1PathEntities+BRUSH;
 prepare(3,0);
 assert(!e->targetname&&ScriptThreadResolve(NULL,&brush,&proof,NULL,0));
 assert(!memcmp(&proof.owner,&brush,sizeof(brush))&&proof.serial==brush.generation&&
        proof.current==G_Cod1UseThreadCurrent&&proof.current(&brush,proof.serial));
 e->targetname="bomb_wall_trigger";assert(proof.current(&brush,proof.serial));
 e->targetname="other";assert(proof.current(&brush,proof.serial));
 assert(!proof.current(&brush,0)&&!proof.current(&brush,proof.serial+1));
 #define REJECT(change) do{prepare(3,0);change;assert(!proof.current(&brush,proof.serial)); \
  assert(!ScriptThreadResolve(NULL,&brush,&out,NULL,0));}while(0)
 REJECT(r->entity.generation++);REJECT(r->entity.epoch++);REJECT(r->entity.slot++);
 REJECT(r->birth=2);REJECT(r->projected=0);REJECT(r->kind=4);REJECT(r->nativeContents=0);
 REJECT(e->r.linked=0);REJECT(e->r.absmin[0]++);REJECT(e->s.modelindex++);
 REJECT(e->classname="trigger_damage");REJECT(e->use=r->use=NULL);
 REJECT(level.restarted=1);level.restarted=0;
 REJECT(level.spawning=1);level.spawning=0;
 REJECT(g_cod1MapEntities=0);g_cod1MapEntities=1;
 #undef REJECT
 brush.generation++;prepare(3,0);
 assert(!proof.current(&proof.owner,proof.serial)&&!proof.current(&brush,proof.serial));
 assert(ScriptThreadResolve(NULL,&brush,&out,NULL,0)&&out.current(&brush,out.serial));
}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 assert(!strcmp(b,"targetname"));*f=1;
 if(!strcmp(a,"b"))*e=brush;
 else if(!strcmp(a,"m"))*e=car;
 else abort();
 return 1;
}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 static const char *entry[]={
  "bind(b,m){b enableLinkTo();b linkto(m,\"tag_test\",(2,0,1),(0,90,0));"
  "wait 0.05;b unlink();wait 0.05;b linkto(m);}",
  "bind(b,m){b linkto(m);}",
  "bind(b,m){b enablelinkto();b enablelinkto();}",
  "bind(b,m){m enablelinkto();}",
  "bind(b,m){b enablelinkto(99);b linkto(m);}",
  "bind(b,m){b enablelinkto();}",
  "bind(b,m){b enablelinkto();}",
  "bind(b,m){b enablelinkto();b linkto(m,\"missing\");}",
  "bind(b,m){b enablelinkto();b linkto(m,\"tag_test\",(0,0,0),(0,0,0));}",
  "bind(b,m){b enablelinkto();b linkto(m);}",
  "bind(b,m){saved=b.origin;b.origin=saved+(0,0,-5000);wait 0.05;b.origin=saved;}",
  "bind(b,m){b enablelinkto();}"};
 if(!strcmp(path,"maps/trip.gsc"))
  text="main(){b=getent(\"b\",\"targetname\");m=getent(\"m\",\"targetname\");maps\\joint::bind(b,m);}";
 if(scenario==12||scenario==13){
  if(!strcmp(path,"maps/trip.gsc"))
   text="main(){b=getent(\"b\",\"targetname\");b thread maps\\joint::moveBrush();}";
  if(!strcmp(path,"maps/joint.gsc"))
   text="moveBrush(){p=self.origin;self.origin=p+(0,0,-10000);wait 0.05;self.origin=p;}";
 }else if(!strcmp(path,"maps/joint.gsc"))text=entry[scenario];
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void trial(int stack,int kind,int bad,int retire){
 char error[1024]={0};uint64_t id,generation;int ok;
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,player};
 GscMapExecutionCertificate map={51,cert};
 GscSession*s;gentity_t*e=g_entities+BRUSH,*parent=g_entities+CAR;
 C1EntityLink *edge=cod1EntityLinks+BRUSH;
 EntityLinksReset();tagX=4;reads=0;
 prepare(kind,kind==5?56:0);
 access.getorigin=EntityGetOrigin;controls.setorigin=EntityControlSetOrigin;scenario=bad;level.time=700;level.framenum=20;
 memset(parent,0,sizeof(*parent));parent->s.density=COD1_VEHICLE_NET_MARKER;
 parent->r.currentOrigin[0]=10;parent->r.currentOrigin[2]=12;
 if(bad==12||bad==13)e->targetname="b";
 if(bad==5||bad==13)cod1PathEntities[BRUSH].entity.generation++;
 if(bad==6){e->think=G_FreeEntity;e->nextthink=800;}
 if(bad==4&&kind==2){e->think=multi_wait;e->nextthink=800;}
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d role=%d case=%d t=%d %s\n",#call,stack,kind,bad,level.time,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
 GscThreadEntityAuthorityHost authority={NULL,ScriptThreadResolve};
 if(bad==12||bad==13){
  MUST(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
  MUST(gsc_session_select_r243_thread_entities(s,&authority,error,sizeof(error)));
 }
 MUST(gsc_session_select_entity_links(s,G_Cod1EntityLinkHost(),error,sizeof(error)));
 MUST(gsc_session_load(s,"maps/trip.gsc",1,&id,error,sizeof(error)));
 if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 ok=gsc_session_start(s,id,level.time,error,sizeof(error));
 if(!bad){
  MUST(ok&&G_Cod1TriggerLinkEnabled(&brush)&&edge->triggerKind==kind&&edge->triggerDue==700&&edge->named);
  MUST(G_Cod1EntityLinkRunEntity(e)&&edge->triggerDue==750&&e->r.linkcount==2);
  MUST(e->r.currentOrigin[0]==16&&e->r.currentOrigin[2]==13&&fabs(e->r.currentAngles[1]-90)<.001);
  MUST(G_Cod1PathTriggerRole(&brush)==kind&&reads==2);
  if(retire==1||retire==2){deleteBrush(1,1,retire==2);goto cleanup;}
  tagX=7;level.time=749;MUST(G_Cod1EntityLinkRunEntity(e)&&e->r.linkcount==2&&reads==2);
  for(int i=1;i<=3;i++){
   level.time=700+i*50;level.framenum++;
   MUST(gsc_session_r237_frame_begin(s,id,level.time,&generation,error,sizeof(error)));
   MUST(gsc_session_r237_run_current_bucket(s,id,generation,error,sizeof(error)));
   MUST(gsc_session_r237_advance_exclusive(s,id,generation,error,sizeof(error)));
   if(i==3)parent->r.currentOrigin[0]+=8;
   MUST(G_Cod1EntityLinkRunEntity(e)&&G_Cod1PathTriggerRole(&brush)==kind);
   MUST(edge->triggerDue==level.time+50&&e->r.currentOrigin[0]==(i==3?27:19));
   MUST(e->r.linkcount==(i==3?4:3)&&reads==3);
   MUST(!!edge->parent.epoch==(i!=2)&&G_Cod1TriggerLinkEnabled(&brush));
   if(kind!=2)MUST(Cod1PathProjectionRecord(&brush));
   if(retire==3&&i==2){deleteBrush(0,0,0);goto cleanup;}
   if(retire==4&&i==3){deleteBrush(1,0,0);goto cleanup;}
  }
  level.time+=171;level.framenum++;
  MUST(G_Cod1EntityLinkRunEntity(e)&&edge->triggerDue==level.time+50&&e->r.linkcount==5);
  MUST(G_Cod1EntityLinksBeforeFree(&car)&&!edge->parent.epoch&&G_Cod1TriggerLinkEnabled(&brush));
  MUST(G_Cod1EntityLinksBeforeFree(&brush)&&!G_Cod1TriggerLinkEnabled(&brush));
  brush.generation++;
  MUST(!EntityLinkOwner(&brush)&&!G_Cod1TriggerLinkEnabled(&brush));
 }else if(bad==4){
  MUST(ok&&!e->nextthink&&!e->think&&G_Cod1TriggerLinkEnabled(&brush));
  parent->r.currentOrigin[1]=5;
  MUST(G_Cod1EntityLinkRunEntity(e)&&e->r.currentOrigin[1]==5);
 }else if(bad==13){
  MUST(!ok&&strstr(error,"R243 thread target authority refused")&&e->r.linkcount==1);
 }else if(bad==10||bad==12){
  const int z=bad==10?-5000:-10000;
  MUST(ok&&e->r.currentOrigin[2]==z&&e->r.absmin[2]==z-4&&e->r.linkcount==2);
  MUST(G_Cod1PathTriggerRole(&brush)==kind&&!G_Cod1TriggerLinkEnabled(&brush));
  if(bad==10)MUST(G_Cod1PathTriggerMultipleCurrent(&brush));
  /* The first exclusive advance stops at the 750ms wake bucket. */
  for(int i=1;i<=2;i++){
   level.time+=50;level.framenum++;
   MUST(gsc_session_r237_frame_begin(s,id,level.time,&generation,error,sizeof(error)));
   MUST(gsc_session_r237_run_current_bucket(s,id,generation,error,sizeof(error)));
   MUST(gsc_session_r237_advance_exclusive(s,id,generation,error,sizeof(error)));
   if(i==1)MUST(e->r.currentOrigin[2]==z&&e->r.linkcount==2);
  }
  MUST(e->r.currentOrigin[2]==0&&e->r.absmin[2]==-4&&e->r.linkcount==3);
  MUST(G_Cod1PathTriggerRole(&brush)==kind&&!G_Cod1TriggerLinkEnabled(&brush));
 }else if(bad==11){
  MUST(!ok&&strstr(error,"requires a current supported trigger brush")&&!G_Cod1TriggerLinkEnabled(&brush));
 }else if(bad>=8){
  MUST(ok);
  if(bad==8)fault=4;
  else car.generation++;
  MUST(!G_Cod1EntityLinkRunEntity(e));
  if(bad==9)car.generation--;
 }else{
  MUST(!ok&&error[0]&&!edge->parent.epoch);
  MUST(!!G_Cod1TriggerLinkEnabled(&brush)==(bad==2||bad==7));
  if(bad==2)MUST(strstr(error,"already enabled"));
  if(bad==6)MUST(e->think==G_FreeEntity&&e->nextthink==800);
 }
cleanup:
 MUST(gsc_session_destroy(s,error,sizeof(error)));
}
int main(void){
 useOwner();
 for(int s=0;s<2;s++){
  for(int k=2;k<=5;k++)if(k!=4){
   EntityLinksReset();prepare(k,k==5?56:0);deleteBrush(0,0,0);
   for(int i=0;i<10;i++)trial(s,k,i,0);
   for(int i=1;i<=4;i++)trial(s,k,0,i);
  }
  trial(s,14,10,0);trial(s,14,11,0);trial(s,3,12,0);trial(s,3,13,0);
  printf("PASS mode=%d USE thread and friendly chain origin roundtrips, guarded links, three BSP trigger classes, 50ms cadence, detach, rebind, contact shape and linked R204 retirement\n",s);
 }
 return 0;
}
"""


def source():
    game = motion.source().split("int main(void){")[0]
    game = game.replace("static int G_Cod1EntitySameAllocation(const GscEntityRef*q){return !memcmp(q,&brush,sizeof(brush));}",
                        "enum {CAR=MAX_CLIENTS+1,PEER_A=BRUSH-2,PEER_B=BRUSH-1};\n"
                        "static GscEntityRef car={51,CAR,12},neighborA={51,PEER_A,6},neighborB={51,PEER_B,7};\n"
                        "static int G_Cod1EntitySameAllocation(const GscEntityRef*q){return "
                        "!memcmp(q,&car,sizeof(car))||!memcmp(q,&brush,sizeof(brush))||"
                        "!memcmp(q,&neighborA,sizeof(neighborA))||!memcmp(q,&neighborB,sizeof(neighborB));}")
    game = game.replace("void G_SetOrigin(gentity_t*e,vec3_t x){memcpy(e->r.currentOrigin,x,12);}",
                        motion.routine(GAME / "g_utils.c", "void G_SetOrigin( gentity_t *ent,"))
    tx = GAME / "gsc_host/g_cod1_entity_delete_transaction.inc"
    source_tx = tx.read_text(encoding="utf-8")
    delete = GAME / "gsc_host/g_cod1_entity_delete.inc"
    if not delete.is_file():
        delete = ROOT / "src/game/gsc_host/g_cod1_entity_delete.inc"
    common = player.source()
    links = (GAME / "gsc_host/g_cod1_entity_links.inc").read_text(encoding="utf-8")
    return "\n".join([
        game,
        '#include "gsc_session.h"',
        '#include "bg_cod1_entity_link_math.h"',
        '#include "bg_cod1_script_entity.h"',
        '#include "cod1_dobj.h"',
        span(common, "typedef struct {\n    cod1SpatialActorKey_t", "void __cdecl G_Printf"),
        "void __cdecl G_Printf(const char*fmt,...){(void)fmt;}",
        "static int cod1EntityReady=1,scenario,reads;",
        "static int cert(uint64_t e){return e==51;}",
        "static uint64_t G_Cod1EntityMapEpoch(void){return 51;}",
        span(common, "static uint64_t G_Cod1LinkReadStamp(", "#define EntityControlInlineModel"),
        span(common, "void multi_wait(gentity_t *e)", "static void EntityError("),
        motion.routine(GAME / "g_utils.c", "void G_SetAngle( gentity_t *ent,"),
        "#define G_Cod1PlayerLinkReady(q) 0",
        "#define G_Cod1PlayerLinkScale(q,s) 0",
        "#define ActorTeleportPublish(q) 1",
        span(links, "typedef struct {GscEntityRef owner,parent;", "static void EntityVisitBorn("),
        span(links, "static int EntityLinkSame(", "void G_Cod1EntityLinkBrushBorn("),
        span(links, "static int EntityLinkCapable(", "/* Scripted action state"),
        span(links, "static void EntityLinkPose(", "/* A normal record"),
        span(links, "static int EntityLinkDetachChecked(", "/* GAME 450C0"),
        span(links, "int G_Cod1TriggerLinkEnabled(", "/* Only a bound immediate item"),
        span(common, "static int entity_write(", "static int script("),
        UNUSED_RECEIVERS,
        motion.routine(GAME / "gsc_host/g_cod1_script_thread_authority.inc", "static int ScriptThreadResolve("),
        DELETE_PRE,
        motion.routine(GAME / "g_cod1_trigger_damage.inc", "int G_Cod1DamageTriggerDeleteBody("),
        motion.routine(GAME / "g_cod1_path_entity_registry.inc", "int G_Cod1MultipleTriggerDeleteBody("),
        motion.routine(delete, "static int EntityDeleteTriggerEligible("),
        span(source_tx, "/* A bound brush is a structural child.", "static struct {"),
        DELETE_FENCE,
        motion.routine(tx, "static void DeleteTriggerFence("),
        motion.routine(tx, "static int DeleteTransactionOrdinaryCurrent("),
        motion.routine(tx, "static int DeleteTransactionOrdinaryGuard("),
        DELETE_TEST,
        CHECK,
    ])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", GAME, "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "test.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
