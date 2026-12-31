"""Run playerLinkTo in a real Session through GAME bind, detach and client tail.

The fixture supplies completed allocations, a local tag table, movement of the
parent and the server link boundary. It never writes the expected child pose.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_script_link_test import span
from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

GAME = CAMPAIGN / "src/game"

PRE = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <stdint.h>
#include "g_local.h"
#include "bg_cod1_stance.h"
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "bg_cod1_entity_link_math.h"
#include "bg_cod1_script_entity.h"
#include "cod1_dobj.h"
@MODEL@
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
level_locals_t level;
vmCvar_t g_gametype,g_reloading;
gentity_t g_entities[MAX_GENTITIES];
gclient_t g_clients[MAX_CLIENTS];
enum {CAR=MAX_CLIENTS+1,DUMMY=CAR+1};
static int cod1EntityReady=1,scenario,updates,reads;
static GscEntityRef man={51,0,9},car={51,CAR,12},dummy={51,DUMMY,15};
static int G_Cod1MapEntities(void){return 1;}
static uint64_t G_Cod1EntityMapEpoch(void){return 51;}
static int cert(uint64_t n){return n==51;}
static int G_Cod1EntitySameAllocation(const GscEntityRef *q){
 return q&&cert(q->epoch)&&((q->slot==0&&q->generation==man.generation)||
    (q->slot==CAR&&q->generation==car.generation)||(q->slot==DUMMY&&q->generation==dummy.generation));
}
static uint64_t G_Cod1LinkReadStamp(const GscEntityRef*r){return G_Cod1EntitySameAllocation(r)?level.framenum:0;}
static int G_Cod1ScriptFrameEntered(void){return 1;}
static int ActorMapAvailable(void){return 1;}
#define G_Cod1VehicleBodyTag(...) 0
static int G_Cod1VehicleScriptTree(const GscEntityRef*q,GscTreeModel*m){
 if(q->slot!=CAR||!G_Cod1EntitySameAllocation(q))return 0;
 memset(m,0,sizeof(*m));m->topology=6;m->revision=4;return 1;
}
static float tagX;
static int G_Cod1VehicleScriptTag(const GscEntityRef*q,const GscTreeModel*m,const char*name,int index,cod1ScriptTagResult_t*out){
 assert(q->slot==CAR&&m->topology==6&&m->revision==4);
 if(strcmp(name,"tag_test")||(index!=-1&&index!=14))return 0;
 memset(out,0,sizeof(*out));out->index=14;
 for(int k=0;k<3;k++)out->matrix[k][k]=1;
 out->matrix[3][0]=tagX;out->hasMatrix=1;reads++;return 1;
}
static struct {GscTreeModel tree;struct {int recordLive;} playback;} scriptModelThreads[MAX_GENTITIES];
#define G_Cod1ScriptTreeCurrent(...) 0
#define G_Cod1ScriptTag(...) 0
#define ScriptTagRead(...) 0
#define EntityLinkPlacedGun(...) (abort(),0)
#define G_Cod1TurretPlacedOwner(q) 0
#define G_Cod1TurretFactoryOwns(q) 0
#define G_Cod1TurretFactoryMovable(q) 0
#define G_Cod1BspHealthStatus(...) (abort(),0)
#define G_Cod1BspHealthPose(...) (abort(),0)
#define G_Cod1TurretFactoryMove(q,o,a,i) 0
#define ActorGoalBuffers(...) 1
#define EntityLinkPlacedModel(q) 0
#define EntityLinkDynamicModel(q) 0
#define EntityLinkRecordModel(q) 0
#define EntityLinkActor(q) 0
#define EntityLinkActorAux(q,s) NULL
#define ScriptItemBody(q) 0
#define EntityLinkBrushCurrent(q,e) 0
#define EntityControlInlineModel(e) 0
#define G_Cod1PathTriggerRole(q) 0
void multi_wait(gentity_t *e){e->nextthink=0;}
#define EntityLinkDetachRecord(q,l) 1
static int cod1ActorByEntity[MAX_GENTITIES];
typedef struct {int record,link;uint64_t revision;} cod1ActorScriptedAux_t;
enum {FRESH_AUX_EMPTY,FRESH_AUX_OWNED,FRESH_LINK_ATTACHED,FRESH_LINK_UNATTACHED};
static int ActorMapUnlinkRecord(const GscEntityLinkRequest*a,const GscEntityLinkRequest*b,int(*c)(void*),void*d){abort();return 0;}
static void EntityError(char*e,size_t cap,const char*m){if(cap)snprintf(e,cap,"%s",m);}
void G_SetOrigin(gentity_t*e,vec3_t x){memcpy(e->r.currentOrigin,x,12);}
void G_SetAngle(gentity_t*e,vec3_t x){memcpy(e->r.currentAngles,x,12);}
void trap_LinkEntity(gentity_t *e){assert(e==g_entities);updates++;e->r.linked=1;}
int G_Cod1PlayerLinkReady(const GscEntityRef *);
"""

