/* GAME 4FAA0/E0C0. Round the sum, root and reciprocal at the original
 * stores. A vertical heading has a genuine zero horizontal direction. */
static int ActorEyeHeading(const float matrix[16],float out[3]){
 float x=matrix[4],y=matrix[5],sq=(float)((double)x*x+(double)y*y),root;
 if(!isfinite(sq))return 0;
 root=(float)sqrt((double)sq);
 if(root!=0){
  float inv=(float)(1.0/root);
  x*=inv;y*=inv;
 }
 out[0]=x;out[1]=y;out[2]=0;
 return isfinite(x)&&isfinite(y);
}

/* 732F0 -> 4B710. The intermediate curve and lateral components, but
 * not the products accumulated into currentOrigin, cross float stores. */
static int ActorSightPlayer(const float origin[3],float height,float yaw,float lean,float out[3]){
 if(!C1TeleportFinite(origin)||!isfinite(height)||!isfinite(lean)||fabs(lean)>1)return 0;
 memcpy(out,origin,12);out[2]+=height;
 if(lean!=0){
  float curve=(float)((2.0-fabs((double)lean))*lean);
  float angle=yaw*0.01745329238474369f;
  float roll=(curve*16.0f)*0.01745329238474369f;
  float amount=curve*20.0f,sy,cy,sr,cr;
  if(!isfinite(angle))return 0;
  sy=(float)sin((double)angle);cy=(float)cos((double)angle);
  sr=(float)sin((double)roll);cr=(float)cos((double)roll);
  out[0]=(float)((double)(float)(cr*sy)*amount+out[0]);
  out[1]=(float)((double)(float)(-cr*cy)*amount+out[1]);
  out[2]=(float)(-(double)sr*amount+out[2]);
 }
 return C1TeleportFinite(out);
}

/* In 6A2B0 an enemy or preferred opponent disables the angular check.
 * In 6A060 max=0 skips both distance tests, even with an active fog. */
static int ActorSightRequired(const C1ActorEyeCache*eye,const float end[3],
 float fov,float limit,float fog,int preferred){
 float dx,dy,dz,sq;
 double z,dot;
 if(preferred)fov=0;
 if(!isfinite(fov)||!isfinite(limit)||(limit&&!isfinite(fog)))return -1;
 if(!fov&&!limit)return 1;
 dx=(float)((double)end[0]-eye->origin[0]);dy=(float)((double)end[1]-eye->origin[1]);
 z=(double)end[2]-eye->origin[2];dz=(float)z;
 sq=(float)((z*dz+(double)dy*dy)+(double)dx*dx);
 if(!isfinite(sq))return -1;
 if(limit&&(sq>limit||sq>fog))return 0;
 if(!fov)return 1;
 dot=((double)dz*eye->forward[2]+(double)dy*eye->forward[1])+(double)dx*eye->forward[0];
 return dot>=0&&(double)sq*fov*fov<=dot*dot;
}

/* 6A2B0 writes the observer's threshold and goal even on angular or
 * distance rejection. Only an actual clear trace refreshes the target's
 * view of the observer. That row uses its own threshold, keeps its old
 * ENGINE code and never writes the target's navigation goal. */
static void ActorSightValue(c1per14Row_t*row,const c1per14Observation_t*sample,
 float threshold,float value,uint32_t*goal,uint32_t*tail){
 uint32_t*w=row->word;
 uint32_t passed=value>=threshold;
 if(goal){
  *goal=(*goal&UINT32_C(0xffffff00))|passed;
  memcpy(tail,&value,4);tail[1]=sample->time;
  if(passed)tail[2]=sample->time;
 }
 w[0]=(w[0]&UINT32_C(0xffffff00))|passed;
 memcpy(w+1,&value,4);w[2]=sample->time;
 if(passed){w[3]=sample->time;w[7]=0;C1PER14_Observe(row,sample);}
}
static void ActorSightStore(c1per14Row_t*row,const c1per14Observation_t*sample,
 float threshold,const uint32_t*hit,uint32_t*goal,uint32_t*tail){
 if(hit)row->word[4]=*hit;
 ActorSightValue(row,sample,threshold,(hit&&!*hit)?1.0f:0.0f,goal,tail);
}
static int ActorSightReciprocal(c1per14Row_t*row,const c1per14Observation_t*sample,
 uint32_t observer54,unsigned char observer58,float threshold,const uint32_t*hit){
 c1per14Observation_t reverse;
 if(!hit||*hit)return 0;
 reverse.time=sample->time;reverse.sentient54=observer54;reverse.sentient58=observer58;
 memcpy(reverse.targetOrigin,sample->observerOrigin,12);
 memcpy(reverse.observerOrigin,sample->targetOrigin,12);
 ActorSightValue(row,&reverse,threshold,1.0f,NULL,NULL);
 return 1;
}

/* INIT and held normal UPDATE have separate, nontransferable owners.
 * Both require the current map bank, tree and the target allocation. */
/* The observer and its peer retain independent packet images. */
typedef struct C1SightClock {
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 unsigned char head[sizeof(C1FaceFrame)];
#else
 unsigned char head[offsetof(C1FaceFrame,notes)];
#endif
 unsigned full;
} C1SightClock;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
typedef struct {unsigned char bytes[sizeof(C1FacePackets)];} C1SightNotes;
#else
typedef struct {unsigned char bytes[sizeof(C1FaceFrame)-offsetof(C1FaceFrame,notes)];} C1SightNotes;
#endif

/* A bitwise OR detects every nonzero byte, including negative zero.
 * Use the same CPU and OS state gate as the paired exact comparison.
 * No aligned loads or reads beyond the requested length. */
#if defined(_MSC_VER) && _MSC_VER >= 1800 && (defined(_M_X64) || defined(_M_IX86))
__declspec(noinline) static int ActorSightZeroAVX2(const unsigned char*p,size_t n){
 __m256i x=_mm256_setzero_si256(),y=x,z=x,t=x;
 while(n>=128){
  x=_mm256_or_si256(x,_mm256_loadu_si256((const __m256i*)p));
  y=_mm256_or_si256(y,_mm256_loadu_si256((const __m256i*)(p+32)));
  z=_mm256_or_si256(z,_mm256_loadu_si256((const __m256i*)(p+64)));
  t=_mm256_or_si256(t,_mm256_loadu_si256((const __m256i*)(p+96)));
  p+=128;n-=128;
 }
 x=_mm256_or_si256(_mm256_or_si256(x,y),_mm256_or_si256(z,t));
 int clean=_mm256_testz_si256(x,x);_mm256_zeroupper();
 if(!clean)return 0;
 while(n){if(*p++)return 0;--n;}return 1;
}
#endif

