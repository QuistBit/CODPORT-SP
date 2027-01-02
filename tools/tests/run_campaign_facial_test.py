"""Independent facial pose and dialog clip admission on x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#include "cod1_gsc/gsc_map_ordinary_source.h"
enum { C1GA_COUNT=12, GSC_ACTOR_ANIMATION_CLEAR=1, GSC_ACTOR_ANIMATION_SET=2,
       GSC_ACTOR_ANIMATION_PRONE_NODES=3, GSC_ACTOR_ANIMATION_ENTER_PRONE=4,
       GSC_ACTOR_ANIMATION_EXIT_PRONE=5, GSC_ACTOR_ANIMATION_UPDATE_PRONE=9,
       GSC_ACTOR_ANIMATION_ANIM_MODE=10,
       GSC_ACTOR_ANIMATION_FLAGGED_RESTART=6, GSC_ACTOR_ANIMATION_KNOB_ALL=7,
       GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART=11, GSC_ACTOR_ANIMATION_FLAGGED_ALL=12,
       GSC_ACTOR_ANIMATION_KNOB=14, GSC_ACTOR_INTERRUPT_POINT=15, GSC_ACTOR_ANIMATION_FLAGGED_KNOB=16,
       GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART=17, GSC_ACTOR_ANIMATION_KNOB_RESTART=19,
       GSC_ACTOR_ANIMATION_FLAGGED_SET=21, GSC_ACTOR_ANIMATION_FLAGGED_SET_RESTART=22 };
enum {GSC_ACTOR_ANIMATION_AIM_NODES=18,GSC_ACTOR_LOOK_AIM_AT_POS=100};
typedef struct {int method;} GscActorLookRequest;
typedef struct { unsigned ordinal; } Bound;
typedef struct { unsigned method; Bound animation[6]; unsigned scalar_bits[3]; char notify[80]; } GscActorAnimationRequest;
typedef struct {int map_path_main;} Task;
/* face step */
typedef struct { char name[64]; } C1ActorXAnimCommand;
#include "g_cod1_actor_read_phase.h"
typedef struct { unsigned actorIndex;struct {unsigned epoch;} entity; } Lease;
typedef struct { cod1ActorReadPhase_t phase;struct {Lease lease;}header;int scripted,frame,pendingMuzzle; } C1ActorPoseRead;
typedef struct {
 Lease lease;
 int now;const GscActorLookRequest*lookNodes;
 const C1ActorPoseRead*triggerPose;
 struct { unsigned instance; } view;
 GscActorAnimationRequest*q;
} C1ActorMapCommand;
typedef struct { unsigned frames,frequencyBits,flags,notes,identity; } C1MapClipRead;
typedef struct { struct { unsigned clientType,descendant,token; int cursor; } flag;
 unsigned registrationGeneration; } c1XAnimRow_t;
typedef struct { unsigned pending[C1GA_COUNT],pendingTick[C1GA_COUNT],generation[C1GA_COUNT]; } Notes;
typedef struct { Notes*notify;int tick; } C1GARecord;
static struct { unsigned parent,children; } cod1GenericDefinitions[C1GA_COUNT];
static struct { char name[24]; } cod1GenericNames[C1GA_COUNT];
static struct { unsigned tree; } cod1ActorXAnim[1];
static Notes notes;
static C1GARecord cod1GenericActors[1]={{&notes}};
static C1MapClipRead clip;
static c1XAnimRow_t row;
static const char*name="";
static int live=1,selected=1;
typedef struct { int current,alive;unsigned aimNodes154[6];struct {int frame,source;} mapPath;
 struct {int currentStack[2],mounted;} turretMount; } cod1ActorRecord_t;
enum { C1_POSE_DEATH_SIGHT=2,C1_POSE_DEATH_BLEND=3 };
static const GscActorAnimationRequest*endAim;
static int ActorMapDeathAimEnd(const Lease*l,const GscActorAnimationRequest*q){
 return !l->actorIndex&&q&&q==endAim&&q->method==GSC_ACTOR_ANIMATION_SET&&!q->notify[0];
}
typedef struct {int count,nextNote,done,open,frame,tick,gameFrame,identity;} C1FaceFrame;
static cod1ActorRecord_t cod1Actors[1];
static C1FaceFrame cod1FaceFrames[1]={{0,0,1,0,5,500,10,7}};
static struct {int time,framenum;} level={500,10};
static struct {int busy;}cod1ControllerAnimation;
static int wake;
static int stepSource=GSC_MAP_COMBAT;
static int ActorMapLookWake(const Lease*l,uint64_t identity,uint64_t frame,int kind,uint64_t serial){
 return wake&&l->actorIndex==0&&identity==7&&frame==5&&GscMapWakeSource(stepSource,kind)&&!serial;
}
static int wave,valid;
static int ActorMapFaceBound(unsigned i){return !i&&live;}
/* No manually suppressed clock in this fixture. */
static int ActorMapSuppressedDeath(const cod1ActorRecord_t*a,const C1FaceFrame*f){return 0;}
static int G_Cod1GscMapPathPartial(const Lease*l,int id,int f){return 0;}
int G_Cod1GscMapTriggerPhase(const cod1ActorReadPhase_t*p){return wave;}
static int ActorPoseReadAllowed(const C1GARecord*r,int now,const C1ActorPoseRead*p){
 return valid&&p->phase.now==now&&p->phase.previousTime==r->tick;
}
static int ActorMapFacialPose(const GscActorAnimationRequest*);
static int provider=1,clipAvailable=1;
static int ActorMapClipRead(unsigned,unsigned,C1MapClipRead*);
static int ActorFaceCommandCanStage(const C1GARecord*r,const GscActorAnimationRequest*q){
 return provider&&r==cod1GenericActors&&q->animation[0].ordinal==9;
}
static int ActorGenericBinding(const Bound*b,unsigned id);
/* blend clock */
typedef struct {
 C1ActorMapCommand*aimCommand;const C1ActorPoseRead*poseRead;Lease lease;
 int now,mapEye;struct {int tick;} eye;const void*source;unsigned entity;
} C1ALCall;
static C1ActorPoseRead previous;
static struct {void*readStage;size_t readBytes;} cod1ActorLookOperation;
static int settled=1,available=1,fieldStores;
static int G_Cod1ActorReserveSettled(void){return settled;}
static int pendingReads;
static int ActorPoseReadBeginMode(const void*entity,int now,C1ActorPoseRead*read,int pending){
 assert(pending==!cod1Actors->alive);
 if(pending){assert(cod1Actors->current);pendingReads++;}
 assert(entity&&now==500);*read=previous;return available;
}
static int ActorMapPathFields(C1ActorMapCommand*m){
 if(!ActorMapPathDispatch(m))return 0;
 ++fieldStores;return 1;
}
/* aim clocks */
static int ActorGenericBinding(const Bound*b,unsigned id){return id==3&&b->ordinal;}
static int ActorMapClipRead(unsigned n,unsigned epoch,C1MapClipRead*v){*v=clip;return clipAvailable&&n==9&&epoch==4;}
static const c1XAnimRow_t*C1XAnimGet(const unsigned*t,unsigned n){return selected?&row:NULL;}
static const char*ActorGenericName(const C1GARecord*r,unsigned n){return name;}
static int ActorMapPendingCommand(const cod1ActorRecord_t*a,const GscActorAnimationRequest*q){
 return !q&&a->current;
}
/* facial validation */

int main(void){
 C1ActorMapCommand m={0};
 GscActorAnimationRequest q={0};
 GscActorLookRequest look={GSC_ACTOR_LOOK_AIM_AT_POS};
 C1MapClipRead save;
 const unsigned n=9;
 unsigned pass=0,deny=0;
 m.q=&q;m.lease.entity.epoch=4;m.view.instance=3;m.now=500;
 {
  C1ActorPoseRead prior={0};C1FaceFrame*f=cod1FaceFrames;
  prior.header.lease=m.lease;prior.scripted=1;prior.frame=f->frame;
  prior.phase.now=m.now;prior.phase.previousTime=f->tick=cod1GenericActors[0].tick=450;
  prior.phase.gameFrame=level.framenum;--f->gameFrame;
  q.method=GSC_ACTOR_ANIMATION_SET;
  assert(!ActorMapBlendClock(&m));m.triggerPose=&prior;
  assert(!ActorMapBlendClock(&m));valid=wave=1;assert(ActorMapBlendClock(&m));
#define BAD(x,bad) do{unsigned char saved[sizeof(x)];memcpy(saved,&(x),sizeof(x));(x)=(bad);assert(!ActorMapBlendClock(&m));memcpy(&(x),saved,sizeof(x));}while(0)
  BAD(wave,0);BAD(valid,0);BAD(m.now,499);BAD(m.lookNodes,&look);
  BAD(f->open,1);BAD(f->done,0);BAD(f->count,1);BAD(f->nextNote,1);
  BAD(prior.phase.gameFrame,8);BAD(prior.phase.previousTime,440);
  BAD(prior.header.lease.entity.epoch,8);BAD(prior.frame,0);BAD(prior.scripted,0);
  BAD(q.method,GSC_ACTOR_ANIMATION_FLAGGED_RESTART);BAD(q.notify[0],'x');
  prior.phase.generation=f->frame+1;
  {
   cod1ActorRecord_t*owner=cod1Actors;
   owner->mapPath.source=GSC_MAP_CUSTOM;owner->turretMount.currentStack[0]=4;
   prior.pendingMuzzle=ActorMapPriorBlendMode(owner,&q,0);
   assert(prior.pendingMuzzle==C1_POSE_DEATH_SIGHT&&!ActorMapBlendClock(&m));
   assert(ActorMapPriorBlendMode(owner,&q,1)==1);
   endAim=&q;
   assert(ActorMapPathDispatch(&m)==prior.phase.generation);
   BAD(q.method,GSC_ACTOR_ANIMATION_CLEAR);BAD(q.notify[0],'x');BAD(m.lookNodes,&look);
   BAD(valid,0);BAD(wave,0);BAD(prior.phase.previousTime,440);
   endAim=NULL;assert(!ActorMapPathDispatch(&m));
   owner->mapPath.source=2;assert(ActorMapPriorBlendMode(owner,&q,0)==1);
   *owner=(cod1ActorRecord_t){0};prior.pendingMuzzle=0;
   puts("PASS pending custom aim release checks the closed tree and command again");
  }
  q.method=GSC_ACTOR_ANIMATION_FLAGGED_ALL;
  q.animation[0].ordinal=n;q.animation[1].ordinal=1;
  strcpy(q.notify,"bodyTransition");
  assert(!ActorMapBlendClock(&m));
  cod1Actors[0].mapPath.frame=f->frame;
  assert(ActorMapPathDispatch(&m)==prior.phase.generation);
  BAD(q.notify[0],0);BAD(q.animation[1].ordinal,n);BAD(q.animation[1].ordinal,C1GA_COUNT);
  BAD(q.animation[0].ordinal,0);BAD(q.animation[0].ordinal,C1GA_COUNT);
  BAD(notes.pending[n],1);BAD(notes.pendingTick[n],450);BAD(wave,0);BAD(m.lookNodes,&look);
  BAD(prior.phase.previousTime,400);BAD(f->open,1);
  --prior.phase.generation;assert(!ActorMapPathDispatch(&m));++prior.phase.generation;
  --prior.frame;assert(!ActorMapPathDispatch(&m));++prior.frame;
  q.method=GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART;
  assert(ActorMapPathDispatch(&m)==prior.phase.generation);
  memset(q.notify,'x',sizeof(q.notify));assert(!ActorMapPathDispatch(&m));
  /* All eleven body methods share one prior pose. A true command still
   * needs the matching root and notification shape for its method. */
  for(unsigned method=1;method<=22;method++)for(unsigned flags=0;flags<4;flags++){
   int all=method==7||method==11||method==12||method==17;
   int named=method==6||method==11||method==12||method==16||method==21||method==22;
   int plain=method==1||method==14||method==19;
   int expect=(plain||all||named)&&flags==(unsigned)(all+2*named);
   memset(&q,0,sizeof(q));q.method=method;q.animation[0].ordinal=n;
   if(flags&1)q.animation[1].ordinal=1;
   if(flags&2)strcpy(q.notify,"done");
   assert(!!ActorMapTriggerPathEdit(&m,cod1GenericActors)==expect);
   if(expect){
    assert(ActorMapPathDispatch(&m)==prior.phase.generation);
    BAD(wave,0);BAD(cod1Actors[0].mapPath.frame,0);BAD(notes.pending[n],1);BAD(notes.pendingTick[n],450);
   }
  }
  puts("PASS 88 method, root and notification combinations in a trigger wave");
  memset(&q,0,sizeof(q));q.method=GSC_ACTOR_INTERRUPT_POINT;
  assert(!ActorMapTriggerPathEdit(&m,cod1GenericActors));
  assert(ActorMapPathDispatch(&m)==prior.phase.generation);
  BAD(q.notify[0],'x');BAD(m.lookNodes,&look);BAD(valid,0);BAD(wave,0);
  BAD(prior.phase.previousTime,400);BAD(prior.phase.gameFrame,8);
  BAD(prior.header.lease.entity.epoch,8);BAD(f->open,1);BAD(f->count,1);BAD(f->nextNote,1);
  BAD(cod1Actors[0].mapPath.frame,f->frame-1);
  for(unsigned i=0;i<6;i++)BAD(q.animation[i].ordinal,n);
  for(unsigned i=0;i<3;i++)BAD(q.scalar_bits[i],1);
  --prior.phase.generation;assert(!ActorMapPathDispatch(&m));++prior.phase.generation;
  assert(ActorMapPathDispatch(&m)==prior.phase.generation&&f->tick==450&&cod1GenericActors[0].tick==450);
  puts("PASS no-argument interrupt on the closed combat pose and current trigger generation");
  {
   C1ActorPoseRead sampled;
   C1ALCall c={0};
   previous=prior;
   m.triggerPose=NULL;q.method=GSC_ACTOR_ANIMATION_AIM_NODES;cod1Actors->alive=1;
   assert(ActorMapPathFieldsAtClock(&m)&&!m.triggerPose&&fieldStores==1);
   wave=0;assert(!ActorMapPathFieldsAtClock(&m)&&!m.triggerPose);wave=1;
   settled=0;assert(!ActorMapPathFieldsAtClock(&m)&&!m.triggerPose);settled=1;
   available=0;assert(!ActorMapPathFieldsAtClock(&m)&&!m.triggerPose);available=1;
   previous.phase.generation--;assert(!ActorMapPathFieldsAtClock(&m));previous=prior;
   q.scalar_bits[0]=1;assert(!ActorMapPathFieldsAtClock(&m));q.scalar_bits[0]=0;
   cod1Actors->alive=0;assert(!ActorMapPathFieldsAtClock(&m));cod1Actors->alive=1;
   q.notify[0]='x';assert(!ActorMapPathFieldsAtClock(&m));q.notify[0]=0;
   assert(fieldStores==1&&!m.triggerPose);
   q.method=GSC_ACTOR_ANIMATION_ANIM_MODE;strcpy(q.notify,"gravity");
   assert(ActorMapPathFieldsAtClock(&m)&&!m.triggerPose&&fieldStores==2);
   wave=0;assert(!ActorMapPathFieldsAtClock(&m));wave=1;
   cod1Actors->alive=0;assert(!ActorMapPathFieldsAtClock(&m));cod1Actors->alive=1;
   q.scalar_bits[0]=1;assert(!ActorMapPathFieldsAtClock(&m));q.scalar_bits[0]=0;
   q.animation[1].ordinal=n;assert(!ActorMapPathFieldsAtClock(&m));q.animation[1].ordinal=0;
   --cod1Actors->mapPath.frame;assert(!ActorMapPathFieldsAtClock(&m));++cod1Actors->mapPath.frame;
   assert(!m.triggerPose&&fieldStores==2&&f->tick==450&&cod1GenericActors->tick==450);
   memset(&q,0,sizeof(q));q.method=GSC_ACTOR_ANIMATION_AIM_NODES;
   m.q=NULL;m.lookNodes=&look;c.lease=m.lease;c.source=&look;c.aimCommand=&m;c.mapEye=2;c.now=500;c.eye.tick=450;
   assert(ActorMapAimBindPose(&c,&sampled)&&c.poseRead==&sampled&&m.triggerPose==&sampled);
   assert(cod1ActorLookOperation.readStage==&sampled&&cod1ActorLookOperation.readBytes==sizeof(sampled));
   assert(ActorMapPathDispatch(&m)==prior.phase.generation&&ActorMapAimClockCurrent(&c,450));
   BAD(wave,0);BAD(valid,0);BAD(look.method,0);BAD(cod1Actors->alive,0);BAD(cod1Actors->mapPath.frame,0);
   BAD(sampled.header.lease.entity.epoch,8);BAD(sampled.phase.previousTime,440);BAD(f->open,1);
   BAD(f->nextNote,1);BAD(f->done,0);BAD(f->count,1);BAD(m.q,&q);
   c.poseRead=&previous;assert(!ActorMapAimClockCurrent(&c,450));c.poseRead=&sampled;
   c.eye.tick=500;assert(!ActorMapAimClockCurrent(&c,500));c.eye.tick=450;
   c.lease.entity.epoch++;assert(!ActorMapAimClockCurrent(&c,450));c.lease=m.lease;
   c.source=NULL;assert(!ActorMapAimClockCurrent(&c,450));c.source=&look;
   --sampled.phase.generation;assert(!ActorMapPathDispatch(&m));++sampled.phase.generation;
   assert(ActorMapPathDispatch(&m)==prior.phase.generation&&f->tick==450&&cod1GenericActors->tick==450);
   m.triggerPose=&prior;m.q=&q;m.lookNodes=NULL;cod1Actors->alive=0;
   puts("PASS trigger SetAimAnims, AimAtPos, separate pose leases and preserved previous clock");
   /* The current controller owns the previous pose until SET 6, even
    * when damage and both aim methods run in one trigger bucket. */
   {
    const unsigned nodes[][6]={{42,40,41,17,15,16},{42,40,41,24,22,23},
                                {53,51,52,28,26,27},{53,51,52,38,36,37}};
    for(unsigned k=0;k<4;k++){
     m.triggerPose=NULL;m.q=&q;m.lookNodes=NULL;c.poseRead=NULL;c.source=&look;
     cod1Actors->current=1;
     for(unsigned j=0;j<6;j++){
      q.animation[j].ordinal=nodes[k][j];
      cod1Actors->aimNodes154[j]=nodes[k][j];
     }
     assert(ActorMapPathFieldsAtClock(&m)&&!m.triggerPose);
     int reads=pendingReads;
     assert(reads==2*k+1);
     cod1Actors->current=0;assert(!ActorMapPathFieldsAtClock(&m));cod1Actors->current=1;
     for(unsigned j=0;j<6;j++){
      q.animation[j].ordinal=0;
      assert(!ActorMapPathFieldsAtClock(&m));q.animation[j].ordinal=nodes[k][j];
     }
     q.notify[0]='x';assert(!ActorMapPathFieldsAtClock(&m));q.notify[0]=0;
     for(unsigned j=0;j<3;j++){
      q.scalar_bits[j]=1;assert(!ActorMapPathFieldsAtClock(&m));q.scalar_bits[j]=0;
     }
     assert(reads==pendingReads);
     m.q=NULL;m.lookNodes=&look;
     assert(ActorMapAimBindPose(&c,&sampled)&&c.poseRead==&sampled&&pendingReads==reads+1);
     assert(ActorMapPathDispatch(&m)==prior.phase.generation&&ActorMapAimClockCurrent(&c,450));
     BAD(cod1Actors->current,0);BAD(wave,0);BAD(valid,0);BAD(f->open,1);
     BAD(look.method,0);BAD(sampled.phase.previousTime,440);
     for(unsigned j=0;j<6;j++)BAD(cod1Actors->aimNodes154[j],999);
    }
    assert(fieldStores==6&&pendingReads==8&&f->tick==450&&cod1GenericActors->tick==450);
    m.triggerPose=&prior;m.q=&q;m.lookNodes=NULL;cod1Actors->current=0;
    memset(cod1Actors->aimNodes154,0,sizeof(cod1Actors->aimNodes154));
    puts("PASS outgoing aim command and Look leases for four standing and crouched sets before SET 6");
   }
  }
  memset(&q,0,sizeof(q));cod1Actors[0].mapPath.frame=0;
  puts("PASS named body transitions in the trigger wave and stale frame rejection");
  q.method=GSC_ACTOR_ANIMATION_FLAGGED_RESTART;q.animation[0].ordinal=n;
  strcpy(q.notify,"animscript faceanim");
  strcpy(cod1GenericNames[4].name,"facial");
  {
   /* A gaze thread wakes on killanimscript after SET 6, before the next
    * Actor clock. Its four direct leaves return to zero independently. */
   const GscActorAnimationRequest named=q;
   cod1ActorRecord_t*owner=cod1Actors;
   q.method=GSC_ACTOR_ANIMATION_SET;q.notify[0]=0;
   q.scalar_bits[0]=0;q.scalar_bits[1]=0x3dcccccdu;q.scalar_bits[2]=0x3f800000u;
   owner->turretMount.currentStack[0]=6;owner->mapPath.frame=f->frame;
   for(unsigned leaf=6;leaf<=9;leaf++){
    q.animation[0].ordinal=leaf;cod1GenericDefinitions[leaf].parent=4;
    assert(ActorMapPriorBlendMode(owner,&q,1)==C1_POSE_DEATH_BLEND);
    assert(ActorMapBlendClock(&m)&&!ActorMapTriggerPathEdit(&m,cod1GenericActors));
    cod1GenericDefinitions[leaf].parent=0;
   }
   cod1GenericDefinitions[n].parent=4;
   clip.frames=1;clipAvailable=1;row.flag.cursor=-1;
   assert(ActorMapFacialCurrent(&m,&save,0)&&ActorMapFacialCurrent(&m,&save,1));
   assert(f->tick==450&&cod1GenericActors->tick==450);
   assert(ActorMapPriorBlendMode(owner,&q,0)!=C1_POSE_DEATH_BLEND);
#define WRONG(x,bad) do{unsigned char b[sizeof(x)];memcpy(b,&(x),sizeof(x));(x)=(bad);assert(ActorMapPriorBlendMode(owner,&q,1)!=C1_POSE_DEATH_BLEND);memcpy(&(x),b,sizeof(x));}while(0)
   WRONG(owner->alive,1);WRONG(owner->turretMount.currentStack[0],1);
   WRONG(q.method,GSC_ACTOR_ANIMATION_CLEAR);WRONG(q.method,GSC_ACTOR_ANIMATION_FLAGGED_RESTART);
   WRONG(q.animation[0].ordinal,0);WRONG(q.animation[0].ordinal,C1GA_COUNT);
   WRONG(q.animation[1].ordinal,1);WRONG(q.notify[0],'x');
   WRONG(q.scalar_bits[0],1);WRONG(q.scalar_bits[1],0x7f800000u);WRONG(q.scalar_bits[1],0xbf800000u);
   WRONG(q.scalar_bits[2],0);WRONG(cod1GenericDefinitions[n].children,1);
   WRONG(cod1GenericDefinitions[n].parent,3);
#undef WRONG
   BAD(wave,0);BAD(valid,0);BAD(f->open,1);BAD(f->done,0);BAD(f->count,1);BAD(f->nextNote,1);
   q.method=GSC_ACTOR_ANIMATION_CLEAR;
   assert(ActorMapPriorBlendMode(owner,&q,0)==C1_POSE_DEATH_BLEND);
   owner->alive=1;assert(ActorMapPriorBlendMode(owner,&q,0)==0);
   owner->alive=0;owner->turretMount.currentStack[0]=1;assert(ActorMapPriorBlendMode(owner,&q,0)==1);
   *owner=(cod1ActorRecord_t){0};q=named;clip=(C1MapClipRead){0};row.flag.cursor=0;
   puts("PASS four gaze resets on the closed death frame, unchanged live and pending clocks");
  }
  cod1GenericDefinitions[5].parent=4;cod1GenericDefinitions[5].children=1;
  strcpy(cod1GenericNames[5].name,"eyes_straight");
  cod1GenericDefinitions[n].parent=5;
  assert(ActorMapBlendClock(&m));
  cod1Actors[0].mapPath.frame=f->frame;
  assert(!ActorMapTriggerPathEdit(&m,cod1GenericActors)&&!ActorMapPathDispatch(&m));
  /* A hit wakes the expression thread before the Actor tick. Like
   * facial_angst, the target exists only in the general clip bank. */
  clipAvailable=0;
  BAD(provider,0);
  provider=0;clipAvailable=1;
  clip=(C1MapClipRead){59,30,0,0,4};row.flag.cursor=-1;
  assert(ActorMapBlendClock(&m));
  assert(ActorMapFacialCurrent(&m,&save,0)&&ActorMapFacialCurrent(&m,&save,1));
  assert(!ActorMapTriggerPathEdit(&m,cod1GenericActors)&&!ActorMapPathDispatch(&m));
  cod1Actors[0].mapPath.frame=0;
  BAD(clipAvailable,0);BAD(wave,0);BAD(prior.phase.previousTime,440);
  BAD(notes.pending[n],1);BAD(notes.pendingTick[n],450);BAD(q.notify[0],0);
  BAD(f->open,1);BAD(f->done,0);BAD(cod1GenericDefinitions[5].children,0);
  ++clip.identity;assert(!ActorMapFacialCurrent(&m,&save,1));
  clip.frequencyBits=0;assert(!ActorMapFacialCurrent(&m,&save,0));
  assert(f->tick==450&&cod1GenericActors[0].tick==450&&f->gameFrame==9);
  puts("PASS map-only expression before Actor step, prior clock and clip identity");
  clipAvailable=0;provider=1;
  BAD(wave,0);BAD(provider,0);BAD(valid,0);BAD(f->open,1);BAD(f->count,1);
  BAD(f->nextNote,1);BAD(f->done,0);BAD(prior.phase.gameFrame,8);
  BAD(prior.header.lease.entity.epoch,8);BAD(m.lookNodes,&look);
  BAD(q.notify[0],0);BAD(q.method,GSC_ACTOR_ANIMATION_SET);
  BAD(notes.pending[n],1);BAD(notes.pendingTick[n],450);
  BAD(q.animation[0].ordinal,C1GA_COUNT);BAD(cod1GenericDefinitions[n].parent,3);
  BAD(cod1GenericDefinitions[n].children,1);BAD(cod1GenericDefinitions[5].children,0);
  assert(ActorMapBlendClock(&m));
  cod1GenericDefinitions[5].parent=cod1GenericDefinitions[5].children=0;
  cod1GenericNames[5].name[0]=0;
  q.method=GSC_ACTOR_ANIMATION_SET;q.notify[0]=0;
#undef BAD
  assert(ActorMapBlendClock(&m)&&f->tick==450&&f->gameFrame==9);
  m.triggerPose=NULL;assert(!ActorMapBlendClock(&m));clipAvailable=1;
  f->tick=cod1GenericActors[0].tick=level.time;f->gameFrame=level.framenum;
  assert(ActorMapBlendClock(&m));
 }
 q.animation[0].ordinal=n;q.method=GSC_ACTOR_ANIMATION_FLAGGED_RESTART;
 strcpy(q.notify,"finished");
 strcpy(cod1GenericNames[4].name,"facial");
 cod1GenericDefinitions[n].parent=4;
 row.flag.cursor=-1;
 {
  cod1ActorRecord_t owner={1};
  strcpy(q.notify,"animscript faceanim");
  assert(ActorMapPendingAnimation(&owner,&q));
  owner.current=0;assert(!ActorMapPendingAnimation(&owner,&q));owner.current=1;
  cod1GenericDefinitions[n].parent=2;
  assert(!ActorMapPendingAnimation(&owner,&q));cod1GenericDefinitions[n].parent=4;
  q.notify[0]=0;assert(!ActorMapPendingAnimation(&owner,&q));
  strcpy(q.notify,"finished");
 }
 for(unsigned k=0;k<256;k++){
  clip.frames=(k&1)?59:1;clip.frequencyBits=(k&2)?50:0;clip.flags=(k&4)?1:0;
  clip.notes=2;notes.pending[n]=k&8;notes.pendingTick[n]=k&16;live=!(k&32);
  m.view.instance=(k&64)?2:3;selected=!!(k&128);
  if((k&127)==3){
   assert(ActorMapFacialCurrent(&m,&save,0)&&ActorMapFacialCurrent(&m,&save,1));
   clip.identity++;
   assert(!ActorMapFacialCurrent(&m,&save,1));pass++;
  }else{
   assert(!ActorMapFacialCurrent(&m,&save,0));deny++;
  }
 }
 m.view.instance=3;live=1;notes.pending[n]=notes.pendingTick[n]=0;
 clip.frames=101;clip.frequencyBits=50;clip.flags=0;selected=1;
 name=q.notify;row.flag.token=n+1;row.flag.cursor=1;row.registrationGeneration=notes.generation[n]=7;
 assert(ActorMapFacialCurrent(&m,&save,0));
 cod1GenericDefinitions[n].parent=5;
 strcpy(cod1GenericNames[5].name,"eyes_straight");
 assert(!ActorMapFacialPose(&q));
 cod1GenericDefinitions[5].children=1;
 assert(!ActorMapFacialPose(&q));
 cod1GenericDefinitions[5].parent=4;
 assert(ActorMapFacialCurrent(&m,&save,0)&&ActorMapFacialCurrent(&m,&save,1));
 clip.flags=1;assert(!ActorMapFacialCurrent(&m,&save,1));
 assert(ActorMapFacialCurrent(&m,&save,0)&&ActorMapFacialCurrent(&m,&save,1));
 notes.pendingTick[n]=1;assert(!ActorMapFacialCurrent(&m,&save,0));notes.pendingTick[n]=0;
 q.method=GSC_ACTOR_ANIMATION_SET;q.notify[0]=0;assert(!ActorMapFacialPose(&q));
 q.method=GSC_ACTOR_ANIMATION_FLAGGED_RESTART;strcpy(q.notify,"finished");
 cod1GenericDefinitions[5].parent=C1GA_COUNT;
 assert(!ActorMapFacialPose(&q));cod1GenericDefinitions[5].parent=4;
 strcpy(cod1GenericNames[5].name,"other");assert(!ActorMapFacialPose(&q));
 cod1GenericDefinitions[n].parent=4;assert(!ActorMapFacialCurrent(&m,&save,0));
 clip.flags=0;assert(ActorMapFacialCurrent(&m,&save,0));
 name="other";assert(!ActorMapFacialCurrent(&m,&save,1));name=q.notify;
 row.flag.clientType=1;assert(!ActorMapFacialCurrent(&m,&save,1));row.flag.clientType=0;
 row.flag.descendant=2;assert(!ActorMapFacialCurrent(&m,&save,1));row.flag.descendant=0;
 row.flag.token=n;assert(!ActorMapFacialCurrent(&m,&save,1));row.flag.token=n+1;
 notes.generation[n]=6;assert(!ActorMapFacialCurrent(&m,&save,1));notes.generation[n]=7;
 cod1GenericDefinitions[n].parent=5;assert(!ActorMapFacialPose(&q));cod1GenericDefinitions[n].parent=4;
 cod1GenericDefinitions[n].children=1;assert(!ActorMapFacialPose(&q));cod1GenericDefinitions[n].children=0;
 memset(q.notify,'X',sizeof(q.notify));assert(!ActorMapFacialPose(&q));
 q.notify[64]=0;assert(!ActorMapFacialPose(&q));
 q.notify[63]=0;assert(ActorMapFacialPose(&q));
 q.notify[0]=0;assert(!ActorMapFacialPose(&q));
 q.method=GSC_ACTOR_ANIMATION_SET;assert(!ActorMapFacialCurrent(&m,&save,0));
 selected=0;name="";notes.generation[n]=0;assert(!ActorMapFacialCurrent(&m,&save,0));
 clip=(C1MapClipRead){1,0,0,0,7};assert(ActorMapFacialCurrent(&m,&save,0));
 {
  C1FaceFrame savedFrame=cod1FaceFrames[0];
  cod1ControllerAnimation.busy=1;
  cod1FaceFrames[0]=(C1FaceFrame){0,0,0,1,5,level.time,level.framenum,7};
  assert(!ActorMapFacialCurrent(&m,&save,0));wake=1;
  assert(ActorMapFacialCurrent(&m,&save,0)&&ActorMapFacialCurrent(&m,&save,1));
  for(stepSource=-1;stepSource<=GSC_MAP_TRAVERSE_LIMIT;stepSource++){
   assert(ActorMapFacialCurrent(&m,&save,0)==(stepSource==0||stepSource==GSC_MAP_COMBAT));
   assert(ActorMapFacialCurrent(&m,&save,1)==(stepSource==0||stepSource==GSC_MAP_COMBAT));
  }
  stepSource=0;
  ++cod1FaceFrames[0].identity;assert(!ActorMapFacialCurrent(&m,&save,1));--cod1FaceFrames[0].identity;
  ++clip.identity;assert(!ActorMapFacialCurrent(&m,&save,1));--clip.identity;
  q.notify[0]='X';assert(!ActorMapFacialCurrent(&m,&save,0));q.notify[0]=0;
  stepSource=GSC_MAP_COMBAT;
  ++cod1FaceFrames[0].gameFrame;assert(!ActorMapFacialCurrent(&m,&save,1));--cod1FaceFrames[0].gameFrame;
  cod1GenericDefinitions[n].children=1;assert(!ActorMapFacialCurrent(&m,&save,0));
  q.animation[0].ordinal=5;
  assert(!ActorMapFacialCurrent(&m,&save,0));
  strcpy(cod1GenericNames[5].name,"eyes_straight");
  assert(ActorMapFacialCurrent(&m,&save,0)&&ActorMapFacialCurrent(&m,&save,1));
  notes.pendingTick[5]=7;assert(!ActorMapFacialCurrent(&m,&save,1));notes.pendingTick[5]=0;
  q.animation[0].ordinal=n;cod1GenericDefinitions[n].children=0;
   {
    Task side={0},mainTask={1};
    GscActorAnimationRequest prior=q;
    C1MapClipRead staticClip=clip;
    assert(r232_map_face_edit(&side,&q)&&r232_map_face_edit(&mainTask,&q));
    q.method=GSC_ACTOR_ANIMATION_FLAGGED_RESTART;
    strcpy(q.notify,"animscript faceanim");
    cod1GenericDefinitions[n].parent=5;
    clip=(C1MapClipRead){24,50,0,2,17};
    assert(r232_map_face_edit(&side,&q)&&!r232_map_face_edit(&mainTask,&q));
    assert(!r232_map_face_edit(NULL,&q));
    assert(ActorMapFacialCurrent(&m,&save,0)&&ActorMapFacialCurrent(&m,&save,1));
    for(stepSource=-1;stepSource<=GSC_MAP_TRAVERSE_LIMIT;stepSource++){
     assert(ActorMapFacialCurrent(&m,&save,0)==
        (stepSource==0||stepSource==GSC_MAP_COMBAT));
    }
    stepSource=GSC_MAP_COMBAT;
    ++clip.identity;assert(!ActorMapFacialCurrent(&m,&save,1));--clip.identity;
    notes.pending[n]=1;assert(!ActorMapFacialCurrent(&m,&save,1));notes.pending[n]=0;
    wake=0;assert(!ActorMapFacialCurrent(&m,&save,1));wake=1;
    cod1GenericDefinitions[n].parent=2;assert(!ActorMapFacialCurrent(&m,&save,0));
    cod1GenericDefinitions[n].parent=5;
    for(unsigned j=0;j<sizeof("animscript faceanim");j++){
     q.notify[j]^=1;
     assert(!r232_map_face_edit(&side,&q)&&!ActorMapFacialCurrent(&m,&save,0));
     q.notify[j]^=1;
    }
    q.method=GSC_ACTOR_ANIMATION_SET;
    assert(!r232_map_face_edit(&side,&q)&&!ActorMapFacialCurrent(&m,&save,0));
    q=prior;clip=staticClip;cod1GenericDefinitions[n].parent=4;
    puts("PASS timed face thread under scripted and combat STEPs, MAIN separation, changed clip, pending note and owner");
   }
  wake=0;assert(!ActorMapFacialCurrent(&m,&save,1));
  cod1ControllerAnimation.busy=0;cod1FaceFrames[0]=savedFrame;
 }
 cod1GenericDefinitions[n].children=1;assert(ActorMapFacialCurrent(&m,&save,0));
 assert(!ActorMapFacialPose(NULL));
 q.animation[0].ordinal=C1GA_COUNT;assert(!ActorMapFacialPose(&q));
 printf("PASS timed clips %u/%u, nested expressions, prior-frame restarts, loop and owner checks, static poses\n",pass,pass+deny);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    step = (ROOT / "src/game/gsc_host/g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    a = step.index("static int ActorMapFacialGroup(")
    b = step.index("\n}", step.index("static int ActorMapFacialCurrent(", a)) + 3
    placed = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_placed_init.inc").read_text(encoding="utf-8")
    first = placed.index("static int ActorMapPendingAnimation(")
    pending = placed[first:placed.index("\n}", first) + 2] + "\n"
    first = placed.index("static int ActorMapPendingAim(")
    resources = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_locomotion_resources.inc").read_text(encoding="utf-8")
    leaf = resources[resources.index("static int ActorAimLeaf("):resources.index("static int ActorAimTarget(")]
    code_head = "static int ActorMapPendingCommand(const cod1ActorRecord_t*,const GscActorAnimationRequest*);\n" + leaf + "\n"
    trigger = placed.index("static int ActorMapTriggerPoseCurrent(", first)
    clock = code_head + placed[first:placed.index("\n}", trigger) + 2] + "\n"
    first = step.index("static int ActorMapBlendClock(const C1ActorMapCommand*m){")
    clock += step[first:step.index("\n}", first) + 2]
    first = step.index("static uint64_t ActorMapPathDispatch(")
    clock += "\n" + step[first:step.index("\n}", first) + 2]
    code = FIXTURE.replace("/* facial validation */", step[a:b] + pending).replace("/* blend clock */", clock)
    immediate = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_immediate_host.inc").read_text(encoding="utf-8")
    aim = (ROOT / "src/game/gsc_host/g_cod1_actor_map_aim.inc").read_text(encoding="utf-8")
    f = immediate[immediate.index("static int ActorMapPathFieldsAtClock("):immediate.index("static int ActorImmediateInvoke(")]
    t = aim[aim.index("static int ActorMapAimClockCurrent("):aim.index("/* ClearGoal (47D440)")]
    code = code.replace("/* aim clocks */", f + t)
    vm = (ROOT / "tools/source-revisions/campaign/src/game/cod1_gsc/gsc_vm_r232_actor_animations.inc").read_text(encoding="utf-8")
    begin = vm.index("static int r232_map_face_edit(")
    code = code.replace("/* face step */", vm[begin:vm.index("\n}", begin) + 2])
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "face.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"),
                        "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"), *flags, "face.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "face.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
