"""Closed-frame actor movement events in the campaign host, MSVC x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define GSC_EVENT_ENTITY 1
#define G_Printf(...) ((void)0)
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {int kind;GscEntityRef entity;} GscEventValue;
typedef struct {struct {uint64_t serial;GscEntityRef entity;} lease;} C1MCPrepared;
typedef struct {int now;struct {struct {uint64_t id;}bank;}binding;} C1MCRequest;
static struct {int integer;}g_debugMove;
static C1MCRequest q;
static C1MCPrepared row;
static GscEntityRef trigger;
static int session,*gscTestSession=&session;
static int count,ok,checks,queries,contact,fail,after,alter,delivery,world_fail;
static int same(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int G_Cod1GscMapPoseCurrent(const C1MCRequest*request,const C1MCPrepared*actor){
 ++checks;
 return ok&&request==&q&&actor==&row&&q.now==12650&&q.binding.bank.id==17&&
    row.lease.serial==401&&row.lease.entity.epoch==24&&row.lease.entity.slot==9&&row.lease.entity.generation==14;
}
static int world(void*ctx){assert(ctx==&contact);return ++queries!=world_fail;}
static int G_Cod1MapTouchOwned(const GscEntityRef*a,uint64_t serial,int now,
 const GscEntityRef*b,int(*current)(void*),void*c){
 return serial==401&&now==12650&&same(a,&row.lease.entity)&&b==&trigger&&
  current==world&&c==&contact&&b->slot==21&&b->generation==5&&delivery;
}
static const char*expected;
static int send(int*s,uint64_t id,const GscEntityRef*r,const char*name,int*n,const GscEventValue*v){
 assert(s==&session&&id==17);
 if(!v){assert(!strcmp(name,expected)&&same(r,&row.lease.entity));}
 else{
  assert(!strcmp(name,"touch")&&count<2&&v->kind==GSC_EVENT_ENTITY);
  assert(same(r,count?&row.lease.entity:&trigger));
  assert(same(&v->entity,count?&trigger:&row.lease.entity));
 }
 ++count;
 if(count==after)ok=0;
 if(count==alter)++row.lease.entity.generation;
 *n=0;return count!=fail;
}
static int gsc_session_notify_entity(int*s,uint64_t id,const GscEntityRef*r,const char*name,int*n,char*b,size_t cap){
 return send(s,id,r,name,n,NULL);
}
static int gsc_session_notify_entity_with_payload(int*s,uint64_t id,const GscEntityRef*r,const char*name,
 const GscEventValue*v,size_t size,int*n,char*b,size_t cap){
 assert(size==1&&v);return send(s,id,r,name,n,v);
}
#include "events.inc"
static void reset(void){
 count=checks=queries=world_fail=fail=alter=after=0;ok=delivery=1;
 expected="groundEntChanged";q.now=12650;q.binding.bank.id=17;
 row.lease.serial=401;row.lease.entity=(GscEntityRef){24,9,14};
 trigger=(GscEntityRef){24,21,5};
}
static int touch(void){return G_Cod1GscMapPathTouch(&q,&row,&trigger,world,&contact);}
static int ground(void){return G_Cod1GscMapActorGround(&q,&row);}
int main(void){
 int i;
 C1MCPrepared copy;C1MCRequest frame;GscEntityRef brush;
 reset();assert(ground()&&count==1&&checks==2);
 reset();expected="death";assert(G_Cod1GscMapBodyDeath(&q,&row)&&count==1&&checks==2);
 reset();expected="death";alter=1;assert(!G_Cod1GscMapBodyDeath(&q,&row)&&count==1);
 reset();expected="death";after=1;assert(!G_Cod1GscMapBodyDeath(&q,&row)&&count==1);
 reset();expected="death";fail=1;assert(!G_Cod1GscMapBodyDeath(&q,&row)&&count==1);
 reset();copy=row;assert(!G_Cod1GscMapBodyDeath(&q,&copy)&&!count);
 reset();row.lease.entity.generation--;assert(!G_Cod1GscMapBodyDeath(&q,&row)&&!count);
 reset();expected="goal";assert(G_Cod1GscMapActorGoal(&q,&row)&&count==1&&checks==2);
 reset();expected="goal";alter=1;assert(!G_Cod1GscMapActorGoal(&q,&row)&&count==1);
 reset();assert(touch()&&count==2&&queries==4);
 reset();copy=row;assert(!G_Cod1GscMapActorGround(&q,&copy)&&!count);
 reset();frame=q;assert(!G_Cod1GscMapActorGround(&frame,&row)&&!count);
 reset();q.now++;assert(!ground()&&!touch()&&!count);
 reset();q.binding.bank.id++;assert(!ground()&&!touch()&&!count);
 reset();row.lease.serial++;assert(!ground()&&!touch()&&!count);
 reset();row.lease.entity.generation--;assert(!ground()&&!touch()&&!count);
 reset();trigger.epoch--;assert(!touch()&&!count);
 reset();trigger.generation=0;assert(!touch()&&!count);
 reset();trigger.slot=row.lease.entity.slot;assert(!touch()&&!count);
 reset();delivery=0;assert(!touch()&&!count);
 reset();brush=trigger;assert(!G_Cod1GscMapPathTouch(&q,&row,&brush,world,&contact)&&!count);
 reset();assert(!G_Cod1GscMapPathTouch(&q,&row,&trigger,world,NULL)&&!count);
 reset();assert(!G_Cod1GscMapPathTouch(&q,&row,&trigger,NULL,&contact)&&!count);
 reset();assert(!G_Cod1GscMapPathTouch(&q,&row,NULL,world,&contact)&&!count);
 reset();alter=1;assert(!ground()&&count==1);
 reset();after=1;assert(!ground()&&count==1);
 reset();fail=1;assert(!ground()&&count==1);
 for(i=1;i<=2;i++){
  reset();after=i;assert(!touch()&&count==i);
  reset();alter=i;assert(!touch()&&count==i);
  reset();fail=i;assert(!touch()&&count==i);
 }
 for(i=1;i<=4;i++){
  reset();world_fail=i;assert(!touch()&&count==i/2);
 }
 puts("PASS closed actor events, ground and ordered touch, stale or failed callbacks");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    src = (HOST / "g_cod1_map_controller_frame.inc").read_text(encoding="utf-8")
    keep = src[src.index("static int GscMapActorMotionEvent("):src.index("static int GscMapControllerFrames(")]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "events.inc").write_text(keep, encoding="utf-8")
        (path / "test.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", *flags,
                        "test.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
