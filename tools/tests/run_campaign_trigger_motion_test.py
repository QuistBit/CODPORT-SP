"""Check BSP trigger motion against the actual inline brush link bounds.

The server link double uses the port's own bounding-box statements. All
constructor receipts and trigger class validations run inside GAME.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_entity_knob_test import routine
from run_campaign_player_link_test import ROOT, GAME, span

PRE = r"""
#include <assert.h>
#include <limits.h>
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include "g_local.h"
#include "../qcommon/cod1_exact_bytes_r242.h"
#include <stddef.h>
#include "gsc_fixture.h"
_Static_assert(sizeof(void*)==4 && COD1_STATE_ABI==89 && COD1_STATE_PROTOCOL==61,
               "paired x86 campaign, unchanged wire");
_Static_assert(sizeof(entityState_t)==1128 && offsetof(entityState_t,cod1TurretTick)==304 &&
               sizeof(entityShared_t)==104 && offsetof(entityShared_t,linked)==0 &&
               offsetof(entityShared_t,linkcount)==4 && offsetof(entityShared_t,svFlags)==8 &&
               offsetof(entityShared_t,singleClient)==12 && offsetof(entityShared_t,bmodel)==16 &&
               offsetof(entityShared_t,mins)==20 && offsetof(entityShared_t,maxs)==32 &&
               offsetof(entityShared_t,contents)==44 && offsetof(entityShared_t,absmin)==48 &&
               offsetof(entityShared_t,absmax)==60 && offsetof(entityShared_t,currentOrigin)==72 &&
               offsetof(entityShared_t,currentAngles)==84 && offsetof(entityShared_t,ownerNum)==96 &&
               offsetof(entityShared_t,eventTime)==100, "shared layout");