#if C1EXACT242_VECTOR_PATH
static int ActorSightZeroBytes(const void*q,size_t n){
 const unsigned char*p=(const unsigned char*)q;
#if defined(_MSC_VER) && _MSC_VER >= 1800 && (defined(_M_X64) || defined(_M_IX86))
 if(R325_HasAvx2())return ActorSightZeroAVX2(p,n);
#endif
 __m128i x=_mm_setzero_si128(),y=x,z=x,t=x;
 while(n>=64){
  x=_mm_or_si128(x,_mm_loadu_si128((const __m128i*)p));
  y=_mm_or_si128(y,_mm_loadu_si128((const __m128i*)(p+16)));
  z=_mm_or_si128(z,_mm_loadu_si128((const __m128i*)(p+32)));
  t=_mm_or_si128(t,_mm_loadu_si128((const __m128i*)(p+48)));
  p+=64;n-=64;
 }
 x=_mm_or_si128(_mm_or_si128(x,y),_mm_or_si128(z,t));
 if(_mm_movemask_epi8(_mm_cmpeq_epi8(x,_mm_setzero_si128()))!=65535)return 0;
 while(n){if(*p++)return 0;--n;}return 1;
}
#else
static int ActorSightZeroBytes(const void*q,size_t n){
 const unsigned char*p=q;while(n){if(*p++)return 0;--n;}return 1;
}
#endif
static int ActorSightNotesEmpty(const unsigned char*tail){
 return ActorSightZeroBytes(tail,sizeof(((C1SightNotes*)0)->bytes));
}
static void ActorSightClockStore(C1SightClock*out,C1SightNotes*notes,const C1FaceFrame*f){
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 memcpy(out->head,f,sizeof(out->head));
 out->full=(unsigned)ActorFacePacketStore(notes->bytes,f);
#else
 const unsigned char*tail=(const unsigned char*)f+sizeof(out->head);
 memcpy(out->head,f,sizeof(out->head));
 out->full=!ActorSightNotesEmpty(tail);
 if(out->full)memcpy(notes->bytes,tail,sizeof(notes->bytes));
#endif
}
static int ActorSightClockSame(const C1FaceFrame*f,const C1SightClock*c,const C1SightNotes*notes){
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 const size_t n=c->full<=sizeof(notes->bytes)?c->full:0;
#else
 const unsigned char*tail=(const unsigned char*)f+sizeof(c->head);
 const size_t n=sizeof(notes->bytes);
#endif
 if(!R242ExactATRBytesEqual(f,c->head,sizeof(c->head)))return 0;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 return n==c->full&&ActorFacePacketSame(f,notes->bytes,n);
#else
 if(!c->full)return ActorSightNotesEmpty(tail);
 /* Delivery fills the queue from the front. A populated first note
  * proves the tail is nonzero. Always compare the entire retained tail. */
 if(c->full!=1||(ActorSightZeroBytes(tail,sizeof(f->notes[0]))&&ActorSightNotesEmpty(tail)))return 0;
 return R242ExactATRBytesEqual(tail,notes->bytes,n);
#endif
}
static int ActorSightClockTick(const C1SightClock*c){
 int tick;
 memcpy(&tick,c->head+offsetof(C1FaceFrame,tick),sizeof(tick));return tick;
}
/* The target can still be on the previous committed animation when its
 * own update follows the observer. Carry that read receipt separately.
 * Sampling its current pose never runs another Actor update. */
typedef struct {
 C1GARecord graph;
 c1XAnimTree_t tree;
 C1SightClock clock;
 cod1ActorRecord_t actor;
 C1ActorEyeCache cache;
 uint64_t identity;
 const C1ActorPoseRead*prior;
 const GscEntityRef*ref;
 int reading;
 C1SightNotes notes;
} C1SightPeer;
typedef struct {
 C1SpawnControllerScope scope;
 const C1TargetScan*initial;
 cod1ActorLease_t observer,target;
 const C1MapPerception*update;
 C1ALCall*script;
 const C1ActorPoseRead*prior;
 cod1ActorBankOwner_t bank;
 int now,frame,cancelled,checking,queryIssued;
 uint64_t generation,peer,loco,look,face,scripted,identity;
 C1GARecord graph;
 c1XAnimTree_t tree;
 C1SightClock clock;
 cod1ActorRecord_t actor;
 cod1SentientRecord_t from,to;
 gentity_t body,targetBody;
 C1SightPeer*pair;
 playerState_t ps;
 C1ActorEyeCache cache;
 const GscEntityRef*ref;
 C1SightNotes notes;
} C1ActorSight;
static C1ActorSight*cod1Sight;
/* The sole active sample owns both images until it unwinds. Keep the
 * entire storage private even between calls. A reset during a provider
 * cancels the sample without releasing either image to a second reader. */
static struct {
 C1ActorSight sample;
 C1SightPeer peer;
} cod1SightStorage;
#include "g_cod1_actor_map_perception.inc"
static int ActorSightPrivate(const void*p,size_t n){
 return ActorOverlap(p,n,&cod1TargetScan,sizeof(cod1TargetScan))||
  (cod1TargetScan&&ActorOverlap(p,n,cod1TargetScan,sizeof(*cod1TargetScan)))||
  ActorOverlap(p,n,&cod1Sight,sizeof(cod1Sight))||
  ActorOverlap(p,n,&cod1SightStorage,sizeof(cod1SightStorage))||
  (cod1Sight&&((cod1Sight->prior&&ActorOverlap(p,n,cod1Sight->prior,sizeof(*cod1Sight->prior)))||
    (cod1Sight->script&&ActorOverlap(p,n,cod1Sight->script,sizeof(*cod1Sight->script)))||
    (cod1Sight->update&&ActorOverlap(p,n,cod1Sight->update,sizeof(*cod1Sight->update)))));
}
static void ActorSightCancel(void){if(cod1Sight)cod1Sight->cancelled=1;}
/* Preserve the layout and every cleared control byte. The Actor image
 * is overwritten in full on capture before any reader can see it. Use
 * memcpy for the payload so padding is also taken from the live Actor. */
