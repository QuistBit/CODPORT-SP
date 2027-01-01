/* Native32C00 death ->46200 unlink/model ->3E830 helpers ->entity retirement.
 * The real G_FreeEntity owns each allocation. Its explicit phase hooks fence
 * every callback before a memset; no ordinary/actor delete predicate changes. */
typedef struct {
 GscVehicleBodyReceipt detached;int notifying,handoff,helper;
 int active,checking,time,phase[3],resources;GscVehicleRow*row;GscVehicleRow expected;
 GscEntityRef refs[3];gentity_t bodies[3];
 const GscDeleteTransactionRequest*input;GscDeleteTransactionRequest request;
 const GscDeleteTransactionServices*borrowed;GscDeleteTransactionServices api;
}GscVehicleDeleteLease;
static GscVehicleDeleteLease gscVehicleDelete;
static int GscVehicleDeleteStoragePrivate(const void*p,size_t n){return C1V14_Overlap(p,n,&gscVehicleDelete,sizeof(gscVehicleDelete));}
static int GscVehicleDeleteInProgress(void){return gscVehicleDelete.active;}
static int GscVehicleDeleteSlot(const GscEntityRef*ref){int i;for(i=0;i<3;i++)if(gscVehicleDelete.refs[i].epoch&&GscVehicleRef(ref,gscVehicleDelete.refs+i))return i;return -1;}
static int GscVehicleDeleteUnteamed(const GscEntityRef*ref){
 const gentity_t*e=g_entities+ref->slot;int i;
 if(e->teamchain||e->teammaster||e->tagParent||e->tagName||(e->team&&e->team[0])||e->neverFree)return 0;
 for(i=0;i<level.num_entities;i++)if(g_entities[i].inuse&&g_entities[i].tagParent==e)return 0;
 return 1;
}
/* A wreck no longer owns a pool row. Keep the death receiver in request
 * and the physical allocation in refs[0] throughout the four free phases. */
