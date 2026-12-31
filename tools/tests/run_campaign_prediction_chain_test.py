"""Link a synthetic prediction, notetrack handoff and playback across GSC modules.

Run the production VM and Actor method dispatcher, sparse clock and journal.
A test host supplies a private frame, DObj, marker clip and clear capsule
traces. The actual solver computes the displacement and loss of ground.
The independent controller/session test covers admission. Pass --archive
with the local PK3 containing animscripts/predict.gsc to exercise the full
installed module, including its actual computed playback handlers.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile
import zipfile

from run_campaign_prediction_reserve_test import actor, source as fixture
from run_campaign_script_chain_test import CAMPAIGN, HOST, CHECK, WORLD, stage

DRIVER = r"""
static int command(void*u,const GscDamageRequest*q,GscDamageGate g,uintptr_t token){abort();return 0;}
static int shot_request(void*u,const GscShotRequest*q,GscShotGate g,uintptr_t token,char*e,size_t n){abort();return 0;}
extern int prediction_move;
static void exercise(int stack,int composed){
 Trial t;
 start(&t,stack,composed,
  "main(){e=getent(\"actor\",\"targetname\");"
  "level thread shared\\listener::capture(e);e BeginPrediction();"
  "shared\\helper::sample(e);"
  "pause=e PredictAnim(1);if(pause)shared\\record::emit(11);"
  "level waittill(\"forwarded\",k);if(k==\"test_marker\")shared\\record::emit(13);"
  "done=e PredictAnim(1);if(!done)shared\\record::emit(14);"
  "level thread shared\\listener::support(e);e PredictOriginAndAngles();"
  "if(e getGroundEntType()==\"none\")shared\\record::emit(21);"
  "e EndPrediction();wait .05;level notify(\"cleanup\");shared\\helper::play(e);}",
  "support(e){level endon(\"cleanup\");e waittill(\"groundEntChanged\");if(e getGroundEntType()==\"world\")shared\\record::emit(22);}"
  "capture(e){e waittill(\"saved\",name);shared\\record::emit(12);level notify(\"forwarded\",name);}",
  "sample(e){if(e getGroundEntType()==\"world\")shared\\record::emit(1);"
  "if(e getHitEntType()==\"world\")shared\\record::emit(2);"
  "if(e getHitYaw()==90)shared\\record::emit(3);if(e isDeflected())shared\\record::emit(4);}"
  "play(e){v=e PredictAnim(0);if(!v)shared\\record::emit(15);}");
 bucket(&t,50);bucket(&t,100);
 int expected[]={1,2,3,4,11,12,13,14,21,22,15};
 int count=prediction_move?11:9;
 if(!prediction_move)expected[8]=15;
 for(int i=0;i<count;i++)expect(&t,i,expected[i]);
 prediction_finish();
 finish(&t,count);
}
int main(void){
 for(prediction_move=0;prediction_move<=1;prediction_move++)
  for(int stack=0;stack<=1;stack++)for(int composed=0;composed<=1;composed++)exercise(stack,composed);
 puts("PASS prediction chain: two interpreters, two bootstrap paths, contacts, note, waittill relay, stationary and moving, ground, rollback and silent playback");
 return 0;
}
"""

BRIDGE = r"""
static GscRuntime *machine;
static int (*witness)(void*);
static void *token;
static const GscActorMethodRequest*active;
static unsigned notes,checks;
static unsigned char cod1ActorByEntity[MAX_GENTITIES];
static int ActorLocomotionReady(uint64_t epoch){return cod1GenericEpoch==epoch&&cod1GenericReceipt!=0;}
static int ActorDObjSummaryValid(const cod1DObjSummary_t*m,uint32_t count){
 return m->topologySerial==321&&m->modelCount==1&&count==1;
}
static int traces,groundWake,live;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static int cod1EntityActive=1;
static unsigned char cod1EntityRetired[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
static int cod1EntityLinkBusy;
typedef struct {GscEntityRef owner,parent;} C1EntityLink;
static C1EntityLink cod1EntityLinks[MAX_GENTITIES];
vmCvar_t g_gravity;
int G_Cod1EntitySameAllocation(const GscEntityRef*e){
 return e->slot<ENTITYNUM_WORLD&&e->epoch==cod1EntityEpoch&&e->generation&&
         (!level.num_entities||(e->slot<(unsigned)level.num_entities&&g_entities[e->slot].inuse&&
            g_entities[e->slot].s.number==(int)e->slot&&!cod1EntityRetired[e->slot]))&&
        e->generation==cod1EntityGeneration[e->slot];
}
static int ActorPredictionBodyRead(const GscEntityRef*);
int G_Cod1NavigationWorldBegin(unsigned mask,uint64_t*receipt){
 GscEntityRef body={77,142,3};
 assert(ActorPredictionBodyRead(&body));
 body.slot=46;assert(!ActorPredictionBodyRead(&body));
 body.slot=142;++body.epoch;assert(!ActorPredictionBodyRead(&body));--body.epoch;
#define STALE_SWEEP(field) do{++(field);assert(!ActorPredictionBodyRead(&body));--(field);}while(0)
 STALE_SWEEP(cod1GenericMapOwner.program);STALE_SWEEP(cod1GenericMapOwner.early);
 STALE_SWEEP(cod1LocoResources.revision);STALE_SWEEP(cod1LocoResources.epoch);
 STALE_SWEEP(cod1ActorReserve.treeRevision);STALE_SWEEP(cod1ActorReserve.frame);
 STALE_SWEEP(cod1ActorReserve.lease.serial);STALE_SWEEP(cod1ActorReserve.revoked);
#undef STALE_SWEEP
 assert(!live&&mask==0x2820011);live=1;*receipt=31;return 1;
}
int G_Cod1NavigationWorldCurrent(uint64_t receipt){assert(live&&receipt==31);return 1;}
void G_Cod1NavigationWorldEnd(uint64_t receipt){assert(live&&receipt==31);live=0;}
int trap_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t*q,trace_t*t){
 assert(live&&q->passEntity[0]==46&&(q->contentsMask==0x2820011||q->contentsMask==0x820011));
 ++traces;memset(t,0,sizeof(*t));
 t->fraction=1;t->entityNum=ENTITYNUM_NONE;memcpy(t->endpos,q->end,12);
 return COD1_SPATIAL_OK;
}
C1PredictionNodes G_Cod1GamePredictionNodes(const GscActorMethodRequest*q,uint64_t fr,void*context,const float*p){
 C1PredictionNodes unused={0};abort();return unused;
}
int G_Cod1GamePredictionLive(const GscActorMethodRequest*q,uint64_t fr,void*context,const C1PredictionStamp*stamp){
 GscEntityRef body={77,142,3};assert(!ActorPredictionBodyRead(&body));
 assert(q==active&&fr==frame&&context==token&&checks==1&&!stamp);
 return witness(token);
}
int G_Cod1GamePredictionGround(const GscActorMethodRequest*q,uint64_t fr,void*context,int commit){
 assert(q==active&&fr==frame&&context==token&&checks==1&&!live&&!groundWake);
 if(commit){
  assert(cod1Actors->defaults.lifeWords[6]==2047&&g_entities[46].s.groundEntityNum==ENTITYNUM_NONE);
  ++groundWake;
 }
 return gsc_runtime_actor_ground(machine,q,witness,token,commit);
}
int G_Cod1GamePredictionCurrent(const GscActorMethodRequest*q,uint64_t fr,void*context){
 assert(q==active&&fr==frame&&context==token&&!checks);
 ++checks;
 return witness(token);
}
int G_Cod1GamePredictionNote(const GscActorMethodRequest*q,uint64_t fr,void*context,
 unsigned count,const char*event,const char*payload){
 assert(active==q&&fr==frame&&context==token&&checks==1&&count==1);
 assert(notes<2&&!strcmp(event,"saved")&&!strcmp(payload,notes?"end":"test_marker"));
 ++notes;
 return gsc_runtime_actor_method_note(machine,q,witness,token,count,event,payload);
}
int G_Cod1ActorPathRead(const GscEntityRef*e,cod1ActorPathView_t*out){
 if(!ActorRefEqual(e,&r->lease.entity))return 0;
 memset(out,0,sizeof(*out));out->lease=r->lease;return 1;
}
static uint32_t supportFlags;
int G_Cod1ContactFlags(const GscEntityRef*e,uint32_t*flags){
 assert(e->slot==414&&G_Cod1EntitySameAllocation(e));
 *flags=supportFlags;return 1;
}
"""
GAME = r"""
/* Ground sampling must see the previous slot even when its allocation has gone away.
 * Replacing it by NONE in advance turns an 18-unit probe into a quarter-unit probe. */