static void ActorSightClear(void*storage,size_t actor,size_t bytes){
 const size_t end=actor+sizeof(cod1ActorRecord_t);
 memset(storage,0,actor);
 memset((unsigned char*)storage+end,0,bytes-end);
}
static void ActorSightRelease(int peer){
 C1ActorSight*o=&cod1SightStorage.sample;
 C1SightPeer*p=&cod1SightStorage.peer;
 /* Every acquired sample exits here, even after cancellation. Clear
  * borrowed pointers and all retained notes before returning ownership.
  * A zero clock never writes the private notes image. */
 if(peer)ActorSightClear(p,offsetof(C1SightPeer,actor),p->clock.full?sizeof(*p):offsetof(C1SightPeer,notes));
 ActorSightClear(o,offsetof(C1ActorSight,actor),o->clock.full?sizeof(*o):offsetof(C1ActorSight,notes));
 cod1Sight=NULL;
}
static int ActorSightPeerCurrent(const C1ActorSight*o){
 const C1SightPeer*p=o->pair;
 const cod1ActorLease_t*t=&o->target;
 unsigned j=t->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+j;
 const C1GARecord*r=cod1GenericActors+j;
 const C1FaceFrame*f=cod1FaceFrames+j;
 cod1ActorLease_t dying;
 if(!p||t->kind!=COD1_ACTOR_LEASE_ACTOR||j==o->observer.actorIndex||
    (!a->alive&&(!ActorMapDeathSightLease(&t->entity,&dying)||memcmp(&dying,t,sizeof(dying))))||
    !a->dobj.present||!ActorMapFaceBound(j)||!ActorMapLookModel(t,a)||
    cod1MapTrees.deferred[j].used||!p->identity||cod1ActorXAnim[j].identity!=p->identity||
    memcmp(&r->lease,t,sizeof(*t))||!ActorSightClockSame(f,&p->clock,&p->notes)||
    f->tick>o->now||f->count||f->nextNote||
    (f->open&&(!G_Cod1GscMapPathPartial(t,f->identity,f->frame)||f->done))||
    /* A spawner can inspect a placed peer in the wave immediately
     * following INIT. Its first STEP has no completion bit yet. */
    (f->tick==o->now?f->gameFrame!=o->frame:
       (!p->prior||!ActorPoseReadAllowed(r,o->now,p->prior)||!ActorMapPoseCommitted(t,f)))||
    !ActorGenericReadOwnerCurrent(r,&p->graph,p->identity)||
    memcmp(&cod1ActorXAnim[j].tree,&p->tree,sizeof(p->tree))||
    memcmp(cod1ActorEyes+j,&p->cache,sizeof(p->cache))||
    !R242ExactATRBytesEqual(a,&p->actor,sizeof(*a)))return 0;
 return ActorVisibilityBinding(a,&o->observer);
}
/* Registered DObj and reserved tree before INIT. No server row, face
 * clock, generic animation or projection may already own this sample. */
static int ActorTargetPoseCurrent(const C1ActorSight*o){
 const cod1ActorLease_t*l=&o->observer;
 unsigned i=l->actorIndex;
 const C1GARecord*r=cod1GenericActors+i;
 const C1ActorXAnim*x=cod1ActorXAnim+i;
 const C1FaceFrame*f=cod1FaceFrames+i;
 const cod1ActorScriptedController_t*m=&cod1Actors[i].scriptedController;
 return o->initial&&o->initial==cod1TargetScan&&m->initialized&&!m->entered&&
    !m->invalid&&!m->initTask&&m->actorSerial==l->serial&&
    !f->selected&&!f->open&&!f->poisoned&&!f->count&&!f->nextNote&&
    ActorSightClockSame(f,&o->clock,&o->notes)&&!r->used&&!r->revision&&!r->notify&&
    !o->identity&&!x->identity&&ActorGenericReadOwnerCurrent(r,&o->graph,0)&&
    !cod1MapTrees.projection[i].record&&!cod1MapTrees.projection[i].tree&&
    !x->importChecked&&!x->importedRevision&&!x->commandBaseValid&&!x->closureBaseValid&&
    ActorMapTreeForLease(l)==&x->tree&&x->tree.revision&&
    !x->tree.rows&&!x->tree.high&&!x->tree.live&&!x->tree.capacity&&
    !memcmp(&x->tree,&o->tree,sizeof(o->tree));
}
/* A CanSee expression holds its own VM operation.
 * The callback and the copied request must still
 * name the same observer, target and map animation registration. */
static int ActorScriptSightOwner(C1ALCall*c,const cod1ActorLease_t*l,const cod1ActorLease_t*t){
 const GscActorLookRequest*q;
 const C1GARecord*r;
 if(!c||!l||!t||c->mapEye!=2||c->mapCommand||c->poseRead||c->sourceOwned||
    !c->source||!c->copy||!c->current||c->bytes!=sizeof(*q)||
    memcmp(l,&c->lease,sizeof(*l))||l->sentientIndex==t->sentientIndex||
    !ActorLeaseValid(l)||!ActorLeaseValid(t)||l->kind!=COD1_ACTOR_LEASE_ACTOR||
    !cod1GenericMapOwner.program||cod1ControllerOperation.busy||cod1TargetScan||
    cod1SpawnControllerScope.active||cod1PlacedControllerScope.active||cod1PlacedInitBusy||
    !ActorLookScope(c))return 0;
 q=c->copy;r=cod1GenericActors+l->actorIndex;
 return q->method==GSC_ACTOR_LOOK_CAN_SEE&&q->now_ms==c->now&&
    q->runtime_identity==r->runtime&&q->catalog_identity==r->catalog&&
    ActorRefEqual(&q->entity,&l->entity)&&ActorRefEqual(&q->argument,&t->entity);
}
/* Only the successful, just-returned UPDATE controller can have checked
 * this live notes tail. ActorMapPerceptionSnapshot and the observer lease
 * comparison below also bind the current controller to its copied seal.
 * No check survives a provider. Compare the independent sight header and
 * retain the full comparison whenever either clock has saved notes. */
