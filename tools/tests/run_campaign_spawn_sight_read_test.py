"""Differential checks of the GAME spawn sight interval using both direct readers."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
GAME = ROOT / "tools/source-revisions/campaign/src/game"


def between(text, start, end):
    a = text.index(start)
    return text[a:text.index(end, a)]


def function(text, name):
    return between(text, "static int " + name + "(", "\n}") + "\n}"


def fixture():
    def host(name):
        return (GAME / "gsc_host" / name).read_text(encoding="utf-8")
    pose = (HOST / "g_cod1_actor_map_sight_pose.inc").read_text(encoding="utf-8")
    sight = (HOST / "g_cod1_actor_spawn_sight.inc").read_text(encoding="utf-8")
    target = host("g_cod1_actor_postinit_placed_target.inc")
    ctrl = host("g_cod1_actor_scripted_controller.inc")
    factory = host("g_cod1_actor_spawn_factory.inc")
    unit = host("g_cod1_entity_host.c")
    marker = '#define C1_ACTOR_DIRECT_SPAWN_READ 1\n#include "g_cod1_actor_spawn_sight.inc"\n#undef C1_ACTOR_DIRECT_SPAWN_READ'
    assert unit.count(marker) == 1
    bindings = "\n".join((
        between(factory, "typedef struct {", "/* Count and lastSpawnTime"),
        between(factory, "static int ActorFactoryPrepareCurrent(", "static void ActorFactoryTicket("),
        between(target, "typedef struct {", "typedef struct {\n    C1PostinitPosition"),
        function(target, "ActorTargetPhaseCurrent"),
        between(target, "/* 73941 runs inside", "static int ActorTargetScanNode("),
        between(ctrl, "typedef struct {\n int active,cancelled,now;GscSession", "static int cod1PlacedInitBusy"),
        function(ctrl, "ActorSpawnControllerCurrent"),
    ))
    fragment = between(function(sight, "ActorSightSample"), " held=ActorSightSynchronous(o);", " sample.time=")
    assert fragment.count("G_Cod1DirectFogVisibility(") == 2
    assert fragment.count("ActorSightProjection(") == 2
    assert "held=0;" in fragment
    code = "\n".join(function(sight, name) for name in (
        "ActorSightLocalPath", "ActorSightSpawnReadOnly", "ActorSightCurrent",
        "ActorSightSynchronous", "ActorSightPeerEye"))
    code += "\n" + function(pose, "ActorMapSightEnclosed")
    return TEST.replace("@BINDINGS@", bindings).replace("@READERS@", code).replace("@INTERVAL@", fragment)


TEST = r"""
#include <assert.h>
#include <limits.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "cod1_spatial.h"

