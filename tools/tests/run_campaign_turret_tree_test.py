"""Ordinary linked VM/Session calls into the placed gun GAME tree and clock.

The test supplies placement, mount, catalog metadata and lifetimes. It uses
the production dispatch, tree validation, initialization, clock and edit.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_entity_knob_test import GAME, ROOT, extract, routine
from run_campaign_vehicle_event_test import stage

ENV = r"""
#include "gsc_session.c"
#include <assert.h>
#include <stdio.h>
#include "game/cod1_entity_knob.h"
#include "qcommon/cod1_actor_turret_tree14.h"
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
extern int R243ProgramSelectFlaggedAll(GscProgram*);
extern int R243RuntimeSelectFlaggedAll(GscRuntime*);
static GscSession bridge,*gscTestSession=&bridge;
static uint64_t gscTestMapEpoch=51,gscTestId=23,cod1EntityEpoch=51;
static GscRuntime *rt;
static GscEntityRef ref={51,17,6},owner={51,4,11};
static int gscTestStopRequested,live,bad,steps,mutation,liveCalls,dying;
static int cert(uint64_t e){return e==51&&live;}
static GscMapExecutionCertificate map={51,cert};
static struct {int time,framenum;} level;
enum {ET_GENERAL,C1T_CAPACITY};
typedef struct {int used,modelIndex;GscEntityRef owner,actor;struct {int index;} placed;} C1TRecord;
static uint64_t cod1TurretProneEpoch;
static int TurretRecordModule(const C1TRecord*r,char *s,size_t n){
 const char*name=r->placed.index==2?"animscripts/mg42/prone":"animscripts/mg42/stand";
 if((unsigned)r->placed.index>2||bad==25||strlen(name)>=n)return 0;
 strcpy(s,name);return 1;
}
typedef struct {int actorIndex;GscEntityRef entity;uint64_t serial;} cod1ActorLease_t;
typedef int cod1ActorTurretMount_t;
typedef struct {int classname,client,physicsObject,neverFree;struct {int modelindex,eType;} s;
 struct {int bmodel;} r;} gentity_t;