static int ActorSightObserverClock(const C1ActorSight*o,const C1FaceFrame*c,int returned){
 const C1ControllerOperation*owner=&cod1ControllerOperation;
 if(returned&&!o->script&&!o->initial&&o->update&&!o->update->path&&o->update->owner==owner&&
    !o->clock.full&&!owner->frameBefore.nonzero&&!cod1TurretWatches[0].base&&!cod1TurretWatches[1].base&&
    !memcmp(&o->observer,&owner->lease,sizeof(o->observer))&&c==cod1FaceFrames+o->observer.actorIndex){
  return R242ExactATRBytesEqual(c,o->clock.head,sizeof(o->clock.head));
 }
 return ActorSightClockSame(c,&o->clock,&o->notes);
}
/* Script CanSee may run before this frame's observer STEP. Keep the
 * actual query time and the committed graph time distinct. Recheck
 * the read phase and both clocks after every external call, also for
 * a cache hit. Neither INIT nor periodic perception borrows this pose. */
static int ActorSightObserverPose(const C1ActorSight*o,const C1FaceFrame*c,const C1GARecord*r){
 if(!o->prior)return c->tick==o->now&&c->gameFrame==o->frame&&r->tick==o->now;
 return o->script&&!o->update&&!o->initial&&!o->prior->pendingMuzzle&&
   c->frame&&c->tick<o->now&&c->tick==r->tick&&o->frame>0&&c->gameFrame==o->frame-1&&
   ActorPoseReadAllowed(r,o->now,o->prior)&&ActorMapPoseCommitted(&o->observer,c);
}
static int ActorSightSame(const C1ActorSight*o,int returned){
 const C1SpawnControllerScope*f=&cod1SpawnControllerScope;
 const cod1ActorLease_t*l=&o->observer,*t=&o->target;
 unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const C1FaceFrame*c=cod1FaceFrames+i;
 const C1GARecord*r=cod1GenericActors+i;
 const c1XAnimTree_t*tree;
 if(cod1Sight!=o||o->cancelled||o->now!=level.time||o->frame!=level.framenum||
    !cod1EntityActive||!cod1EntityReady||level.spawning||level.restarted||
    !o->bank.program||!o->bank.id||o->bank.epoch!=cod1EntityEpoch||
    (o->script?
     (o->initial||o->update||memcmp(&o->bank,&cod1GenericMapOwner,sizeof(o->bank))||
      !ActorScriptSightOwner(o->script,l,t)):
     o->initial?
     (o->update||cod1ControllerOperation.busy||f->active||o->initial!=cod1TargetScan||
      !cod1PlacedTargetBusy||cod1PlacedTargetCancelled||
      memcmp(l,&o->initial->observer,sizeof(*l))||o->bank.program!=o->initial->scope.program||
      o->bank.id!=o->initial->scope.id):
     o->update?
     (!ActorMapPerceptionSnapshot(o->update)||memcmp(l,ActorMapSenseLease(o->update),sizeof(*l))||
      memcmp(&o->bank,ActorMapSenseBank(o->update),sizeof(o->bank))):
     (cod1ControllerOperation.busy||memcmp(f,&o->scope,sizeof(*f))||!f->active||f->cancelled||!f->session||
      memcmp(l,&f->lease,sizeof(*l))||!f->borrowed||memcmp(f->borrowed,&f->seal,sizeof(f->seal))||
      f->now!=o->now||o->bank.program!=f->program||o->bank.id!=f->id))||
    !ActorLeaseValid(l)||!ActorLeaseValid(t)||
    !G_Cod1ActorPlacedMapDataCurrent(&o->bank,C1GA_COUNT-1)||
    !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,o->bank.epoch,o->bank.program)||
    cod1NativeAnimEnabled||cod1NativeDObjEnabled||!!cod1ActorLookOperation.busy!=!!o->script||
    cod1FaceFrameOperation||cod1MapReview||cod1DisplacedReview||
    cod1MapTrees.poseBusy||cod1MapTrees.closing||cod1MapTrees.moving||cod1MapTrees.deferred[i].used||
    !o->generation||cod1MapTrees.generation!=o->generation||cod1GenericMapPeer!=o->peer||
    o->loco==UINT64_MAX||cod1LocoResources.revision!=o->loco||cod1GenericLookRevision!=o->look||
    cod1FaceResources.revision!=o->face||cod1ScriptedResources.revision!=o->scripted||
    !G_Cod1ActorReserveSettled()||!a->dobj.present||
    (a->turretMount.mounted&&(!o->update||!o->update->path||!ActorMapMountedPhysical(l)))||
    a->modelBusy||a->modelMethodBusy||a->dobj.busy||a->spatial.busy||!ActorMapLookModel(l,a))return 0;
 if(o->initial){
  if(!ActorTargetPoseCurrent(o))return 0;
 }else if(!m->initialized||!m->entered||!m->revision||m->actorSerial!=l->serial||
    !m->initTask||(!o->update&&!o->script&&(m->initTask!=f->run.task_serial||m->entered_ms!=o->now))||
    m->runtime!=r->runtime||m->catalog!=r->catalog||
    !c->selected||!c->scripted||(c->open&&(!o->script||!o->script->eye.partial))||
    !ActorSightObserverPose(o,c,r)||
    c->identity!=o->identity||memcmp(&c->lease,l,sizeof(*l))||!ActorSightObserverClock(o,c,returned)||
    !r->used||r->detachedMG||memcmp(&r->lease,l,sizeof(*l))||
    !ActorGenericReadOwnerCurrent(r,&o->graph,o->identity)||o->identity!=cod1ActorXAnim[i].identity||
    !r->revision||r->revision!=cod1MapTrees.projection[i].record||!ActorReserveProjection(r)||
    !(tree=ActorMapTreeForLease(l))||!tree->revision||tree->revision!=cod1MapTrees.projection[i].tree||
    memcmp(tree,&o->tree,sizeof(*tree)))return 0;
 return !memcmp(cod1ActorEyes+i,&o->cache,sizeof(o->cache))&&
   !memcmp(cod1Sentients+l->sentientIndex,&o->from,sizeof(o->from))&&
   !memcmp(cod1Sentients+t->sentientIndex,&o->to,sizeof(o->to))&&
   R242ExactATRBytesEqual(g_entities+l->entity.slot,&o->body,sizeof(o->body))&&
   R242ExactATRBytesEqual(g_entities+t->entity.slot,&o->targetBody,sizeof(o->targetBody))&&
   R242ExactATRBytesEqual(a,&o->actor,sizeof(*a))&&
   (o->pair?ActorSightPeerCurrent(o):
    (o->targetBody.client==level.clients&&level.clients&&o->targetBody.client->pers.connected==CON_CONNECTED&&
     R242ExactATRBytesEqual(&o->targetBody.client->ps,&o->ps,sizeof(o->ps))));
}
static int ActorSightLocalPath(const C1ActorSight*o){
 const C1MapPerception*p=o->update;
 return !o->cancelled&&!o->script&&!o->initial&&p&&!p->owner&&p->path&&!p->path->interrupt&&!p->path->cover&&
   !o->actor.avoidance77c.serial&&!cod1TurretWatches[0].base&&!cod1TurretWatches[1].base;
}
/* A successful dynamic node scan or returned INIT reads only the live
 * lease, spawner and the issued Session/VM owner. Run that check in full,
 * including the factory's independent addresses. Arena reentry always
 * fails before we can use a read. No permit survives this call.
 *
 * Classify before the first full read. A stale live peer can already be
 * mounted, dead or in a partial clock even if the image says otherwise.
 * In those cases the first read itself could reach a provider. */
