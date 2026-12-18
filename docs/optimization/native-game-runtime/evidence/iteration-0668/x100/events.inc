#include "cod1_xanim_clock.h"
/* Supply only the immutable tables consumed by the native step. */
static struct {
 const c1anm14Metadata_t *metadata[C1GA_COUNT];
 float frequency[C1GA_COUNT];
} cod1LocoResources;
static void install(unsigned n,const c1anm14Metadata_t*m){
 cod1LocoResources.metadata[n]=m;
 cod1LocoResources.frequency[n]=m->frequency;
}
#define C1PhaseProfile46 int
#define ActorPhaseProfileStart46(a,b) 0
#define ActorPhaseProfileEnd46(a,b,c) ((void)(b))
/* X99 already holds one selected actor. Supply new snapshots after each
   publication. The actual current check and post-callback fence stay active. */
static C1FaceFrameCall *ActorFaceFrameRead(const GscEntityRef*e,int now,int(*fn)(void*),void*ctx){
 CHECK(!cod1FaceFrameOperation&&fn==valid&&ctx==&frame&&e==frame.borrowed&&now==level.time);
 actorCopy=cod1Actors[1];entityCopy=observedEntities[1];
 frame.saved=*frame.tree;frame.frame=cod1FaceFrames[1];frame.now=now;
 cod1FaceFrameOperation=&frame;
 CHECK(ActorFaceFrameFence(&frame));
 return &frame;
}
static void ActorFaceFrameLeave(C1FaceFrameCall*c){
 CHECK(c==cod1FaceFrameOperation&&!c->xanim);cod1FaceFrameOperation=NULL;
}
/*CORE*/
typedef struct {
 unsigned packets,attempts,accepted,branches,part[32],index[32];
 cod1ActorFaceNote_t notes[32];
 uint64_t revision[46],tree[46];
 c1atl14Node_t target[46],other[46];
} Trace;
static Trace traces[2],*tr;
static unsigned refuse,part,invalid;
static int take(void*ctx,const cod1ActorFaceNote_t*p){
 CHECK(ctx==&frame);
 ++tr->attempts;
 if(refuse&&!--refuse)return 0;
 CHECK(tr->accepted<32);
 tr->part[tr->accepted]=part;
 tr->index[tr->accepted]=cod1FaceFrames[1].nextNote;
 tr->notes[tr->accepted++]=*p;
 return 1;
}
static int drain(uint64_t gen){
 return G_Cod1ActorFaceFrameDrain(&provider.entity,level.time,gen,valid,take,&frame);
}
static void exercise(unsigned k,unsigned old,unsigned clip){
 unsigned tick,i,delayed=0,neighbor=0,replacement=0;
 C1FaceFrame*f=cod1FaceFrames+1,next;
 C1GARecord*r=cod1GenericActors+1;
 float dt;CHECK(ActorGenericDt(50,&dt));
 cod1FaceFrameOperation=NULL;
 tr=traces+k;memset(tr,0,sizeof(*tr));
 level.framenum=0;
 for(tick=0;tick<46;tick++){
  uint64_t gen=48+tick;
  level.previousTime=level.time;level.time+=50;level.framenum++;
  CHECK(f->done&&!f->open&&!f->count&&!f->nextNote&&f->tick==r->tick);
  CHECK(ActorFrameCadence(f,level.time,gen)&&!ActorFrameCadence(f,level.time,gen-1));
  ActorFaceFrameRead(&provider.entity,level.time,valid,&frame);
  next=*f;next.open=1;next.done=0;next.tick=level.time;next.frame=gen;next.gameFrame=level.framenum;
  CHECK(ActorXAnimRunFrame(&frame,&next,dt,0));
  ActorFaceFrameLeave(&frame);
  part=0;
  do{
   CHECK(++part<=8&&f->open&&!f->count&&!f->nextNote);
   ActorFaceFrameRead(&provider.entity,level.time,valid,&frame);
   next=*f;
   if(invalid){
    CHECK(tick==0&&part==1&&r->notify->flags[1660].cursor==-1);
    CHECK(!ActorXAnimRunFrame(&frame,&next,dt,1)&&!f->count&&!tr->attempts);
    CHECK(!memcmp(f,&frame.frame,sizeof(*f))&&frame.saved.revision==r->revision);
    ActorFaceFrameLeave(&frame);level.time=17050;level.framenum=level.previousTime=0;
    return;
   }
   CHECK(ActorXAnimRunFrame(&frame,&next,dt,1));
   ActorFaceFrameLeave(&frame);
   ++tr->branches;
   if(f->count){
    unsigned count=f->count,first=tr->accepted,attempts=tr->attempts;
    C1FaceFrame packet=*f;
    CHECK(!drain(gen-1)&&!drain(gen+1)&&!memcmp(&packet,f,sizeof(packet))&&tr->attempts==attempts);
    tr->packets+=count;
    CHECK(gen>=89&&part<=2);
    if(C1ASB14_TowerLoop(clip))CHECK(count==1+(gen==90&&part==1));
    else CHECK(count==2&&part==1);
    CHECK(packet.notes[0].ordinal==1660);
    if(count==2)CHECK(packet.notes[1].ordinal==clip);
    refuse=count;
    CHECK(!drain(gen)&&tr->accepted==first+count-1&&f->nextNote==count-1&&f->count==count);
    if(count==1)CHECK(!memcmp(&packet,f,sizeof(packet)));
    else{
     cod1ActorFaceNote_t empty;
     memset(&empty,0,sizeof(empty));
     CHECK(!memcmp(&empty,f->notes,sizeof(empty))&&!memcmp(f->notes+1,packet.notes+1,sizeof(empty)));
    }
    CHECK(drain(gen)&&tr->accepted==first+count&&tr->attempts==attempts+count+1);
    for(i=0;i<count;i++){
     cod1ActorFaceNote_t*p=tr->notes+first+i;
     CHECK(!memcmp(p,packet.notes+i,sizeof(*p))&&tr->index[first+i]==i);
     CHECK(!memcmp(&p->entity,&provider.entity,sizeof(p->entity))&&p->runtime==18&&p->catalog==22);
     CHECK(p->frame_generation==gen&&p->owner_identity==27&&p->produced_ms==level.time&&!strcmp(p->payload,"end"));
     if(p->generation==2)++delayed;
     if(p->ordinal==1660){CHECK(p->generation==1&&!strcmp(p->event,"outside"));++neighbor;}
     else {CHECK(p->generation==3&&p->ordinal==clip&&!strcmp(p->event,"single anim"));++replacement;}
    }
    CHECK(!f->count&&!f->nextNote&&!f->poisoned);
    if(f->done)CHECK(!drain(gen));
    CHECK(tr->accepted==first+count&&tr->attempts==attempts+count+1);
   }
  }while(!f->done);
  CHECK(!f->open&&!f->count&&r->tick==level.time);
  CHECK(cod1ActorXAnim[1].importedRevision==r->revision);
  CHECK(r->notify->generation[1660]==1&&r->notify->generation[clip]==3);
  if(old!=clip)CHECK(!r->notify->generation[old]);
  tr->revision[tick]=r->revision;tr->tree[tick]=cod1ActorXAnim[1].tree.revision;
  tr->target[tick]=r->nodes[clip];tr->other[tick]=r->nodes[1660];
 }
 CHECK(!delayed&&neighbor&&replacement&&tr->accepted==tr->packets);
 CHECK(C1ASB14_TowerLoop(clip)?(neighbor==6&&replacement==1&&tr->branches==47&&tr->attempts==13):
                                  (neighbor==5&&replacement==5&&tr->branches==46&&tr->attempts==15));
 level.time=17050;level.framenum=level.previousTime=0;
}
static void compare(unsigned old,unsigned clip){
 unsigned i;tr=traces;
 CHECK(!memcmp(tr,tr+1,sizeof(*tr)));
 printf("%u->%u steps=%u packets=%u attempts=%u registers:",old,clip,tr->branches,tr->accepted,tr->attempts);
 for(i=0;i<tr->accepted;i++)printf(" %llu.%u.%u=%u/%llu",tr->notes[i].frame_generation,tr->part[i],tr->index[i],tr->notes[i].ordinal,tr->notes[i].generation);
 puts(" equal");
}