static int GscVehicleDeleteBodyScope(const GscVehicleDeleteLease*l){
 const GscEntityRef*ref=l->refs;
 if(l->request.vehicle_program||ref->epoch!=gscVehicleBankEpoch||GscVehicleFind(ref)||
    GscVehicleFind(&l->request.entity)||l->refs[1].epoch||l->refs[2].epoch)return 0;
 if(!G_Cod1VehicleDeleteBody(&l->request.entity,ref,l->resources)||!GscVehicleDeleteUnteamed(ref))return 0;
 if(l->resources)return !l->detached.serial;
 return l->phase[0]>=2||GscVehicleRetainedHull(ref,0);
}
static int GscVehicleDeleteScope(void){GscVehicleDeleteLease*l=&gscVehicleDelete;int i;
 if(!l->active||!gscVehicleBusy||gscVehicleCancelled||l->time!=level.time||!l->refs[0].epoch||l->refs[0].epoch!=G_Cod1EntityMapEpoch()||
    level.spawning||level.restarted||g_gametype.integer!=GT_SINGLE_PLAYER||!G_Cod1MapEntities()||
    memcmp(l->input,&l->request,sizeof(l->request))||memcmp(l->borrowed,&l->api,sizeof(l->api)))return 0;
 if(l->row?memcmp(l->row,&l->expected,sizeof(l->expected)):!GscVehicleDeleteBodyScope(l))return 0;
 if((!l->row||l->detached.serial)&&memcmp(&l->detached,gscVehicleBodies+l->refs[0].slot,sizeof(l->detached)))return 0;
 for(i=0;i<3;i++)if(l->refs[i].epoch){
  if(l->phase[i]==4){if(!G_Cod1EntityDeleteRetiredIdentity(l->refs+i,NULL))return 0;}
  else if(!G_Cod1EntitySameAllocation(l->refs+i))return 0;
  if(memcmp(g_entities+l->refs[i].slot,l->bodies+i,sizeof(gentity_t)))return 0;
 }
 return 1;
}
static int GscVehicleDeleteCurrent(void){GscVehicleDeleteLease*l=&gscVehicleDelete;int ok;
 if(!GscVehicleDeleteScope())return 0;if(l->checking){gscVehicleCancelled=1;return 0;}
 l->checking=1;ok=l->api.current(l->api.context);l->checking=0;
 return ok==1&&GscVehicleDeleteScope();
}
int G_Cod1VehicleFreePhase(const GscEntityRef*ref,int phase){GscVehicleDeleteLease*l=&gscVehicleDelete;int n,i;gentity_t retired;
 if(!l->active)return 1;
 n=GscVehicleDeleteSlot(ref);if(n<0||phase<0||phase>3||l->checking||(l->request.vehicle_program&&(!n||l->helper!=n))){gscVehicleCancelled=1;return 0;}
 if(phase==0){
  if(l->phase[n]||!GscVehicleDeleteCurrent())return 0;l->phase[n]=1;return 1;
 }
 if(phase==1){
  if(l->phase[n]!=1)return 0;l->bodies[n].r.linked=qfalse;l->phase[n]=2;
  return GscVehicleDeleteCurrent();
 }
 if(phase==2){
  if(l->phase[n]!=2||(!n&&!l->resources))return 0;
  /* EntityFree retires native strings after the DObj and both helpers.
   * Bind the expected change before checking the Session again. */
  if(memcmp(l->bodies+n,g_entities+ref->slot,sizeof(gentity_t))){
   if(!G_Cod1EntityNativeDetachedMatch(ref,l->bodies+n))return 0;
   memcpy(l->bodies+n,g_entities+ref->slot,sizeof(gentity_t));
  }
  if(!GscVehicleDeleteCurrent())return 0;
  l->phase[n]=3;return 1;
 }
 if(l->phase[n]!=3)return 0;
 memset(&retired,0,sizeof(retired));retired.classname=g_entities[ref->slot].classname;retired.freetime=l->time;
 if(!retired.classname||strcmp(retired.classname,"freed")||memcmp(g_entities+ref->slot,&retired,sizeof(retired))||!G_Cod1EntityDeleteRetiredIdentity(ref,NULL))return 0;
 l->bodies[n]=retired;l->phase[n]=4;
 if(!GscVehicleDeleteCurrent())return 0;
 if(!n){
  for(i=1;i<3;i++)if(l->refs[i].epoch&&l->phase[i]!=4)return 0;
  if(GscVehicleRetireReferences(ref)!=l->row)return 0;
  if(l->row){memset(l->row,0,sizeof(*l->row));l->expected=*l->row;}
 }
 return GscVehicleDeleteCurrent();
}
static int GscVehicleDeleteHelpers(GscVehicleDeleteLease *l){int i,k;
 /* Both 4029D (handoff) and 4648B (free) call 3E830. It writes zero
  * to the owner's health before 3D4F0 links the silent sound entities.
  * For a free, the death notification has already observed live health. */
 if(!GscVehicleDeleteCurrent())return 0;
 g_entities[l->refs[0].slot].health=0;l->bodies[0].health=0;
 for(i=1;i<3;i++)if(l->refs[i].epoch){gentity_t*e=g_entities+l->refs[i].slot;gentity_t expected=l->bodies[i];
  if(expected.r.bmodel||expected.r.contents||expected.r.linkcount==INT_MAX||expected.s.loopSound)return 0;
  expected.s.solid=0;expected.r.linked=qtrue;expected.r.linkcount++;
  for(k=0;k<3;k++){expected.r.absmin[k]=(expected.r.currentOrigin[k]+expected.r.mins[k])-1.0f;expected.r.absmax[k]=(expected.r.currentOrigin[k]+expected.r.maxs[k])+1.0f;}
  l->bodies[i]=expected;l->row->childLinked[i-1]=1;l->expected=*l->row;
  trap_LinkEntity(e);if(!GscVehicleDeleteCurrent())return 0;
 }
 for(i=1;i<3;i++)if(l->refs[i].epoch){
  l->helper=i;G_FreeEntity(g_entities+l->refs[i].slot);l->helper=0;
  if(l->phase[i]!=4||!GscVehicleDeleteCurrent())return 0;
  GscVehicleRetireReferences(l->refs+i);
  if(l->row->children[i-1].epoch||l->row->record.soundEntities[i-1]!=2047)return 0;
  l->expected=*l->row;
 }
 return GscVehicleDeleteCurrent();
}
static int GscVehicleDeleteBeforeFree(const GscEntityRef*ref){GscVehicleDeleteLease*l=&gscVehicleDelete;cod1DObjFree_t q,seal;int n,status;
 n=GscVehicleDeleteSlot(ref);if(n<0||l->phase[n]!=2||!GscVehicleDeleteCurrent())return 0;
 if(n)return 1;
 if(!l->row){
  if(l->resources||!GscVehicleReleaseBody(ref))return 0;
  memset(&l->detached,0,sizeof(l->detached));l->resources=1;
  return GscVehicleDeleteCurrent();
 }
 if(l->resources||!l->row->dobj||l->row->freeing)return 0;
 l->row->freeing=1;l->expected=*l->row;
 memset(&q,0,sizeof(q));q.version=COD1_DOBJ_VERSION;q.bytes=sizeof(q);q.key=GscVehicleKey(l->row);seal=q;
 status=trap_Cod1DObjFree(&q);
 /* A successful release is irreversible even if the outer Session expired.
  * Preserve that exact resource receipt for subsequent owned cleanup. */
 if(status==COD1_DOBJ_OK&&!memcmp(&q,&seal,sizeof(q))&&GscVehicleSameRow(l->row,&l->expected)){
  l->row->dobj=0;l->expected=*l->row;
 }
 if(status!=COD1_DOBJ_OK||memcmp(&q,&seal,sizeof(q))||!GscVehicleDeleteCurrent())return 0;
 if(!GscVehicleDeleteHelpers(l))return 0;
 l->resources=1;return GscVehicleDeleteCurrent();
}
static int GscVehicleNotifyOwner(const GscEntityRef *q,uint64_t serial){
    const GscVehicleDeleteLease *l=&gscVehicleDelete;
    return l->active&&l->notifying&&l->detached.serial==serial&&
        GscVehicleRef(q,&l->refs[0])&&GscVehicleDeleteScope()&&
        GscVehicleBodyMatches(&l->detached,q);
}
int G_Cod1VehicleHandoffCurrent(const GscEntityRef *q){
    const GscVehicleDeleteLease *l=&gscVehicleDelete;
    return q&&l->active&&l->handoff&&!l->notifying&&l->detached.serial&&
        GscVehicleRef(q,&l->refs[0])&&GscVehicleDeleteScope()&&GscVehicleBodyMatches(&l->detached,q);
}
/* An existing named child keeps its physical parent after the script
 * controller is retired. Only the exact pre-existing model and bone can
 * read its retained DObj. No new lookup or script owner is created. */
