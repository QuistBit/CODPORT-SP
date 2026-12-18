extern int M61Gate(void*,const C141Seal*,const M59Exchange*);
static unsigned m61Visiting;
/* Validate the released sample's immutable inputs. cod1Sight must be closed.
 * No ActorSightCurrent call on an owner which is no longer active. */
static int M61Current(const M61Frame*q,const C141Seal*p,const M59Exchange*x){
    const C1ActorSight*o=q->source;
    const C1FirstSightOwner*h=&q->owner;
    const C1FirstSightResult*y=&q->result;
    const c1XAnimTree_t*tree;
    unsigned i,j;
    M59Image check;
    if(m61Visiting!=1||!o||cod1Sight||o->cancelled||o->checking||o->ref||o->update||o->first!=h||
       h->entry!=p||h->borrowed!=&q->row||memcmp(p,&q->seal,sizeof(*p))||
       memcmp(x,&q->observed,sizeof(*x))||x->stable!=1||x->blocks||x->chosen||
       x->roster||!x->far||!x->noNear||!x->miss||x->order!=1234||
       o->now!=p->now||o->frame!=p->gameFrame||o->identity!=p->identity||
       o->queryIssued||y->issued||!y->eye.valid||!y->eye.direction||y->eye.tick!=p->now||
       memcmp(&o->observer,&q->row.lease,sizeof(o->observer))||
       memcmp(&o->observer,&y->eye.lease,sizeof(o->observer))||
       memcmp(&o->target,&h->target,sizeof(o->target))||
       !M59Sample(h,x,&check)||memcmp(&q->before,&check,sizeof(check))||
       !M60Miss(h,y,&check.all))return 0;
    i=o->observer.actorIndex;j=o->target.sentientIndex;
    if(i>=32||j>=36||o->observer.sentientIndex>=36||
       o->target.entity.slot||o->observer.entity.slot>=MAX_GENTITIES||
       !level.clients||o->player.client!=level.clients||
       o->generation!=cod1MapTrees.generation||o->peer!=cod1GenericMapPeer||
       o->loco!=cod1LocoResources.revision||o->look!=cod1GenericLookRevision||
       o->face!=cod1FaceResources.revision||o->scripted!=cod1ScriptedResources.revision||
       memcmp(&o->bank,&cod1GenericMapOwner,sizeof(o->bank))||
       memcmp(&o->clock,cod1FaceFrames+i,sizeof(o->clock))||
       !ActorGenericReadOwnerCurrent(cod1GenericActors+i,&o->graph,o->identity)||
       !(tree=ActorMapTreeForLease(&o->observer))||memcmp(tree,&o->tree,sizeof(*tree)))return 0;
    return !memcmp(&o->actor,cod1Actors+i,sizeof(o->actor))&&
      !memcmp(&o->cache,cod1ActorEyes+i,sizeof(o->cache))&&
      !memcmp(&o->from,cod1Sentients+o->observer.sentientIndex,sizeof(o->from))&&
      !memcmp(&o->to,cod1Sentients+j,sizeof(o->to))&&
      !memcmp(&o->body,g_entities+o->observer.entity.slot,sizeof(o->body))&&
      !memcmp(&o->player,g_entities,sizeof(o->player))&&
      !memcmp(&o->ps,&level.clients->ps,sizeof(o->ps));
}
static int M61Take(M61Frame*q,const C141Seal*p,M59Exchange*x,
                   void*ctx,M61Fresh*v){
    const C1ActorSight*o=q->source;
    int status;
    if(q->consumed||!ctx)return 0;
    q->consumed=1;
    if(!M61Current(q,p,x))return -1;
    status=M61Gate(ctx,p,x);
    if(!M61Current(q,p,x))return -2;
    if(status!=1&&status!=2)return -3;
    memcpy(&v->seal,p,sizeof(*p));memcpy(&v->id,&x->id,sizeof(x->id));
    v->stamp=x->stamp;v->completion=q->owner.completion;
    v->observer=o->observer;v->target=o->target;v->projected=q->result;
    v->oldEye=o->cache;v->prior=q->before.prior;
    v->oldBinding=o->actor.observationTargets[o->target.sentientIndex];
    v->queries=q->owner.plan.queries;v->effects=x->effects;v->sessionRead=status==2;
    return status;
}
int M61WithSight(const C141Seal*p,M59Exchange*x,
                 void*ctx){
    M61Frame q={0};
    M61Fresh fresh={0};
    int rc;
    if(m61Visiting){m61Visiting=2;return -17;}
    if(!p)return -10;
    m61Visiting=1;
    memcpy(&q.seal,p,sizeof(*p));
    rc=E0659Observe(p,x,&q);
    if(rc==1&&x&&x->stable&&!x->blocks&&!x->chosen){
        int result;
        memcpy(&q.observed,x,sizeof(*x));
        result=M61Take(&q,p,x,ctx,&fresh);
        x->provider=result;
        if(result>0){
            /* Sole synchronous consumer. No callbacks or publication here. */
            x->targetSerial=fresh.target.serial;
            x->rowTime=fresh.projected.row.word[2];
            x->joined=fresh.sessionRead;
        }
    }
    free(q.source);
    if(m61Visiting!=1)rc=-17;
    m61Visiting=0;
    return rc;
}
