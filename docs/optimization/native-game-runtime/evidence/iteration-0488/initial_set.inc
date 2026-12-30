/* Map startup only. The command owns its edit, never a clock or DObj.
 * The dense record is a compatibility projection. Only this writer can
 * create a matching pair of map revisions, beginning with an empty slot. */
extern int MapSessionInitialSet(const GscActorAnimationRequest*,int(*)(void*),void*,int);
typedef struct {
 cod1ActorRecord_t actor;
 gentity_t entity;
 C1GARecord graph;
} C1MapInitialSnapshot;

static int ActorMapInitialOwner(C1ActorMapCommand*m,C1MapSetReview*a,int finish){
 unsigned i;
 const cod1ActorRecord_t*actor;
 const C1ActorXAnim*o;
 const C1GARecord*r;
 if(!ActorMapReviewOwner(m,a,finish)||!MapSessionInitialSet(m->q,m->current,m->ctx,0))return 0;
 i=m->lease.actorIndex;actor=cod1Actors+i;o=cod1ActorXAnim+i;r=cod1GenericActors+i;
 if(!actor->alive||!actor->nativeDataInitialized||!actor->dataInitialized||
    actor->modelBusy||actor->modelMethodBusy||actor->spatial.busy||actor->dobj.busy||
    actor->dobj.present||actor->turretMount.mounted||cod1FaceFrames[i].selected||
    cod1NativeAnimEnabled||cod1NativeDObjEnabled||o->importChecked||o->importedRevision||
    o->commandBaseValid||o->closureBaseValid||!ActorReserveProjection(r->used?r:&a->empty))return 0;
 if(!r->used)return !r->revision&&!cod1MapTrees.projection[i].record&&!cod1MapTrees.projection[i].tree&&
    !o->tree.high&&!o->tree.rows;
 return r->revision==cod1MapTrees.projection[i].record&&o->tree.revision==cod1MapTrees.projection[i].tree&&
    !r->notify->nameCount&&!r->notify->serial;
}
/* Do not enter a separate mounted clock through a SetAnim path. */
static int ActorMapInitialNodes(const C1MapSetReview*a){
 unsigned map[2][25],i,j,k;
 if(!ActorGenericMGMap(map))return 0;
 for(i=0;i<a->tx.count;i++){
  const c1XAnimChange_t*edit=a->tx.changes+i;
  if(!edit->present||edit->row.flag.token||edit->row.registrationGeneration)return 0;
  for(j=0;j<2;j++)for(k=0;k<25;k++)if(map[j][k]==edit->ordinal)return 0;
 }
 return 1;
}
static int ActorMapInitialApply(C1ActorMapCommand*m,C1MapSetReview*a){
 unsigned index=m->lease.actorIndex,j;
 C1ActorXAnim*o=cod1ActorXAnim+index;
 C1GARecord*r=cod1GenericActors+index,fresh={0};
 int first=!r->used;
 if(!MapSessionInitialSet(m->q,m->current,m->ctx,1))return 0;
 if(first&&!ActorGenericFresh(&fresh,&m->lease,m->view.instance,m->view.space,m->now))return 0;
 /* No calls outside the owner between the final fence and installation.
  * C1XAnimApply validates and reserves before writing any live row. */
 if(!C1XAnimApply(&a->tx)){
  if(first)ActorGenericFreeOwned(&fresh);
  return 0;
 }
 if(first){
  *r=fresh;o->identity=r->notify->ownerIdentity;
 }
 for(j=0;j<a->tx.count;j++){
  unsigned n=a->tx.changes[j].ordinal;
  const c1XAnimRow_t*row=C1XAnimGet(&o->tree,n);
  r->nodes[n]=row->server;r->notify->flags[n]=row->flag;
  r->notify->generation[n]=row->registrationGeneration;
 }
 ++r->revision;
 cod1MapTrees.projection[index].record=r->revision;
 cod1MapTrees.projection[index].tree=o->tree.revision;
 return 1;
}
static int ActorMapInitialSet(C1ActorMapCommand*m){
 C1MapSetReview a={0};
 C1MapInitialSnapshot*before=NULL;
 c1XAnimCommand_t cmd={0};
 const GscActorAnimationRequest*q;
 const C1GARecord*r;
 const cod1ActorRecord_t*actor;
 const gentity_t*entity;
 float f[3];
 int ok=0,live;
 if(cod1MapReview||cod1GenericOperation.busy||!m||!(q=m->q)||q->method!=GSC_ACTOR_ANIMATION_SET||
    q->notify[0]||q->precision_bits!=53||q->rounding||!q->animation[0].ordinal||
    !ActorGenericBinding(q->animation,q->runtime_identity))return 0;
 a.empty.lease=m->lease;a.empty.runtime=m->view.instance;a.empty.catalog=m->view.space;
 if(!ActorMapInitialOwner(m,&a,0))return 0;
 r=cod1GenericActors+m->lease.actorIndex;actor=cod1Actors+m->lease.actorIndex;entity=g_entities+m->lease.entity.slot;
 memcpy(f,q->scalar_bits,sizeof(f));
 cmd.kind=C1XANIM_SET;cmd.target=q->animation[0].ordinal;cmd.weight=f[0];cmd.blend=f[1];cmd.rate=f[2];
 a.items=a.local;a.capacity=4;
 if(!ActorXAnimStageJournal(&a.tx,&cod1ActorXAnim[m->lease.actorIndex].tree,&cmd,cod1LocoResources.metadata)||
    !ActorMapReviewRows(&a,r,0)||!ActorMapInitialNodes(&a))goto done;
 before=malloc(sizeof(*before));if(!before)goto done;
 memcpy(&before->actor,actor,sizeof(*actor));memcpy(&before->entity,entity,sizeof(*entity));
 memcpy(&before->graph,r,sizeof(*r));
 a.snapshot=before;a.snapshotBytes=sizeof(*before);
 cod1MapReview=&a;cod1GenericOperation.busy=1;
 live=m->current(m->ctx)==1;
 cod1GenericOperation.busy=0;cod1MapReview=NULL;
 if(!live||!ActorMapInitialOwner(m,&a,1)||
    memcmp(&before->actor,actor,sizeof(*actor))||memcmp(&before->entity,entity,sizeof(*entity))||
    memcmp(&before->graph,r,sizeof(*r))||!ActorMapReviewRows(&a,r,1))goto done;
 ok=ActorMapInitialApply(m,&a);
done:
 free(before);C1XAnimDiscard(&a.tx);
 if(a.items!=a.local)free(a.items);
 return ok;
}