enum {COD1_ACTOR_CAPACITY=2, COD1_ACTOR_LEASE_ACTOR=1, GSC_ENTITY_ENTRY_RETURNED=7, YAW=1};
typedef struct {unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;unsigned actorIndex,sentientIndex,kind,serial;} cod1ActorLease_t;
typedef struct {int busy,retired;uint64_t id,program,serial;GscEntityRef owner;} GscSession;
typedef struct {GscEntityRef spawner;int serial;} GscActorSpawnRequest;
typedef struct {int status;unsigned task_serial;GscEntityRef entity;} GscEntityScriptRun;
typedef struct {unsigned task_serial;int byte;} GscActorInitReturnRequest;
typedef struct {int status,type;float origin[3];} GscActorBootstrapNodeTarget;
typedef int GscActorBootstrapServices;
typedef struct {float visibilitythreshold,fovcosine,maxsightdistsqrd;} cod1ActorAllocatorDefaults_t;
typedef struct {
 int alive,positionPostinit,targetAttempted,placedTargetApplied,dynamicTargetApplied;
 int initialized,nativeDataInitialized,dataInitialized,modelBusy,modelMethodBusy,criticalBusy,scriptStateBusy;
 struct {int linked,busy;} spatial;
 struct {int busy;} dobj;
 struct {int active,busy;} motion;
 struct {int assigned;} goal;
 struct {struct {float origin[3],angles[3];}entity;} nativeData;
 struct {int mounted;} turretMount;
 struct {int serial;} avoidance77c;
 struct {cod1ActorAllocatorDefaults_t allocation;}defaults;
 GscEntityRef favoriteEnemy10f8;
 uint32_t nativeVisibilityQueriesF0;
 struct {struct {uint32_t word[6];}row[2];} observations;
} cod1ActorRecord_t;
static cod1ActorRecord_t cod1Actors[2];
static struct {struct {float currentOrigin[3],currentAngles[3];}r;}g_entities[3];
static struct {struct {float position[3];}rawGoal;}cod1Sentients[2];
static struct {int time,previousTime,framenum,spawning,restarted;}level;
static struct {int tick,open;}cod1FaceFrames[2];
static struct {int base;}cod1TurretWatches[2];
static int cod1PlacedTargetBusy,cod1PlacedTargetCancelled,cod1EntityReady;
static GscSession session;
static GscActorInitReturnRequest request;
static GscEntityRef spawner;
static const void *excluded;
static unsigned issued,prepared,checks;
static int ActorMapAvailable(void){return cod1EntityReady;}
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int ActorLeaseValid(const cod1ActorLease_t*l){return l->serial==99&&l->entity.slot==1&&l->entity.generation==4;}
static int EntityValidate(void*u,const GscEntityRef*r){(void)u;return ActorRefEqual(r,&spawner);}
static uint64_t G_Cod1SpawnerIntakeIdentity(const GscEntityRef*r){return EntityValidate(NULL,r)?14:0;}
static int G_Cod1ActorBootstrapPostinitCurrent(const cod1ActorLease_t*l){(void)l;assert(0);return 0;}
/* Session and VM storage are checked separately in run_campaign_spawn_owner_pair_test.
 * Deliberately test the two non-interchangeable caller addresses here. */
