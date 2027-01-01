"""Exercise native entity counts through the map host and real BSP trigger registry."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_trigger_motion_test as motion
from run_campaign_entity_knob_test import routine
from run_campaign_player_link_test import ROOT, GAME, span

HOST = GAME / "gsc_host/g_cod1_map_items.inc"
PRE = r"""
#define COD1_GSC_TEST_WIP 1
#include "g_cod1_actor.h"
static int actor,linked,alive;
int G_Cod1ActorPathRead(const GscEntityRef *q,cod1ActorPathView_t *v){
 if(!actor||!G_Cod1EntitySameAllocation(q))return 0;
 memset(v,0,sizeof(*v));v->lease.entity=*q;v->lease.serial=39;v->linked=linked;
 return 1;
}
int G_Cod1ActorLinkedAndAlive(const cod1ActorLease_t *l){
 return actor&&alive&&linked&&l->serial==39&&G_Cod1EntitySameAllocation(&l->entity);
}
static int current=1,gscOrdinaryBspSelected=1,item,spawner,bad,reads,writes;
static GscEntityRef *swapKey;
static GscStringCastValue *swapValue;
static unsigned char gscMapItems[sizeof(GscStringCastValue)];
static int GscMapItemCurrent(void *user){
 if(swapKey)swapKey->generation++;
 if(swapValue)swapValue->integer++;
 return current;
}
static int validateCount(void *user,const GscEntityRef *q){
 if(bad==2)((GscEntityRef *)q)->generation++;
 return bad!=1&&G_Cod1EntitySameAllocation(q);
}
static const GscEntityHost *G_Cod1EntityHost(void){
 static GscEntityHost host;
 host.validate=validateCount;return &host;
}
static int G_Cod1ItemLifecycleOwns(const GscEntityRef *q){return item;}
static int G_Cod1ItemLifecycleGetCount(const GscEntityRef *q,int32_t *v,char *error,size_t size){
 assert(item&&!spawner);reads++;*v=81;return 1;
}
static int G_Cod1ItemLifecycleSetCount(const GscEntityRef *q,int32_t v,char *error,size_t size){
 assert(item&&!spawner);writes++;return 1;
}
static uint64_t G_Cod1SpawnerIntakeIdentity(const GscEntityRef *q){return spawner;}
static int G_Cod1SpawnerCountRead(const GscEntityRef *q,GscStringCastValue *v,char *error,size_t size){
 assert(!item&&spawner);reads++;memset(v,0,sizeof(*v));v->type=5;v->integer=51;return 1;
}
static int G_Cod1SpawnerCountWrite(const GscEntityRef *q,const GscStringCastValue *v,char *error,size_t size){
 assert(!item&&spawner);writes++;return 1;
}
"""

TEST = r"""
static const GscEntityFieldHost *fields;
static int refused;
static void deny(const GscEntityRef *ref){
 GscStringCastValue value,before;
 gentity_t old;
 memcpy(&old,g_entities+BRUSH,sizeof(old));
 memset(&value,0x93,sizeof(value));value.type=5;value.integer=173;
 memcpy(&before,&value,sizeof(before));
 assert(fields->classify(NULL,ref,"count",NULL,0)==-1);
 assert(!fields->read(NULL,ref,"count",&value,NULL,0));
 assert(!fields->write(NULL,ref,"count",&value,NULL,0));
 assert(!memcmp(&value,&before,sizeof(value)));
 assert(!memcmp(&old,g_entities+BRUSH,sizeof(old)));
 refused++;
}
static void check(int32_t count){
 GscStringCastValue expected={0},got;
 expected.type=5;expected.integer=count;
 memset(&got,0x71,sizeof(got));
 assert(fields->classify(NULL,&brush,"count",NULL,0)==1);
 assert(fields->read(NULL,&brush,"count",&got,NULL,0));
 assert(!memcmp(&expected,&got,sizeof(got)));
}
int main(void){
 static const int32_t numbers[]={INT32_MIN,-65536,-1,0,1,2,65536,INT32_MAX};
 static const float reals[]={-2147483648.f,-13.875f,-1.25f,-.75f,-0.f,0.f,.75f,1.25f,99.875f,2147483520.f};
 static const float invalid[]={NAN,INFINITY,-INFINITY,2147483648.f,-2147483904.f};
 GscStringCastValue value={0},got;
 GscEntityRef q;
 gentity_t before,*e=g_entities+BRUSH;
 int i,f;
 fields=GscMapCountFieldHost();
 assert(!fields->classify(NULL,&brush,"other",NULL,0));
 for(f=0;f<32;f++){
  prepare(2,f);assert(G_Cod1PathTriggerRole(&brush)==2);
  check(0);e->count=3;check(3);
  for(i=0;i<8;i++){
   value.type=5;value.integer=numbers[i];
   memcpy(&before,e,sizeof(before));before.count=value.integer;
   assert(fields->write(NULL,&brush,"count",&value,NULL,0));check(value.integer);
   assert(!memcmp(&before,e,sizeof(before)));
  }
  for(i=0;i<10;i++){
   value.type=4;value.number=reals[i];
   memcpy(&before,e,sizeof(before));before.count=(int32_t)value.number;
   assert(fields->write(NULL,&brush,"count",&value,NULL,0));check(before.count);
   assert(!memcmp(&before,e,sizeof(before)));
  }
  for(i=0;i<6;i++){
   value.type=i==5?0:4;value.number=i==5?0:invalid[i];
   assert(!fields->write(NULL,&brush,"count",&value,NULL,0));check(before.count);
  }
  assert(!fields->read(NULL,&brush,"count",(GscStringCastValue*)e,NULL,0));
  assert(!fields->read(NULL,&brush,"count",(GscStringCastValue*)&level,NULL,0));
  assert(!fields->read(NULL,&brush,"count",(GscStringCastValue*)gscMapItems,NULL,0));
  assert(!fields->read(NULL,&brush,"count",&got,(char*)&got,sizeof(got)));
  assert(!memcmp(&before,e,sizeof(before)));
 }
 for(i=0;i<19;i++){
  prepare(2,0);q=brush;
  switch(i){
   case 0:item=1;break;
   case 1:spawner=1;break;
   case 2:item=spawner=1;break;
   case 3:current=0;break;
   case 4:gscOrdinaryBspSelected=0;break;
   case 5:level.spawning=1;break;
   case 6:level.restarted=1;break;
   case 7:q.epoch++;break;
   case 8:q.generation++;break;
   case 9:q.slot++;break;
   case 10:cod1PathEntities[BRUSH].entity.generation++;break;
   case 11:e->r.contents=0;break;
   case 12:e->s.modelindex++;break;
   case 13:e->r.linked=0;break;
   case 14:e->r.mins[0]++;break;
   case 15:e->inuse=0;break;
   case 16:bad=1;break;
   case 17:bad=2;break;
   case 18:cod1PathEntities[BRUSH].birth=2;break;
  }
  deny(&q);
  current=gscOrdinaryBspSelected=1;bad=item=spawner=level.spawning=level.restarted=0;
 }
 once=1;prepare(2,0);assert(G_Cod1PathTriggerRole(&brush)==2);deny(&brush);once=0;
 prepare(3,0);deny(&brush);prepare(14,0);deny(&brush);
 prepare(5,0);deny(&brush);prepare(16,0);deny(&brush);
 prepare(2,0);q=brush;brush.generation++;prepare(2,0);deny(&q);check(0);
 q=brush;swapKey=&q;assert(!fields->read(NULL,&q,"count",&got,NULL,0));swapKey=NULL;
 value.type=5;value.integer=85;swapValue=&value;
 assert(!fields->write(NULL,&brush,"count",&value,NULL,0));swapValue=NULL;check(0);
 assert(!reads&&!writes);
 e->classname="weapon";item=1;check(81);assert(fields->write(NULL,&brush,"count",&value,NULL,0));
 e->classname="actor";item=0;spawner=1;check(51);assert(fields->write(NULL,&brush,"count",&value,NULL,0));
 item=1;deny(&brush);assert(reads==2&&writes==2);
 item=spawner=0;actor=linked=alive=1;
 e->r.bmodel=0;e->r.linked=1;
 value.type=5;value.integer=0;e->count=14;
 memcpy(&before,e,sizeof(before));before.count=0;
 assert(fields->write(NULL,&brush,"count",&value,NULL,0));check(0);
 assert(!memcmp(e,&before,sizeof(before)));
 value.type=4;value.number=-13.875f;
 assert(fields->write(NULL,&brush,"count",&value,NULL,0));check(-13);
 value.number=INFINITY;assert(!fields->write(NULL,&brush,"count",&value,NULL,0));check(-13);
 value.type=1;assert(!fields->write(NULL,&brush,"count",&value,NULL,0));check(-13);
 for(i=0;i<15;i++){
  q=brush;before=*e;
  switch(i){
   case 0:item=1;break;
   case 1:spawner=1;break;
   case 2:actor=0;break;
   case 3:linked=0;break;
   case 4:alive=0;break;
   case 5:e->r.linked=0;break;
   case 6:e->r.bmodel=1;break;
   case 7:e->client=(gclient_t*)e;break;
   case 8:q.generation++;break;
   case 9:q.epoch++;break;
   case 10:level.restarted=1;break;
   case 11:level.spawning=1;break;
   case 12:bad=1;break;
   case 13:bad=2;break;
   case 14:gscOrdinaryBspSelected=0;break;
  }
  deny(&q);*e=before;
  current=gscOrdinaryBspSelected=actor=linked=alive=1;
  bad=item=spawner=level.spawning=level.restarted=0;
 }
 prepare(2,0);deny(&brush);assert(reads==2&&writes==2);
 printf("PASS trigger_multiple and live Actor counts, %d rejected owners and item/spawner routing\n",refused);
 return 0;
}
"""


def source():
    registry = motion.source()
    assert registry.endswith(motion.TEST)
    code = HOST.read_text(encoding="utf-8")
    return "\n".join([
        registry[:-len(motion.TEST)],
        PRE,
        routine(ROOT / "src/game/bg_cod1_ammo_registry.h", "static int CAR_Overlap("),
        span(code, "static int GscMapItemStorageProtected(", "static int GscMapItemOwner("),
        span(code, "static int GscMapItemFieldClassify(", '#include "../g_cod1_spawner.h"'),
        span(code, "enum { MAP_COUNT_NONE", "static int GscMapItemSelect("),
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
