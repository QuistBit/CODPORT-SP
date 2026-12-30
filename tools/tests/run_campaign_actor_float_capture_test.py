"""Alternate campaign route and enemy-distance calls on the same GAME read frame."""
import argparse
from pathlib import Path
import subprocess
import tempfile

GAME = Path(__file__).resolve().parents[2] / "tools/source-revisions/campaign/src/game"

FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct GscProgram GscProgram;
typedef struct GscRuntime GscRuntime;
typedef struct {int unused;} GscMapExecutionCertificate;
#include "cod1_gsc/actor-float-profile.h"
enum {COD1_ACTOR_CAPACITY=32,COD1_SENTIENT_CAPACITY=36,MAX_GENTITIES=1024,MAX_CLIENTS=64,
 COD1_ACTOR_LEASE_ACTOR=2,COD1_ACTOR_LEASE_PLAYER=1,CON_DISCONNECTED=0,FL_NOTARGET=128};
typedef struct {unsigned kind;uint64_t serial;GscEntityRef entity;unsigned actorIndex,sentientIndex;} cod1ActorLease_t;
typedef struct {GscEntityRef owner;uint64_t serial;} Cod1ObservationTarget;
typedef struct {
 int activation,alive,initialized,dataInitialized,nativeDataInitialized;
 unsigned sentientIndex;GscEntityRef owner;uint64_t serial;
 struct {struct {unsigned nativeEntityFlags;} entity;} nativeData;
 struct {struct {unsigned word[8];} row[36];} observations;
 Cod1ObservationTarget observationTargets[36];
 float heading;
} cod1ActorRecord_t;
typedef struct {
 int activation,ignoreMe30;struct {unsigned team;} defaults;GscEntityRef owner;
 uint64_t serial;unsigned kind,actorIndex;
} cod1SentientRecord_t;
typedef struct {GscEntityRef entity;uint64_t serial;} cod1PlayerLifetime_t;
typedef struct {int inuse,flags;void*client;struct {float currentOrigin[3];}r;} gentity_t;
typedef struct {unsigned spawnerRows,retiredSpawnerRows,unaccountedRows;} cod1AiDomainSnapshot_t;
static cod1ActorRecord_t cod1Actors[32];
static cod1SentientRecord_t cod1Sentients[36];
static unsigned char cod1ActorByEntity[1024],cod1SentientByEntity[1024];
static gentity_t g_entities[1024];
static struct {struct {int connected;}pers;} g_clients[MAX_CLIENTS];
static struct {int time,spawning,restarted,maxclients;} level={750,0,0,1};
static struct {int integer;} g_debugMove;
static uint64_t cod1ActorSerial=70,cod1EntityEpoch=19;
static int cod1EntityReady=1,change,calls;
#define G_Printf printf
#define ActorMapAvailable() 1
#define R242ExactATRBytesEqual(a,b,n) (!memcmp(a,b,n))
static int ActorRefEqual(const GscEntityRef*x,const GscEntityRef*y){return !memcmp(x,y,sizeof(*x));}
static int ActorOverlap(const void*a,size_t n,const void*b,size_t m){
 return a&&b&&(uintptr_t)a<(uintptr_t)b+m&&(uintptr_t)b<(uintptr_t)a+n;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 assert(l->sentientIndex<36);
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 return s->activation>=0&&s->kind==l->kind&&s->serial==l->serial&&l->actorIndex==s->actorIndex&&
  ActorRefEqual(&s->owner,&l->entity)&&cod1SentientByEntity[s->owner.slot]==l->sentientIndex+1;
}
static int ActorFloatReceiver(const GscEntityRef*r,unsigned method,cod1ActorLease_t*l){
 unsigned row=cod1SentientByEntity[r->slot];
 if(!row||row>36)return 0;
 const cod1SentientRecord_t*s=cod1Sentients+row-1;
 memset(l,0,sizeof(*l));l->kind=s->kind;l->serial=s->serial;l->entity=*r;l->sentientIndex=row-1;
 l->actorIndex=s->actorIndex;
 return ActorLeaseValid(l)&&(l->kind==COD1_ACTOR_LEASE_ACTOR||method==R243_ACTOR_FLOAT_ENEMY);
}
static int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*r){
 assert(e==g_entities);*r=cod1Sentients[35].owner;return 1;
}
static int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*r,uint64_t serial){
 return ActorRefEqual(r,&cod1Sentients[35].owner)&&serial==cod1Sentients[35].serial;
}
static int G_Cod1PlayerLifetimeRead(const GscEntityRef*r,cod1PlayerLifetime_t*l){
 l->entity=*r;l->serial=cod1Sentients[35].serial;return 1;
}
static int G_Cod1PlayerLifetimeSameCompleted(const cod1PlayerLifetime_t*l){
 return G_Cod1PlayerLifetimeOwnsSentient(&l->entity,l->serial);
}
static int G_Cod1AiDomainRead(cod1AiDomainSnapshot_t*d,char*e,size_t size){
 if(change==12)return 0;
 d->spawnerRows=37;d->retiredSpawnerRows=4;d->unaccountedRows=0;return 1;
}
static int G_Cod1AiDomainFenceRead(const cod1AiDomainSnapshot_t*d,int t,int(*read)(void*),void*c){
 return t==level.time&&d->spawnerRows==37&&d->retiredSpawnerRows==4&&read(c);
}
int Cod1ActorFloatConsume(const R243ActorFloatRequest*q,const R243ActorFloatReply*out,
 const char*error,size_t n,int(*current)(void*),void*ctx,int now){return q->now==now;}
