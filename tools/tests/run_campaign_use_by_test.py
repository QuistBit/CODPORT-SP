"""Use an entity from one module and consume the queued trigger from another."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_model_flags_test import CHECK as model_check
from run_campaign_player_link_test import TEST as player_test, span
from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

PRE = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include "gsc_fixture.h"
#include "gsc_session.h"
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
enum {CAR=65,DUMMY=66};
static struct {int time,framenum;} level;
static GscEntityRef man={51,0,9},car={51,CAR,12},dummy={51,DUMMY,15};
static int cert(uint64_t e){return e==51;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*q){
 return q&&cert(q->epoch)&&((q->slot==0&&q->generation==man.generation)||
    (q->slot==CAR&&q->generation==car.generation)||(q->slot==DUMMY&&q->generation==dummy.generation));
}
static int scenario,events,indexHost;
static char order[16];
static void*saved;
static int (*stale)(void*);
static uint64_t program;
static void received(char letter){
 assert(events+1<sizeof(order));order[events++]=letter;order[events]=0;
}
static int next(void*u,const GscEntityRef*q,int t,char*e,size_t n,int(*f)(void*),void*c){
 assert(u==&indexHost&&G_Cod1EntitySameAllocation(q)&&f(c)==1);
 assert(t==100&&level.time==800);
 received(q->slot==CAR?'B':q->slot==DUMMY?'M':'W');
 return 1;
}
static int use(void*u,const GscEntityUseRequest *q,char*err,size_t cap,int(*f)(void*),void*c){
 assert(u==&indexHost&&q->owner.slot==CAR&&q->activator.slot==0&&q->now_ms==100);
 assert(q->owner.generation==12&&q->activator.generation==9&&f(c));
 assert(q->program==program&&q->game_time==level.time);
 if(saved)assert(!stale(saved));
 saved=c;stale=f;
 assert(!strcmp(order,"M"));received('A');
 switch(scenario){
 case 1:return 0;
 case 2:((GscEntityUseRequest*)q)->owner.slot=DUMMY;break;
 case 3:((GscEntityUseRequest*)q)->activator.generation++;break;
 case 4:((GscEntityUseRequest*)q)->now_ms++;break;
 case 5:man.generation++;assert(!f(c));break;
 case 6:car.generation++;assert(!f(c));break;
 case 7:((GscEntityUseRequest*)q)->owner.slot=DUMMY;assert(!f(c));
        ((GscEntityUseRequest*)q)->owner.slot=CAR;break;
 case 8:return 2;
 case 13:((GscEntityUseRequest*)q)->game_time++;break;
 case 14:((GscEntityUseRequest*)q)->program++;break;
 }
 return 1;
}
"""
BODY = r"""
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/trip.gsc")){
  text="main(){p=getent(\"p\",\"targetname\");m=getent(\"m\",\"targetname\");d=getent(\"d\",\"targetname\");"
       "thread ride(m,p); thread stop(m); wait .05; maps\\vehicle::enter(m,p,d);m locklightvis();wait .05;}"
       "ride(m,p){m waittill(\"trigger\",actor);if(actor==p) actor locklightvis();}"
       "stop(m){m endon(\"trigger\");m waittill(\"trigger\");m locklightvis();}";
 }
 if(!strcmp(path,"maps/vehicle.gsc")){
  text="enter(m,p,d){m endon(\"trigger\");m UsEbY(p,mark(d));}mark(d){d locklightvis();return 5;}";
  if(scenario==10)text="enter(m,p,d){m useby(1);}";
  if(scenario==11)text="enter(m,p,d){m useby();}";
  if(scenario==12)text="enter(m,p,d){d locklightvis();m useby(p);}";
 }
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void trial(int stack,int bad){
 char error[1024]={0};uint64_t id,generation;int ok;
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,player};
 GscMapExecutionCertificate map={51,cert};
 GscHudElemHost h={NULL,hud,check,retire};
 GscEntityCollisionHost collision={0};
 GscSession *s;
 man.generation=9;car.generation=12;scenario=bad;events=0;order[0]=0;
 level.time=700;level.framenum=20;controls.setorigin=entity_write;
 collision.user=&indexHost;collision.notsolid=next;collision.lock_light_vis=next;
 if(bad!=9)collision.use_by=use;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d case=%d t=%d events=%s %s\n",#call,stack,bad,level.time,order,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
 MUST(gsc_session_select_startup_hud(s,&h,error,sizeof(error)));
 MUST(gsc_session_select_r200_entity_collision(s,&collision,error,sizeof(error)));
 MUST(gsc_session_select_connectpaths(s,collision.notsolid));
 ok=gsc_session_load(s,"maps/trip.gsc",1,&id,error,sizeof(error));
 if(ok){
  program=gsc_session_prepared_program_identity(s,id);MUST(program);
  if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
  ok=gsc_session_start(s,id,level.time,error,sizeof(error));
 }
 if(bad!=11)MUST(ok&&!events);
 for(int i=1;i<=4&&ok;i++){
  level.time+=50;level.framenum++;
  ok=gsc_session_r237_frame_begin(s,id,level.time,&generation,error,sizeof(error))&&
     gsc_session_r237_run_current_bucket(s,id,generation,error,sizeof(error))&&
     gsc_session_r237_advance_exclusive(s,id,generation,error,sizeof(error));
 }
 if(!bad||bad==12)MUST(ok&&!strcmp(order,"MABW"));
 else{
  MUST(!ok&&error[0]);
  if(bad<=8||bad>=13)MUST(!strcmp(order,"MA"));
  if(bad==9)MUST(!strcmp(order,"M"));
  if(bad==10||bad==11)MUST(!events);
 }
 if(saved)MUST(!stale(saved));
 MUST(gsc_session_destroy(s,error,sizeof(error)));
}
int main(void){
 for(int s=0;s<2;s++){
  for(int i=0;i<15;i++)trial(s,i);
  printf("PASS mode=%d useBy, trigger payload, wait, endon, extra argument and physical frame and 13 refusal prefixes\n",s);
 }
 return 0;
}
"""


def source():
    return "\n".join((PRE, span(player_test, "static int lookup(", "static int script("),
                      span(model_check, "static int hud(", "static int script("), BODY))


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
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "test.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