typedef struct {int calls,support,refuse;float depth;} SupportTrace;
static int sampleSupport(void*data,const float*x,const float*y,const float*mins,const float*maxs,
                        int pass,unsigned mask,C1APTrace*t){
 SupportTrace *w=data;
 assert(pass==46&&mask==0x2820011);
 memset(t,0,sizeof(*t));
 t->fraction=1;t->entity=2047;memcpy(t->end,y,12);
 if(!w->calls++){
  w->depth=x[2]-y[2];
  if(w->refuse)return 0;
  if(w->support!=2047&&w->depth>8){
   t->fraction=8.f/w->depth;t->entity=(uint16_t)w->support;t->normal[2]=1;
   t->end[2]=x[2]-8;
  }
 }
 return 1;
}
static void sampleTransition(C1ActorReserveFields*prior){
 const C1ActorReserveFields saved=*prior;
 const unsigned char*life=prior->image+0x10;
 unsigned self=C1APU(life,0x3c);
 const unsigned targets[]={2046,2047,477};
 int ground;
 for(unsigned phys=1;phys<=2;phys++)for(unsigned i=0;i<3;i++){
  SupportTrace tr={0};
  C1PredictionStep step={0};
  tr.support=(int)targets[i];
  step.motion.physics=phys;
  assert(ActorPredictionSolve(&step,life,prior->origin,0,800,0,sampleSupport,&tr,NULL,NULL));
  assert(tr.calls&&tr.depth==18.25f&&step.changed&&step.ground==targets[i]);
  assert(C1APU(step.move.physics,0xf0)==2047);
  assert(ActorMovementContacts(&step,prior,31));
  assert(ActorMapReplacementSupport(prior,&step,31));
  assert(!ActorMapReplacementSupport(prior,&step,0));
  C1PredictionStep bad=step;
  bad.changed=0;assert(!ActorMapReplacementSupport(prior,&bad,31));
  bad=step;bad.ground=C1APS(life,0x18);assert(!ActorMapReplacementSupport(prior,&bad,31));
  for(unsigned m=0;m<=5;m++)if(m!=1&&m!=2){
   bad=step;bad.motion.physics=m;assert(!ActorMapReplacementSupport(prior,&bad,31));
  }
  assert(ActorMovementGround(&step,self,&ground));
  assert(ground==(i==0?ENTITYNUM_WORLD:i==1?ENTITYNUM_NONE:477));
  if(i==2){
   cod1EntityGeneration[477]++;
   assert(!ActorMovementGround(&step,self,&ground));
   cod1EntityGeneration[477]--;
  }
  assert(!memcmp(prior,&saved,sizeof(saved)));
 }
 {
  C1ActorReserveFields early=saved;
  SupportTrace tr={0,2046};
  C1PredictionStep step={0};
  C1APSetS(early.image+0x10,0x18,2047);
  step.motion.physics=2;
  assert(ActorPredictionSolve(&step,early.image+0x10,early.origin,0,800,0,sampleSupport,&tr,NULL,NULL));
  assert(tr.calls&&tr.depth==.5f&&step.ground==2047&&!step.changed);
 }
}
static void releasedSupport(void){
 const int oldTime=level.time,oldCount=level.num_entities;
 const unsigned slot=414;
 gentity_t*t=g_entities+slot,*e=g_entities+46;
 const gentity_t saved=*t,actor=*e;
 C1ActorReserveFields prior={0};int released=-1;
 unsigned char*life=prior.image+0x10;
 ActorReserveTransfer(&prior,r,0);
 level.num_entities=ENTITYNUM_WORLD;level.time=900;
 const gentity_t replacement=g_entities[477];
 g_entities[477].inuse=1;g_entities[477].s.number=477;
 cod1EntityGeneration[slot]=17;cod1EntityGeneration[477]=81;
 t->s.number=slot;t->inuse=qtrue;t->r.linked=qtrue;t->classname="script_brushmodel";
 e->s.groundEntityNum=slot;C1APSetS(life,0x18,slot);
 assert(ActorContactBind(slot,&prior.contacts.ground));
 for(int i=1;i<=8;i++)assert(ActorMapSupportInput(&prior,e,900,i,&released)&&!released);
 memset(t,0,sizeof(*t));t->classname="freed";t->freetime=900;
 assert(!ActorContactCurrent(slot,&prior.contacts.ground));
 for(int i=-1;i<=9;i++){
  int ok=ActorMapSupportInput(&prior,e,900,i,&released);
  if(i==1||i==2||i==3||i==4||i==7)assert(ok&&released);else assert(!ok);
 }
 sampleTransition(&prior);
 #define REJECT(field,x) do { (field)=(x);assert(!ActorMapSupportInput(&prior,e,900,4,&released)); } while(0)
 REJECT(t->freetime,850);REJECT(t->freetime,950);t->freetime=900;
 REJECT(level.time,950);level.time=900;
 REJECT(level.num_entities,slot);level.num_entities=ENTITYNUM_WORLD;
 REJECT(t->classname,"script_brushmodel");REJECT(t->classname,NULL);t->classname="freed";
 REJECT(t->inuse,1);t->inuse=0;REJECT(t->r.linked,1);t->r.linked=0;
 REJECT(t->s.number,slot);t->s.number=0;
 REJECT(e->s.groundEntityNum,477);e->s.groundEntityNum=slot;
 REJECT(prior.contacts.ground.ref.slot,477);prior.contacts.ground.ref.slot=slot;
 REJECT(prior.contacts.ground.ref.epoch,78);prior.contacts.ground.ref.epoch=77;
 REJECT(prior.contacts.ground.ref.generation,16);prior.contacts.ground.ref.generation=17;
 REJECT(prior.contacts.ground.actorSerial,91);prior.contacts.ground.actorSerial=0;
 REJECT(cod1EntityRetired[slot],1);cod1EntityRetired[slot]=0;
 REJECT(cod1SentientByEntity[slot],2);cod1SentientByEntity[slot]=0;
 REJECT(cod1ActorByEntity[slot],2);cod1ActorByEntity[slot]=0;
 REJECT(cod1EntityGeneration[slot],18);
 t->inuse=1;t->s.number=slot;
 assert(!ActorMapSupportInput(&prior,e,900,4,&released));
 assert(!ActorMapFreedSupport(&prior,e,900));
 #undef REJECT
 g_entities[477]=replacement;
 *t=saved;*e=actor;level.time=oldTime;level.num_entities=oldCount;
 cod1EntityGeneration[slot]=cod1EntityGeneration[477]=0;
 static int printed;
 if(!printed++)puts("PASS released support, exact generation and free tick, movement modes, 18-unit depth and replacement ground");
}
static void supports(void){
 C1PredictionStep step={0};
 C1ActorReserveFields prior={0};
 unsigned char*life=prior.image+0x10;
 unsigned count=0;
 int ground;
 const unsigned self=r->lease.entity.slot;
 assert(self==46);
 C1APSetU(life,0x18,2046);
 C1APSetU(step.move.physics,0xf0,2047);
 step.motion.physics=1;
 for(unsigned slot=0;slot<=2047;slot++){
  if(slot<ENTITYNUM_WORLD)cod1EntityGeneration[slot]=slot==self?r->lease.entity.generation:11;
  step.ground=slot;step.changed=slot!=2046;
  C1APSetU(step.move.physics,0x18,slot);ground=-7;
  if(slot>=ENTITYNUM_WORLD&&slot<2046){
   assert(!ActorMovementContacts(&step,&prior,31)&&!ActorMovementGround(&step,self,&ground));
   assert(ground==-7);continue;
  }
  assert(ActorMovementContacts(&step,&prior,31));
  if(slot==self){
   assert(!ActorMovementGround(&step,self,&ground)&&ground==-7);
   assert(step.contacts.ground.actorSerial==r->lease.serial);
   assert(ActorMovementGround(&step,17,&ground)&&ground==46);
   ++r->lease.serial;assert(!ActorMovementGround(&step,17,&ground));--r->lease.serial;
  }else if(slot<ENTITYNUM_WORLD){
   assert(ActorMovementGround(&step,self,&ground)&&ground==(int)slot);
   assert(!step.contacts.ground.actorSerial&&step.contacts.ground.ref.generation==11);
   ++cod1EntityGeneration[slot];ground=-7;
   assert(!ActorMovementGround(&step,self,&ground)&&ground==-7);
   cod1EntityGeneration[slot]=0;
   assert(!ActorMovementContacts(&step,&prior,31));
  }else{
   assert(ActorMovementGround(&step,self,&ground)&&ground==(slot==2046?ENTITYNUM_WORLD:ENTITYNUM_NONE));
  }
  count++;
 }
 assert(count==ENTITYNUM_WORLD+2);
 cod1EntityGeneration[414]=13;step.ground=414;step.changed=1;
 C1APSetU(step.move.physics,0x18,414);
 assert(!ActorMovementContacts(&step,&prior,0));
 assert(ActorMovementContacts(&step,&prior,31)&&ActorMovementGround(&step,self,&ground)&&ground==414);
 {
  const cod1ActorRecord_t saved=*cod1Actors;
  const C1AIRecord turn=*cod1ActorImmediate;
  const gentity_t before=g_entities[self];
  GscActorMethodReply reply={0};
  ActorMovementWrite(r,&step,ground,0);
  assert(g_entities[self].s.groundEntityNum==414&&cod1Actors->defaults.lifeWords[6]==414);
  assert(cod1Actors->contacts.ground.ref.generation==13);
  supportFlags=0;
  assert(ActorContactType(414,&cod1Actors->contacts.ground,&reply));
  assert(reply.kind==GSC_ACTOR_METHOD_RESULT_CONTACT&&reply.integer==GSC_CONTACT_WORLD);
  supportFlags=0x4000;
  assert(ActorContactType(414,&cod1Actors->contacts.ground,&reply)&&reply.integer==GSC_CONTACT_OBSTACLE);
  ++cod1EntityGeneration[414];assert(!ActorContactType(414,&cod1Actors->contacts.ground,&reply));
  --cod1EntityGeneration[414];supportFlags=0;
  g_entities[self]=before;*cod1Actors=saved;*cod1ActorImmediate=turn;
 }
 prior.contacts=step.contacts;step.changed=0;C1APSetU(life,0x18,414);
 for(int i=1;i<=4;i++){
  step.motion.physics=i;
  assert(ActorMovementContacts(&step,&prior,i<3?31:0));
  assert(ActorMovementGround(&step,self,&ground)&&ground==414);
  cod1EntityGeneration[414]++;
  assert(!ActorMovementContacts(&step,&prior,31)||!ActorMovementGround(&step,self,&ground));
  cod1EntityGeneration[414]--;
  step.changed=1;assert(!ActorMovementContacts(&step,&prior,31));step.changed=0;
 }
 cod1EntityGeneration[self]=cod1EntityGeneration[414]=0;
 static int printed;
 if(!printed++)puts("PASS 2048 support slots, generation, Actor serial, ground publication and live contact flags");
}
static int moves,played,silent,modes;
int after_preload;
static float xyz[4][3],angles[4][3];
int animation_invoke(void*u,const GscActorAnimationRequest*q,char*why,size_t n,int(*current)(void*),void*ctx){
 assert(ActorRefEqual(&q->entity,&r->lease.entity)&&q->runtime_identity==r->runtime&&q->catalog_identity);
 assert(q->method==GSC_ACTOR_ANIMATION_ANIM_MODE&&modes<2&&G_Cod1ActorReserveSettled());
 int mode=ActorModeNumber(q->notify);
 assert(mode==(modes?0:8)&&current(ctx)==1&&moves==3);
 ++modes;
 return ActorModeStore(cod1Actors,mode);
}
int prediction_move,installed;
void prediction_start(GscRuntime*vm){
 static c1ar14Root_t root;
 static c1ab14Clip_t body;
 cod1ActorRecord_t*a=cod1Actors;
 machine=vm;notes=0;traces=groundWake=live=modes=moves=played=silent=0;
 memset(r,0,sizeof(*r));memset(nodes,0,sizeof(nodes));memset(&notify,0,sizeof(notify));
 memset(names,0,sizeof(names));memset(a,0,sizeof(*a));memset(&supplied,0,sizeof(supplied));
 supplied.epoch=77;supplied.generation=frame;supplied.session=9;
 a->nativeDataInitialized=a->dataInitialized=a->dobj.present=1;
 a->dobj.summary.topologySerial=321;a->dobj.summary.modelCount=1;
 float box[]={-15,-15,0,15,15,72};
 unsigned char*p=(unsigned char*)a->defaults.lifeWords;
 a->defaults.allocation.cell0120=1;a->nativeMode264=4;a->nativeData.entity.nativeEntityFlags=0x100f;
 g_entities[46].s.groundEntityNum=ENTITYNUM_WORLD;g_entities[46].r.linked=qtrue;
 g_entities[46].r.currentOrigin[2]=a->nativeData.entity.origin[2]=7;
 C1APSetU(p,0x3c,46);C1APSetU(p,0x48,50);C1APSetU(p,0x64,0x2820011);
 memcpy(p+0x4c,box,24);g_gravity.value=800;
 a->defaults.lifeWords[6]=2046;a->defaults.lifeWords[0xf0/4]=2046;
 a->defaults.lifeWords[0x100/4]=0xbf800000;
 ((unsigned char*)a->defaults.lifeWords)[0x105]=1;
 cod1ActorByEntity[46]=1;
 SetUp(1);
 supports();releasedSupport();
 r->runtime=cod1FaceFrames->runtime=bridge_runtime=gsc_runtime_instance_identity(vm);
 root.frames=root.serializedFrames=5;root.intervals=4;root.fps=20;
 /* Move off the support. A grounded, stationary clip takes the early
    return in C1APMoveInner and intentionally issues no trace. */
 root.flags=2;root.translationKeys=2;root.translationIndex[1]=4;
 root.translation[1][0]=16.f*prediction_move;
 root.magic=C1AR14_MAGIC;body.magic=C1AB14_MAGIC;root.bones=body.bones=1;
 cod1LocoResources.revision=41;cod1LocoResources.epoch=77;
 cod1LocoResources.leaf[1].root=&root;cod1LocoResources.leaf[1].body=&body;
 cod1LocoResources.leaf[1].metadata=&metadata;cod1LocoResources.frequency[1]=frequency[1];
}
int prediction_call(void*u,const GscActorMethodRequest*q,GscActorMethodReply*reply,
 char*error,size_t n,int(*current)(void*),void*ctx){
 assert(!active&&q&&q->runtime_identity==r->runtime&&!q->invalid_operands);
 assert(ActorRefEqual(&q->entity,&r->lease.entity));
 active=q;token=ctx;witness=current;checks=0;
 level.time=q->now_ms;
 if(q->method==GSC_ACTOR_PREDICT_ANIM&&!q->operand.notify&&G_Cod1ActorReserveSettled()){
  if(installed){
   assert(modes==1&&notes==(installed==1?2:0)&&silent==played&&played<3);
   /* Direct startup drains time zero. Composed startup leaves the note
      relay ready for the first bucket at host time 50. Both paths serve
      the subsequent 50 and 100 deadlines at host times 100 and 150. */
   assert(q->now_ms==(played?50*(1+played):50*(installed==1&&after_preload)));
   if(!silent){
    assert(nodes[1].phase==.125f&&notify.flags[1].cursor==0);
    assert(g_entities[46].r.currentOrigin[2]==7&&cod1Actors->defaults.lifeWords[6]==2046);
   }
   ++silent;
  }else{
   assert(nodes[1].phase==.125f&&notify.flags[1].cursor==0);
   assert(q->now_ms>=50&&notes==1&&traces==2*prediction_move&&groundWake==prediction_move);
   assert(g_entities[46].r.currentOrigin[2]==7&&cod1Actors->defaults.lifeWords[6]==2046);
   assert(g_entities[46].s.groundEntityNum==(prediction_move?ENTITYNUM_NONE:ENTITYNUM_WORLD));
  }
 }else if(q->method==GSC_ACTOR_PREDICT_ANIM&&!q->operand.notify){
  assert(installed==2&&moves<3&&!modes);
 }
 reply->kind=q->method==GSC_ACTOR_PREDICT_ANIM?GSC_ACTOR_METHOD_RESULT_INTEGER:GSC_ACTOR_METHOD_RESULT_VOID;
 const char*why=G_Cod1ActorPredictionInvoke(q,frame,ctx,reply);
 active=NULL;witness=NULL;token=NULL;
 if(why){snprintf(error,n,"%s",why);return 0;}
 if(q->method==GSC_ACTOR_LERP_POSITION){
  assert(installed&&played<3&&silent==played+1);
  assert(q->now_ms==(played?50*(1+played):50*(installed==1&&after_preload)));
  assert(!memcmp(xyz[played],g_entities[46].r.currentOrigin,12));
  assert(!memcmp(angles[played],g_entities[46].r.currentAngles,12));
  ++played;
 }
 if(q->method==GSC_ACTOR_PREDICT_ORIGIN_ANGLES){
  assert(moves<(installed?3:1));
  memcpy(xyz[moves],g_entities[46].r.currentOrigin,12);
  memcpy(angles[moves],g_entities[46].r.currentAngles,12);
  ++moves;
  assert(!live&&traces==2*moves*prediction_move&&groundWake==prediction_move);
  assert(g_entities[46].r.currentOrigin[2]==7-moves*moves*prediction_move);
  assert(cod1Actors->defaults.lifeWords[6]==2046+prediction_move);
  assert(!cod1Actors->alive&&cod1Actors->defaults.allocation.cell025c==4);
  assert(nodes[1].oldPhase==nodes[1].phase);
 }
 assert(checks==1);return 1;
}
void prepare_tick(int now){
 if(now==50&&after_preload&&installed==1){assert(!G_Cod1ActorReserveSettled()&&notes==1&&!modes);return;}
 c1XAnimTxn_t tx;
 assert(G_Cod1ActorReserveSettled()&&cod1Actors->nativeMode264==8);
 assert(C1XAnimStart(&tx,&o->tree)&&C1XAnimBegin(&tx,.05f)&&C1XAnimApply(&tx));
 ActorXAnimFrameMirror(r,&tx,0);
 ActorPredictionAdvance(r,o);
 C1XAnimDiscard(&tx);
 assert(nodes[1].oldPhase==nodes[1].phase);
 verify_owner(1);
}
int predicted_origin(void*u,const GscEntityRef*e,float*out,char*why,size_t n){
 assert(ActorRefEqual(e,&r->lease.entity));
 memcpy(out,g_entities[46].r.currentOrigin,12);return 1;
}
int predicted_angles(void*u,const GscEntityRef*e,float*out,char*why,size_t n){
 assert(ActorRefEqual(e,&r->lease.entity));
 memcpy(out,g_entities[46].r.currentAngles,12);return 1;
}
void prediction_finish(void){
 assert(!active&&G_Cod1ActorReserveSettled());
 if(installed){
  assert(notes==(installed==1?2:0)&&nodes[1].phase==.875f);
  assert(played==3&&silent==3&&modes==2&&moves==3&&cod1Actors->nativeMode264==0);
 }else assert(moves==1&&notes==1&&nodes[1].phase==.375f);
 verify_owner(1);
 ActorXAnimRetire(0);ActorReserveClear();machine=NULL;
}
"""

def driver(installed=False):
    text = CHECK[:CHECK.index("static void lifecycle(")]
    text = text.replace("{44, 541, 7}", "{77, 46, 3}").replace("{44,", "{77,")
    text = text.replace("void __cdecl G_Printf(const char *fmt,...) { (void)fmt; }", """
