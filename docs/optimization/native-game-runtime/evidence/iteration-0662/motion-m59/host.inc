/* Supplemental checks. M47Identify, E0659Current and ActorFirstSightSame
 * continue to own the queue, observers and control stack. */
typedef struct {
    M48Read orientation;
    M59Suppression planes;
    uint32_t ground,hit,origin[3],small,radius,yaw;
    uint64_t binding;
    c1per14Row_t prior;
    unsigned blocks,target58;
} M59Image;
static int M59Empty(GscEntityRef r){return !r.epoch&&!r.slot&&!r.generation;}
static int M59Aim(const M48Value*v,const M48Read*y){
    return v->valid==1&&v->status==M44_OK&&v->f4==y->pair[0]&&v->f8==y->pair[1]&&
      v->oldPitch==y->base[0]&&v->oldYaw==y->base[1]&&v->copy==y->base[2]&&
      v->body==y->angles[1]&&v->goal==y->goal&&v->bodyTick==y->bodyTick&&
      v->clockActive==y->clock.active&&v->clockTick==y->clock.tick&&
      v->clockLease==y->clock.lease.serial&&v->clockRuntime==y->clock.runtime&&
      v->clockCatalog==y->clock.catalog;
}
static unsigned M59Bounds(const uint32_t p[3],uint32_t small,uint32_t radius,uint32_t yaw){
    unsigned i;
    for(i=0;i<3;i++)if((p[i]&0x7fffffffu)>0x49742400u)return 1;
    return small<0x3f800000u||small>0x49742400u||radius<0x3f800000u||
           radius>0x49742400u||yaw>=0x43b40000u;
}
static int M59Sample(const C1FirstSightOwner*h,const M59Exchange*x,M59Image*b){
    const cod1ActorLease_t*l=&h->prepared.lease;
    const cod1ActorRecord_t*a;
    const cod1SentientRecord_t*s;
    const cod1ActorScriptedController_t*m;
    unsigned j=h->target.sentientIndex,i;
    memset(b,0,sizeof(*b));
    if(!h->entry||!ActorFirstSightSame(h)||j>=COD1_SENTIENT_CAPACITY||j>=C1PER14_SLOTS||
       j==l->sentientIndex||!M48Sample(&x->id,x->stamp,&b->orientation)||
       memcmp(&b->orientation.lease,l,sizeof(*l))||!M59Aim(&x->aim,&b->orientation))return 0;
    a=cod1Actors+l->actorIndex;s=cod1Sentients+l->sentientIndex;m=&a->scriptedController;
    if(!ActorVisibilityBinding(a,&h->target))return 0;
    b->ground=a->defaults.lifeWords[6];b->hit=a->defaults.lifeWords[60];
    b->binding=a->observationTargets[j].serial;
    b->prior=a->observations.row[j];b->target58=cod1Sentients[j].observation58;
    b->planes.wait=a->defaults.allocation.suppressionwait;b->planes.cache=s->observation58;
    for(i=0;i<4;i++){
        b->planes.since[i]=a->suppressionPlanes[i].since;
        b->planes.friendly[i]=a->suppressionPlanes[i].friendly;
    }
    if(a->initialized||b->planes.cache>1||b->target58>1||s->observation59>1)b->blocks|=1;
    if(s->rawGoal.node004c)b->blocks|=2;
    if(m->force250||m->requestedCategory260||m->requestedClass269||
       a->defaults.allocation.cell0120!=1||a->defaults.allocation.cell0134||
       a->defaults.allocation.cell025c||a->nativeMode264||a->nativeInteraction1170)b->blocks|=4;
    if(!M59Empty(a->grenade1164)||!M59Empty(a->turretMount.requestedGun)||
       !M59Empty(a->turretMount.occupiedGun)||!a->turretMount.blocker1164Known||
       a->turretMount.blocker1164||!a->turretMount.claimedNode40Known||
       a->turretMount.claimedNode40)b->blocks|=8;
    memcpy(b->origin,g_entities[l->entity.slot].r.currentOrigin,12);
    if(s->rawGoal.node0040||a->goal.assigned||a->goal.assignment||a->goalGraphReceipt||
       a->motion.busy||a->motion.moving||memcmp(b->origin,a->nativeData.entity.origin,12)||
       memcmp(b->origin,s->rawGoal.position,12))b->blocks|=16;
    if(!ActorControllerUnrouted(a)||a->pathPlanning||a->pathGraphReceipt)b->blocks|=32;
    memcpy(&b->small,&a->nativeData.actor.cell074c,4);
    memcpy(&b->radius,&s->defaults.goalradius,4);b->yaw=b->orientation.goal;
    if(a->rawGoalCell078f!=1||M59Bounds(b->origin,b->small,b->radius,b->yaw))b->blocks|=64;
    return 1;
}
static void M59Finish(M59Exchange*x,const C1FirstSightOwner*h,const C1FirstSightResult*y,const M59Image*b){
    M59Image n;
    M59Update u;
    if(!M59Sample(h,x,&n)||memcmp(b,&n,sizeof(n))||y->queries!=h->plan.queries+(uint32_t)y->issued||
       (unsigned)y->issued>1||(!y->issued&&y->hit))return;
    u=M59Expire(&b->planes,(uint32_t)x->id.now);
    x->blocks=b->blocks|(u.expired?128u:0u);
    x->expired=u.expired;x->changed=u.changed;x->chosen=y->best.target.serial;
    if(memcmp(cod1ActorEyes+x->id.actor,&y->eye,sizeof(y->eye)))x->effects|=1;
    if(memcmp(&b->prior,&y->row,sizeof(b->prior)))x->effects|=2;
    if(!b->binding)x->effects|=4;
    if(y->issued)x->effects|=8;
    if(x->chosen)x->effects|=16;
    x->stable=1;
}