int G_Cod1VehicleBodyTag(const GscEntityRef *ref,const GscTreeModel *model,
                         const char *name,int index,cod1ScriptTagResult_t *out){
    GscVehicleBodyReceipt saved;
    GscVehicleRow row={0};
    GscTreeModel live={0};
    cod1ScriptTagResult_t result;
    if(!model||!name||!*name||index<0||gscVehicleBusy||!gscVehicleBankEpoch||
       !GscVehicleRetainedHull(ref,0)||ref->epoch!=gscVehicleBankEpoch||GscVehicleFind(ref))return 0;
    saved=gscVehicleBodies[ref->slot];
    if((unsigned)index>=saved.boneCount||!saved.model[0]||
       !memchr(saved.model,0,sizeof(saved.model)))return 0;
    row.owner=saved.owner;row.serial=saved.serial;
    live.key=GscVehicleKey(&row);live.topology=saved.topology;live.revision=saved.treeRevision;
    if(memcmp(&live,model,sizeof(live)))return 0;
    if(!out)return 1;
    if(GscVehiclePrivate(out,sizeof(*out))||C1V14_Overlap(ref,sizeof(*ref),out,sizeof(*out))||
       C1V14_Overlap(model,sizeof(*model),out,sizeof(*out)))return 0;
    row.topology.topologySerial=saved.topology;row.topology.boneCount=saved.boneCount;
    row.modelIndex=saved.modelIndex;memcpy(row.model,saved.model,sizeof(row.model));
    row.treeRevision=saved.treeRevision;row.treeSpace=saved.treeSpace;row.treeCursor=saved.treeCursor;
    if(GscVehicleDObjTag(&row,name,index,&result)!=1||gscVehicleBusy||
       gscVehicleBankEpoch!=saved.owner.epoch||!GscVehicleRef(ref,&saved.owner)||
       !GscVehicleRetainedHull(ref,0)||GscVehicleFind(ref)||
       memcmp(&saved,gscVehicleBodies+ref->slot,sizeof(saved))||memcmp(model,&live,sizeof(live)))return 0;
    *out=result;
    return 1;
}
static int GscVehicleTransfer(GscVehicleDeleteLease *l,char *error,size_t cap){
    GscVehicleRow *r=l->row;
    const GscEntityRef *ref=l->refs;
    gentity_t *e=g_entities+ref->slot;
    GscVehicleBodyReceipt *b=gscVehicleBodies+ref->slot;
    GscEntityExecutionCertificate proof;
    if(!GscVehicleDeleteCurrent()||b->serial||ref->generation==UINT32_MAX||
       !r->serial||r->program!=l->request.vehicle_program||!l->api.handoff||
       gscVehicleBankEpoch!=ref->epoch)return 0;
    /* 3E830 publishes every existing helper silently before freeing any.
     * The owner never passes through G_FreeEntity or an unlink here. */
    if(!GscVehicleDeleteHelpers(l)||!GscVehicleDeleteCurrent()||b->serial)return 0;
    e->nextthink=0;e->think=NULL;e->takedamage=qfalse;
    e->s.pos.trType=TR_STATIONARY;e->s.apos.trType=TR_STATIONARY;
    e->s.loopSound=0;
    e->classname="script_vehicle_corpse";
    l->bodies[0]=*e;
    memset(b,0,sizeof(*b));b->owner=*ref;b->serial=r->serial;b->modelIndex=r->modelIndex;
    b->treeRevision=r->treeRevision;b->topology=r->topology.topologySerial;
    b->contents=e->r.contents;
    memcpy(b->origin,e->r.currentOrigin,12);memcpy(b->angles,e->r.currentAngles,12);
    memcpy(b->mins,e->r.mins,12);memcpy(b->maxs,e->r.maxs,12);
    b->treeSpace=r->treeSpace;b->treeCursor=r->treeCursor;b->boneCount=r->topology.boneCount;
    memcpy(b->model,r->model,sizeof(b->model));
    l->detached=*b;
    memset(r,0,sizeof(*r));l->expected=*r;
    if(!GscVehicleDeleteCurrent())return 0;
    l->notifying=1;
    if(l->api.notify_death(l->api.context,error,cap)!=1)return 0;
    l->notifying=0;
    if(!GscVehicleDeleteCurrent())return 0;
    l->handoff=1;
    if(!G_Cod1VehicleEntityHandoff(ref))return 0;
    l->handoff=0;b->published=1;l->detached=*b;
    memset(&proof,0,sizeof(proof));proof.owner=*ref;proof.serial=b->serial;proof.current=GscVehicleReturnedBody;
    return GscVehicleDeleteCurrent()&&l->api.handoff(l->api.context,&proof)==1&&
        GscVehicleDeleteCurrent()&&GscVehicleReturnedBody(ref,b->serial);
}
static int GscVehicleDeleteTopology(GscVehicleRow*r){int k;
 if(!r||!r->committed||r->freeing||r->deleteAttempted||
    !G_Cod1EntitySameAllocation(&r->owner)||!GscVehiclePrepared(r))return 0;
 for(k=0;k<3;k++){const GscEntityRef*ref=k?r->children+k-1:&r->owner;
  if(ref->epoch&&!GscVehicleDeleteUnteamed(ref))return 0;
 }
 return 1;
}
static int GscVehicleDelete(void*u,const GscDeleteTransactionRequest*input,const GscDeleteTransactionServices*api,char*error,size_t cap){
 GscVehicleDeleteLease*l=&gscVehicleDelete;GscVehicleRow*r;GscDeleteTransactionRequest q;GscDeleteTransactionServices services;int i,ok=0;(void)u;
 GscVehicleBodyReceipt*b=NULL;
 if(!input||!api)return 0;r=GscVehicleFind(&input->entity);
 if(l->active&&!l->row){gscVehicleCancelled=1;return 0;}
 if(input->entity.slot<MAX_GENTITIES&&gscVehicleBodies[input->entity.slot].serial)b=gscVehicleBodies+input->entity.slot;
 if(!r&&!b)return !input->vehicle_program&&G_Cod1EntityDeleteTransactionHost()->invoke(NULL,input,api,error,cap);
 if(gscVehicleBusy||l->active){gscVehicleCancelled=1;return 0;}
 if((cap&&!error)||GscVehiclePrivate(input,sizeof(*input))||GscVehiclePrivate(api,sizeof(*api))||GscVehiclePrivate(error,cap)||
  C1V14_Overlap(input,sizeof(*input),api,sizeof(*api))||C1V14_Overlap(input,sizeof(*input),error,cap)||C1V14_Overlap(api,sizeof(*api),error,cap)||
  !api->current||!api->notify_death||input->now_ms<0)return 0;
 if(b){
  if(r||input->vehicle_program||b->deleteAttempted||!G_Cod1VehicleDeleteBody(&input->entity,&b->owner,0))return 0;
 }else if(!GscVehicleDeleteTopology(r))return 0;
 if(input->vehicle_program&&(!gsc_session_vehicle_transfer_begin(input,api)||
   r->program!=input->vehicle_program||r->owner.generation==UINT32_MAX||gscVehicleBodies[r->owner.slot].serial))return 0;
 q=*input;services=*api;memset(l,0,sizeof(*l));l->active=1;l->request=q;l->input=input;l->api=services;l->borrowed=api;l->time=level.time;
 if(b){l->detached=*b;l->refs[0]=b->owner;}
 else{l->row=r;l->expected=*r;l->refs[0]=r->owner;l->refs[1]=r->children[0];l->refs[2]=r->children[1];}
 for(i=0;i<3;i++)if(l->refs[i].epoch)l->bodies[i]=g_entities[l->refs[i].slot];
 gscVehicleBusy=1;gscVehicleCancelled=0;
 if(!GscVehicleDeleteCurrent())goto done;
 if(b){b->deleteAttempted=1;l->detached=*b;}
 else{r->deleteAttempted=1;l->expected=*r;}
 if(q.vehicle_program){ok=GscVehicleTransfer(l,error,cap);goto done;}
 if(services.notify_death(services.context,error,cap)!=1||!GscVehicleDeleteCurrent())goto done;
 G_FreeEntity(g_entities+q.entity.slot);
 ok=l->phase[0]==4&&(b?!b->serial:!r->present)&&GscVehicleDeleteCurrent();
 done:
 if(!ok&&r&&GscVehicleSameRow(r,&l->expected)){r->broken=1;r->freeing=0;}
 memset(l,0,sizeof(*l));gscVehicleBusy=0;
 if(!ok)GscTestError(error,cap,"vehicle death/free transaction refused; exact owner retained or retired");
 return ok;
}