void prediction_start(GscRuntime*);
void prediction_finish(void);
int prediction_call(void*,const GscActorMethodRequest*,GscActorMethodReply*,char*,size_t,int(*)(void*),void*);
""")
    text = text.replace("    GscProgram*g=t->program;", """
    GscProgram*g=t->program;
    check(t,gsc_program_select_actor_method(g),"actor method profile");
""")
    text = text.replace("    if(composed){", """
    GscActorMethodHost host={NULL,prediction_call};
    check(t,gsc_runtime_select_actor_method(r,&host),"actor method host");
    prediction_start(r);
    if(composed){""")
    if installed:
        shared = text[:text.index("static int command(void*,")]
        shared += text[text.index("static void expect("):]
        relay = Path(__file__).with_name("campaign_prediction_relay.inc")
        return shared + relay.read_text(encoding="utf-8")
    return text + DRIVER


def physical():
    text = fixture().split("static void calendar_relay(void)")[0]
    start = text.index("static int interrupted;")
    end = text.index("static const c1XAnimTree_t*ActorMapTreeForLease(", start)
    text = text[:start]+text[end:]
    text = text.replace("static int cod1EntityReady=1,stale;", """
static int cod1EntityReady=1,stale;
static uint64_t bridge_runtime;
""").replace("if(runtime!=18||", "if(runtime!=bridge_runtime||")
    text = text.replace("static struct {const c1anm14Metadata_t*metadata[C1GA_COUNT];}cod1LocoResources;",
                        '#include "../qcommon/cod1_actor_bone14.h"\n'
                        '#include "../qcommon/cod1_actor_clock_ranges46.h"\n'
                        'typedef struct {uintptr_t lo,hi;} TurretClipExtent;\n' +
                        actor("locomotion_resources", "", "static void ActorLocomotionFree("))
    return "\n".join((
        text, BRIDGE, '#include "../qcommon/cod1_world_contact.h"',
        actor("locomotion_resources", "static uint64_t ActorPredictionResources(", "static int ActorLocomotionKernel46("),
        actor("reserve", "static int ActorContactBind(", "static int ActorContactType("),
        actor("locomotion_resources", "static const c1ar14Root_t*ActorLocomotionRoot(",
              "static const c1ab14Clip_t*ActorLocomotionBody("),
        "static const c1ar14Root_t*ActorMapMotionRoot(unsigned n){return n<C1GA_COUNT?cod1LocoResources.leaf[n].root:NULL;}",
        actor("locomotion_resources", '#include "../../qcommon/cod1_actor_general_root_interval14.h"',
              "static int MotionWireExitDistance("),
        actor("reserve", "static int ActorContactType(", "static void ActorReserveRetire("),
        actor("path_step", "/* Ground is also the previous-step scalar", "/* 52BE2, 61500."),
        GAME,
    ))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--archive", type=Path, help="Local game PK3 containing animscripts/predict.gsc")
    args = parser.parse_args()
    module = None
    if args.archive:
        with zipfile.ZipFile(args.archive) as z:
            info = z.getinfo("animscripts/predict.gsc")
            if not 0 < info.file_size < 32768:
                raise ValueError("unexpected module size")
            module = z.read(info)
        if b"\0" in module:
            raise ValueError("unexpected embedded NUL")
        print("predict.gsc sha256", sha256(module).hexdigest(), flush=True)
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "chain.c").write_text(driver(module is not None), encoding="utf-8")
        (path / "prediction.c").write_text(physical(), encoding="utf-8")
        (path / "world.c").write_text(WORLD, encoding="utf-8")
        includes = [flag for src in (CAMPAIGN / "src/game", HOST.parent)
                    for sub in ("", "gsc_host", "cod1_gsc") for flag in ("/I", src / sub)]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/DWIN32", "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        *includes, "chain.c", "prediction.c", "world.c",
                        "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "chain.exe"], cwd=path, input=module, check=True)


if __name__ == "__main__":
    main()