static uint64_t gsc_session_spawn_prepare_program(GscSession*s,uint64_t id,const GscActorSpawnRequest*q){
 ++prepared;return s==&session&&id==s->id&&q!=excluded&&q->serial==21?s->program:0;
}
static uint64_t gsc_session_spawn_entry_program(GscSession*s,uint64_t id,const GscEntityRef*r){
 (void)s;(void)id;(void)r;assert(0);return 0;
}
static uint64_t gsc_session_spawn_issued_owner_program(GscSession*s,uint64_t id,const GscEntityRef*r,
 const GscEntityRef*owner,uint64_t serial){
 ++issued;
 return s==&session&&s->busy&&!s->retired&&id==s->id&&r!=excluded&&owner!=excluded&&
  ActorRefEqual(owner,&s->owner)&&ActorRefEqual(r,&spawner)&&serial==s->serial?s->program:0;
}
@BINDINGS@
typedef struct {int valid,direction,tick;cod1ActorLease_t lease;float origin[3],forward[3];} C1ActorEyeCache;
typedef struct {int interrupt,cover;cod1ActorRecord_t actor;} Path;
typedef struct {cod1ActorRecord_t*before,*stage;} C1ControllerOperation;
typedef struct {Path *path;C1ControllerOperation*owner;} C1MapPerception;
typedef struct {const void*prior;int reading;GscEntityRef*ref;cod1ActorRecord_t actor;C1ActorEyeCache cache;} C1SightPeer;
typedef struct {float viewangles[3],leanf;} playerState_t;
typedef struct {
 int now,checking,cancelled,queryIssued,script;
 C1SpawnControllerScope scope;
 const C1TargetScan*initial;
 C1MapPerception*update;
 C1SightPeer*pair;
 cod1ActorRecord_t actor;
 cod1ActorLease_t observer,target;
 C1ActorEyeCache cache;
 playerState_t ps;
 struct {GscEntityRef enemy;int enemyKnown;struct{GscEntityRef entityGoal;}rawGoal;}from;
 struct {struct {float currentOrigin[3];}r;}targetBody;
 struct {unsigned high;} tree;
 void*prior;
} C1ActorSight;
typedef struct {int local[4];} C1MapSetReview;
typedef struct {int squared;} Fog;
typedef struct {
 int sourcePose,scripted,jumper,poseRead;
 struct {int used;}genericBefore;
 int(*current)(void*);
 void*context;
} C1FActorTagCall;
static C1FActorTagCall *cod1FaceTagOperation;
static int cod1NativeDObjEnabled;
static C1ActorSight*cod1Sight;
static struct {C1ActorSight sample; C1SightPeer peer;}cod1SightStorage;
static C1TargetScan scan;
static int mutation,traceRequired,prior,custom;
static unsigned sequence,matrixCalls,projections,fogCalls,traces;
static int ActorSightCurrent(void*);
static void event(unsigned n){sequence=sequence*11+n;}
static int ActorSightSame(const C1ActorSight*o,int returned){
 ++checks;assert(!returned&&o->checking);
 if(custom&&checks==1){
  if(custom==1)assert(!ActorSightCurrent(cod1Sight));
  if(custom==2){cod1TurretWatches[0].base=0;cod1Actors[0].modelBusy=1;return 1;}
 }
 return o==cod1Sight&&!o->cancelled&&o->now==level.time&&
  !memcmp(&o->actor,&cod1Actors[0],sizeof(o->actor))&&
  (!o->pair||!memcmp(&o->pair->actor,&cod1Actors[1],sizeof(o->pair->actor)))&&
  (o->initial?o->initial==cod1TargetScan:
   !memcmp(&o->scope,&cod1SpawnControllerScope,sizeof(o->scope)));
}
static int ActorLookFence(int x){(void)x;assert(0);return 0;}
static int ActorControllerCurrent(void*x){(void)x;assert(0);return 0;}
static int ActorMapPerceptionCurrent(void*x){(void)x;assert(0);return 0;}
static int ActorSightProjection(const C1ActorSight*o){
 event(1);++projections;
 if(o->tree.high>4&&mutation==12)session.retired=1;
 return mutation!=13;
}
static int ActorSightRelation(const GscEntityRef*a,const cod1ActorLease_t*b){(void)a;(void)b;return 0;}
static int BG_Cod1LeanActive(const playerState_t*p){(void)p;return 1;}
static float BG_Cod1LeanEyeHeight(const playerState_t*p){(void)p;return 2;}
static int ActorSightPlayer(const float*a,float h,float y,float l,float*v){
 (void)a;(void)y;(void)l;v[0]=h;v[1]=0;v[2]=0;return 1;
}
static int ActorFaceTagMatrixRead(const GscEntityRef*r,const char*name,int now,float*m,
 int(*current)(void*),void*ctx,const void*read){
 C1ActorSight *o=ctx;
 assert(!strcmp(name,"BIP01 HEAD")&&current==ActorSightCurrent&&now==o->now&&ctx==cod1Sight);
 assert((o->pair&&o->pair->reading)?r==o->pair->ref&&read==o->pair->prior:r->slot==1&&!read);
 event(2+r->slot);++matrixCalls;
 if(!current(ctx))return 0;
 if(mutation==1)session.retired=1;
 if(mutation==2)++cod1Actors[0].nativeData.entity.angles[0];
 if(mutation==3)cod1Sight->cancelled=1;
 if(mutation==4)return 0;
 if(mutation==14)cod1TurretWatches[1].base=1;
 m[0]=(float)r->slot;
 return 1;
}
static int ActorEyeMatrixOrigin(const float*m,float*out){out[0]=m[0];return 1;}
static int ActorEyeHeading(const float*m,float*out){out[0]=-m[0];return 1;}
static int G_Cod1DirectFogVisibility(Fog*f){
 ++fogCalls;event(5);f->squared=100;
 if(mutation==5&&fogCalls==1)session.retired=1;
 if(mutation==6&&fogCalls==2)++session.serial;
 if(mutation==7&&fogCalls==2)++f->squared;
 if(mutation==15){if(cod1TargetScan)++scan.scope.frame;else ++request.byte;}
 return 1;
}
static int ActorSightRequired(const C1ActorEyeCache*e,const float*end,float fov,float max,int fog,int forced){
 (void)e;(void)end;(void)fov;(void)max;(void)fog;(void)forced;return traceRequired;
}
static int ActorVisibilityBinding(const cod1ActorRecord_t*a,const cod1ActorLease_t*t){
 return a==cod1Actors&&t==&cod1Sight->target;
}
static int trap_Cod1SpatialPointSight(cod1SpatialTraceQuery_t*q,int old,int*result){
 assert(old==0&&cod1Sight->queryIssued&&q->passEntity[0]==1);
 assert(cod1Actors[0].nativeVisibilityQueriesF0==1);
 ++traces;event(6);*result=12;
 if(mutation==8)++session.owner.generation;
 if(mutation==9)cod1Actors[0].motion.active=1;
 if(mutation==10)++q->start[1];
 if(mutation==11)return COD1_SPATIAL_STALE;
 if(mutation==16)cod1Sight->queryIssued=0;
 if(mutation==17){if(cod1TargetScan)++cod1ActorFactory.request.serial;else ++request.byte;}
 return COD1_SPATIAL_OK;
}
#define C1_ACTOR_DIRECT_SPAWN_READ 1
@READERS@
#include "g_cod1_actor_point_sight.inc"
static int drive(C1ActorSight*o,unsigned *value){
 const cod1ActorLease_t*l=&o->observer,*t=&o->target;
 const C1MapPerception*update=o->update;
 const cod1ActorAllocatorDefaults_t*d;
 const playerState_t*ps;
 const char*why="";
 C1ActorEyeCache eye,other={0};
 int held,required,enemy,favorite,goal,isPeer=o->pair!=NULL;
 Fog fog={0},after;
 float matrix[16],end[3];
 uint32_t hit=0;
 GscEntityRef ref=l->entity;
@INTERVAL@
 *value=100*hit+(unsigned)eye.origin[0]+10*(unsigned)end[0];return 1;
done:
 (void)why;return 0;
}
static C1ActorSight*setup(int initial,int peer,int misses,int fog,int watched){
 C1ActorSight*o=cod1Sight=&cod1SightStorage.sample;
 C1SpawnControllerScope*f=&cod1SpawnControllerScope;
 C1ActorFactory*factory=&cod1ActorFactory;
 cod1ActorRecord_t*a=cod1Actors;
 memset(&cod1SightStorage,0,sizeof(cod1SightStorage));
 memset(a,0,sizeof(cod1Actors));memset(f,0,sizeof(*f));memset(factory,0,sizeof(*factory));
 memset(&scan,0,sizeof(scan));memset(cod1FaceFrames,0,sizeof(cod1FaceFrames));
 memset(&request,0,sizeof(request));
 issued=prepared=checks=sequence=matrixCalls=fogCalls=projections=traces=custom=0;
 excluded=NULL;cod1TurretWatches[0].base=watched;cod1TurretWatches[1].base=0;
 o->now=level.time=164100;level.previousTime=164050;level.framenum=28;cod1EntityReady=1;
 o->observer=(cod1ActorLease_t){{1,4},0,0,COD1_ACTOR_LEASE_ACTOR,99};
 o->target=(cod1ActorLease_t){{2,6},1,1,COD1_ACTOR_LEASE_ACTOR,77};
 session=(GscSession){1,0,6,9,99,{1,4}};spawner=(GscEntityRef){0,7};
 cod1PlacedTargetBusy=initial;cod1PlacedTargetCancelled=0;
 cod1TargetScan=o->initial=initial?&scan:NULL;
 if(initial){
  scan.scope=(ActorTargetScope){NULL,&session,spawner,6,9,14,164100,164050,28};
  scan.observer=o->observer;scan.node.status=2;scan.node.type=6;
  factory->busy=factory->phase=1;factory->operation=cod1ActorFactorySerial=8;
  factory->session=&session;factory->program=9;factory->id=6;factory->intake=14;
  factory->request.spawner=spawner;factory->request.serial=21;
  factory->lease=o->observer;factory->allocation=o->observer.entity;
 }else{
  f->active=1;f->session=&session;f->now=level.time;f->source=spawner;
  f->lease=o->observer;f->id=6;f->program=9;
  f->run=(GscEntityScriptRun){GSC_ENTITY_ENTRY_RETURNED,19,o->observer.entity};
  request.task_serial=19;f->seal=request;f->borrowed=&request;o->scope=*f;
 }
 a->alive=a->positionPostinit=a->targetAttempted=a->nativeDataInitialized=1;
 a->dataInitialized=a->spatial.linked=1;
 a->defaults.allocation.maxsightdistsqrd=(float)fog;
 o->actor=*a;o->from.enemyKnown=1;
 o->cache=(C1ActorEyeCache){!(misses&1),1,o->now,o->observer,{1,0,0}};
 if(peer){
  C1SightPeer*p=o->pair=&cod1SightStorage.peer;
  p->actor.alive=cod1Actors[1].alive=1;p->ref=&o->target.entity;
  p->cache=(C1ActorEyeCache){!(misses&2),1,o->now,o->target,{2,0,0}};
  cod1FaceFrames[1].tick=o->now;
 }
 return o;
}
static void owner_checks(void){
 for(int initial=0;initial<2;initial++){
  for(int mode=0;mode<19;mode++){
   C1ActorSight*o=setup(initial,1,0,1,0);
   C1SpawnControllerScope*f=&cod1SpawnControllerScope;
   switch(mode){
    case 0:break;
    case 1:session.retired=1;break;
    case 2:session.busy=0;break;
    case 3:++session.serial;break;
    case 4:++session.id;break;
    case 5:++session.owner.generation;break;
    case 6:++spawner.generation;break;
    case 7:if(initial)++scan.scope.frame;else ++request.byte;break;
    case 8:if(initial)++scan.node.origin[0];else ++f->run.task_serial;break;
    case 9:if(initial)++cod1ActorFactorySerial;else ++f->run.entity.generation;break;
    case 10:if(initial)cod1ActorFactory.cancelled=1;else ++f->run.status;break;
    case 11:if(initial)++cod1ActorFactory.request.serial;else ++f->lease.serial;break;
    case 12:excluded=initial?&o->observer.entity:&f->lease.entity;break;
    case 13:excluded=initial?&scan.scope.source:&f->source;break;
    case 14:if(initial)excluded=&cod1ActorFactory.lease.entity;else ++f->id;break;
    case 15:if(initial)excluded=&cod1ActorFactory.request;else f->cancelled=1;break;
    case 16:if(initial)cod1PlacedTargetCancelled=1;else ++f->now;break;
    case 17:++o->actor.goal.assigned;break;
    case 18:o->checking=1;assert(!ActorSightCurrent(o)&&o->cancelled);
            o->checking=0;break;
   }
   if(!initial)o->scope=*f;
   assert(ActorSightCurrent(o)==(mode==0));
   assert(!o->checking);
   if(mode==0){
    assert(checks==1&&issued==1u+initial&&prepared==(unsigned)initial);
    ++session.serial;
    assert(!ActorSightCurrent(o));
    --session.serial;
    assert(ActorSightCurrent(o));
   }
   if(mode==17||mode==18)assert(!issued&&!prepared);
  }
  for(int mode=0;mode<14;mode++){
   C1ActorSight*o=setup(initial,1,0,1,0);
   C1FActorTagCall tag={2,1,0,0,{1},ActorSightCurrent,o};
   cod1FaceTagOperation=&tag;
   switch(mode){
    case 0:break;
    case 1:cod1TurretWatches[0].base=1;break;
    case 2:cod1TurretWatches[1].base=1;break;
    case 3:o->actor.avoidance77c.serial=1;break;
    case 4:o->actor.turretMount.mounted=1;break;
    case 5:o->pair->prior=&prior;break;
    case 6:o->pair->actor.alive=0;break;
    case 7:o->pair->actor.turretMount.mounted=1;break;
    case 8:cod1Actors[1].alive=0;break;
    case 9:cod1Actors[1].turretMount.mounted=1;break;
    case 10:cod1FaceFrames[1].open=1;break;
    case 11:cod1FaceFrames[1].tick-=50;break;
    case 12:o->target.actorIndex=COD1_ACTOR_CAPACITY;break;
    case 13:o->cancelled=1;break;
   }
   assert(ActorSightSynchronous(o)==(mode==0));
   assert(!ActorMapSightEnclosed(&tag));cod1FaceTagOperation=NULL;
   if(mode==1||mode==2||mode==5||mode==10||mode==11)
    assert(ActorSightCurrent(o)&&checks==2);
  }
 }
 C1ActorSight*o=setup(1,1,0,1,0);
 cod1ActorFactory.busy=cod1ActorFactory.phase=0;
 assert(ActorSightCurrent(o)&&issued==1&&!prepared);
 o=setup(0,0,0,0,1);custom=1;
 assert(!ActorSightCurrent(o)&&o->cancelled&&!o->checking&&!issued);
 o=setup(0,0,0,0,1);custom=2;
 assert(!ActorSightCurrent(o)&&checks==2&&!o->checking);
}
typedef struct {unsigned ok,value,events,matrices,fogs,traces,projections,count,issuedFlag;} Outcome;
int main(void){
 unsigned cases=0,sum=0,old=0;
 owner_checks();
 for(int initial=0;initial<2;initial++)for(int peer=0;peer<2;peer++)
 for(int misses=0;misses<4;misses++)for(int fog=0;fog<2;fog++)
 for(traceRequired=0;traceRequired<=1;traceRequired++)for(mutation=0;mutation<18;mutation++){
  Outcome ref={0};unsigned full=0,requests=0;
  for(int watched=1;watched>=0;watched--){
   C1ActorSight*o=setup(initial,peer,misses,fog,watched);
   Outcome result={0};result.value=9999;
   if(mutation==12)o->tree.high=5;
   result.ok=drive(o,&result.value);
   result.events=sequence;result.matrices=matrixCalls;result.fogs=fogCalls;
   result.traces=traces;result.projections=projections;
   result.count=cod1Actors[0].nativeVisibilityQueriesF0;result.issuedFlag=o->queryIssued;
   assert(!o->checking&&(!o->pair||!o->pair->reading));
   if(!mutation){
    assert(result.ok&&result.count==(unsigned)traceRequired);
    assert(result.value==21+1200u*traceRequired);
    assert(result.matrices==(unsigned)((misses&1)+(peer&&!!(misses&2))));
    assert(result.fogs==(unsigned)(fog*2)&&result.projections==2);
   }
   if(result.traces&&((mutation>=8&&mutation<=11)||mutation==16||mutation==17))
    assert(!result.ok&&result.count==1&&result.value==9999);
   if(fog&&(mutation==5||mutation==15))assert(!result.ok&&!result.traces);
   if((mutation==6||mutation==7)&&fog)assert(!result.ok);
   if(mutation==12||mutation==13)assert(!result.ok&&!result.traces);
   if(watched){ref=result;full=checks;requests=issued;old+=issued;}
   else{
    assert(!memcmp(&result,&ref,sizeof(ref))&&checks<=full&&issued<=requests);
    if(!mutation&&!misses)assert(checks<full&&issued<requests);
    sum+=issued;
   }
  }
  ++cases;
 }
 assert(sum<old);
 printf("PASS %u spawn sight cases, direct issued reads %u vs %u, same traps, counters and outcomes\n",cases,sum,old);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "spawn_sight.c").write_text(fixture(), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(HOST),
                        "spawn_sight.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "spawn_sight.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