static int ActorSightSpawnReadOnly(const C1ActorSight*o){
#if defined(C1_ACTOR_DIRECT_SPAWN_READ) && C1_ACTOR_DIRECT_SPAWN_READ
 const cod1ActorRecord_t*a;
 unsigned i;
 if(!o||o!=cod1Sight||o!=&cod1SightStorage.sample||o->cancelled||o->script||o->update||
    o->actor.avoidance77c.serial||o->actor.turretMount.mounted||
    cod1TurretWatches[0].base||cod1TurretWatches[1].base)return 0;
 if(o->initial){
  if(o->initial!=cod1TargetScan||cod1PlacedTargetBusy!=1||cod1PlacedTargetCancelled)return 0;
 }else if(!cod1SpawnControllerScope.active||!cod1SpawnControllerScope.session)return 0;
 if(!o->pair)return 1;
 i=o->target.actorIndex;
 if(o->pair!=&cod1SightStorage.peer||o->pair->prior||!o->pair->actor.alive||
    o->pair->actor.turretMount.mounted||i>=COD1_ACTOR_CAPACITY)return 0;
 a=cod1Actors+i;
 return a->alive&&!a->turretMount.mounted&&!cod1FaceFrames[i].open&&cod1FaceFrames[i].tick==o->now;
#else
 (void)o;return 0;
#endif
}
static int ActorSightCurrent(void*ctx){
 C1ActorSight*o=ctx;
 int ok;
 if(!o||o!=cod1Sight)return 0;
 if(o->checking){o->cancelled=1;return 0;}
 o->checking=1;
 /* ActorSightSame already checks the full path snapshot through
  * ActorMapPerceptionSnapshot. On the synchronous local path the middle
  * check is that same read with no provider. Keep both fences for every
  * callback, including interrupt/cover paths, and for observable reads
  * of a player obstruction or a writable catalog under WriteWatch.
  * Classify before the first read. A callback can change the route. */
 int local=ActorSightLocalPath(o);
 int spawn=!o->update&&!o->script&&ActorSightSpawnReadOnly(o);
 ok=ActorSightSame(o,0);
 if(ok&&!local){
  const int controller=!o->script&&!o->initial&&o->update&&!o->update->path;
  ok=(o->script?ActorLookFence(o->script):
      o->initial?ActorTargetScanCurrent(o->initial,&o->observer):
      o->update?(o->update->path?ActorMapPerceptionCurrent(o->update):
                 ActorControllerCurrent(o->update->owner)):
      ActorSpawnControllerCurrent(&cod1SpawnControllerScope))&&
      ((spawn&&o==cod1Sight&&!o->cancelled)||ActorSightSame(o,controller));
 }
 o->checking=0;
 return ok;
}
/* One local interval for the cached eyes or the pre-trace arithmetic.
 * Only UPDATE can also close the inner face-tag checks. */
static int ActorSightSynchronous(const C1ActorSight*o){
 if(!o||o!=cod1Sight||o->checking)return 0;
 if(!o->update)return ActorSightSpawnReadOnly(o)&&(!o->pair||!o->pair->reading);
 return ActorSightLocalPath(o)&&!o->actor.turretMount.mounted&&
    (!o->pair||(!o->pair->prior&&o->pair->actor.alive&&!o->pair->actor.turretMount.mounted));
}
static int ActorSightDeathTagLease(C1FActorTagCall*c){
 const C1ActorSight*o=cod1Sight;
 const C1SightPeer*p;
 if(!o||o->cancelled||c->current!=ActorSightCurrent||c->context!=o||
    !(p=o->pair)||!p->reading||c->borrowed!=p->ref||c->poseRead!=p->prior||
    (p->prior&&p->prior->pendingMuzzle!=C1_POSE_DEATH_SIGHT)||
    c->now!=o->now||strcmp(c->copiedName,"BIP01 HEAD"))return 0;
 return ActorMapDeathSightLease(c->borrowed,&c->lease)&&
    !memcmp(&c->lease,&o->target,sizeof(c->lease));
}
/* Reset increments this revision. The initial loaded bank can be revision 0. */
static int ActorSightTagOwned(const C1FActorTagCall*c,uint64_t*bind){
 C1ActorSight*o=cod1Sight;
 if(o&&o->pair&&o->pair->reading){
  const C1SightPeer*p=o->pair;
  if(c->current!=ActorSightCurrent||c->context!=o||!p->ref||c->borrowed!=p->ref||
     !c->scripted||c->jumper||c->poseRead!=p->prior||c->now!=o->now||
     strcmp(c->copiedName,"BIP01 HEAD")||memcmp(&c->lease,&o->target,sizeof(c->lease))||
     c->treeOwnerIdentity!=p->identity||o->cancelled||o->loco!=cod1LocoResources.revision)return 0;
  if(bind){*bind=o->loco;return 1;}
  return c->sourcePose==2&&c->sourceRevision==o->loco;
 }
 if(!(o&&c->current==ActorSightCurrent&&c->context==o&&o->ref&&c->borrowed==o->ref&&
  (o->initial?(!c->scripted&&!c->genericBefore.used&&ActorTargetPoseCurrent(o)):c->scripted)&&
  !c->jumper&&c->poseRead==o->prior&&c->now==o->now&&!strcmp(c->copiedName,"BIP01 HEAD")&&
  !memcmp(&c->lease,&o->observer,sizeof(c->lease))&&c->treeOwnerIdentity==o->identity&&
  !o->cancelled&&o->loco==cod1LocoResources.revision))return 0;
 if(bind){*bind=o->loco;return 1;}
 return c->sourcePose==2&&c->sourceRevision==o->loco;
}
static const c1ab14Clip_t*ActorSightClip(const C1FActorTagCall*c,unsigned source){
 C1MapClipRead clip;
 return ActorSightTagOwned(c,NULL)&&ActorMapClipRead(source,c->actor.epoch,&clip)?
  (const c1ab14Clip_t*)clip.body:NULL;
}
static int ActorSightProjection(const C1ActorSight*o){
 C1MapSetReview check={0};
 int ok;
 check.items=check.local;check.capacity=sizeof(check.local)/sizeof(*check.local);
 if(o->pair&&o->pair->reading)
  ok=C1XAnimStart(&check.tx,&cod1ActorXAnim[o->target.actorIndex].tree)&&
     ActorMapReviewRows(&check,&o->pair->graph,0);
 else
  ok=C1XAnimStart(&check.tx,&cod1ActorXAnim[o->observer.actorIndex].tree)&&
     ActorMapReviewRows(&check,&o->graph,0);
 C1XAnimDiscard(&check.tx);if(check.items!=check.local)free(check.items);
 return ok;
}