_Static_assert(offsetof(sharedEntity_t,r)==1128 && sizeof(sharedEntity_t)==1232 &&
               offsetof(gentity_t,r)==1128 && offsetof(gentity_t,client)==1232 &&
               sizeof(gentity_t)==2000, "GAME and ENGINE prefix / GAME stride");
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
enum {BRUSH=MAX_CLIENTS+7};
static int g_cod1MapEntities=1,fault;
static GscEntityRef brush={51,BRUSH,22};
static int G_Cod1EntitySameAllocation(const GscEntityRef*q){return !memcmp(q,&brush,sizeof(brush));}
static int G_Cod1EntityCollectionReady(uint64_t e,int n){return e==51&&n==BRUSH+1&&!level.spawning;}
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*q){assert(e==g_entities+BRUSH);*q=brush;return 1;}
int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
void G_Cod1TriggerMultipleTouch(gentity_t*a,gentity_t*b,trace_t*c){abort();}
void G_Cod1TriggerUse(gentity_t*a,gentity_t*b,gentity_t*c){abort();}
void G_FreeEntity(gentity_t*a){abort();}
void hurt_touch(gentity_t*a,gentity_t*b,trace_t*c){abort();}
void hurt_use(gentity_t*a,gentity_t*b,gentity_t*c){abort();}
void hurt_think(gentity_t*a){abort();}
void G_SetOrigin(gentity_t*e,vec3_t x){memcpy(e->r.currentOrigin,x,12);}
static int EntityValidate(void*u,const GscEntityRef*q){return G_Cod1EntitySameAllocation(q);}
static int EntitySetOrigin(void*u,const GscEntityRef*q,const float*p,char*err,size_t n){return 0;}
#define G_Cod1PlayerLinkReady(...) (abort(),0)
static void EntityError(char*e,size_t cap,const char*m){if(cap)snprintf(e,cap,"%s",m);}
static void server(gentity_t*gEnt){
 float *origin,*angles;
 @BOUNDS@
 gEnt->r.linkcount++;
 gEnt->r.linked=qtrue;
 switch(fault){
 case 1:gEnt->s.modelindex++;break;
 case 2:gEnt->r.contents=0;break;
 case 3:gEnt->r.linkcount++;break;
 case 4:gEnt->r.absmin[1]-=1;break;
 case 5:gEnt->r.currentAngles[0]++;break;
 case 6:gEnt->r.currentOrigin[1]++;break;
 case 7:gEnt->r.mins[0]++;break;
 case 8:gEnt->spawnflags^=1;break;
 case 9:gEnt->r.svFlags=0;break;
 case 10:brush.generation++;break;
 case 11:gEnt->r.linked=0;break;
 case 12:gEnt->r.bmodel=0;break;
 }
}
void trap_LinkEntity(gentity_t*e){assert(e==g_entities+BRUSH);server(e);}
"""

BIRTH = r"""
static int once;
static void prepare(int kind,int flags){
 gentity_t*e=g_entities+BRUSH;
 memset(e,0,sizeof(*e));memset(cod1PathEntities+BRUSH,0,sizeof(*cod1PathEntities));
 fault=0;level.spawning=1;level.num_entities=BRUSH+1;
 e->s.number=BRUSH;e->inuse=1;e->classname="noclass";
 Cod1PathEntityMapBirth(e);
 e->classname=kind==2?(once?"trigger_once":"trigger_multiple"):kind==3?"trigger_use":kind==4?"trigger_lookat":kind==16?"trigger_hurt":"trigger_damage";
 if(kind==14){e->classname="trigger_friendlychain";e->target="next";}
 e->model="*29";e->spawnflags=flags;e->wait=once?-1.0f:.5f;
 Cod1PathEntityDispatch(e);
 e->r.bmodel=1;e->s.modelindex=29;e->s.eType=ET_INVISIBLE;e->r.svFlags=SVF_NOCLIENT;
 e->r.contents=(kind==2||kind==14)?G_Cod1TriggerMultipleContents(flags):CONTENTS_TRIGGER;
 for(int i=0;i<3;i++){e->r.mins[i]=-i-1;e->r.maxs[i]=2*i+6;}
 if((kind==2||kind==14)&&!(flags&8))e->touch=G_Cod1TriggerMultipleTouch;
 if(kind==3)e->use=G_Cod1TriggerUse;
 if(kind==16){
    e->damage=10;e->noise_index=5;e->r.contents=0x405c0008u;e->use=hurt_use;
    if(!(flags&1))e->touch=hurt_touch;
 }
 if(kind==5){
    e->takedamage=flags==3;
    cod1DamageTriggerOwned[BRUSH]=1;cod1DamageTriggerRefs[BRUSH]=brush;
    nativeDamageTriggers[BRUSH].threadModel=29;nativeDamageTriggers[BRUSH].actor=1;
 }
 server(e);
 if(kind==2||kind==14)G_Cod1PathTriggerMultipleBorn(e,&brush);
 else if(kind==16)assert(G_Cod1PathTriggerHurtBorn(e,&brush));
 else G_Cod1PathTriggerProjectedBorn(e,&brush,kind);
 level.spawning=0;
}
"""

TEST = r"""
/* Trigger translation may only alter linkcount and the three vectors.
 * Contents projection grants a different, disjoint exception. Check each
 * byte on both sides of the collision block. */
