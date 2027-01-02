"""Check CanSee cache ownership, expiry and typed GSC results on x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
#define COD1_SENTIENT_CAPACITY 4
typedef struct {uint32_t epoch,slot,generation;} Ref;
typedef struct {Ref owner;uint64_t serial;} Cod1ObservationTarget;
typedef struct {Ref entity;uint64_t serial;unsigned sentientIndex,actorIndex,kind;} cod1ActorLease_t;
typedef struct {uint32_t word[16];} Row;
typedef struct {
 int nativeVisibilityQueriesF0;
 Cod1ObservationTarget observationTargets[COD1_SENTIENT_CAPACITY];
 struct {Row row[COD1_SENTIENT_CAPACITY];} observations;
} cod1ActorRecord_t;
static int ActorRefEqual(const Ref*x,const Ref*y){return !memcmp(x,y,sizeof(*x));}
/* read observation */
#define C1PER14_WORDS 16
typedef Row c1per14Row_t;
enum {GSC_ACTOR_LOOK_CAN_SEE=6,COD1_ACTOR_LEASE_ACTOR=1};
typedef struct {int now_ms,method;Ref entity,argument;uint64_t runtime_identity,catalog_identity;} GscActorLookRequest;
typedef struct {uint64_t runtime,catalog;int tick;} C1GARecord;
typedef struct {cod1ActorLease_t observer;int frame,now,queries;} C1VisibilityPlan;
typedef struct {
 cod1ActorLease_t lease;int now,mapEye,mapCommand,poseRead,sourceOwned,current,eye;
 const void*source,*copy;size_t bytes;
} C1ALCall;
static C1GARecord cod1GenericActors[2]={{0},{15,16}};
static struct {int program;} cod1GenericMapOwner={1};
static struct {int busy;}cod1ControllerOperation;
static struct {int active;}cod1SpawnControllerScope,cod1PlacedControllerScope;
static int cod1TargetScan,cod1PlacedInitBusy,cod1Sight,issued,mode;
static struct {int integer;}g_debugMove={2};
#define G_Printf(...) ((void)0)
static struct {int time,framenum;}level={202450,86};
static cod1ActorRecord_t cod1Actors[2];
static int ActorObservationReused(const cod1ActorRecord_t*a,const cod1ActorLease_t*t){return mode==30;}
static int ActorLeaseValid(const cod1ActorLease_t*l){return l&&l->sentientIndex<4&&l->actorIndex<2&&l->serial;}
static int ActorLookScope(C1ALCall*c){return !memcmp(c->source,c->copy,c->bytes)&&c->now==level.time&&c->eye==1;}
static int ActorMapEyeRead(const cod1ActorLease_t*l,int n,int*eye,int verify){
 assert(!verify);*eye=1;return mode!=1;
}
static int ActorLookTracePose(C1ALCall*c,int k){return k==GSC_ACTOR_LOOK_CAN_SEE&&mode!=2;}
/* live sight owner */
static int ActorSightSample(const C1VisibilityPlan*p,const cod1ActorLease_t*t,char*e,size_t size,
                            const void*update,C1ALCall*script){
 cod1ActorRecord_t*a=cod1Actors+1;
 uint32_t*row=a->observations.row[t->sentientIndex].word;
 GscActorLookRequest*q=(GscActorLookRequest*)script->source;
 float visible=mode==4?0.0f:.375f;
 assert(!update&&script&&script->mapEye==2&&p->now==level.time&&p->frame==level.framenum);
 assert(p->queries==a->nativeVisibilityQueriesF0&&ActorScriptSightOwner(script,&p->observer,t));
 ++issued;
 if(mode==3)return 0;
 if(mode==5)q->argument.generation++;
 if(mode==6)cod1ControllerOperation.busy=1;
 if(mode==7)cod1GenericActors[1].catalog++;
 if(mode==8)script->lease.serial++;
 if(!ActorScriptSightOwner(script,&p->observer,t))return 0;
 a->nativeVisibilityQueriesF0++;
 if(mode!=9)row[2]=level.time;
 memcpy(row+1,&visible,4);a->observationTargets[t->sentientIndex]=(Cod1ObservationTarget){t->entity,t->serial};
 return 1;
}
/* live sight refresh */
static int query(C1ALCall*c,const cod1ActorLease_t*t,float*value){
 return ActorMapSightFraction(cod1Actors+1,t,level.time,250,value)||
        ActorMapScriptSight(c,t,250,value,NULL,0);
}
enum { V_NUMBER=2, GSC_ACTOR_LOOK_RESULT_BOOL=5, GSC_ACTOR_LOOK_RESULT_FLOAT=7 };
typedef struct {unsigned kind,boolean,vector_bits[3];} Reply;
static int actor_look_current(const int*l){return *l;}
static int state_entity_live(int r,const Ref*ref){return ref->generation?r:0;}
static int unpack(Reply reply,int r,int l,float*out){
 struct {Ref argument;} q={{1,8,2}};
 struct {int kind;float number;} value={0};
 /* decode */
 if(value.kind!=V_NUMBER)return 0;
 *out=value.number;
 return 1;
invalid:
 return 0;
}
typedef struct {int frame,gameFrame,tick,done,open;} C1FaceFrame;
typedef struct {int pendingMuzzle,phase;} C1ActorPoseRead;
typedef struct {
 const C1ALCall*script;const C1ActorPoseRead*prior;int update,initial,now,frame;
 cod1ActorLease_t observer;
} C1ActorSight;
static int phase;
static int ActorPoseReadAllowed(const C1GARecord*r,int now,const C1ActorPoseRead*p){
 return p&&p->phase==phase&&r->tick==now-50;
}
static int ActorMapPoseCommitted(const cod1ActorLease_t*l,const C1FaceFrame*f){
 return l->serial==42&&f->done&&!f->open;
}
/* observer pose */
static void observer(void){
 C1ALCall c={0};
 C1ActorPoseRead read={0,77};
 C1ActorSight s={&c,&read,0,0,272000,5436};
 C1GARecord r={15,16,271950};
 C1FaceFrame f={5422,5435,271950,1,0};
 phase=77;s.observer.serial=42;
 assert(ActorSightObserverPose(&s,&f,&r));
#define NO_PRIOR(op) do{C1ActorSight a=s;C1GARecord b=r;C1FaceFrame h=f;op;assert(!ActorSightObserverPose(&a,&h,&b));}while(0)
 NO_PRIOR(a.script=NULL);NO_PRIOR(a.initial=1);NO_PRIOR(a.update=1);
 NO_PRIOR(a.observer.serial++);NO_PRIOR(a.prior=NULL);NO_PRIOR(h.frame=0);
 NO_PRIOR(h.gameFrame++);NO_PRIOR(h.gameFrame--);NO_PRIOR(h.tick--);
 NO_PRIOR(b.tick--);NO_PRIOR(b.tick=h.tick-=50);
 NO_PRIOR(h.done=0);NO_PRIOR(h.open=1);NO_PRIOR(a.now--);
 NO_PRIOR(read.pendingMuzzle=1);read.pendingMuzzle=0;
 NO_PRIOR(phase++);phase--;
 assert(ActorSightObserverPose(&s,&f,&r));
 f.tick=r.tick=s.now;f.gameFrame=s.frame;
 assert(!ActorSightObserverPose(&s,&f,&r));
 s.prior=NULL;s.script=NULL;s.update=1;
 assert(ActorSightObserverPose(&s,&f,&r));
 NO_PRIOR(h.gameFrame--);NO_PRIOR(h.tick--);NO_PRIOR(b.tick--);
#undef NO_PRIOR
 puts("PASS CanSee pre-STEP observer, changed owner and phase, independent same-frame perception");
}
static void refresh(void){
 int count=0;
 observer();
 for(unsigned j=0;j<4;j++)for(mode=0;mode<=30;mode++){
  cod1ActorLease_t l={{7,557,3},33,1,1,1},t={{7,j?598:0,9},92,j,0,j?1:2};
  GscActorLookRequest q={level.time,GSC_ACTOR_LOOK_CAN_SEE,l.entity,t.entity,15,16},copy=q;
  C1ALCall c={l,level.time,0,0,0,0,1,0,&q,&copy,sizeof(copy)};
  cod1ActorRecord_t*a=cod1Actors+1;
  Cod1ObservationTarget*b=a->observationTargets+j;
  uint32_t*row=a->observations.row[j].word;
  int ok=mode==0||mode==4||mode==29||mode==30;
  float prior=.75f,out=-2.0f;
  if(j==1)continue;
  memset(a,0,sizeof(*a));*b=(Cod1ObservationTarget){t.entity,t.serial};
  issued=cod1Sight=cod1TargetScan=cod1PlacedInitBusy=cod1ControllerOperation.busy=0;
  cod1SpawnControllerScope.active=cod1PlacedControllerScope.active=0;
  cod1GenericMapOwner.program=1;cod1GenericActors[1].catalog=16;
  row[2]=level.time-250;memcpy(row+1,&prior,4);
  assert(query(&c,&t,&out)&&out==prior&&!issued);
  row[2]--;out=-2.0f;
  switch(mode){
   case 10:row[2]=level.time+1;break;
   case 11:row[1]=0x7fc00000;break;
   case 12:b->serial++;break;
   case 13:b->owner.generation++;break;
   case 14:q.method=copy.method=1;break;
   case 15:q.now_ms=copy.now_ms=level.time-1;break;
   case 16:q.runtime_identity=copy.runtime_identity=44;break;
   case 17:q.catalog_identity=copy.catalog_identity=99;break;
   case 18:q.entity.slot=copy.entity.slot=42;break;
   case 19:q.argument.generation=copy.argument.generation=11;break;
   case 20:cod1Sight=1;break;
   case 21:cod1TargetScan=1;break;
   case 22:cod1PlacedInitBusy=1;break;
   case 23:cod1SpawnControllerScope.active=1;break;
   case 24:cod1PlacedControllerScope.active=1;break;
   case 25:cod1GenericMapOwner.program=0;break;
   case 26:c.sourceOwned=1;break;
   case 27:c.mapCommand=1;break;
   case 28:c.poseRead=1;break;
   case 29:memset(row,0,16*4);memset(b,0,sizeof(*b));break;
   case 30:memset(b,0,sizeof(*b));row[2]=level.time;break;
  }
  assert(query(&c,&t,&out)==ok&&!c.mapEye);
  if(ok){
   assert(out==(mode==4?0.0f:.375f)&&row[2]==level.time&&issued==1);
   out=-1;assert(query(&c,&t,&out)&&out==(mode==4?0.0f:.375f)&&issued==1);
  }else assert(out==-2&&issued==(mode>=3&&mode<=9));
  count++;
 }
 assert(count==93);
 puts("PASS CanSee 93 direct sight cases, cache expiry, fresh and reused targets, zero sight and owner changes");
}
int main(void){
 refresh();
 int count=0,current=0;
 int ages[]={-1,0,1,50,249,250,251,999,2000,2001,5000};
 int budget[]={-1,0,1,250,2000,2001,INT32_MAX};
 float samples[]={0,.25f,.33333334f,.99999f,1,-1,1.00001f,INFINITY,-INFINITY,NAN};
 cod1ActorRecord_t a={0};
 for(int i=0;i<4;i++)for(int stamp=0;stamp<=5000;stamp+=5000)
 for(int k=0;k<11;k++)for(int j=0;j<7;j++)for(int m=0;m<10;m++){
  cod1ActorLease_t t={{23,0,111},10001,i};
  Cod1ObservationTarget b={t.entity,t.serial};
  Reply reply={GSC_ACTOR_LOOK_RESULT_FLOAT,0};
  uint32_t *w=a.observations.row[i].word;
  int now=stamp+ages[k],latency=budget[j];
  float f=samples[m],out=-7;
  int valid=m<5;
  int fresh=valid&&stamp&&ages[k]>=0&&ages[k]<=latency&&((int64_t)stamp+latency<=INT32_MAX);
  a.observationTargets[i]=b;w[0]=!valid;w[2]=stamp;
  memcpy(w+1,&f,4);memcpy(reply.vector_bits,&f,4);
  assert(ActorMapSightFraction(&a,&t,now,latency,&out)==fresh);
  assert(fresh?out==f:out==-7);
  current+=fresh;
  out=-7;
  assert(unpack(reply,1,1,&out)==valid&&(valid?out==f:out==-7));
  assert(!unpack(reply,0,1,&out)&&!unpack(reply,1,0,&out));
  reply.kind=GSC_ACTOR_LOOK_RESULT_BOOL;assert(!unpack(reply,1,1,&out));
  reply.kind=GSC_ACTOR_LOOK_RESULT_FLOAT;reply.boolean=1;assert(!unpack(reply,1,1,&out));
  reply.boolean=0;reply.vector_bits[1]=1;assert(!unpack(reply,1,1,&out));
  reply.vector_bits[1]=0;reply.vector_bits[2]=1;assert(!unpack(reply,1,1,&out));
  t.serial++;assert(!ActorMapSightFraction(&a,&t,now,latency,&out));
  t.serial--;t.entity.generation++;assert(!ActorMapSightFraction(&a,&t,now,latency,&out));
  t.entity.generation--;t.sentientIndex=4;assert(!ActorMapSightFraction(&a,&t,now,latency,&out));
  count++;
 }
 assert(count==6160&&current);
 printf("PASS CanSee %d cache and VM cases, %d current\n",count,current);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    combat = (GAME / "gsc_host/g_cod1_actor_map_combat.inc").read_text(encoding="utf-8")
    vm = (GAME / "cod1_gsc/gsc_vm_r232_actor_look.inc").read_text(encoding="utf-8")
    start = combat.index("static int ActorMapSightFraction(")
    read = combat[start:combat.index("\n}", start) + 2]
    decode = vm.rsplit("if(kind==GSC_ACTOR_LOOK_CAN_SEE){\n", 1)[1]
    decode = decode.split("    }else if(kind==GSC_ACTOR_LOOK_CAN_SHOOT||", 1)[0]
    code = CHECK.replace("/* read observation */", read).replace("/* decode */", decode)
    sight = (ROOT / "src/game/gsc_host/g_cod1_actor_spawn_sight.inc").read_text(encoding="utf-8")
    binding = (GAME / "gsc_host/g_cod1_actor_observation.inc").read_text(encoding="utf-8")
    def function(text, name):
        start = text.index("static int " + name + "(")
        return text[start:text.index("\n}", start) + 2]
    code = code.replace("/* live sight owner */", function(binding, "ActorVisibilityBinding") + "\n" +
                        function(sight, "ActorScriptSightOwner"))
    code = code.replace("/* live sight refresh */", function(sight, "ActorMapScriptSight"))
    code = code.replace("/* observer pose */", function(sight, "ActorSightObserverPose"))
    sampled = function(sight, "ActorSightSample")
    assert "ActorPoseReadBegin(&ref,o->now,&observerPrior)" in sampled
    assert "ActorSightCurrent,o,o->prior)" in sampled
    assert "c->poseRead==o->prior" in function(sight, "ActorSightTagOwned")
    assert "!ActorSightObserverPose(o,c,r)" in function(sight, "ActorSightSame")
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