#include "g_cod1_actor_map_sight_pose.inc"
#include "g_cod1_actor_point_sight.inc"
static int ActorSightOwner(const GscEntityRef*ref,const cod1ActorLease_t*t){
 if(!ref->epoch&&!ref->slot&&!ref->generation)return 0;
 return ActorRefEqual(ref,&t->entity)?1:-1;
}
static int ActorSightPeerEye(C1ActorSight*o,C1ActorEyeCache*out,int*held){
 C1SightPeer*p=o->pair;
 C1ActorEyeCache eye=p->cache;
 float matrix[16];
 const cod1ActorLease_t*t=&o->target;
 if(!eye.valid||!eye.direction||eye.tick!=o->now||memcmp(&eye.lease,t,sizeof(*t))){
  int read,local;
  if(!o->now||(!*held&&!ActorSightCurrent(o)))return 0;
  *held=0;
  p->reading=1;
  char headTag[]="BIP01 HEAD";
  read=ActorFaceTagMatrixRead(p->ref,headTag,o->now,matrix,ActorSightCurrent,o,p->prior);
  p->reading=0;
  if(!read||!ActorEyeMatrixOrigin(matrix,eye.origin)||!ActorEyeHeading(matrix,eye.forward))return 0;
  eye.tick=o->now;eye.valid=eye.direction=1;eye.lease=*t;
  /* The matrix consumed the old check. Reclassify before the fresh
   * check. Only a cached observer eye can reuse it on return. */
  local=ActorSightSynchronous(o);
  if(!ActorSightCurrent(o))return 0;
  *held=local;
 }else if(!*held&&!ActorSightCurrent(o))return 0;
 *out=eye;return 1;
}
/* Other live assignments do not turn an unrelated opponent into the
 * selected enemy, favorite or current movement goal. */
