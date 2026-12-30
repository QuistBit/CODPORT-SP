/* Initial Entity visit only. The first closed Session row keeps its
 * original ownership test and never receives the entry pointer. */
static unsigned E0659Bits(float x){
 uint32_t v;memcpy(&v,&x,sizeof(v));return (unsigned)v;
}
int E0659Observe(const C141Seal*p){
 C1FirstSightOwner h={0};
 C1MCPrepared row={0};
 C1FirstSightResult out={0};
 cod1ActorLease_t *l=&row.lease,*t=&h.target;
 const cod1ActorRecord_t*a;
 const cod1SentientRecord_t*s;
 const gentity_t*e,*player;
 const playerState_t*ps;
 const cod1ActorAllocatorDefaults_t*d;
 char reason[192]={0};
 int ok;
 if(!p||cod1Sight||cod1FaceTagBusy||cod1FaceTagOperation||!E0659Current(p))return -10;
 if(!ActorGoalLease(&p->ref,l)||!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||
    l->actorIndex>=COD1_ACTOR_CAPACITY||p->actor!=l->serial||!p->identity)return -11;
 row.identity=p->identity;
 if(!ActorVisibilityCollect(l,&h.plan))return -12;
 G_Printf("[E0659] actor h=%d slot=%u serial=%llu team=%u count=%u queries=%u tag=%llu registry=%llu grant=0\n",
  p->now,l->entity.slot,(unsigned long long)l->serial,(unsigned)h.plan.team,
  (unsigned)h.plan.count,(unsigned)h.plan.queries,(unsigned long long)cod1FaceTagSerial,
  (unsigned long long)CW_RegistryRevision());
 if(h.plan.count!=1||ActorVisibilityNext(&h.plan,t)<0||
    t->kind!=COD1_ACTOR_LEASE_PLAYER||t->entity.slot||!ActorLeaseValid(t)||
    !level.clients||level.maxclients<1||g_entities[0].client!=level.clients)return -13;
 h.entry=p;h.borrowed=&row;memcpy(&h.prepared,&row,sizeof(row));h.tag=cod1FaceTagSerial;
 h.completion=G_Cod1MapSightLife(&t->entity,t->serial);
 h.registry=CW_RegistryRevision();ActorFirstSightVars(h.vars);
 a=cod1Actors+l->actorIndex;s=cod1Sentients+l->sentientIndex;
 d=&a->defaults.allocation;e=g_entities+l->entity.slot;player=g_entities;ps=&level.clients->ps;
 G_Printf("[E0659] plan h=%d slot=%u gen=%u serial=%llu life=%llu team=%u known=%d enemy=%d favorite=%d goal=%d deadline=%d frame=%llu done=%d open=%d models=%u cached=%d grant=0\n",
  p->now,t->entity.slot,(unsigned)t->entity.generation,(unsigned long long)t->serial,
  (unsigned long long)h.completion,(unsigned)cod1Sentients[t->sentientIndex].defaults.team,
  !!s->enemyKnown,!!s->enemy.epoch,!!a->favoriteEnemy10f8.epoch,!!s->rawGoal.entityGoal.epoch,
  (int)s->nativeEnemyDeadline38,(unsigned long long)cod1FaceFrames[l->actorIndex].frame,
  !!cod1FaceFrames[l->actorIndex].done,!!cod1FaceFrames[l->actorIndex].open,
  (unsigned)a->modelComposition.descriptorCount,!!cod1ActorEyes[l->actorIndex].valid);
 if(!ActorFirstSightSame(&h))return -14;
#define E659V(v) E0659Bits((v)[0]),E0659Bits((v)[1]),E0659Bits((v)[2])
 G_Printf("[E0659] input h=%d body=%08x,%08x,%08x angles=%08x,%08x,%08x base=%d yawbase=%d target=%08x,%08x,%08x ps=%08x,%08x,%08x height=%08x lean=%08x yaw=%08x fov=%08x limit=%08x threshold=%08x grant=0\n",
  p->now,E659V(e->r.currentOrigin),E659V(e->r.currentAngles),!memcmp(e->s.pos.trBase,e->r.currentOrigin,12),
  !memcmp(e->s.apos.trBase,e->r.currentAngles,12),E659V(player->r.currentOrigin),E659V(ps->origin),
  E0659Bits(BG_Cod1LeanEyeHeight(ps)),E0659Bits(ps->leanf),E0659Bits(ps->viewangles[YAW]),
  E0659Bits(d->fovcosine),E0659Bits(d->maxsightdistsqrd),E0659Bits(d->visibilitythreshold));
 ok=ActorSightSample(&h.plan,t,reason,sizeof(reason),NULL,&h,&out);
 if(!ok){G_Printf("[E0659] refused %s\n",reason);return -15;}
 if(cod1Sight||cod1FaceTagBusy||cod1FaceTagOperation||!ActorFirstSightSame(&h)||
    out.eye.tick!=p->now||!out.eye.valid||!out.eye.direction||
    memcmp(&out.eye.lease,l,sizeof(*l))||a->nativeVisibilityQueriesF0!=h.plan.queries)return -16;
 G_Printf("[E0659] result h=%d eye=%08x,%08x,%08x forward=%08x,%08x,%08x end=%08x,%08x,%08x fog=%08x issued=%d queries=%u observed=%u visible=%u stamp=%u chosen=%llu score=%d delayed=%d grant=0\n",
  p->now,E659V(out.eye.origin),E659V(out.eye.forward),E659V(out.end),E0659Bits(out.fog),
  out.issued,(unsigned)out.queries,(unsigned)a->nativeVisibilityQueriesF0,
  (unsigned)(out.row.word[0]&255u),(unsigned)out.row.word[2],(unsigned long long)out.best.target.serial,
  (int)out.best.score,!!out.best.delayed);
#undef E659V
 return 1;
}