TEST = r"""
/* The ordinary movement slices must not run while input is frozen. */
int PM_Cod1BoundRun(pmove_t*m,int(*current)(void*),void*ctx){
 assert(m->ps->pm_type==PM_FREEZE && current(ctx));
 return PM_Cod1LinkFreeze(m,0);
}
static void freeze(void){
 playerState_t *ps=&g_clients->ps,prior=*ps,expect;
 pmove_t m={0};
 m.ps=ps;m.cmd.serverTime=750;
 ps->pm_type=PM_FREEZE;ps->commandTime=700;
 ps->maxs[2]=46;ps->pm_flags|=PMF_DUCKED;
 assert(G_Cod1PlayerLinkInput(g_entities)&&ps->cod1LinkMode==C1LINK_BOUND);
 expect=*ps;
 assert(!PM_Cod1LinkFreeze(&m,1)&&!memcmp(&expect,ps,sizeof(expect)));
 assert(G_Cod1LinkCommand(&m)==-1);
 g_reloading.integer=RELOAD_SAVEGAME;
 assert(G_Cod1LinkCommand(&m)==-1);
 g_reloading.integer=RELOAD_NEXTMAP_WAITING;
 m.cmd.buttons=1;assert(G_Cod1LinkCommand(&m)==-1);m.cmd.buttons=0;
 m.cmd.wbuttons=WBUTTON_COD1_STANCE;assert(G_Cod1LinkCommand(&m)==-1);m.cmd.wbuttons=0;
 m.cmd.forwardmove=1;assert(G_Cod1LinkCommand(&m)==-1);m.cmd.forwardmove=0;
 ++dummy.generation;assert(G_Cod1LinkCommand(&m)==-1);--dummy.generation;
 assert(!memcmp(&expect,ps,sizeof(expect)));
 assert(!G_Cod1LinkCommand(&m)&&m.mins[2]==-24&&m.maxs[2]==26);
 expect.commandTime=750;assert(!memcmp(&expect,ps,sizeof(expect)));
 m.cmd.serverTime=725;assert(!G_Cod1LinkCommand(&m)&&ps->commandTime==750);
 g_reloading.integer=RELOAD_ENDGAME;ps->pm_flags&=~PMF_DUCKED;
 m.cmd.serverTime=800;assert(!G_Cod1LinkCommand(&m)&&ps->commandTime==800&&m.maxs[2]==46);
 g_reloading.integer=0;g_clients->cameraPortal=g_entities+DUMMY;
 m.cmd.serverTime=850;assert(!G_Cod1LinkCommand(&m)&&ps->commandTime==850);
 ps->stats[STAT_HEALTH]=0;assert(G_Cod1LinkCommand(&m)==-1);
 assert(PM_Cod1LinkFreeze(&m,0)==C1LC_UNAVAILABLE);
 g_clients->cameraPortal=NULL;*ps=prior;
}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 assert(!strcmp(b,"targetname"));*f=1;
 if(!strcmp(a,"p"))*e=man;
 else if(!strcmp(a,"m"))*e=car;
 else if(!strcmp(a,"d"))*e=dummy;
 else abort();
 return 1;
}
static int entity_write(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){abort();return 0;}
static int valid(void*u,const GscEntityRef*e){return G_Cod1EntitySameAllocation(e);}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int kind,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int console_emit_test(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 static const char *entry[]={
  "ride(p,m,d){p playerLinkTo(d);wait 0.05;p playerlinkto(m,\"tag_test\",(0.1,0.5,0.9),mark());if(!isdefined(level.called))p unlink();"
  "wait 0.05;p unlink();p linkto(m,\"tag_test\");wait 0.05;p playerlinkto(m,\"tag_test\");"
  "wait 0.05;p playerlinkto(d,\"\",(1,1,1));wait 0.05;p unlink();}"
  "mark(){level.called=true;return 99;}",
  "ride(p,m,d){d playerlinkto(m);}",
  "ride(p,m,d){p playerlinkto(d);p playerlinkto(m,\"tag_test\",1);}",
  "ride(p,m,d){p playerlinkto(d);p playerlinkto(m,\"missing\",(1,2,3));}",
  "ride(p,m,d){p playerlinkto(d);p playerlinkto(p,\"\",(1,2,3));}",
  "ride(p,m,d){p playerlinkto(m,1,(1,1,1));}",
  "ride(p,m,d){p playerlinkto(7);}",
  "ride(p,m,d){p playerlinkto();}",
  "ride(p,m,d){p playerlinkto(m,\"tag_test\",(0,0,0));}",
  "ride(p,m,d){p playerlinkto(m,\"tag_test\",(1,1,1));}",
  "ride(p,m,d){p playerlinkto(m,\"tag_test\",(1,1,1));}",
  "ride(p,m,d){p playerlinkto(m,\"tag_test\",(1,1,1));}"};
 if(!strcmp(path,"maps/trip.gsc"))
  text="main(){p=getent(\"p\",\"targetname\");m=getent(\"m\",\"targetname\");d=getent(\"d\",\"targetname\");maps\\vehicle::ride(p,m,d);}";
 if(!strcmp(path,"maps/vehicle.gsc"))text=entry[scenario];
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void init(void){
 C1PlayerLife *r=cod1PlayerLife;gclient_t *c=g_clients;
 memset(g_entities,0,sizeof(g_entities));memset(g_clients,0,sizeof(g_clients));
 memset(cod1PlayerLife,0,sizeof(cod1PlayerLife));EntityLinksReset();
 reads=updates=0;tagX=4;
 level.clients=g_clients;level.time=700;level.framenum=20;level.maxclients=1;
 g_gametype.integer=GT_SINGLE_PLAYER;
 c->pers.connected=CON_CONNECTED;c->ps.persistant[PERS_SPAWN_COUNT]=8;c->ps.stats[STAT_HEALTH]=100;
 c->ps.cod1EyeTarget=60;c->ps.cod1EyeHeight=60;c->ps.mins[2]=-24;
 g_entities[0].inuse=1;g_entities[0].client=c;g_entities[0].health=100;g_entities[0].r.linked=1;
 g_entities[0].s.eType=ET_PLAYER;g_entities[0].r.currentOrigin[2]=c->ps.origin[2]=24;
 g_entities[DUMMY].classname="script_origin";g_entities[DUMMY].s.eType=ET_GENERAL;
 g_entities[CAR].s.density=COD1_VEHICLE_NET_MARKER;
 r->client=c;r->born=r->receipt.entity=man;r->activity=1;r->receipt.completion=42;
 r->receipt.spawn_count=8;r->link.revision=1;r->link.scale[1]=0.7f;
 r->link.previous[1]=1;c->ps.cod1LinkAngles[1]=3;
 G_Cod1EntityLinkPlayerBorn(&man);G_Cod1EntityLinkOriginBorn(&dummy);
 assert(EntityLinkCapable(&man)&&EntityLinkCapable(&dummy));
}
static void trial(int stack,int bad){
 char error[1024]={0};uint64_t id,generation;int ok;
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,player};
 GscMapExecutionCertificate map={51,cert};
 GscSession*s;C1PlayerLife *r=cod1PlayerLife;playerState_t*ps=&g_clients->ps;
 init();controls.setorigin=entity_write;scenario=bad;
 if(bad==9)g_clients->sess.sessionTeam=TEAM_SPECTATOR;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d case=%d t=%d %s\n",#call,stack,bad,level.time,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
 if(bad!=8)MUST(gsc_session_select_entity_links(s,G_Cod1EntityLinkHost(),error,sizeof(error)));
 ok=gsc_session_load(s,"maps/trip.gsc",1,&id,error,sizeof(error));
 if(ok){
  if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
  ok=gsc_session_start(s,id,level.time,error,sizeof(error));
 }
 if(!bad){
  MUST(ok&&r->link.revision==2&&r->link.scale[1]==0&&r->link.previous[1]==1&&ps->cod1LinkAngles[1]==3);
  {
   int old=ps->cod1LinkMode,hp=ps->stats[STAT_HEALTH];
   ps->cod1LinkMode=C1LINK_DEAD_BOUND;ps->pm_type=PM_DEAD;
   g_entities->health=ps->stats[STAT_HEALTH]=-39;
   MUST(!G_Cod1PlayerPauseMovement(g_entities));
   g_reloading.integer=RELOAD_SAVEGAME;
   MUST(G_Cod1PlayerPauseMovement(g_entities));
   ++r->pending;MUST(!G_Cod1PlayerPauseMovement(g_entities));--r->pending;
   ps->cod1LinkMode=C1LINK_DEAD;MUST(!G_Cod1PlayerPauseMovement(g_entities));
   ps->cod1LinkMode=C1LINK_DEAD_BOUND;
   ps->stats[STAT_HEALTH]=1;MUST(!G_Cod1PlayerPauseMovement(g_entities));
   ps->stats[STAT_HEALTH]=-39;g_entities->health=100;MUST(!G_Cod1PlayerPauseMovement(g_entities));
   ps->cod1LinkMode=old;ps->pm_type=PM_NORMAL;ps->stats[STAT_HEALTH]=hp;g_reloading.integer=0;
  }
  freeze();
  MUST(!G_Cod1PlayerLinkScale(&r->born,NULL));
  MUST(!G_Cod1PlayerLinkScale(&man,r->link.previous));
  MUST(!G_Cod1PlayerLinkScale(&man,(float[]){0,NAN,0}));
  for(int i=0;i<6;i++){
   /* At +50 this consumes [0,50). The first wait resumes at +100. */
   level.time+=50;level.framenum++;
   MUST(gsc_session_r237_frame_begin(s,id,level.time,&generation,error,sizeof(error)));
   MUST(gsc_session_r237_run_current_bucket(s,id,generation,error,sizeof(error)));
   MUST(gsc_session_r237_advance_exclusive(s,id,generation,error,sizeof(error)));
   if(!i)g_entities[DUMMY].r.currentOrigin[0]=4;
   if(i==1){
    MUST(r->link.scale[0]==0.1f&&r->link.scale[1]==0.5f&&r->link.scale[2]==0.9f);
    MUST(cod1EntityLinks[0].named&&cod1LinkTags[0].index==14&&cod1LinkTags[0].vehicle);
    tagX=7;g_entities[CAR].r.currentOrigin[0]=10;g_entities[CAR].r.currentAngles[1]=90;
   }
   if(i==2){
    MUST(r->link.scale[1]==0.5f&&r->link.revision==5);
    g_entities[CAR].r.currentAngles[1]=210;
   }
   if(i==3){
    MUST(r->link.scale[1]==0);
    g_entities[CAR].r.currentAngles[1]=220;
   }
   if(i==4){
    MUST(!cod1EntityLinks[0].named&&r->link.scale[1]==1);
    g_entities[DUMMY].r.currentAngles[1]=30;
   }
   MUST(G_Cod1PlayerLinkEndFrame(g_entities));
   MUST(ps->cod1LinkMode==(i==5?0:1)&&fabsf(ps->origin[2]-24)<0.001f);
   if(i==0)MUST(ps->origin[0]==4&&ps->cod1LinkAngles[1]==3);
   if(i==1)MUST(fabsf(ps->origin[0]-10)<0.001f&&fabsf(ps->origin[1]-7)<0.001f&&fabsf(ps->cod1LinkAngles[1]-48)<0.001f);
   if(i==2||i==3)MUST(fabsf(ps->cod1LinkAngles[1]-63)<0.001f);
   if(i>=4)MUST(fabsf(ps->cod1LinkAngles[1]-83)<0.001f);
  }
  MUST(r->link.scale[1]==1&&!G_Cod1EntityLinkPlayerBound(&man)&&updates==5&&reads==9);
 }else if(bad>=10){
  MUST(ok&&G_Cod1EntityLinkPlayerBound(&man));
  if(bad==10)car.generation++;
  else g_clients->ps.persistant[PERS_SPAWN_COUNT]++;
  MUST(!G_Cod1PlayerLinkEndFrame(g_entities)&&!updates);
  if(bad==10)car.generation--;
  else MUST(!r->receipt.completion);
 }else{
  MUST(!ok&&error[0]&&!updates);
  if(bad==3||bad==4){
    MUST(!G_Cod1EntityLinkPlayerBound(&man)&&r->link.scale[1]==2&&r->link.revision==3);
    MUST(strstr(error,bad==3?"tag":"cycle"));
  }else if(bad==2){
    MUST(G_Cod1EntityLinkPlayerBound(&man)&&r->link.scale[1]==0&&r->link.revision==2);
    MUST(strstr(error,"GetVector2"));
  }else MUST(!G_Cod1EntityLinkPlayerBound(&man)&&r->link.revision==1);
  MUST(!G_Cod1EntityLinkPlayerBound(&dummy));
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
}
int main(void){
 for(int s=0;s<2;s++){
  for(int i=0;i<12;i++)trial(s,i);
  printf("PASS mode=%d player link, relative tag, scale, history, detach, refusal prefixes and stale lifetimes\n",s);
 }
 return 0;
}
"""


