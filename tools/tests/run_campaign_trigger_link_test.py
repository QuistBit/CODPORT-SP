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
static void trial(int stack,int kind,int bad){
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
 MUST(gsc_session_destroy(s,error,sizeof(error)));
}
int main(void){
 useOwner();
 for(int s=0;s<2;s++){
  for(int k=2;k<=5;k++)if(k!=4)for(int i=0;i<10;i++)trial(s,k,i);
  trial(s,14,10);trial(s,14,11);trial(s,3,12);trial(s,3,13);
  printf("PASS mode=%d USE thread and friendly chain origin roundtrips, guarded links, three BSP trigger classes, 50ms cadence, detach, rebind, contact shape and retirement\n",s);
 }
 return 0;
}
"""


def source():
    game = motion.source().split("int main(void){")[0]
    game = game.replace("static int G_Cod1EntitySameAllocation(const GscEntityRef*q){return !memcmp(q,&brush,sizeof(brush));}",
                        "enum {CAR=MAX_CLIENTS+1};static GscEntityRef car={51,CAR,12};\n"
                        "static int G_Cod1EntitySameAllocation(const GscEntityRef*q){return "
                        "!memcmp(q,&car,sizeof(car))||!memcmp(q,&brush,sizeof(brush));}")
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
        span(common, "void G_SetAngle(", "void trap_LinkEntity("),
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