static void projectionBytes(void){
 gentity_t*e=g_entities+BRUSH;
 C1PathEntityRecord*r=cod1PathEntities+BRUSH;
 for(int k=3;k<=5;k++){
  unsigned out;
  prepare(k,0);
  assert(Cod1PathProjectionRecord(&brush));
  for(int side=0;side<2;side++){
   unsigned char*p=(unsigned char*)(side?&r->shape:&e->r);
   for(size_t i=0;i<sizeof(e->r);i++){
#define IN(field) (i>=offsetof(entityShared_t,field)&&i<offsetof(entityShared_t,field)+sizeof(e->r.field))
    int projection=IN(contents);
    int translated=k!=5&&(IN(linkcount)||IN(absmin)||IN(absmax)||IN(currentOrigin));
#undef IN
    p[i]^=1;
    assert(!!Cod1PathProjectionRecord(&brush)==projection);
    out=13;
    assert(Cod1NavigationTriggerMask(&brush,0x820011,&out)==translated);
    assert(out==(translated?r->nativeContents:13));
    p[i]^=1;
   }
  }
  if(k!=5){
   ++e->r.linkcount;e->r.currentOrigin[2]=-10000;
   assert(Cod1NavigationTriggerMask(&brush,0x820011,&out)&&out==r->nativeContents);
   assert(!Cod1NavigationTriggerMask(&brush,r->nativeContents,&out));
   e->r.currentOrigin[0]=1000001;assert(!Cod1NavigationTriggerMask(&brush,0x820011,&out));
   e->r.currentOrigin[0]=0;e->r.absmin[1]=NAN;assert(!Cod1NavigationTriggerMask(&brush,0x820011,&out));
   e->r.absmin[1]=0;e->r.absmax[2]=INFINITY;assert(!Cod1NavigationTriggerMask(&brush,0x820011,&out));
  }
 }
}
int main(void){
 int n=0,stale=0;
 projectionBytes();
 for(int k=2;k<=16;k++){
  if(k!=2&&k!=3&&k!=5&&k!=16)continue;
  for(int flags=0;flags<(k==5?512:k==2?32:k==16?64:1);flags++){
   gentity_t*e=g_entities+BRUSH;entityShared_t before;float o[3]={12,7,90},a[3]={10,90,35};
   prepare(k,flags);assert(G_Cod1PathTriggerRole(&brush)==k);
   assert(EntityControlSetOrigin(NULL,&brush,o,NULL,0));
   assert(G_Cod1PathTriggerRole(&brush)==k&&!memcmp(o,e->r.currentOrigin,12));
   if(k==3||k==5)assert(Cod1PathProjectionRecord(&brush));
   before=e->r;
   memcpy(e->r.currentAngles,a,12);
   trap_LinkEntity(e);
   assert(G_Cod1PathTriggerRelink(&brush,k,&before,o,a));
   assert(G_Cod1PathTriggerRole(&brush)==k);
   if(k==3||k==5){
    assert(Cod1PathProjectionRecord(&brush));
    assert(!G_Cod1PathTriggerRelink(&brush,k,&before,o,a));
   }
   n++;
  }
  for(int i=1;i<=12;i++){
   float target[3]={100,101,103};
   GscEntityRef input;
   prepare(k,k==5?56:0);input=brush;fault=i;
   assert(!EntityControlSetOrigin(NULL,&input,target,NULL,0));stale++;
  }
 }
 once=1;
 for(int f=0;f<32;f++){
  gentity_t*e=g_entities+BRUSH;float target[3]={100,101,103};
  prepare(2,f);assert(G_Cod1PathTriggerRole(&brush)==2);
  assert(EntityControlSetOrigin(NULL,&brush,target,NULL,0));
  e->classname="trigger_multiple";assert(!G_Cod1PathTriggerMultipleCurrent(&brush));
  e->classname="trigger_once";e->wait=0;assert(!G_Cod1PathTriggerMultipleCurrent(&brush));
  e->wait=-1;e->touch=NULL;e->think=G_FreeEntity;e->nextthink=10100;
  assert(G_Cod1PathTriggerMultipleCurrent(&brush));
  cod1PathEntities[BRUSH].entity.generation++;assert(!G_Cod1PathTriggerMultipleCurrent(&brush));n++;
 }
 once=0;
 for(int f=0;f<32;f++){
  gentity_t*e=g_entities+BRUSH;float hidden[3]={12,7,-5000},previous[3]={0,0,0};
  entityShared_t original;
  prepare(14,f);original=e->r;
  assert(G_Cod1PathTriggerRole(&brush)==14);
  assert(EntityControlSetOrigin(NULL,&brush,hidden,NULL,0));
  assert(e->r.absmin[2]==original.absmin[2]-5000&&e->r.absmax[2]==original.absmax[2]-5000);
  assert(G_Cod1PathTriggerMultipleCurrent(&brush)&&e->r.contents==original.contents);
  assert(EntityControlSetOrigin(NULL,&brush,previous,NULL,0));original.linkcount+=2;
  assert(!memcmp(&e->r,&original,sizeof(original))&&G_Cod1PathTriggerRole(&brush)==14);
  e->target=NULL;assert(!EntityControlSetOrigin(NULL,&brush,hidden,NULL,0));
  e->target="next";e->classname="trigger_multiple";assert(!G_Cod1PathTriggerRole(&brush));
  e->classname="trigger_friendlychain";cod1PathEntities[BRUSH].entity.generation++;
  assert(!EntityControlSetOrigin(NULL,&brush,hidden,NULL,0));n++;
 }
 for(int i=1;i<=12;i++){
  float target[3]={2,1,-5000};GscEntityRef input;
  prepare(14,0);input=brush;fault=i;
  assert(!EntityControlSetOrigin(NULL,&input,target,NULL,0));stale++;
 }
 prepare(5,512);assert(!G_Cod1PathTriggerRole(&brush));
 prepare(5,-1);assert(!G_Cod1PathTriggerRole(&brush));
 prepare(5,56);cod1DamageTriggerOwned[BRUSH]=0;assert(!G_Cod1PathTriggerRole(&brush));
 prepare(3,0);cod1PathEntities[BRUSH].entity.generation++;assert(!G_Cod1PathTriggerRole(&brush));
 printf("PASS %d BSP trigger motions with native bounds, %d changed server results rejected\n",n,stale);
 return 0;
}
"""


def source():
    def read(name):
        return (GAME / name).read_text(encoding="utf-8")

    path = read("g_cod1_path_entity_registry.inc")
    damage = read("g_cod1_trigger_damage.inc")
    trigger = GAME / "g_trigger.c"
    controls = GAME / "gsc_host/g_cod1_entity_host.c"
    math = ROOT / "src/game/q_math.c"
    world = read("../server/sv_world.c")
    bounds = span(world, "origin = gEnt->r.currentOrigin;", "// link to PVS leafs")
    return "\n".join([
        PRE.replace("@BOUNDS@", bounds),
        routine(math, "vec_t VectorLength( const vec3_t v )"),
        routine(math, "float RadiusFromBounds("),
        routine(trigger, "uint32_t G_Cod1TriggerMultipleContents("),
        "#define COD1_GSC_TEST_WIP 1",
        routine(trigger, "int G_Cod1TriggerUseEligible("),
        "#undef COD1_GSC_TEST_WIP",
        span(damage, "static unsigned char cod1DamageTriggerOwned", "/* GAME 38380"),
        routine(GAME / "g_cod1_trigger_damage.inc", "int G_Cod1DamageTriggerThreadCurrent("),
        span(path, "typedef struct {", "static int Cod1PathProjectionActive("),
        span(path, "static void Cod1PathEntityMapBirth(", "static void Cod1PathEntityOriginBorn("),
        routine(GAME / "g_cod1_path_entity_registry.inc", "void G_Cod1PathTriggerProjectedBorn("),
        routine(GAME / "g_cod1_path_entity_registry.inc", "static C1PathEntityRecord*Cod1PathProjectionRecord("),
        span(path, "/* 43d00 retains", "/* The R204 fence passes"),
        routine(controls, "static int EntityGetPose("),
        routine(controls, "static int EntityGetOrigin("),
        routine(controls, "static int EntityControlInlineModel("),
        routine(controls, "static int EntityTriggerOriginEligible("),
        routine(controls, "static int EntityControlSetOrigin("),
        BIRTH,
        routine(GAME / "g_cod1_navigation_world.inc", "static int Cod1NavigationTriggerMask("),
        TEST,
    ])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/I", GAME, "/I", GAME / "cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/game/cod1_gsc", "/I", ROOT / "src/qcommon",
                        "test.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