int Cod1ActorFloatReadClose(const R243ActorFloatRequest*q,int(*current)(void*),void*ctx){
 return current(ctx);
}
@FRAME@
@READ@
static int ActorFloatRoute(R243ActorFloatGameFrame*f,float*out){
 if(!ActorFloatReadCurrent(f)||!r243_actor_float_game_scope(f))return 0;
 *out=f->actor.heading;return 1;
}
@QUERY@
static int changeDuring(void*v){
 R243ActorFloatRequest*q=v;
 assert(r243ActorFloatGameActive==&cod1ActorFloatRead&&cod1ActorFloatRead.source==q);
 ++calls;
 switch(change){
 case 1:return 0;
 case 2:cod1Sentients[0].owner.generation++;break;
 case 3:cod1Actors[0].heading++;break;
 case 4:g_entities[180].r.currentOrigin[0]++;break;
 case 5:cod1ActorByEntity[180]++;break;
 case 6:cod1SentientByEntity[180]++;break;
 case 7:q->call++;break;
 case 8:g_clients[0].pers.connected=0;break;
 case 9:cod1Actors[2].activation=1;break;
 case 10:cod1Sentients[1].defaults.team=1;break;
 case 11:cod1ActorSerial++;break;
 case 13:cod1Actors[1].alive=0;break;
 case 14:cod1EntityEpoch++;break;
 case 15:{
  R243ActorFloatReply inner={19,21};
  assert(!r243_actor_float_game_query(NULL,q,&inner,NULL,0,changeDuring,v));
  assert(inner.bits==19&&inner.kind==21);
  break;
 }
 }
 return 1;
}
static void setup(int player,int team,int enemy){
 memset(cod1Actors,0,sizeof(cod1Actors));memset(cod1Sentients,0,sizeof(cod1Sentients));
 memset(g_entities,0,sizeof(g_entities));memset(cod1ActorByEntity,0,sizeof(cod1ActorByEntity));
 memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));memset(g_clients,0,sizeof(g_clients));
 for(int i=0;i<36;i++)cod1Sentients[i].activation=-1;
 for(int i=0;i<32;i++)cod1Actors[i].activation=-1;
 for(int i=0;i<=enemy;i++){
  unsigned slot=180+i;
  cod1ActorRecord_t*a=cod1Actors+i;
  cod1SentientRecord_t*s=cod1Sentients+i;
  s->activation=a->activation=0;s->serial=a->serial=++cod1ActorSerial;
  s->owner=a->owner=(GscEntityRef){cod1EntityEpoch,slot,(unsigned)cod1ActorSerial};
  s->actorIndex=a->sentientIndex=i;s->kind=COD1_ACTOR_LEASE_ACTOR;s->defaults.team=i?2:team;
  a->alive=a->initialized=a->dataInitialized=a->nativeDataInitialized=1;a->heading=-72.5f;
  cod1SentientByEntity[slot]=cod1ActorByEntity[slot]=i+1;
  g_entities[slot].r.currentOrigin[0]=i*9.f;
  cod1Actors[0].observations.row[i].word[6]=100;
  cod1Actors[0].observationTargets[i]=(Cod1ObservationTarget){s->owner,s->serial};
 }
 if(player){
  cod1SentientRecord_t*s=cod1Sentients+35;
  s->activation=1;s->serial=++cod1ActorSerial;s->kind=COD1_ACTOR_LEASE_PLAYER;
  s->actorIndex=UINT32_MAX;s->owner=(GscEntityRef){cod1EntityEpoch,0,(unsigned)cod1ActorSerial};
  s->defaults.team=2;cod1SentientByEntity[0]=36;
  g_clients[0].pers.connected=1;g_entities[0].client=g_clients;g_entities[0].inuse=1;
  g_entities[0].r.currentOrigin[1]=7.f;
  cod1Actors[0].observationTargets[35]=(Cod1ObservationTarget){s->owner,s->serial};
  cod1Actors[0].observations.row[35].word[6]=100;
 }
}
static void query(unsigned method,int row,int fault,int ok,float expected,int undefined){
 R243ActorFloatRequest q={0};R243ActorFloatReply reply={99,100};char error[256]={0};
 q.entity=cod1Sentients[row].owner;q.program=4;q.runtime=8;q.call=15;q.catalog=16;
 q.method=method;q.now=level.time;change=fault;calls=0;
 uint64_t before=r243ActorFloatGameNonce;
 assert(r243_actor_float_game_query(NULL,&q,&reply,error,sizeof(error),changeDuring,&q)==ok);
 assert(calls==(fault!=12)&&!r243ActorFloatGameActive&&!cod1ActorFloatRead.source&&
  !cod1ActorFloatRead.current&&!cod1ActorFloatRead.context&&r243ActorFloatGameNonce==before+1);
 if(!ok){
  assert(reply.kind==100&&reply.bits==99);
  if(fault==12)assert(strstr(error,"spawners=0 retired=0 missing=0"));
 }else{
  float value;memcpy(&value,&reply.bits,sizeof(value));
  assert(value==expected&&reply.kind==(unsigned)(undefined?COD1_FLOAT_UNDEFINED:COD1_FLOAT_VALUE));
 }
}
int main(void){
 const int distance=R243_ACTOR_FLOAT_ENEMY,angle=COD1_ACTOR_MOTION_ANGLE;
 for(int it=0;it<32;it++){
  memset(&cod1ActorFloatRead,0x80+it,sizeof(cod1ActorFloatRead));
  setup(1,1,1);query(distance,0,15,1,49,0);query(angle,0,0,1,-72.5f,0);
  query(distance,0,12,0,0,0);
  g_entities[0].flags=FL_NOTARGET;query(distance,0,0,1,81,0);
  setup(0,1,1);query(distance,0,0,1,81,0);
  setup(0,1,0);query(distance,0,0,1,100000000.f,0);
  setup(1,4,0);query(distance,0,0,1,0,1);query(distance,35,0,1,100000000.f,0);
  setup(1,1,1);query(angle,0,15,1,-72.5f,0);
  for(int fault=1;fault<=14;fault++){
   setup(1,1,1);query(distance,0,fault,0,0,0);
   if(fault<=7||fault==14){setup(1,1,1);query(angle,0,fault,0,0,0);}
  }
 }
 printf("PASS %llu alternating float queries, poisoned frame, player, disconnect, domain failure and stale owner\n",
  (unsigned long long)r243ActorFloatGameNonce);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    text = (GAME / "gsc_host/g_cod1_actor_float.inc").read_text(encoding="utf-8")
    frame = text[text.index("typedef struct {"):text.index("static int ActorFloatLease(")]
    read = text[text.index("static int ActorFloatNearer("):text.index("static int r243_actor_float_game_validate(")]
    read += text[text.index("static int ActorFloatPlayers("):text.index("/* GAME 20068F40")]
    query = text[text.index("static void ActorFloatCapture("):text.index("static const R243ActorFloatHost r243ActorFloatGameHost=")]
    case = FIXTURE.replace("@FRAME@", frame).replace("@READ@", read).replace("@QUERY@", query)
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "float_read.c").write_text(case, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(GAME), *flags, "float_read.c", "/link", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "float_read.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