static gentity_t g_entities[64];
static C1TRecord cod1Turrets[1];
static struct {int turretMount;} cod1Actors[1];
static uint64_t cod1TurretAnimationReceipt=9,cod1TurretAnimationSerial;
static GscTurretAnimationHost cod1TurretAnimationFacade;
static struct {uint64_t epoch,serial;int busy,cancelled;} cod1TurretAnimationOperation;
static c1ar14Root_t roots[3],*cod1TurretRoots[2][21],*cod1TurretGunRoots[2],*cod1TurretRecoverRoot;
static int ActorRefEqual(const GscEntityRef*x,const GscEntityRef*y){return !memcmp(x,y,sizeof(*x));}
static int G_Cod1EntitySameAllocation(const GscEntityRef*x){
 return live&&(ActorRefEqual(x,&ref)||ActorRefEqual(x,&owner));
}
static int TurretMountOwnerCurrent(C1TRecord*r,int now,GscEntityRef*out){
 if(!r||!live||now!=level.time||!cod1Actors->turretMount||!ActorRefEqual(&r->actor,&owner))return 0;
 *out=r->actor;return 1;
}
static int TurretMountOccupantLease(const GscEntityRef*a,cod1ActorLease_t*l){
 if(!ActorRefEqual(a,&owner)||!live||dying==2)return 0;
 l->entity=*a;l->actorIndex=0;l->serial=dying==3?20:19;return 1;
}
static int TurretMountLease(const GscEntityRef*a,cod1ActorLease_t*l){
 return !dying&&TurretMountOccupantLease(a,l);
}
static int TurretMapGunSelected(void){return live;}
static int ActorLeaseValid(cod1ActorLease_t*l){return l->actorIndex==0&&ActorRefEqual(&l->entity,&owner);}
static int TurretAnimationMapCurrent(uint64_t receipt){return receipt==9&&live;}
static int ActorOwnerAllowed(const GscEntityRef*q,int a){return G_Cod1EntitySameAllocation(q);}
static int TurretBodyClass(const C1TRecord*r,int c){return !c;}
static int TrainingRigKind(const GscEntityRef*q){return -1;}
#define TrainingRigAssociate(...) (abort(),0)
#define TurretAnimationBuffers(...) 1
#define GscEntityTreeApply(...) (abort(),0)
#define GscEntityGoalInvoke(...) (abort(),0)
static void GscTestError(char*e,size_t n,const char*m){snprintf(e,n,"%s",m);}
"""
MOUNT = r"""
static int ActorDismountRestore(C1TARecord *r,int now){return now==level.time;}
static int ActorGenericTurretCommit(const GscTurretAnimationRequest*q,const C1TARecord*r){
 assert(q->now_ms==level.time&&q->now_ms==bridge.view.logical_ms+750&&r->runtime&&r->catalog);
 if(bad==5)return 0;
 steps++;return 1;
}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 *f=1;*e=ref;return 1;
}
static int writepos(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){abort();return 0;}
static int valid(void*u,const GscEntityRef*e){
 if(!G_Cod1EntitySameAllocation(e))return 0;
 if(cod1TurretAnimationOperation.busy&&cod1TurretAnimationOperation.serial==2&&++liveCalls==2){
  if(bad==6)cod1Actors->turretMount=0;
  if(bad==7)gscTestStopRequested=1;
  if(bad==8)level.framenum++;
  if(bad==9)bridge.view.last_host_ms++;
  if(bad==10)cod1Turrets->owner.generation++;
  if(bad==11)g_entities[owner.slot].physicsObject++;
  if(bad==12)gscTestId++;
  if(bad>=6&&bad<=12)mutation=1;
 }
 return 1;
}
static int running(void*u){return 1;}
static int onfog(void*u,const GscFogEvent*g){return 0;}
static int unused_check(void*u,const GscEntityRef*q,uint64_t i,int t,char*e,size_t n,int(*f)(void*),void*c){
 abort();return 0;
}
static int unused_command(void*u,const GscActorAnimationRequest*q,char*e,size_t n,int(*f)(void*),void*c){
 abort();return 0;
}
static int query(void*u,const GscNodeQueryRequest*q,GscNodeRef*o,size_t n,size_t*t,char*e,size_t z,int(*f)(void*),void*c){abort();return 0;}
static int node(void*u,const GscNodeRef*q,int t,int*b,char*e,size_t z,int(*f)(void*),void*c){abort();return 0;}
static int readnode(void*u,const GscNodeRef*q,const char*k,int t,GscNodeFieldValue*v,char*e,size_t z,int(*f)(void*),void*c){abort();return 0;}
"""

CHECK = r"""
static int invoke(void*u,const GscEntityTreeRequest*q,char*err,size_t n,GscEntityTreeCurrent f,void*c){
 int ok;
 assert(q->now_ms==level.time-750);
 ok=GscMapTreeInvoke(u,q,err,n,f,c);
 if(ok){
  assert(!gsc_session_entity_tree_physical(&bridge,q,f,c,level.time,1));
  assert(!gsc_session_entity_tree_node(&bridge,q,f,c,level.time,1).present);
 }
 return ok;
}
static void run(int stack,int fault){
 char error[1024]={0},script[1536];
 GscEntityHost entities={NULL,lookup,writepos,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscEntityTreeHost host={&bridge,session_entity_tree_invoke};
 GscActorAnimationHost h={NULL,unused_check,unused_command};
 GscNodeQueryHost nodes={NULL,query,node,readnode};
 GscMapAnimationNames names={0};
 GscMapAnimationNamespaceSelection resources={0};
 GscProgram*g=gsc_program_create_with_dynamic_randomfloat();
 GscAnimationCatalog*def,*rig;
 const char*atr="discarded\nidle\naim\nfire\nrecover\n";
 C1TARecord *row=cod1TurretAnimations,old;
 int ok;
 #define MUST(x) do{if(!(x)){fprintf(stderr,"%d stack=%d bad=%d steps=%d %s %s\n",__LINE__,stack,bad,steps,error,rt?gsc_runtime_error(rt):"");abort();}}while(0)
 live=1;dying=0;bad=fault>=65?0:fault;gscTestId=23;
 steps=gscTestStopRequested=liveCalls=mutation=0;
 memset(&bridge,0,sizeof(bridge));memset(g_entities,0,sizeof(g_entities));
 memset(row,0,sizeof(*row));cod1TurretAnimationSerial=0;
 level.time=750;level.framenum=7;
 *cod1Turrets=(C1TRecord){1,0,ref,owner};cod1Actors->turretMount=bad!=1;
 cod1Turrets->placed.index=bad>=22&&bad<=37?2:0;
 cod1TurretProneEpoch=bad==23?cod1EntityEpoch+1:cod1EntityEpoch;
 strcpy(names.names[0],"generic_human");strcpy(names.names[1],bad==2?"other":"mg42");names.count=2;
 def=gsc_animation_catalog_parse("generic_human",atr,strlen(atr),error,sizeof(error));
 rig=gsc_animation_catalog_parse(names.names[1],atr,strlen(atr),error,sizeof(error));
 resources.map_certificate=map;resources.catalogs[0]=def;resources.catalogs[1]=rig;
 for(int i=0;i<2;i++){
  roots[i].magic=C1AR14_MAGIC;roots[i].flags=2+i;roots[i].fps=20;roots[i].intervals=10;
  cod1TurretGunRoots[i]=roots+i;
  for(int j=0;j<21;j++)cod1TurretRoots[i][j]=roots+i;
  MUST(gsc_animation_catalog_entry(rig,i+2,&cod1TurretAnimationDeclarations[1][i]));
  cod1TurretAnimationDeclarations[2][i]=cod1TurretAnimationDeclarations[1][i];
  if(bad==24)cod1TurretAnimationDeclarations[2][i].ordinal++;
  if(bad==26&&i==1)cod1TurretAnimationDeclarations[2][i].ordinal=0;
 }
 cod1TurretRecoverRoot=roots+2;roots[2]=roots[0];
 MUST(gsc_animation_catalog_entry(rig,4,&cod1TurretAnimationDeclarations[2][2]));
 MUST(g&&def&&rig&&gsc_program_select_anim_data(g)&&
      gsc_program_select_map_animation_namespace(g,&names)&&
      gsc_program_select_entity_tree(g)&&gsc_program_select_map_actor_animations(g)&&
      gsc_program_select_node_queries(g)&&gsc_program_select_waittillmatch(g)&&
      R243ProgramSelectFlaggedAll(g)&&gsc_program_select_r233_flagged_all_restart(g));
 MUST(gsc_module_compile(g,"caller","main(){e=getent(\"one\",\"targetname\");"
    "e shared\\gun::apply();}",error,sizeof(error)));
 snprintf(script,sizeof(script),"#using_animtree(\"%s\"); apply(){%s"
    "self %s(%%aim); wait .05; self useanimtree(#animtree); wait .05;"
    "self setanimknobrestart(%%%s%s); wait .05; self stopuseanimtree(); self stopuseanimtree();}",
    names.names[1],bad==3?"":"self useanimtree(#animtree);",bad==4?"setanim":"setanimknobrestart",
    bad>=38?(bad==39||bad>=53?"fire":"aim"):bad==28?"aim":bad>=29?"recover":"fire",
    bad<38?",.75,0,1.5":bad==40||bad==53?",.75":bad==41||bad==54?",1,0":bad==42||bad==55?",1,.2,1.5":"");
 MUST(gsc_module_compile(g,"shared/gun",script,error,sizeof(error))&&
      gsc_program_link_with_dynamic_randomfloat(g,"caller",error,sizeof(error)));
 rt=gsc_runtime_new_with_dynamic_randomfloat(g,onfog,NULL,&entities,&access,&controls,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 MUST(rt&&gsc_runtime_select_anim_data(rt,&map)&&
      gsc_runtime_select_map_animation_namespace(rt,&resources)&&gsc_runtime_select_entity_tree(rt,&host)&&
      gsc_runtime_select_node_queries(rt,&nodes)&&gsc_runtime_select_waittillmatch(rt)&&
      gsc_runtime_select_map_actor_animations(rt,&h)&&R243RuntimeSelectFlaggedAll(rt)&&
      gsc_runtime_select_r233_flagged_all_restart(rt));
 if(stack)MUST(gsc_runtime_select_stack_vm(rt,error,sizeof(error)));
 bridge.runtime=rt;bridge.program=g;bridge.busy=bridge.root_map_enabled=bridge.animation_namespace_enabled=1;
 bridge.view.state=GSC_SESSION_RUNNING;bridge.view.session_id=23;
 bridge.view.origin_host_ms=bridge.view.last_host_ms=750;
 bridge.root_map=bridge.animation_namespace_map=map;
 bridge.map_animation_names=names;bridge.animation_namespace_catalogs[0]=def;bridge.animation_namespace_catalogs[1]=rig;
 bridge.entity_tree=(GscEntityTreeHost){&bridge,invoke};
 ok=gsc_start_with_map(rt,&map,running,NULL);
 if(bad>=23&&bad<=26){
  MUST(!ok&&steps==1&&row->gunActive&&!row->gunNode[0].goalWeight&&!row->gunNode[1].goalWeight);
 }else if(bad&&bad<=12){
  MUST(!ok&&steps==(bad==4)&&row->gunActive==(bad==4)&&!row->gunNode[0].goalWeight&&mutation==(bad>=6));
 }else{
  MUST(ok&&steps==2&&row->used&&row->gunActive&&row->gunTick==750&&row->treeSerial&&
       row->gunNode[0].goalWeight==1&&row->gunNode[0].rate==1&&!row->gunNode[1].goalWeight);
  if(bad>=18&&bad<=21){
   uint64_t id=row->treeSerial,identity=row->actorClockIdentity;
   TurretAnimationRetire(&owner);
   MUST(row->treeSerial==id&&!row->used&&row->gunActive&&!row->actor.epoch&&
        !row->lease.serial&&!row->actorClockIdentity&&!row->actorClockRevision&&identity);
   ++owner.generation;cod1Turrets->actor=owner;
   if(bad==19)row->catalog++;
   if(bad==20)row->runtime++;
   if(bad==21)row->gun.generation++;
  }
  old=*row;
  for(int i=1;i<=3;i++){
   level.time+=50;level.framenum++;
   bridge.view.logical_ms+=50;bridge.view.last_host_ms=level.time;
   if(i==2){
    if(fault>=65){
     /* The hit is visible, but EXIT has not released the physical
      * occupant or tree. The gun thread may still switch its clip. */
     dying=fault-64;
     if(dying==4)row->treeSerial=0;
     if(dying==5)row->runtime++;
     if(dying==6)row->lease.actorIndex++;
     if(dying==7)row->gunActive=0;
     if(dying==8)row->actor.generation++;
     if(dying==9)row->catalog++;
     if(dying==10)cod1Actors->turretMount=0;
    }
    if(bad==13)row->catalog++;
    if(bad==14)row->runtime++;
    if(bad==15)cod1TurretAnimationDeclarations[1][1].ordinal++;
    if(bad==16)cod1TurretAnimationDeclarations[1][1].flags++;
    if(bad==17)g_entities[ref.slot].s.modelindex++;
    if(bad>=27){
     TurretAnimationRetire(&owner);
     memset(&cod1Turrets->actor,0,sizeof(owner));
     cod1Actors->turretMount=0;
     MUST(TurretGunOnly(row,cod1Turrets,level.time)&&row->gunActive);
     if(bad==29)row->catalog++;
     if(bad==30)row->runtime++;
     if(bad==31)row->gun.generation++;
     if(bad==32)row->treeSerial=0;
     if(bad==33)cod1Turrets->placed.index=0;
     if(bad==34)cod1TurretProneEpoch++;
     if(bad==35)cod1TurretAnimationDeclarations[2][2].flags++;
     if(bad==36)cod1TurretRecoverRoot=NULL;
     if(bad==37)memset(row,0,sizeof(*row));
      /* A standing gun must switch from the full opposite goal.
       * Keep its retained clock unchanged on every refusal. */
      if(bad>=39&&bad<=52)MUST(TurretAnimationGunRestart(row->gunNode,1,1,.2f,1));
      if(bad==43)row->catalog++;
      if(bad==44)row->runtime++;
      if(bad==45)row->gun.generation++;
      if(bad==46)row->treeSerial=0;
      if(bad==47)cod1Turrets->placed.index=3;
      if(bad==48)cod1TurretAnimationDeclarations[1][0].flags++;
      if(bad==49)row->gunNode[0].goalWeight=1;
      if(bad==50)row->gunNode[2].goalWeight=1;
      if(bad==51)row->gunNode[1].goalWeight=.5f;
      if(bad==52||bad==56)cod1Turrets->placed.index=2;
      if(bad==57)cod1TurretAnimationDeclarations[1][1].flags++;
      if(bad==58)row->gunNode[1].goalWeight=1;
      if(bad==59)row->gunNode[2].goalWeight=1;
      if(bad==60)row->gunNode[0].goalWeight=.5f;
      if(bad==61)row->gunNode[0].goalWeight=0;
      if(bad==62)cod1Turrets->actor.slot=1;
      if(bad==63)cod1Turrets->actor.generation=1;
      if(bad==64)row->gun.generation++;
    }
    old=*row;
   }
   ok=gsc_advance(rt,i*50);
   if(i==2&&dying){
    if(dying!=1){MUST(!ok&&steps==2&&!memcmp(&old,row,sizeof(old)));break;}
    MUST(ok&&steps==3&&row->used&&row->gunActive&&row->treeSerial==old.treeSerial&&
         row->lease.serial==old.lease.serial&&row->gunTick==850&&
         row->gunNode[1].goalWeight==.75f&&row->gunNode[1].rate==1.5f);
    TurretAnimationRetire(&owner);
    memset(&cod1Turrets->actor,0,sizeof(owner));cod1Actors->turretMount=0;
    MUST(TurretGunOnly(row,cod1Turrets,level.time)&&row->gunActive);
    continue;
   }
   if(i==3&&dying){MUST(ok&&!row->used&&!row->gunActive&&!row->treeSerial&&!gsc_active_threads(rt));break;}
   if((bad>=19&&bad<=21&&i==1)||(((bad>0&&bad<=17)||bad>=27)&&i==2)){
    MUST(!ok&&steps==2&&!memcmp(&old,row,sizeof(old)));break;
   }
   MUST(ok);
   if(i==1&&bad==18){
    MUST(steps==2&&row->used&&ActorRefEqual(&row->actor,&owner)&&row->actorClockIdentity&&
         row->actorTree[0].sampleTick==800&&old.gunTick==row->gunTick&&old.treeSerial==row->treeSerial&&
         !memcmp(old.gunNode,row->gunNode,sizeof(old.gunNode)));
   }else if(i==1)MUST(steps==2&&!memcmp(&old,row,sizeof(old)));
   if(i==2)MUST(steps==3&&row->treeSerial==old.treeSerial&&row->gunTick==850&&
     row->gunNode[0].phase>0&&row->gunNode[0].goalWeight==0&&
     row->gunNode[1].goalWeight==.75f&&row->gunNode[1].rate==1.5f);
   if(i==3)MUST(steps==4&&!row->treeSerial&&!row->gunActive&&!row->gunNode[1].goalWeight&&
      row->gunTick==900&&!gsc_active_threads(rt));
  }
 }
 MUST(!bridge.entity_tree_call&&!cod1TurretAnimationOperation.busy);
 gsc_runtime_free(rt);rt=NULL;gsc_program_free(g);
 gsc_animation_catalog_free(rig);gsc_animation_catalog_free(def);
}
int main(void){
 for(int s=0;s<2;s++){
  for(int b=0;b<=74;b++)run(s,b);
  printf("PASS mode=%d linked gun attach/aim/rebind/fire/detach, standing and prone, new mount transfer, pending death and 71 refusals\n",s);
 }
 return 0;
}
"""


def source():
    gun = GAME / "gsc_host/g_cod1_turret_host.inc"
    clock = GAME / "gsc_host/g_cod1_turret_animation_host.inc"
    common = GAME / "gsc_host/g_cod1_map_animation_namespace.inc"
    return "".join([
        ENV,
        routine(gun, "static C1TRecord *TurretFind("),
        extract(gun, "int G_Cod1TurretPlacedOwner(", "typedef struct {"),
        extract(clock, "typedef struct {", "static uint16_t cod1TurretActorOrdinals"),
        MOUNT,
        extract(clock, "static int TurretAnimationRow(", "/* A script_model has an independent tree"),
        extract(clock, "static int TurretAnimationValidate(", "static int TurretAnimationActorRead("),
        extract(common, "/* A placed gun has", "static int GscMapSelectTreeNamespace("),
    ])


def check(program, asan):
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        (path / "gun.c").write_text(program, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "gun.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_fixture.c", "/link", "/opt:ref", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "gun.exe"], cwd=path, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    check(source() + CHECK, parser.parse_args().asan)