static int ActorSightRelation(const GscEntityRef*ref,const cod1ActorLease_t*t){
 int same=ActorSightOwner(ref,t);
 return same<0&&G_Cod1EntitySameAllocation(ref)?0:same;
}
static int ActorSightSample(const C1VisibilityPlan*p,const cod1ActorLease_t*t,char*error,size_t cap,
 const C1MapPerception*update,C1ALCall*script){
 const cod1ActorLease_t*l=&p->observer;
 const unsigned i=l->actorIndex,j=t->sentientIndex;
 C1ActorSight*o;
 cod1ActorRecord_t*a;
 const cod1ActorAllocatorDefaults_t*d;
 const playerState_t*ps;
 C1ActorEyeCache eye,other={0};
 C1ActorPoseRead prior,observerPrior;
 GscEntityRef targetRef=t->entity;
 const int isPeer=t->kind==COD1_ACTOR_LEASE_ACTOR;
 c1per14Observation_t sample={0};
 cod1DirectFogVisibility_t fog={0},after;
 float end[3],matrix[16];
 GscEntityRef ref=l->entity;
 int enemy,favorite,goal,required,held,ok=0;
 uint32_t hit=0;
 const char*why="ownership";
 if(cod1Sight){ActorSightCancel();return 0;}
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||
    (isPeer?(t->actorIndex==i||t->sentientIndex==l->sentientIndex||g_entities[t->entity.slot].client):
     (t->kind!=COD1_ACTOR_LEASE_PLAYER||t->entity.slot||!level.clients||level.maxclients<1||
      g_entities[t->entity.slot].client!=level.clients))||p->frame!=level.framenum||p->now!=level.time||
    (script?(update||!ActorScriptSightOwner(script,l,t)):
     update?(!ActorMapPerceptionSame(update)||memcmp(l,ActorMapSenseLease(update),sizeof(*l))):
     cod1TargetScan?!ActorTargetScanCurrent(cod1TargetScan,l):
     (memcmp(l,&cod1SpawnControllerScope.lease,sizeof(*l))||!cod1SpawnControllerScope.active))){
  EntityError(error,cap,script?"CanSee: changed script observer or target":
   update?"map native6A2B0 requires held UPDATE and a current observer/target pair":
   cod1TargetScan?"spawn native6A2B0 requires a current node scan and observer/target pair":
   "spawn native6A2B0 requires returned map INIT and a current observer/target pair");return 0;
 }
 a=cod1Actors+i;
 if(!ActorVisibilityBinding(a,t)||a->nativeVisibilityQueriesF0!=p->queries)return 0;
 /* Static initialization and ActorSightRelease clear all control
  * fields. Capture contains no provider before publication. */
 o=&cod1SightStorage.sample;
 if(script)o->script=script;
 else if(!update&&cod1TargetScan)o->initial=cod1TargetScan;
 else if(!update)o->scope=cod1SpawnControllerScope;
 o->update=update;o->observer=*l;o->target=*t;o->bank=cod1GenericMapOwner;
 o->now=p->now;o->frame=p->frame;o->generation=cod1MapTrees.generation;o->peer=cod1GenericMapPeer;
 o->loco=cod1LocoResources.revision;o->look=cod1GenericLookRevision;
 o->face=cod1FaceResources.revision;o->scripted=cod1ScriptedResources.revision;
 o->identity=cod1ActorXAnim[i].identity;o->tree=cod1ActorXAnim[i].tree;
 ActorSightClockStore(&o->clock,&o->notes,cod1FaceFrames+i);o->graph=cod1GenericActors[i];
 memcpy(&o->actor,a,sizeof(o->actor));
 o->from=cod1Sentients[l->sentientIndex];o->to=cod1Sentients[j];
 o->body=g_entities[ref.slot];o->targetBody=g_entities[t->entity.slot];
 o->cache=cod1ActorEyes[i];o->ref=&ref;cod1Sight=o;
 if(script&&script->eye.tick<o->now){
  if(!ActorPoseReadBegin(&ref,o->now,&observerPrior))goto done;
  o->prior=&observerPrior;
 }
 if(isPeer){
  unsigned k=t->actorIndex;
  C1SightPeer*peer=o->pair=&cod1SightStorage.peer;
  why="target clock";
  peer->ref=&targetRef;peer->identity=cod1ActorXAnim[k].identity;
  peer->graph=cod1GenericActors[k];peer->tree=cod1ActorXAnim[k].tree;
  ActorSightClockStore(&peer->clock,&peer->notes,cod1FaceFrames+k);
  memcpy(&peer->actor,cod1Actors+k,sizeof(peer->actor));peer->cache=cod1ActorEyes[k];
  if(ActorSightClockTick(&peer->clock)<o->now){
   if(!ActorPoseReadBeginMode(&targetRef,o->now,&prior,peer->actor.alive?0:C1_POSE_DEATH_SIGHT))goto done;
   peer->prior=&prior;
  }
 }else o->ps=level.clients->ps;
 why="target ownership";
 /* The projection, relation tests and cached eye reads below are local.
  * Any actual matrix request consumes this proof before entering the
  * resource/pose path. Never carry it over a provider or a fog query. */
 held=ActorSightSynchronous(o);
 /* A fresh review has no edit rows. At most one dependency per slot
  * can be appended. Never carry the spawn read over heap growth. */
 if(held&&!update&&o->tree.high>sizeof(((C1MapSetReview*)0)->local)/sizeof(((C1MapSetReview*)0)->local[0]))held=0;
 if(!ActorSightCurrent(o)||!ActorSightProjection(o))goto done;
 why="target";
 d=&o->actor.defaults.allocation;ps=&o->ps;
 enemy=ActorSightRelation(&o->from.enemy,t);favorite=ActorSightRelation(&o->actor.favoriteEnemy10f8,t);
 goal=ActorSightRelation(&o->from.rawGoal.entityGoal,t);
 if(!o->from.enemyKnown||enemy<0||favorite<0||goal<0||!isfinite(d->visibilitythreshold))goto done;
 if(isPeer){
  why="target head";
  if(!isfinite(o->pair->actor.defaults.allocation.visibilitythreshold)||
     !ActorSightPeerEye(o,&other,&held))goto done;
  memcpy(end,other.origin,12);
 }else if((ps->leanf&&!BG_Cod1LeanActive(ps))||
    !ActorSightPlayer(o->targetBody.r.currentOrigin,BG_Cod1LeanEyeHeight(ps),ps->viewangles[YAW],ps->leanf,end))goto done;
 why="head";
 eye=o->cache;
 if(!eye.valid||!eye.direction||eye.tick!=o->now||memcmp(&eye.lease,l,sizeof(*l))){
  held=0;
  char headTag[]="BIP01 HEAD";
  if(!o->now||!ActorFaceTagMatrixRead(&ref,headTag,o->now,matrix,ActorSightCurrent,o,o->prior)||
     !ActorEyeMatrixOrigin(matrix,eye.origin)||!ActorEyeHeading(matrix,eye.forward))goto done;
  eye.tick=o->now;eye.valid=eye.direction=1;eye.lease=*l;
 }
 if(!eye.direction||(!held&&!ActorSightCurrent(o)))goto done;
 why="fog";
 if(d->maxsightdistsqrd){
  /* The configstring read can change the owner. Establish a new
   * local check only after it returns, before the pure FOV math. */
  if(!G_Cod1DirectFogVisibility(&fog))goto done;
  held=ActorSightSynchronous(o);
  if(!ActorSightCurrent(o))goto done;
 }
 required=ActorSightRequired(&eye,end,d->fovcosine,d->maxsightdistsqrd,fog.squared,enemy||favorite);
 if(required<0)goto done;
 if(required){
  why="ENGINE point sight query refused";
  if(!ActorSightQuery(o,&eye,end,&hit,held))goto done;
 }
 why="changed owner";
 if(d->maxsightdistsqrd&&(!G_Cod1DirectFogVisibility(&after)||memcmp(&fog,&after,sizeof(fog))))goto done;
 if(!ActorSightCurrent(o)||!ActorSightProjection(o))goto done;
 sample.time=(uint32_t)p->now;sample.sentient54=o->to.observation54;sample.sentient58=o->to.observation58;
 memcpy(sample.observerOrigin,o->body.r.currentOrigin,12);memcpy(sample.targetOrigin,o->targetBody.r.currentOrigin,12);
 /* Commit the cache and the entire row together, after the last callback. */
 cod1ActorEyes[i]=eye;
 ActorSightStore(a->observations.row+j,&sample,d->visibilitythreshold,required?&hit:NULL,
   goal?&a->rawGoalCell07e4:NULL,a->goalObservationTail);
 a->observationTargets[j].owner=t->entity;a->observationTargets[j].serial=t->serial;
 if(isPeer){
  cod1ActorRecord_t*target=cod1Actors+t->actorIndex;
  const unsigned index=l->sentientIndex;
  cod1ActorEyes[t->actorIndex]=other;
  if(ActorSightReciprocal(target->observations.row+index,&sample,o->from.observation54,
     o->from.observation58,o->pair->actor.defaults.allocation.visibilitythreshold,required?&hit:NULL)){
   target->observationTargets[index].owner=l->entity;
   target->observationTargets[index].serial=l->serial;
  }
 }
 if(update)ActorMapSightMirror(update,a,j,goal);
 if(isPeer&&!o->pair->actor.alive&&g_debugMove.integer>1)
  G_Printf("[death sight] observer=%u target=%u tick=%d base=%d pose=%d\n",
    l->entity.slot,t->entity.slot,o->now,o->pair->actor.turretMount.currentStack[0],ActorSightClockTick(&o->pair->clock));
 ok=1;
