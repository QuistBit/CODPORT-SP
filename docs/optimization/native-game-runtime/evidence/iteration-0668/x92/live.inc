/* Observe only existing GAME decisions. Never call current() or acquire a tree. */
static int x92Bound,x92Look,x92TriedCommit;
static void X92Owner(const C1NormalOperation*o,int look){
 const C1FaceFrameCall*c=o->frame;
 const C1GARecord*r=&c->stage;
 x92Look=look;
 x92Bound=o==&cod1NormalOperation && o->busy && !o->cancelled && c==cod1FaceFrameOperation &&
   c->tree==cod1GenericActors+c->lease.actorIndex && c->tree->revision==r->revision &&
   c->saved.revision==r->revision && r->revision!=UINT64_MAX && r->nodes!=c->tree->nodes &&
   r->names!=c->tree->names && r->notify!=c->tree->notify &&
   !memcmp(&c->lease,&r->lease,sizeof(c->lease)) && !memcmp(&c->lease,&o->record->lease,sizeof(c->lease)) &&
   !memcmp(&c->lease.entity,&o->q.entity,sizeof(o->q.entity)) &&
   c->treeIdentity==r->notify->ownerIdentity && c->treeIdentity==c->tree->notify->ownerIdentity &&
   c->epoch==cod1EntityEpoch && c->now==level.time && r->tick==c->now && c->now==o->q.now_ms &&
   r->runtime==o->q.runtime_identity && r->catalog==o->q.catalog_identity;
}
static void X92Finish(const C1NormalOperation*o,int committed){
 const cod1ActorLease_t*l=&x92.ref.lease;
 unsigned k=l->actorIndex,n=o->q.animation.ordinal;
 int published=0,waiting=0;
 if(committed){
  const C1GARecord*r=cod1GenericActors+k;
  published=cod1NormalRecords[k] && !memcmp(&r->lease,l,sizeof(*l)) &&
    r->revision==x92.ref.revision+1 && r->tick==x92.ref.tick && r->runtime==x92.ref.runtime &&
    r->catalog==x92.ref.catalog && X92Same(r);
  if(published&&x92.registered&&cod1NativeAnimEnabled){
   X92Import*t=x92Wait+k;
   waiting=t->ready?2:1;
   t->ready=1;t->lease=*l;t->identity=x92.notify.ownerIdentity;t->revision=r->revision;
   t->clip=n;t->generation=x92.notify.generation[n];t->tick=r->tick;
  }
 }
 G_Printf("[X92] owner=%u/%u epoch=%llu serial=%llu id=%llu tick=%d rev=%llu clip=%u root=%u look=%d bound=%d prepared=%d inner=%d old=%d same=%d set=%d tried=%d ok=%d published=%d wait=%d\n",
   l->entity.slot,l->entity.generation,(unsigned long long)l->entity.epoch,(unsigned long long)l->serial,
   (unsigned long long)x92.notify.ownerIdentity,x92.ref.tick,(unsigned long long)x92.ref.revision,
   n,o->q.root.ordinal,x92Look,x92Bound,x92.prepared,x92Inner,x92.oldOK,x92.equalBeforeSet,
   x92.registered,x92TriedCommit,committed,published,waiting);
 x92.seen=0;
}
