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

/* The +10 cell is retained unless ENGINE actually wrote it. The threshold
 * check is independent of the boolean line result, including threshold 0.
 * For a player there is no reciprocal actor observation at 6A5BD. */
static void ActorSightStore(c1per14Row_t*row,const c1per14Observation_t*sample,
 float threshold,const uint32_t*hit,uint32_t*goal,uint32_t*tail){
 uint32_t*w=row->word;
 float value=(hit&&!*hit)?1.0f:0.0f;
 uint32_t passed=value>=threshold;
 if(hit)w[4]=*hit;
 if(goal){
  *goal=(*goal&UINT32_C(0xffffff00))|passed;
  memcpy(tail,&value,4);tail[1]=sample->time;
  if(passed)tail[2]=sample->time;
 }
 w[0]=(w[0]&UINT32_C(0xffffff00))|passed;
 memcpy(w+1,&value,4);w[2]=sample->time;
 if(passed){w[3]=sample->time;w[7]=0;C1PER14_Observe(row,sample);}
}

/* INIT and held normal UPDATE have separate, nontransferable owners.
 * Both require the current map bank, tree and real player. */
typedef struct {
 C1SpawnControllerScope scope;
 cod1ActorLease_t observer,target;
 const C1MapPerception*update;
 cod1ActorBankOwner_t bank;
 int now,frame,cancelled,checking,queryIssued;
 uint64_t generation,peer,loco,look,face,scripted,identity;
 C1GARecord graph;
 c1XAnimTree_t tree;
 C1FaceFrame clock;
 cod1ActorRecord_t actor;
 cod1SentientRecord_t from,to;
 gentity_t body,player;
 playerState_t ps;
 C1ActorEyeCache cache;
 const GscEntityRef*ref;
} C1ActorSight;
static C1ActorSight*cod1Sight;
#include "g_cod1_actor_map_perception.inc"
static int ActorSightPrivate(const void*p,size_t n){
 return ActorOverlap(p,n,&cod1Sight,sizeof(cod1Sight))||
  (cod1Sight&&(ActorOverlap(p,n,cod1Sight,sizeof(*cod1Sight))||
    (cod1Sight->update&&ActorOverlap(p,n,cod1Sight->update,sizeof(*cod1Sight->update)))));
}
static void ActorSightCancel(void){if(cod1Sight)cod1Sight->cancelled=1;}
static int ActorSightSame(const C1ActorSight*o){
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
    (o->update?
     (!ActorMapPerceptionSame(o->update)||memcmp(l,ActorMapSenseLease(o->update),sizeof(*l))||
      memcmp(&o->bank,ActorMapSenseBank(o->update),sizeof(o->bank))):
     (cod1ControllerOperation.busy||memcmp(f,&o->scope,sizeof(*f))||!f->active||f->cancelled||!f->session||
      memcmp(l,&f->lease,sizeof(*l))||!f->borrowed||memcmp(f->borrowed,&f->seal,sizeof(f->seal))||
      f->now!=o->now||o->bank.program!=f->program||o->bank.id!=f->id))||
    !ActorLeaseValid(l)||!ActorLeaseValid(t)||
    !G_Cod1ActorPlacedMapDataCurrent(&o->bank,C1GA_COUNT-1)||
    !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,o->bank.epoch,o->bank.program)||
    cod1NativeAnimEnabled||cod1NativeDObjEnabled||cod1ActorLookOperation.busy||
    cod1FaceFrameOperation||cod1MapReview||cod1DisplacedReview||
    cod1MapTrees.poseBusy||cod1MapTrees.closing||cod1MapTrees.moving||cod1MapTrees.deferred[i].used||
    !o->generation||cod1MapTrees.generation!=o->generation||cod1GenericMapPeer!=o->peer||
    o->loco==UINT64_MAX||cod1LocoResources.revision!=o->loco||cod1GenericLookRevision!=o->look||
    cod1FaceResources.revision!=o->face||cod1ScriptedResources.revision!=o->scripted||
    !G_Cod1ActorReserveSettled()||a->turretMount.mounted||!a->dobj.present||
    a->modelBusy||a->modelMethodBusy||a->dobj.busy||a->spatial.busy||!ActorMapLookModel(l,a)||
    !m->initialized||!m->entered||!m->revision||m->actorSerial!=l->serial||
    !m->initTask||(!o->update&&(m->initTask!=f->run.task_serial||m->entered_ms!=o->now))||
    m->runtime!=r->runtime||m->catalog!=r->catalog||
    !c->selected||!c->scripted||c->open||c->tick!=o->now||c->gameFrame!=o->frame||
    c->identity!=o->identity||memcmp(&c->lease,l,sizeof(*l))||memcmp(c,&o->clock,sizeof(*c))||
    !r->used||r->detachedMG||r->tick!=o->now||memcmp(&r->lease,l,sizeof(*l))||
    !ActorGenericReadOwnerCurrent(r,&o->graph,o->identity)||o->identity!=cod1ActorXAnim[i].identity||
    !r->revision||r->revision!=cod1MapTrees.projection[i].record||!ActorReserveProjection(r)||
    !(tree=ActorMapTreeForLease(l))||!tree->revision||tree->revision!=cod1MapTrees.projection[i].tree||
    memcmp(tree,&o->tree,sizeof(*tree)))return 0;
 return !memcmp(cod1ActorEyes+i,&o->cache,sizeof(o->cache))&&
   !memcmp(cod1Sentients+l->sentientIndex,&o->from,sizeof(o->from))&&
   !memcmp(cod1Sentients+t->sentientIndex,&o->to,sizeof(o->to))&&
   !memcmp(g_entities+l->entity.slot,&o->body,sizeof(o->body))&&
   !memcmp(g_entities+t->entity.slot,&o->player,sizeof(o->player))&&
   o->player.client==level.clients&&level.clients&&o->player.client->pers.connected==CON_CONNECTED&&
   !memcmp(&o->player.client->ps,&o->ps,sizeof(o->ps))&&!memcmp(a,&o->actor,sizeof(*a));
}
static int ActorSightCurrent(void*ctx){
 C1ActorSight*o=ctx;
 int ok;
 if(!o||o!=cod1Sight)return 0;
 if(o->checking){o->cancelled=1;return 0;}
 o->checking=1;
 ok=ActorSightSame(o)&&(o->update?ActorMapPerceptionCurrent(o->update):
    ActorSpawnControllerCurrent(&cod1SpawnControllerScope))&&ActorSightSame(o);
 o->checking=0;
 return ok;
}
/* Reset increments this revision. The initial loaded bank can be revision 0. */
static int ActorSightTagOwned(const C1FActorTagCall*c,uint64_t*bind){
 C1ActorSight*o=cod1Sight;
 if(!(o&&c->current==ActorSightCurrent&&c->context==o&&o->ref&&c->borrowed==o->ref&&
  c->scripted&&!c->jumper&&!c->poseRead&&c->now==o->now&&!strcmp(c->copiedName,"BIP01 HEAD")&&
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
static int ActorSpawnSight(const C1VisibilityPlan*p,const cod1ActorLease_t*t,char*error,size_t cap,
 const C1MapPerception*update){
 const cod1ActorLease_t*l=&p->observer;
 const unsigned i=l->actorIndex,j=t->sentientIndex;
 C1ActorSight*o;
 cod1ActorRecord_t*a;
 const cod1ActorAllocatorDefaults_t*d;
 const playerState_t*ps;
 C1ActorEyeCache eye;
 c1per14Observation_t sample={0};
 cod1DirectFogVisibility_t fog={0},after;
 float end[3],matrix[16];
 GscEntityRef ref=l->entity;
 int enemy,favorite,goal,required,ok=0;
 uint32_t hit=0;
 const char*why="ownership";
 if(cod1Sight){ActorSightCancel();return 0;}
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||
    t->kind!=COD1_ACTOR_LEASE_PLAYER||t->entity.slot||!level.clients||level.maxclients<1||
    g_entities[t->entity.slot].client!=level.clients||p->frame!=level.framenum||p->now!=level.time||
    (update?(!ActorMapPerceptionSame(update)||memcmp(l,ActorMapSenseLease(update),sizeof(*l))):
     (memcmp(l,&cod1SpawnControllerScope.lease,sizeof(*l))||!cod1SpawnControllerScope.active))){
  EntityError(error,cap,update?"map native6A2B0 requires held UPDATE and an actual player pair":
   "spawn native6A2B0 requires returned map INIT and an actual player pair");return 0;
 }
 a=cod1Actors+i;
 if(!ActorVisibilityBinding(a,t)||a->nativeVisibilityQueriesF0!=p->queries)return 0;
 o=calloc(1,sizeof(*o));if(!o)return 0;
 if(!update)o->scope=cod1SpawnControllerScope;
 o->update=update;o->observer=*l;o->target=*t;o->bank=cod1GenericMapOwner;
 o->now=p->now;o->frame=p->frame;o->generation=cod1MapTrees.generation;o->peer=cod1GenericMapPeer;
 o->loco=cod1LocoResources.revision;o->look=cod1GenericLookRevision;
 o->face=cod1FaceResources.revision;o->scripted=cod1ScriptedResources.revision;
 o->identity=cod1ActorXAnim[i].identity;o->tree=cod1ActorXAnim[i].tree;
 o->clock=cod1FaceFrames[i];o->graph=cod1GenericActors[i];o->actor=*a;
 o->from=cod1Sentients[l->sentientIndex];o->to=cod1Sentients[j];
 o->body=g_entities[ref.slot];o->player=g_entities[t->entity.slot];o->ps=level.clients->ps;
 o->cache=cod1ActorEyes[i];o->ref=&ref;cod1Sight=o;
 if(!ActorSightCurrent(o)||!ActorSightProjection(o))goto done;
 why="target";
 d=&o->actor.defaults.allocation;ps=&o->ps;
 enemy=ActorSightOwner(&o->from.enemy,t);favorite=ActorSightOwner(&o->actor.favoriteEnemy10f8,t);
 goal=ActorSightOwner(&o->from.rawGoal.entityGoal,t);
 if(!o->from.enemyKnown||enemy<0||favorite<0||goal<0||!isfinite(d->visibilitythreshold)||
    (ps->leanf&&!BG_Cod1LeanActive(ps))||
    !ActorSightPlayer(o->player.r.currentOrigin,BG_Cod1LeanEyeHeight(ps),ps->viewangles[YAW],ps->leanf,end))goto done;
 why="head";
 eye=o->cache;
 if(!eye.valid||!eye.direction||eye.tick!=o->now||memcmp(&eye.lease,l,sizeof(*l))){
  if(!o->now||!ActorFaceTagMatrixRead(&ref,"BIP01 HEAD",o->now,matrix,ActorSightCurrent,o,NULL)||
     !ActorEyeMatrixOrigin(matrix,eye.origin)||!ActorEyeHeading(matrix,eye.forward))goto done;
  eye.tick=o->now;eye.valid=eye.direction=1;eye.lease=*l;
 }
 if(!eye.direction||!ActorSightCurrent(o))goto done;
 why="fog";
 if(d->maxsightdistsqrd&&(!G_Cod1DirectFogVisibility(&fog)||!ActorSightCurrent(o)))goto done;
 required=ActorSightRequired(&eye,end,d->fovcosine,d->maxsightdistsqrd,fog.squared,enemy||favorite);
 if(required<0)goto done;
 if(required){
  why="ENGINE point sight query refused";
  if(!ActorSightQuery(o,&eye,end,&hit))goto done;
 }
 why="changed owner";
 if(d->maxsightdistsqrd&&(!G_Cod1DirectFogVisibility(&after)||memcmp(&fog,&after,sizeof(fog))))goto done;
 if(!ActorSightCurrent(o)||!ActorSightProjection(o))goto done;
 sample.time=(uint32_t)p->now;sample.sentient54=o->to.observation54;sample.sentient58=o->to.observation58;
 memcpy(sample.observerOrigin,o->body.r.currentOrigin,12);memcpy(sample.targetOrigin,o->player.r.currentOrigin,12);
 /* Commit the cache and the entire row together, after the last callback. */
 cod1ActorEyes[i]=eye;
 ActorSightStore(a->observations.row+j,&sample,d->visibilitythreshold,required?&hit:NULL,
   goal?&a->rawGoalCell07e4:NULL,a->goalObservationTail);
 a->observationTargets[j].owner=t->entity;a->observationTargets[j].serial=t->serial;
 if(update)ActorMapSightMirror(update,a,j,goal);
 ok=1;
done:
 cod1Sight=NULL;free(o);
 if(!ok){
  char message[192];
  Com_sprintf(message,sizeof(message),"spawn native6A2B0 %s: observer=%u target=%u index=%u now=%d",
   why,l->entity.slot,t->entity.slot,j,p->now);
  EntityError(error,cap,message);
 }
 return ok;
}

/* Native threat selection here is part of the one dynamic post-INIT
 * sequence. Earlier node scans and frame callers have no such grant. */
static int ActorThreatMapOwner(const cod1ActorLease_t*l){
 C1SpawnControllerScope*f=&cod1SpawnControllerScope;
 const cod1ActorScriptedController_t*m=&cod1Actors[l->actorIndex].scriptedController;
 const C1FaceFrame*clock=cod1FaceFrames+l->actorIndex;
 const C1GARecord*r=cod1GenericActors+l->actorIndex;
 return f->active&&!f->cancelled&&!memcmp(&f->lease,l,sizeof(*l))&&
  !cod1Sight&&!cod1ControllerOperation.busy&&!cod1ActorLookOperation.busy&&
  f->session&&f->id&&f->id==cod1GenericMapOwner.id&&f->program&&f->program==cod1GenericMapOwner.program&&
  ActorSpawnControllerCurrent(f)&&G_Cod1ActorPlacedMapDataCurrent(&cod1GenericMapOwner,C1GA_COUNT-1)&&
  m->initialized&&!m->invalid&&m->entered&&m->actorSerial==l->serial&&m->revision&&
  m->initTask==f->run.task_serial&&m->entered_ms==level.time&&m->runtime==r->runtime&&m->catalog==r->catalog&&
  r->used&&r->tick==level.time&&!memcmp(&r->lease,l,sizeof(*l))&&
  clock->selected&&clock->scripted&&!clock->open&&clock->tick==level.time&&clock->gameFrame==level.framenum&&
  !memcmp(&clock->lease,l,sizeof(*l));
}
