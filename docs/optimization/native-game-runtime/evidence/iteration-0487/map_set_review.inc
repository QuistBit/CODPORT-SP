/* Ordinary map SetAnim. Inspect a private journal without importing dense
 * clocks or authorizing publication. Only live rows and newly created
 * ordinals participate. No ordering of events or weights is inferred. */
typedef struct {
 C1MapClipRead clip;
 unsigned ordinal,leaf;
 uint64_t registration;
 int cursor;
 char name[64];
} C1MapDependency;

typedef struct {
 c1XAnimTxn_t tx;
 C1MapDependency local[4],*items;
 unsigned count,capacity,rows,weights,names;
 uintptr_t clocks,notify,strings;
 uint64_t identity,revision,serial;
} C1MapSetReview;

static C1MapSetReview*cod1MapReview;
static int ActorMapReviewPrivate(const void*p,size_t n){
 const C1MapSetReview*a=cod1MapReview;
 return ActorOverlap(p,n,&cod1MapReview,sizeof(cod1MapReview))||
  (a&&(ActorOverlap(p,n,a,sizeof(*a))||
       ActorOverlap(p,n,a->items,a->capacity*sizeof(*a->items))||
       ActorOverlap(p,n,a->tx.changes,a->tx.capacity*sizeof(*a->tx.changes))||
       ActorOverlap(p,n,a->tx.table,2*a->tx.capacity*sizeof(*a->tx.table))));
}
static int ActorMapReviewOwner(C1ActorMapCommand*m,C1MapSetReview*a,int finish){
 const C1GARecord*r;
 const C1ActorXAnim*owner;
 if(!m||!G_Cod1ActorReserveSettled()||
    !ActorMapCommandCurrent(m,m->q,&m->lease,m->current,m->ctx))return 0;
 r=cod1GenericActors+m->lease.actorIndex;owner=cod1ActorXAnim+m->lease.actorIndex;
 if(!r->used)return !a->identity&&!owner->identity&&!owner->tree.live&&!r->nodes&&!r->notify&&!r->names;
 if(!r->nodes||!r->notify||!r->names||!r->revision||r->revision==UINT64_MAX||r->tick!=m->now||
    memcmp(&r->lease,&m->lease,sizeof(r->lease))||r->runtime!=m->view.instance||r->catalog!=m->view.space||
    !r->notify->ownerIdentity||r->notify->ownerIdentity!=owner->identity||
    r->notify->nameCount>owner->tree.live||r->detachedMG)return 0;
 if(finish)return a->identity==owner->identity&&a->revision==r->revision&&a->serial==r->notify->serial&&
  a->clocks==(uintptr_t)r->nodes&&a->notify==(uintptr_t)r->notify&&a->strings==(uintptr_t)r->names;
 a->identity=owner->identity;a->revision=r->revision;a->serial=r->notify->serial;
 a->clocks=(uintptr_t)r->nodes;a->notify=(uintptr_t)r->notify;a->strings=(uintptr_t)r->names;
 return 1;
}
static int ActorMapReviewRow(C1MapSetReview*a,const C1GARecord*r,unsigned n,int finish){
 const c1XAnimRow_t*row=C1XAnimRead(&a->tx,n);
 const c1XAnimRow_t*prior=C1XAnimGet(a->tx.tree,n);
 C1MapDependency item;
 unsigned leaf=n;
 int weighted;
 if(!row||row->ordinal!=n||!C1XAnimValidClock(&row->server))return 0;
 ++a->rows;
 if(r->used){
  if(r->notify->pending[n]||r->notify->pendingTick[n])return 0;
  if(prior){
   if(memcmp(&prior->server,r->nodes+n,sizeof(prior->server))||
      memcmp(&prior->flag,r->notify->flags+n,sizeof(prior->flag))||
      prior->registrationGeneration!=r->notify->generation[n])return 0;
  }else if(r->nodes[n].currentWeight||r->nodes[n].goalWeight||
           r->notify->flags[n].token||r->notify->generation[n])return 0;
 }
 weighted=!cod1GenericDefinitions[n].children&&(row->server.currentWeight||row->server.goalWeight);
 if(weighted)++a->weights;
 /* A SetAnim replacing a live registration needs a separate name edit.
  * Until it exists, never silently drop that registration. */
 if(!row->flag.token){
  if(row->registrationGeneration||(prior&&prior->flag.token))return 0;
  if(!weighted)return 1;
 }
 memset(&item,0,sizeof(item));
 if(row->flag.token){
  const char*name;
  if(!r->used||!prior||row->flag.token!=n+1||!row->registrationGeneration||
     row->registrationGeneration!=prior->registrationGeneration||
     row->registrationGeneration>r->notify->serial)return 0;
  name=ActorGenericName(r,n);
  if(!*name||!memchr(name,0,sizeof(item.name)))return 0;
  memcpy(item.name,name,sizeof(item.name));
  item.registration=row->registrationGeneration;item.cursor=row->flag.cursor;
  if(cod1GenericDefinitions[n].children){
   leaf=row->flag.descendant;
   if(!leaf||leaf>=C1GA_COUNT||!C1AGT14_Descendant(cod1GenericDefinitions,leaf,n))return 0;
  }
  ++a->names;
 }
 item.ordinal=n;item.leaf=leaf;
 if(!ActorMapClipRead(leaf,cod1EntityEpoch,&item.clip))return 0;
 if(item.registration&&(item.cursor< -1||item.cursor>=(int)cod1LocoResources.metadata[leaf]->count))return 0;
 if(finish){
  if(a->count>=a->capacity||memcmp(&item,a->items+a->count,sizeof(item)))return 0;
 }else{
  if(a->count==a->capacity){
   unsigned cap=a->capacity*2;
   C1MapDependency*more;
   if(cap>C1GA_COUNT)cap=C1GA_COUNT;
   if(cap<=a->capacity||!(more=malloc(cap*sizeof(*more))))return 0;
   memcpy(more,a->items,a->count*sizeof(*more));
   if(a->items!=a->local)free(a->items);
   a->items=more;a->capacity=cap;
  }
  memcpy(a->items+a->count,&item,sizeof(item));
 }
 ++a->count;return 1;
}
static int ActorMapReviewRows(C1MapSetReview*a,const C1GARecord*r,int finish){
 const c1XAnimTree_t*t=a->tx.tree;
 unsigned i,expected=a->count,rows=a->rows,weights=a->weights,names=a->names;
 if(!t||a->tx.failed||a->tx.revision!=t->revision||t->high>t->capacity||t->capacity>t->count||
    (t->high&&!t->rows))return 0;
 if(finish)a->capacity=expected;
 a->count=a->weights=a->names=a->rows=0;
 for(i=1;i<=t->high;i++){
  const c1XAnimRow_t*old=t->rows+i;
  if(!old->generation)continue;
  if(old->ordinal>=t->count||t->slots[old->ordinal]!=i||
     !ActorMapReviewRow(a,r,old->ordinal,finish))return 0;
 }
 if(a->rows!=t->live)return 0;
 for(i=0;i<a->tx.count;i++){
  const c1XAnimChange_t*edit=a->tx.changes+i;
  if(!edit->present||edit->ordinal>=t->count)return 0;
  if(!t->slots[edit->ordinal]&&!ActorMapReviewRow(a,r,edit->ordinal,finish))return 0;
 }
 return (!r->used||a->names==r->notify->nameCount)&&
  (!finish||(expected==a->count&&rows==a->rows&&weights==a->weights&&names==a->names));
}
/* Always discard. This is not a host result, frame permit or clock. */
static int ActorMapReviewSet(C1ActorMapCommand*m){
 C1MapSetReview a={0};
 c1XAnimCommand_t cmd={0};
 const GscActorAnimationRequest*q;
 const C1GARecord*r;
 float f[3];
 int ok=0;
 if(cod1MapReview||!m||!(q=m->q)||q->method!=GSC_ACTOR_ANIMATION_SET||q->notify[0]||
    q->precision_bits!=53||q->rounding||!ActorMapReviewOwner(m,&a,0)||
    !ActorGenericBinding(q->animation,q->runtime_identity))return 0;
 r=cod1GenericActors+m->lease.actorIndex;
 memcpy(f,q->scalar_bits,sizeof(f));
 cmd.kind=C1XANIM_SET;cmd.target=q->animation[0].ordinal;cmd.weight=f[0];cmd.blend=f[1];cmd.rate=f[2];
 a.items=a.local;a.capacity=4;
 if(!ActorXAnimStageJournal(&a.tx,&cod1ActorXAnim[m->lease.actorIndex].tree,&cmd,cod1LocoResources.metadata)||
    !ActorMapReviewRows(&a,r,0))goto done;
 /* Keep only value receipts over the callback. Reacquire the record,
  * slot and clips before another read of the staged view. */
 cod1MapReview=&a;
 ok=m->current(m->ctx)==1&&ActorMapReviewOwner(m,&a,1)&&ActorMapReviewRows(&a,r,1);
 cod1MapReview=NULL;
done:
 C1XAnimDiscard(&a.tx);
 if(a.items!=a.local)free(a.items);
 return ok;
}