def source():
    def read(name):
        return (GAME / name).read_text(encoding="utf-8")

    links = read("gsc_host/g_cod1_entity_links.inc")
    life = read("g_cod1_player_lifetime.inc")
    header = read("g_cod1_player_lifetime.h")
    movement = (ROOT / "src/game/bg_cod1_link_move.h").read_text(encoding="utf-8")
    return "\n".join([
        PRE.replace("@MODEL@", span(read("g_cod1_entity_host.h"), "typedef struct {\n    cod1SpatialActorKey_t", "/* This state belongs")),
        span(header, "typedef struct {", "/* Internal owner contract"),
        span(header, "typedef struct {int index,start,duration;}", "int G_Cod1PlayerShockCommit("),
        span(life, "#include <stdint.h>", "void G_Cod1PlayerLifetimeMapReset("),
        span(life, "static int Cod1PlayerLifeSelection(", "static int Cod1PlayerLifeNormal("),
        span(life, "static C1PlayerLife*Cod1PlayerLifeCompleted(", "/* A second reservation"),
        span(life, "typedef struct {\n    GscEntityRef entity;", "/* Suppressing the user's input"),
        span(links, "typedef struct {GscEntityRef owner,parent;", "static void EntityVisitBorn("),
        span(links, "static int EntityLinkSame(", "void G_Cod1EntityLinkBrushBorn("),
        span(links, "static int EntityLinkCapable(", "/* Scripted action state"),
        span(links, "static void EntityLinkPose(", "/* A normal record"),
        span(links, "static int EntityLinkDetachChecked(", "/* GAME 450C0"),
        span(links, "void G_Cod1EntityLinkPlayerBorn(", "int G_Cod1EntityLinkRunEntity("),
        span(life, "int G_Cod1PlayerLinkReady(", "#endif"),
        "#define Cod1PlayerLifeBound(e,r,s) (assert(0),0)",
        span(header, "typedef struct {\n    GscEntityRef parent;", "int G_Cod1LinkCommand("),
        links[links.index("int G_Cod1PlayerLinkOccupied("):],
        span(life, "int G_Cod1PlayerPauseMovement(", '#include "g_cod1_player_trail.h"'),
        "#define Cod1PlayerTrailRecord(...) (abort(),0)",
        span(life, "int G_Cod1LinkCommand(", "/* GAME 158C0"),
        span(movement, "enum { C1LC_OK=", "typedef struct {"),
        TEST,
    ])


def main(fixture=source):
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "test.c").write_text(fixture(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", GAME, "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "test.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
