/* Private to the translation unit after actor_spawn_sight. No ABI or live caller.
 * M21Current must identify a synchronous, sealed operation, never load a log. */
typedef struct {
 cod1ActorLease_t observer,player;
 int now,frame;
 uint64_t generation,tree;
 uint32_t queries;
 int sample,issued,status,hit;
 C1ActorEyeCache eye;
 float height,yaw,lean,fogSquared;
 cod1SpatialTraceQuery_t ray;
 uint32_t previous;
} M21Inputs;

typedef struct {
 int complete;
 C1ThreatBest best;
 uint32_t queries;
 int sampled;
 c1per14Row_t row;
} M21Result;

static const M21Inputs *M21Current(void);

static int M21Empty(const GscEntityRef*r){
 return !r->epoch&&!r->slot&&!r->generation;
}

static M21Result M21Evaluate(void){
 M21Result reject={0},out={0};
 const M21Inputs*o=M21Current();
 const cod1ActorLease_t*l;
 const cod1ActorRecord_t*a;
 const cod1SentientRecord_t*s;
 C1VisibilityPlan p={0};
 cod1ActorLease_t t={0};
 c1per14ScanCell_t cells[C1PER14_SLOTS];
 unsigned from=0,team;
 int i;
 if(!o||o->generation!=1||!o->tree||o->now!=level.time||o->now<=0||
    o->frame!=level.framenum)return reject;
 l=&o->observer;
 if(!ActorPerceptionTailTeam(l,&team)||team!=1||
    g_cod1AIDebugThreat.integer==(int)l->entity.slot)return reject;
 a=cod1Actors+l->actorIndex;s=cod1Sentients+l->sentientIndex;
 if(!a->nativeDataInitialized||!s->enemyKnown||!M21Empty(&s->enemy)||
    !M21Empty(&a->favoriteEnemy10f8)||!M21Empty(&s->rawGoal.entityGoal)||
    (s->nativeEnemyDeadline38&&level.time>=s->nativeEnemyDeadline38)||
    !ActorVisibilityCollect(l,&p)||p.queries!=o->queries)return reject;
 out.queries=p.queries;
 i=ActorVisibilityNext(&p,&t);
 if(i>=0){
  const cod1SentientRecord_t*target=cod1Sentients+i;
  const cod1ActorAllocatorDefaults_t*d=&a->defaults.allocation;
  c1per14Observation_t sample={0};
  uint32_t hit;
  int need;
  float end[3];
  if(o->sample!=1||t.kind!=COD1_ACTOR_LEASE_PLAYER||t.entity.slot||
     memcmp(&t,&o->player,sizeof(t))||!level.clients||level.maxclients<1||
     g_entities[0].client!=level.clients||!o->eye.valid||!o->eye.direction||
     o->eye.tick!=o->now||memcmp(&o->eye.lease,l,sizeof(*l))||
     !C1TeleportFinite(o->eye.origin)||!C1TeleportFinite(o->eye.forward)||
     !isfinite(d->visibilitythreshold)||!isfinite(o->yaw)||
     !ActorSightPlayer(g_entities[0].r.currentOrigin,o->height,o->yaw,o->lean,end))return reject;
  need=ActorSightRequired(&o->eye,end,d->fovcosine,d->maxsightdistsqrd,o->fogSquared,0);
  if(need<0||o->issued!=need)return reject;
  out.row=a->observations.row[i];
  if(need){
   cod1SpatialTraceQuery_t q={0};
   q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
   memcpy(q.start,o->eye.origin,12);memcpy(q.end,end,12);
   q.passEntity[0]=(int)l->entity.slot;q.passEntity[1]=(int)t.entity.slot;
   q.contentsMask=UINT32_C(0x0280d003);
   if(o->status!=COD1_SPATIAL_OK||o->hit< -1||o->previous!=out.row.word[4]||
      memcmp(&o->ray,&q,sizeof(q)))return reject;
   memcpy(&hit,&o->hit,4);
   ++out.queries;
  }
  sample.time=(uint32_t)o->now;sample.sentient54=target->observation54;
  sample.sentient58=target->observation58;
  memcpy(sample.observerOrigin,g_entities[l->entity.slot].r.currentOrigin,12);
  memcpy(sample.targetOrigin,g_entities[t.entity.slot].r.currentOrigin,12);
  ActorSightStore(&out.row,&sample,d->visibilitythreshold,need?&hit:NULL,NULL,NULL);
  out.sampled=i+1;
  /* A query ends this traversal even at wrap. Without one, do not invent
   * an actor sight provider for any other due opponent. */
  if(!need&&ActorVisibilityNext(&p,&t)!=C1PER14_NONE)return reject;
 }else if(i!=C1PER14_NONE||o->sample||o->issued)return reject;
 if(!ActorPerceptionPoolRead(cells))return reject;
 out.best.score=INT32_MIN+1;out.best.delayed=1;
 while((i=C1PER14_Scan(cells,from,UINT32_C(4)))>=0){
  const c1per14Row_t*row=out.sampled==i+1?&out.row:a->observations.row+i;
  if(!ActorPerceptionMemberLease(cod1Sentients+i,&t)||
     memcmp(&p.owners[i],&t,sizeof(t))||!M21Advance(l,&t,&out.best,row))return reject;
  from=(unsigned)i+1;
 }
 if(i!=C1PER14_NONE||(out.best.target.serial&&
    cod1Sentients[out.best.target.sentientIndex].nativeAttackers3c>=COD1_SENTIENT_CAPACITY)||
    M21Current()!=o)return reject;
 out.complete=1;
 return out;
}