done:
 ActorSightRelease(isPeer);
 if(!ok){
  char message[192];
  Com_sprintf(message,sizeof(message),"%s native6A2B0 %s: observer=%u target=%u index=%u now=%d",
   script?"CanSee":"spawn",why,l->entity.slot,t->entity.slot,j,p->now);
  EntityError(error,cap,message);
 }
 return ok;
}

static int ActorSpawnSight(const C1VisibilityPlan*p,const cod1ActorLease_t*t,char*error,size_t cap,
 const C1MapPerception*update){
 return ActorSightSample(p,t,error,cap,update,NULL);
}
/* 6A680 falls through to a single 6A2B0 observation on expiry.
 * Keep the periodic scan cursor, threat selection and combat order.
 * Never use invalid history as a cache hit, even on a reused index. */
static int ActorMapScriptSight(C1ALCall*c,const cod1ActorLease_t*t,int latency,float*visibility,
 char*error,size_t cap){
 C1VisibilityPlan plan={0};
 C1ALCall read;
 const cod1ActorRecord_t*a;
 const uint32_t*row;
 uint32_t stamp;
 float previous;
 if(!c||!t||!visibility||latency<0||cod1Sight||!cod1GenericMapOwner.program||
    c->now<=0||c->now!=level.time||!ActorLeaseValid(&c->lease)||!ActorLeaseValid(t)||
    c->lease.sentientIndex==t->sentientIndex)return 0;
 a=cod1Actors+c->lease.actorIndex;
 if(!ActorVisibilityBinding(a,t))return 0;
 row=a->observations.row[t->sentientIndex].word;
 memcpy(&previous,row+1,sizeof(previous));
 stamp=row[2];
 if(!isfinite(previous)||previous<0||previous>1||stamp>(uint32_t)c->now)return 0;
 read=*c;read.mapEye=2;
 if(!ActorMapEyeRead(&read.lease,read.now,&read.eye,0)||
    !ActorScriptSightOwner(&read,&c->lease,t)||
    !ActorLookTracePose(&read,GSC_ACTOR_LOOK_CAN_SEE))return 0;
 plan.observer=read.lease;plan.frame=level.framenum;plan.now=read.now;
 plan.queries=a->nativeVisibilityQueriesF0;
 if(!ActorSightSample(&plan,t,error,cap,NULL,&read))return 0;
 /* No further provider call after publishing the row. */
 if(cod1Sight||!ActorScriptSightOwner(&read,&c->lease,t)||row[2]!=(uint32_t)read.now||
    !ActorMapSightFraction(a,t,read.now,latency,visibility))return 0;
 if(g_debugMove.integer>1)
    G_Printf("[script sight] owner=%u target=%u tick=%d prior=%u latency=%d traced=%d fraction=%.4f\n",
       read.lease.entity.slot,t->entity.slot,read.now,stamp,latency,
       plan.queries!=a->nativeVisibilityQueriesF0,*visibility);
 return 1;
}

/* Called while the BSP constructor owns this exact returned row. The
 * target scope expires at the end of the synchronous sight/threat pass. */
static int ActorPlacedTargetBank(ActorTargetScope*c,const cod1ActorLease_t*l){
 if(!c||!c->api||c->session||!c->api->current||c->api->current(c->api->context)!=1||
    !ActorTargetPhaseCurrent(c,l,1)||!cod1GenericMapOwner.id||!cod1GenericMapOwner.program||
    cod1GenericMapOwner.epoch!=l->entity.epoch||
    !G_Cod1ActorPlacedMapDataCurrent(&cod1GenericMapOwner,C1GA_COUNT-1))return 0;
 c->id=cod1GenericMapOwner.id;c->program=cod1GenericMapOwner.program;
 return 1;
}
/* Node scans and returned INIT are distinct from a held UPDATE. */
static int ActorThreatMapOwner(const cod1ActorLease_t*l){
 C1SpawnControllerScope*f=&cod1SpawnControllerScope;
 const cod1ActorScriptedController_t*m=&cod1Actors[l->actorIndex].scriptedController;
 const C1FaceFrame*clock=cod1FaceFrames+l->actorIndex;
 const C1GARecord*r=cod1GenericActors+l->actorIndex;
 if(cod1TargetScan)return !f->active&&!cod1Sight&&!cod1ControllerOperation.busy&&
  !cod1ActorLookOperation.busy&&cod1TargetScan->scope.id==cod1GenericMapOwner.id&&
  cod1TargetScan->scope.program==cod1GenericMapOwner.program&&
  G_Cod1ActorPlacedMapDataCurrent(&cod1GenericMapOwner,C1GA_COUNT-1)&&
  ActorTargetScanCurrent(cod1TargetScan,l)?C1THREAT_NODE:0;
 return f->active&&!f->cancelled&&!memcmp(&f->lease,l,sizeof(*l))&&
  !cod1Sight&&!cod1ControllerOperation.busy&&!cod1ActorLookOperation.busy&&
  f->session&&f->id&&f->id==cod1GenericMapOwner.id&&f->program&&f->program==cod1GenericMapOwner.program&&
  ActorSpawnControllerCurrent(f)&&G_Cod1ActorPlacedMapDataCurrent(&cod1GenericMapOwner,C1GA_COUNT-1)&&
  m->initialized&&!m->invalid&&m->entered&&m->actorSerial==l->serial&&m->revision&&
  m->initTask==f->run.task_serial&&m->entered_ms==level.time&&m->runtime==r->runtime&&m->catalog==r->catalog&&
  r->used&&r->tick==level.time&&!memcmp(&r->lease,l,sizeof(*l))&&
  clock->selected&&clock->scripted&&!clock->open&&clock->tick==level.time&&clock->gameFrame==level.framenum&&
  !memcmp(&clock->lease,l,sizeof(*l))?C1THREAT_INIT:0;
}
