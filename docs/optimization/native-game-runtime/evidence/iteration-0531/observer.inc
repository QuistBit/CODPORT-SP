#include "samples.inc"
extern int fault;
static const Sample*z;
static int observing,windows,reference,queries,successes,foreign,stale,repeated,match,mutated;
static unsigned total,totalAccepted,totalMatched,commandCount,totalLive,totalAbsent,totalWindows,totalChanged;
static GscEntityRef receiver;
static const R243AnimTimeRequest *pending;
static c1XAnimRow_t*sampleRow;
static void start_time(void){
 z=samples+fault;
 observing=windows=queries=successes=foreign=stale=repeated=match=mutated=0;
 validations=accepted=invokes=injected=0;
 receiver=lease.entity;
 assert(!cod1GenericActors->used&&!cod1ActorXAnim->tree.live);
 assert((cod1GenericDefinitions[149].flags&3)==1&&(cod1GenericDefinitions[142].flags&3)==2);
}
void next_time(int n){assert(z->issue==21&&level.time==17000+n*50);level.time+=50;}
int validate(void *u,const GscEntityRef*r,uint64_t id,int now,char*why,size_t cap,int(*cur)(void*),void*p){
 const GscActorAnimationHost*h=G_Cod1ActorComposedAnimationHost();
 ++validations;
 int ok=h->validate(h->user,r,id,now,why,cap,cur,p);
 accepted+=ok;return ok;
}
int invoke(void*u,const GscActorAnimationRequest*q,char*why,size_t cap,int(*cur)(void*),void*p){
 const GscActorAnimationHost*h=G_Cod1ActorComposedAnimationHost();
 assert(!invokes&&q->method==GSC_ACTOR_ANIMATION_SET&&q->animation->ordinal==z->producer);
 assert(q->now_ms==level.time&&q->runtime_identity==ready.instance&&q->catalog_identity==ready.space);
 int ok=h->invoke(h->user,q,why,cap,cur,p);
 if(ok){
    assert(C1XAnimGet(&cod1ActorXAnim->tree,z->producer));
    ++invokes;++commandCount;
 }
 return ok;
}
static void controlled_phase(void){
 c1XAnimTree_t*t=&cod1ActorXAnim->tree;
 const c1XAnimRow_t*row=C1XAnimGet(t,z->n);
 assert(!!row==z->live);
 if(!row||z->issue==20||z->issue==21||z->n==5)return;
 /* Provide the two clock halves as data, outside the actual read. The
  * live slot, ordinal and generation must come from the script command. */
 c1XAnimTxn_t tx;
 assert(C1XAnimStart(&tx,t));
 c1XAnimRow_t*edit=C1XAnimEdit(&tx,z->n);
 assert(edit&&edit->generation==row->generation);
 edit->client.phase=0.625f;
 edit->server.oldPhase=0.375f;
 edit->server.currentWeight=edit->server.goalWeight=0;
 memcpy(&edit->server.phase,&z->bits,4);
 assert(C1XAnimApply(&tx));C1XAnimDiscard(&tx);
 row=C1XAnimGet(t,z->n);assert(row);
 cod1GenericActors->nodes[z->n]=row->server;
 cod1MapTrees.projection[0].record=++cod1GenericActors->revision;
 cod1MapTrees.projection[0].tree=t->revision;
}
void map_observe(void){
 if(!observing||!cod1GenericOperation.busy)return;
 ++windows;++totalWindows;
 if(injected||!z->issue||(z->issue>=20&&z->issue<=23))return;
 if(z->issue==3||z->issue==4||z->issue==8||z->issue==12||z->issue==24){
  if(windows!=reference)return;
 }
 c1XAnimTree_t*t=&cod1ActorXAnim->tree;
 switch(z->issue){
 case 1:level.time+=50;break;
 case 2:cod1EntityGeneration[144]++;break;
 case 3:cod1Actors->serial++;cod1Sentients->serial++;break;
 case 4:++t->serverPoseRevision;break;
 case 5:++t->revision;break;
 case 6:++cod1LocoResources.revision;break;
 case 7:++cod1MapTrees.generation;break;
 case 8:gscTestEarlyProgram.cancelled=1;break;
 case 9:++cod1GenericMapOwner.early;break;
 case 10:sampleRow->server.phase=0.75f;break;
 case 11:++sampleRow->generation;break;
 case 12:sampleRow->server.phase=cod1GenericActors->nodes[z->n].phase=0.75f;break;
 case 13:++cod1GenericActors->revision;break;
 case 14:cod1GenericOperation.cancelled=1;break;
 case 15:((R243AnimTimeRequest*)pending)->animation.ordinal++;break;
 case 16:t->slots[z->n]=0;break;
 case 17:++cod1GenericActors->notify->ownerIdentity;break;
 case 24:sampleRow->client.phase=0.875f;break;
 case 25:sampleRow->server.oldPhase=cod1GenericActors->nodes[z->n].oldPhase=0.75f;break;
 case 26:cod1Actors->nativeData.entity.health++;break;
 case 29:++cod1MapTrees.projection[0].record;break;
 case 30:++gscTestId;break;
 default:return;
 }
 injected=1;
}
static int read_time(void*u,const R243AnimTimeRequest*q,R243AnimTimeReply*out,
 char*err,size_t cap,int(*cur)(void*),void*ctx){
 const R243AnimTimeHost*h=Cod1GameMapTimeHost();
 int issue=z->issue;
 assert(cur&&q&&out&&q->now==level.time-17050&&level.time==(issue==21?17150:17050));
 assert(q->program==ready.program&&q->runtime==ready.instance&&q->catalog==ready.space&&q->task&&q->call);
 assert(q->animation.ordinal==z->n&&!memcmp(&q->entity,&receiver,sizeof(receiver)));
 assert(invokes==!!z->producer&&!cod1GenericOperation.busy&&out->bits==0x7fc00000u);
 if(lastCurrent){assert(lastNonce!=ctx&&!lastCurrent(lastNonce));++stale;}
 lastCurrent=cur;lastNonce=ctx;
 ++queries;++total;
 R243AnimTimeRequest copy=*q;R243AnimTimeReply other={0x7fffffff};
 char otherErr[384];
 assert(!h->query(NULL,&copy,out,err,cap,cur,ctx));
 assert(!h->query(NULL,q,&other,err,cap,cur,ctx)&&other.bits==0x7fffffff);
 assert(!h->query(NULL,q,out,otherErr,cap,cur,ctx));
 assert(!h->query(NULL,q,out,err,cap-1,cur,ctx));
 assert(!h->query(NULL,q,out,err,cap,cur,&other));
 foreign+=5;
 assert(out->bits==0x7fc00000u&&cur(ctx)==1);
 if(issue==27){out->bits=z->bits;injected=1;return 1;}
 if(queries==1)controlled_phase();
 C1ActorXAnim*owner=cod1ActorXAnim;
 c1XAnimTree_t*t=&owner->tree;
 C1GARecord*r=cod1GenericActors;
 C1ActorXAnim before=*owner;
 C1GARecord saved=*r;
 uint16_t slots[C1GA_COUNT];
 memcpy(slots,t->slots,sizeof(slots));
 c1XAnimRow_t rows[32]={0};
 assert(t->high<32);
 if(t->high)memcpy(rows+1,t->rows+1,t->high*sizeof(*rows));
 sampleRow=t->slots[z->n]?t->rows+t->slots[z->n]:NULL;
 assert(!!sampleRow==z->live);
 if(issue==20||issue==21)assert(!sampleRow||sampleRow->server.phase==0);
 uint64_t hostId=gscTestId;
 uint64_t generation=cod1MapTrees.generation,loco=cod1LocoResources.revision;
 uint64_t paired=cod1MapTrees.projection[0].record;
 uint64_t identity=r->used?r->notify->ownerIdentity:0;
 c1atl14Node_t dense={0};
 if(r->used)dense=r->nodes[z->n];
 int savedTime=level.time,prior=windows,health=cod1Actors->nativeData.entity.health;
 observing=1;pending=q;
 int ok=h->query(h->user,q,out,err,cap,cur,ctx);
 observing=0;pending=NULL;
 assert(!cod1GenericOperation.busy);
 if(ok!=(z->ok||issue==28)){
    fprintf(stderr,"unexpected name=%s n=%d ok=%d callbacks=%d injected=%d reason=%s\n",z->tag,z->n,ok,windows,injected,err);abort();
 }
 if(ok){
    assert(out->bits==z->bits&&!cur(ctx));
    unsigned delta=windows-prior;
    if(!reference)reference=delta;
    if(!issue)assert(reference&&delta==reference);
    ++successes;++totalAccepted;
    if(z->live)++totalLive;else ++totalAbsent;
 }else assert(out->bits==0x7fc00000u);
 if(z->original>=0){++match;++totalMatched;}
 if(!injected){
    assert(!memcmp(&before,owner,sizeof(before))&&!memcmp(&saved,r,sizeof(saved)));
    assert(!memcmp(slots,t->slots,sizeof(slots))&&(!t->high||!memcmp(rows+1,t->rows+1,t->high*sizeof(*rows))));
    if(r->used)assert(!memcmp(&dense,r->nodes+z->n,sizeof(dense)));
    assert(paired==cod1MapTrees.projection[0].record&&cod1MapTrees.projection[0].tree==(r->used?t->revision:0));
 }else{
    ++mutated;++totalChanged;
    if(issue==3){--cod1Actors->serial;--cod1Sentients->serial;}
    if(issue==2)--cod1EntityGeneration[144];
    *owner=before;*r=saved;
    memcpy(t->slots,slots,sizeof(slots));
    if(t->high)memcpy(t->rows+1,rows+1,t->high*sizeof(*rows));
    if(r->used){r->nodes[z->n]=dense;r->notify->ownerIdentity=identity;}
    cod1MapTrees.generation=generation;cod1LocoResources.revision=loco;
    cod1GenericMapOwner=bank;cod1MapTrees.projection[0].record=paired;
    gscTestEarlyProgram.cancelled=0;cod1GenericOperation.cancelled=0;
    level.time=savedTime;gscTestId=hostId;cod1Actors->nativeData.entity.health=health;
 }
 uint32_t previous=out->bits;
 assert(!h->query(h->user,q,out,err,cap,cur,ctx)&&out->bits==previous);++repeated;
 if(issue==28){out->bits=0x3f000000;injected=1;}
 return ok;
}
int phase_select(GscSession*s,char*why,size_t size){
 R243AnimTimeHost h=*Cod1GameMapTimeHost();
 h.query=read_time;return gsc_session_select_r243_animtime(s,&h,why,size);
}
void finish(void){
 assert(!lastCurrent||!lastCurrent(lastNonce));
 assert(invokes==!!z->producer&&accepted==invokes&&validations==accepted);
 assert(queries==((z->issue==18||z->issue==19)?0:z->issue==23?2:1));
 assert(injected==((z->issue>=1&&z->issue<=17)||z->issue>=24));
 assert(!cod1GenericOperation.busy&&!cod1MapReview&&!cod1Actors->dobj.present);
 printf("read n=%d issue=%d producer=%d same=%d calls=%d ok=%d copies=%d replay=%d expired=%d callbacks=%d injected=%d\n",
    z->n,z->issue,invokes,match,queries,successes,foreign,repeated,stale,windows,injected);
 printf("total calls=%u same=%u good=%u live=%u absent=%u set=%u windows=%u mutated=%u window=%d sample=%u\n",
    total,totalMatched,totalAccepted,totalLive,totalAbsent,commandCount,totalWindows,totalChanged,reference,(unsigned)sizeof(C1MapTimeSample));
 assert(G_Cod1ActorRelease(&lease,NULL,0));
 ActorPoolReset();ActorGenericReset();assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
 gscTestSession=NULL;
}
