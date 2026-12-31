/* Map bodies keep the entity, sparse tree, notify strings and DObj.
 * They do not occupy a controller position or own an Actor certificate.
 * The map cursor still prepares and advances them in entity-slot order. */
typedef char C1BodyCapacityCheck[((int)C1MAP_BODY_COUNT==(int)C1MC_BODY_CAPACITY)?1:-1];
static int BodyFrameKey(const C1MCRequest*q,const C1MCPrepared*row,C1BodyPoseKey*k){
 unsigned j=row->body-1;
 const C1BodyModel*m;
 const C1GARecord*r;
 const GscEntityRef*ref=&row->lease.entity;
 if(j>=C1MAP_BODY_COUNT||row->lease.serial||!row->identity||!row->model||
    ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL||ref->epoch!=cod1EntityEpoch||
    !q->generation||q->gameFrame!=level.framenum||q->now!=level.time||q->previous!=level.previousTime||
    q->binding.resources.bankGeneration!=cod1MapTrees.generation)return 0;
 r=cod1MapTrees.body+j;m=cod1MapTrees.models+j;
 k->bank=q->binding.bank;k->entity=*ref;k->slot=j;k->generation=cod1MapTrees.generation;
 k->identity=row->identity;k->tree=cod1MapTrees.other[1+j].revision;k->record=r->revision;
 k->model=row->model;k->topology=m->model.topologySerial;k->now=q->now;
 return r->runtime==q->binding.key.runtime&&r->catalog==q->binding.key.catalog&&
   BodyPoseOwner(k,C1BODY_POSE_READY)&&!cod1MapTrees.poseBusy;
}
static int BodyFrameRow(unsigned j,C1MCPrepared*row){
 const C1GARecord*r;
 if(j>=C1MAP_BODY_COUNT)return 0;
 r=cod1MapTrees.body+j;
 if(!r->used||!r->notify||cod1MapTrees.closed[j]||cod1MapTrees.detached[j])return 0;
 memset(row,0,sizeof(*row));
 row->lease.entity=r->lease.entity;row->identity=r->notify->ownerIdentity;
 row->body=j+1;row->model=cod1MapTrees.models[j].key.lease;
 return 1;
}
static int BodyClockApply(C1GARecord*r,c1XAnimTxn_t*tx){
 unsigned i;
 if(!r->revision||r->revision==UINT64_MAX)return 0;
 for(i=0;i<tx->count;i++){
  const c1XAnimChange_t*edit=tx->changes+i;
  const unsigned n=edit->ordinal;
  const c1XAnimRow_t*old=C1XAnimGet(tx->tree,n);
  if(!old||edit->created||n>=C1GA_COUNT||
     memcmp(&old->server,r->nodes+n,sizeof(old->server))||
     memcmp(&old->flag,r->notify->flags+n,sizeof(old->flag))||
     r->notify->pending[n]||r->notify->pendingTick[n]||
     old->registrationGeneration!=r->notify->generation[n]||
     (edit->present&&edit->row.registrationGeneration!=old->registrationGeneration))return 0;
 }
 if(!C1XAnimApply(tx))return 0;
 ActorXAnimFrameMirror(r,tx,0);
 for(i=0;i<tx->count;i++)if(!tx->changes[i].present){
  unsigned n=tx->changes[i].ordinal;
  (void)ActorGenericNameSet(r,n,NULL,0);r->notify->generation[n]=0;
 }
 ++r->revision;
 return 1;
}
static int BodyClockBegin(C1MCOperation*o,unsigned slot,C1MCReply*result){
 const C1MCRequest*q=o->q;
 unsigned j=cod1MapTrees.bodyByEntity[slot]-1;
 C1BodyPoseKey k={0};
 C1BodyPose*p;
 C1GARecord*r;
 c1XAnimTxn_t tx={0};
 float dt;
 int ok;
 if(!BodyFrameRow(j,&o->owner)||o->owner.lease.entity.slot!=slot||
    !G_Cod1GscMapClockCurrent(q,o->out,0)||!BodyFrameKey(q,&o->owner,&k))return 0;
 p=cod1MapTrees.pose+j;r=cod1MapTrees.body+j;
 if(p->open||p->frame!=q->generation-1||p->gameFrame!=q->gameFrame-1||
    r->tick!=q->previous||q->now-q->previous!=50||!ActorGenericDt(50,&dt))return 0;
 ok=C1XAnimStart(&tx,cod1MapTrees.other+j+1)&&C1XAnimBegin(&tx,dt)&&BodyClockApply(r,&tx);
 C1XAnimDiscard(&tx);
 if(!ok)return 0;
 p->frame=q->generation;p->gameFrame=q->gameFrame;p->open=1;r->tick=q->now;
 result->found=1;result->prepared=o->owner;
 return 1;
}
int G_Cod1BodyNoteCurrent(const C1MCRequest*q,const cod1ActorFaceNote_t*note){
 const C1MCOperation*o=cod1MapActorCall;
 C1BodyPoseKey k={0};
 const C1GARecord*r;
 const C1BodyPose*p;
 unsigned n;
 if(!o||o->q!=q||!note||o->bodyNote!=note||o->operation!=C1MC_DRAIN_CALL||
    q->stage!=C1MC_STEP||!BodyFrameKey(q,&q->expected,&k)||
    !ActorRefEqual(&note->entity,&k.entity)||note->owner_identity!=k.identity||
    note->frame_generation!=q->generation||note->produced_ms!=q->now||
    (n=note->ordinal)>=C1GA_COUNT)return 0;
 r=cod1MapTrees.body+k.slot;p=cod1MapTrees.pose+k.slot;
 return p->open&&p->frame==q->generation&&p->gameFrame==q->gameFrame&&r->tick==q->now&&
    note->generation&&note->generation==r->notify->generation[n]&&
    r->notify->flags[n].token==n+1&&!memcmp(ActorGenericName(r,n),note->event,64);
}
static int BodyClockStep(C1MCOperation*o,C1MCReply*result){
 const C1MCRequest*q=o->q;
 const GscEntityRef*ref=&q->expected.lease.entity;
 C1BodyPoseKey k={0};
 C1BodyPose*p;
 C1GARecord*r;
 c1XAnimTxn_t tx={0};
 C1FaceFrame*notes=&cod1MapBodyStep.notes;
 c1agc14Step_t*packet=&cod1MapBodyStep.packet;
 unsigned i;
 float dt;int ok=0;
 if(q->slot<4||q->slot>=ENTITYNUM_MAX_NORMAL||ref->slot!=(unsigned)q->slot||
    ref->epoch!=cod1EntityEpoch||!G_Cod1GscMapClockCurrent(q,o->out,0))return 0;
 if(!G_Cod1EntitySameAllocation(ref))
  return q->expected.body<=C1MAP_BODY_COUNT&&!BodyMemberAt(q->expected.body-1,ref);
 if(!BodyFrameKey(q,&q->expected,&k)||!ActorGenericDt(50,&dt))return 0;
 p=cod1MapTrees.pose+k.slot;r=cod1MapTrees.body+k.slot;
 if(!p->open||p->frame!=q->generation||p->gameFrame!=q->gameFrame||r->tick!=q->now)return 0;
 if(!C1XAnimStart(&tx,cod1MapTrees.other+k.slot+1)||
    !C1XAnimStep(&tx,cod1LocoResources.metadata,cod1LocoResources.frequency,dt,1,1,packet))goto done;
 if(packet->count){
  notes->frame=q->generation;notes->tick=q->now;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
  notes->notes=cod1MapBodyStep.packets.item;
#endif
  if(!ActorLocomotionDecodeFrame(r,notes,packet))goto done;
 }
 if(!BodyClockApply(r,&tx))goto done;
 o->operation=C1MC_DRAIN_CALL;
 for(i=0;i<packet->count;i++){
  o->bodyNote=notes->notes+i;
  if(!G_Cod1BodyNoteCurrent(q,o->bodyNote)||
     !G_Cod1GscMapClockDeliver(q,o->out,o->bodyNote)||
     !G_Cod1BodyNoteCurrent(q,o->bodyNote))goto done;
  o->bodyNote=NULL;
 }
 result->resume=packet->resume;p->open=(unsigned char)!!packet->resume;ok=1;
done:
 o->bodyNote=NULL;C1XAnimDiscard(&tx);return ok;
}

/* The numerical snapshot stays on the existing source-pose wire.
 * GAME owns the body separately, including the six terrain words. */
static int BodyWritePose(const C1BodyPoseKey*k,const C1BodyPose*p,entityState_t*s){
 const c1XAnimTree_t*tree=cod1MapTrees.other+k->slot+1;
 c1asp14Packet_t packet;
 c1asp14Decoded_t decoded;
 c1apr14State_t pose={0};
 float raw[8]={0};
 unsigned i,body=0;
 if(!BodyPoseOwner(k,C1BODY_POSE_READY)||p->open||s->number!=(int)k->entity.slot||
    s->cod1TurretActorVersion!=COD1_SOURCE_POSE_WIRE_VERSION||
    (unsigned)s->cod1TurretActorGeneration!=k->entity.generation||
    (((uint64_t)(uint32_t)s->cod1TurretEpochHi<<32)|(uint32_t)s->cod1TurretEpochLo)!=k->entity.epoch||
    !C1XAnimCollectPose(tree,&packet,&decoded))return 0;
 for(i=0;i<decoded.leaves;i++){
  unsigned resource=decoded.resource[i],n=c1asp14Source[resource];
  if(strcmp(cod1GenericNames[n].name,c1asp14Name[resource]))return 0;
  if(C1AGT14_Descendant(cod1GenericDefinitions,n,5))body=n;
 }
 if(!body)return 0;
 memset(packet.controller,0,sizeof(packet.controller));
 memcpy(&pose.disabled,p->cells,sizeof(p->cells));
 if(C1APR14_Controller(&pose,k->now,raw)){
  packet.controller[0]=1;memcpy(packet.controller+1,raw,16);packet.controller[5]=raw[7];
 }
 s->otherEntityNum2=0;s->cod1TurretActorTick=k->now;
 return C1ASP14_ControllerValid(packet.controller)&&C1SourcePoseWireWrite(s,&packet)&&
   C1SourcePoseWireValid(s,k->now);
}
int G_Cod1MapBodyPublish(const C1MCRequest*q,const C1MCPrepared*row){
 const C1BodyPose*p;
 const GscEntityRef*ref=&row->lease.entity;
 C1BodyPoseKey k={0};
 gentity_t*e;
 entityState_t wire;
 if(!G_Cod1GscMapPoseCurrent(q,row)||!row->body||row->body>C1MAP_BODY_COUNT)return 0;
 if(!G_Cod1EntitySameAllocation(ref))return !BodyMemberAt(row->body-1,ref);
 if(!BodyFrameKey(q,row,&k))return 0;
 p=cod1MapTrees.pose+k.slot;e=g_entities+ref->slot;
 if(p->frame!=q->generation||p->gameFrame!=q->gameFrame||p->open||
    cod1MapTrees.body[k.slot].tick!=q->now||!e->r.linked||e->r.bmodel||
    !(e->r.svFlags&SVF_NOCLIENT)||e->client||e->r.contents||e->s.solid||
    !VectorCompare(e->r.currentOrigin,e->s.pos.trBase)||
    !VectorCompare(e->r.currentAngles,e->s.apos.trBase))return 0;
 wire=e->s;
 if(!BodyWritePose(&k,p,&wire))return 0;
 e->s=wire;
 return 1;
}
static int BodyConversionCurrent(void*ctx){
 const C1MapPoseCall*c=ctx;
 const C1MCRequest*q=c->clock.q;
 return !memcmp(q,&c->request,sizeof(*q))&&
   !memcmp(c->borrowed,&c->clock.owner,sizeof(c->clock.owner))&&
   G_Cod1GscMapPoseCurrent(q,c->borrowed)&&G_Cod1EntitySameAllocation(&c->clock.owner.lease.entity);
}
static int BodySupportCurrent(void*ctx,const Ground6Request*request){
 const C1MapPoseCall*c=ctx;
 const unsigned slot=c->clock.owner.lease.entity.slot;
 return request->slot==(int)slot&&request->now==level.time&&request->entry==1&&
   request->mask==UINT32_C(0x00820011)&&BodyConversionCurrent(ctx)&&!g_entities[slot].r.linked;
}
static int BodyLinkFrame(C1MapPoseCall*c,const C1BodyBind*b,const C1BodyModel*m,
 uint32_t flags,entityState_t*wire){
 const GscEntityRef*ref=&b->source.entity;
 gentity_t*e=g_entities+ref->slot;
 C1BodyPose*p=cod1MapTrees.pose+b->slot;
 C1BodyPoseKey k={0};
 Ground6Provider ground={0};
 cod1SpatialActorLink_t link={0};
 k.bank=b->bank;k.entity=*ref;k.slot=b->slot;k.generation=b->generation;
 k.identity=b->identity;k.record=b->record;k.tree=b->tree;k.model=m->key.lease;
 k.topology=m->model.topologySerial;k.now=b->now;
 ground.owner=c;ground.current=BodySupportCurrent;ground.trace=ActorDeathGroundTrace;
 e->clipmask=UINT32_C(0x00820011);
 if(!BodyConversionCurrent(c)||!BodyPoseFinalize(&k,&ground))return 0;
 p->frame=c->request.generation;p->gameFrame=c->request.gameFrame;
 wire->pos.trType=wire->apos.trType=TR_STATIONARY;
 wire->pos.trTime=wire->pos.trDuration=0;
 VectorClear(wire->pos.trDelta);
 VectorCopy(e->r.currentOrigin,wire->pos.trBase);VectorCopy(e->r.currentAngles,wire->apos.trBase);
 if(!BodyWritePose(&k,p,wire)||!BodyConversionCurrent(c))return 0;
 link.version=COD1_SPATIAL_VERSION;link.bytes=sizeof(link);link.key=m->key;
 link.nativeContents=CONTENTS_CORPSE;link.nativeServerFlags=flags;link.hasDObj=1;
 e->s=*wire;e->flags&=~FL_NODRAW;
 return trap_Cod1SpatialActorLink(&link)==COD1_SPATIAL_OK&&BodyConversionCurrent(c)&&
    BodyPoseOwner(&k,C1BODY_POSE_READY)&&e->r.linked&&VectorCompare(e->r.currentOrigin,e->s.pos.trBase)&&
    VectorCompare(e->r.currentAngles,e->s.apos.trBase);
}

extern int G_Cod1GscMapBodyDeath(const C1MCRequest*,const C1MCPrepared*);
/* Original map Actors all occupy distinct indices at construction.
 * A later spawn can reuse either index or entity number. Neither is
 * evidence that the declaration was retired. Keep the whole lease. */
int G_Cod1BspBodyEvicted(const cod1ActorLease_t*l){
 return l&&l->kind==COD1_ACTOR_LEASE_ACTOR&&l->serial&&l->actorIndex<COD1_ACTOR_CAPACITY&&
    cod1MapTrees.ready&&!cod1MapTrees.closing&&cod1MapTrees.generation&&
    l->entity.epoch==cod1GenericMapOwner.epoch&&
    !memcmp(cod1MapTrees.evicted+l->actorIndex,l,sizeof(*l))&&
    !G_Cod1EntitySameAllocation(&l->entity);
}
/* BodyMapSelect chooses the farthest live allocation when all positions
 * are occupied. Its clock has drained before the controller phase. The
 * old body already delivered death at conversion. Free that allocation
 * once, through the normal model, sector and entity teardown, leaving
 * the animation storage paired until the replacement owns its pose. */
static int BodyMakeRoom(C1MapPoseCall*c,const C1MapBodyChoice*choice,
 C1MapBodyMove*move,C1BodyRelease*release){
 const unsigned j=choice->index;
 const C1GARecord*r=cod1MapTrees.body+j;
 const c1XAnimTree_t*tree=cod1MapTrees.other+1+j;
 const cod1ActorLease_t prior=r->lease;
 const GscEntityRef*old=&prior.entity;
 int placed=0;
 if(!choice->retained)return !choice->previous.epoch;
 if(!ActorMapOutsideClock()||cod1MapTrees.moving||cod1MapTrees.poseBusy||
    cod1MapReview||cod1DisplacedReview||!BodyConversionCurrent(c)||
    !r->used||!r->nodes||!BodyRegistrationsIdle(r)||!r->revision||
    !r->notify->ownerIdentity||r->notify->ownerIdentity==move->identity||
    r->notify->nameCount>tree->live||!BodyTreeLayout(tree)||!tree->revision||
    prior.actorIndex>=COD1_ACTOR_CAPACITY||!prior.serial||prior.kind!=COD1_ACTOR_LEASE_ACTOR||
    old->slot==move->lease.entity.slot||old->epoch!=move->lease.entity.epoch)return 0;
 move->displaced=*old;move->oldRecord=r->revision;move->oldTree=tree->revision;
 move->oldIdentity=r->notify->ownerIdentity;
 release->displaced=prior;release->oldIdentity=move->oldIdentity;release->oldGraph=move->oldRecord;
 release->oldRegistration=r->notify->serial;release->oldNames=r->notify->nameCount;
 if(choice->previous.epoch){
  if(!ActorRefEqual(old,&choice->previous)||!BodyMemberAt(j,old)||
     !G_Cod1MapBodyPhysical(old)||!BodyPoseUnattached(old)||g_entities[old->slot].neverFree||
     cod1MapTrees.pose[j].frame!=c->request.generation||r->tick!=move->now||
     !G_Cod1BspBodyOwner(&prior))return 0;
  placed=PlacedFind(old)!=NULL;
  if(placed&&cod1MapTrees.evicted[prior.actorIndex].serial)return 0;
  G_FreeEntity(g_entities+old->slot);
 }
 if(!G_Cod1EntityDeleteRetiredIdentity(old,&prior)||BodyAllocationHeld(old)||
    !cod1MapTrees.closed[j]||!cod1MapTrees.detached[j]||cod1MapTrees.models[j].key.lease||
    cod1MapTrees.models[j].busy||move->generation!=cod1MapTrees.generation||
    !r->used||!r->notify||memcmp(&prior,&r->lease,sizeof(prior))||
    r->notify->ownerIdentity!=move->oldIdentity||r->revision!=move->oldRecord||
    tree->revision!=move->oldTree)return 0;
 if(placed)cod1MapTrees.evicted[prior.actorIndex]=prior;
 return BodyConversionCurrent(c)&&ActorMapPublishCurrent(c);
}
/* A pending body row in the map cursor carries an entity generation
 * and model key, never a borrowed tree. BodyPublish skips that exact
 * old row after free. The numeric pose table also owns its own copy. */
static int BodyReplacementLinked(const C1BodyRelease*q,void*ctx){
 const C1MapPoseCall*c=ctx;
 return ActorMapOutsideClock()&&BodyConversionCurrent(ctx)&&
    !memcmp(&q->survivor,&c->clock.owner.lease,sizeof(q->survivor))&&
    G_Cod1EntityDeleteRetiredIdentity(&q->displaced.entity,&q->displaced)&&
    !BodyAllocationHeld(&q->displaced.entity)&&
    cod1MapTrees.pose[q->slot].frame==c->request.generation;
}
/* 59614 returns 2 when the death MAIN has finished. The VM has
 * delivered killanimscript at H and relinquished its one retained root.
 * The actor's identity is still current up to the tree transfer. */
static int ActorMapCompleteDeath(C1MapPoseCall*c){
 const cod1ActorLease_t*l=&c->clock.owner.lease;
 const GscEntityRef*ref=&l->entity;
 const unsigned i=l->actorIndex;
 cod1ActorRecord_t*a=cod1Actors+i;
 cod1ActorScriptedController_t*ctl=&a->scriptedController;
 const C1GARecord*r=cod1GenericActors+i;
 const C1TActorPublished*published=cod1UnmountedPublished+i;
 const cod1ActorModelComposition_t*composition=&a->modelComposition;
 const int now=c->request.now;
 gentity_t*e=g_entities+ref->slot;
 C1MapBodyMove move={0};
 C1MapBodyChoice choice={0};
 C1BodyRelease release={0};
 C1BodyBind bind={0};
 entityState_t wire;
 char why[160]={0};
 int stage=1;
 uint32_t flags,models,bones;
 if(!ActorMapPublishCurrent(c)||!ActorDeathLifetime(a)||!ActorMapDeathSource(a)||
    ctl->currentSource!=GSC_MAP_DEATH||ctl->lastSelectionFrame!=c->request.generation||
    !ActorLeaseValid(l)||!BodyPoseUnattached(ref)||!e->r.linked||e->r.bmodel||e->client||e->neverFree||
    !a->dobj.present||!a->spatial.linked||!a->dobj.summary.topologySerial||a->modelBusy||a->modelMethodBusy||
    !composition->descriptorCount||composition->descriptorCount>COD1_DOBJ_MODELS_MAX||
    !published->used||!ActorRefEqual(&published->owner,ref)||cod1UnmountedPublishBusy||
    cod1NormalRecords[i]||cod1MapTrees.projection[i].queued.selection||
    !BodyTreeLayout(&cod1ActorXAnim[i].tree)||cod1ActorSerial==UINT64_MAX)goto fail;
 wire=e->s;
 if(wire.cod1TurretActorTick!=level.previousTime||!C1SourcePoseWireValid(&wire,now))goto fail;
 flags=a->nativeData.entity.nativeServerFlags;
 models=a->dobj.summary.modelCount;bones=a->dobj.summary.boneCount;
 move.bank=c->request.binding.bank;move.lease=*l;move.capacity=C1MAP_BODY_COUNT;
 move.generation=cod1MapTrees.generation;move.identity=c->clock.owner.identity;
 move.runtime=ctl->runtime;move.catalog=ctl->catalog;move.record=r->revision;
 move.tree=cod1ActorXAnim[i].tree.revision;move.now=now;
 stage=2;
 if(!G_Cod1EntityCapture(g_entities,&move.player)||!BodyMapSelect(move.capacity,&move.player,&choice))goto fail;
 move.slot=choice.index;
 if(!BodyMakeRoom(c,&choice,&move,&release))goto fail;
 bind.bank=move.bank;bind.source=*l;bind.slot=move.slot;bind.generation=move.generation;
 bind.identity=move.identity;bind.record=move.record;bind.now=now;
 bind.build.version=COD1_DOBJ_VERSION;bind.build.bytes=sizeof(bind.build);
 bind.build.modelCount=composition->descriptorCount;
 memcpy(bind.build.models,composition->descriptors,composition->descriptorCount*sizeof(bind.build.models[0]));
 stage=3;
 if(ctl->timer28==400){
  if(ctl->revision==UINT64_MAX||!ActorDeathDetach(c))goto fail;
  ActorMapCombatTimer(ctl,now,401);++ctl->revision;
 }
 if(ctl->timer28!=401||cod1Sentients[l->sentientIndex].defaults.team!=4||
    !ActorMapPublishCurrent(c)||!ActorDObjFreeLease(l,why,sizeof(why)))goto fail;
 stage=4;
 if(!BodyConversionCurrent(c)||!ActorSpatialUnlinkLease(l,why,sizeof(why))||
    !BodyConversionCurrent(c)||!ActorLeaseValid(l)||e->r.linked)goto fail;
 ActorFaceFrameRetire(i,ref);
 ActorUnmountedPublisherRetire(ref);
 stage=5;
 if(!ActorMapBodyTransfer(&move,BodyConversionCurrent,c))goto fail;
 bind.tree=cod1MapTrees.other[1+move.slot].revision;
 ActorRetireEntity(ref);
 stage=6;
 /* 4D66D is the conversion event on the same allocation. Actor and
  * Sentient are gone and the body owns the tree. No further damage or
  * controller transition is involved. Recheck before creating its DObj. */
 if(!BodyConversionCurrent(c)||ActorLeaseRecordsValid(l)||!BodyMemberAt(move.slot,ref)||
    !G_Cod1GscMapBodyDeath(c->clock.q,c->borrowed)||
    !BodyConversionCurrent(c)||ActorLeaseRecordsValid(l)||!BodyMemberAt(move.slot,ref)||
    cod1MapTrees.other[1+move.slot].revision!=bind.tree||
    !BodyModelBind(&bind,BodyConversionCurrent,c))goto fail;
 stage=7;
 {
  const C1BodyModel*m=cod1MapTrees.models+move.slot;
  if(m->model.modelCount!=models||m->model.boneCount!=bones||
     !BodyLinkFrame(c,&bind,m,flags,&wire))goto fail;
  if(move.oldIdentity){
   stage=8;
   release.bank=move.bank;release.survivor=move.lease;release.slot=move.slot;
   release.generation=move.generation;release.oldTree=move.tree+1;
   release.identity=move.identity;release.graph=move.record;release.tree=bind.tree;
   release.model=m->key.lease;release.topology=m->model.topologySerial;release.now=now;
   if(!BodyReleaseDeferred(&release,BodyReplacementLinked,c))goto fail;
   if(g_debugMove.integer)
    G_Printf("[body recycle] tick=%d body=%u previous=%u/%u owner=%u/%u\n",
       now,move.slot,move.displaced.slot,move.displaced.generation,ref->slot,ref->generation);
  }
  if(g_debugMove.integer)
   G_Printf("[body transfer] owner=%u tick=%d body=%u retired=%llu model=%llu bones=%u registrations=%u\n",
     ref->slot,now,move.slot,l->serial,m->key.lease,bones,cod1MapTrees.body[move.slot].notify->nameCount);
 }
 return 1;
fail:
 G_Printf("[body transfer] refused owner=%u tick=%d stage=%d detail=%s\n",ref->slot,now,stage,why);
 return 0;
}

/* An original BSP Actor can finish its death MAIN without freeing the
 * entity. Its body record keeps the exact former lease. This proves
 * continuity of the declaration only, never a live controller or Sentient.
 * A body may be between pose steps while the Session checks the map. */
int G_Cod1BspBodyOwner(const cod1ActorLease_t*lease){
 const GscEntityRef*ref;
 const C1BodyModel*m;
 const C1GARecord*r;
 const C1BodyPose*p;
 unsigned j;
 if(!lease||!lease->serial||lease->kind!=COD1_ACTOR_LEASE_ACTOR||
    lease->actorIndex>=COD1_ACTOR_CAPACITY||!cod1MapTrees.ready||
    cod1MapTrees.closing||!cod1MapTrees.generation||!cod1MapTrees.retained)return 0;
 ref=&lease->entity;
 if(ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL||ref->epoch!=cod1GenericMapOwner.epoch||
    !G_Cod1EntitySameAllocation(ref)||cod1ActorByEntity[ref->slot]||cod1SentientByEntity[ref->slot]||
    (j=cod1MapTrees.bodyByEntity[ref->slot]-1)>=C1MAP_BODY_COUNT||
    cod1MapTrees.closed[j]||!BodyMemberAt(j,ref))return 0;
 r=cod1MapTrees.body+j;m=cod1MapTrees.models+j;p=cod1MapTrees.pose+j;
 return !memcmp(&r->lease,lease,sizeof(*lease))&&r->nodes&&r->names&&r->notify&&
  r->notify->ownerIdentity&&r->notify->ownerIdentity==m->tree&&cod1MapTrees.other[j+1].live&&
  !m->busy&&!m->cancelled&&m->bank==cod1MapTrees.generation&&
  m->key.slot==ref->slot&&m->key.epoch==ref->epoch&&m->key.generation==ref->generation&&
  m->key.lease&&m->key.lease==p->model&&m->model.topologySerial&&
  m->model.topologySerial==p->topology&&p->phase==C1BODY_POSE_READY&&p->frame;
}

/* A completed corpse still owns its physical slot. Navigation can
 * exclude that channel only after checking the new model and the
 * publication on either side of the current entity cursor. */
uint64_t G_Cod1MapBodyPhysical(const GscEntityRef*ref){
 const C1BodyModel*m;
 const C1GARecord*r;
 const C1BodyPose*p;
 const gentity_t*e;
 C1BodyPoseKey k;
 unsigned j;
 if(!ref||ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL||
    (j=cod1MapTrees.bodyByEntity[ref->slot]-1)>=C1MAP_BODY_COUNT||
    !BodyMemberAt(j,ref)||cod1MapTrees.poseBusy)return 0;
 memset(&k,0,sizeof(k));
 m=cod1MapTrees.models+j;r=cod1MapTrees.body+j;p=cod1MapTrees.pose+j;
 k.bank=cod1GenericMapOwner;k.entity=*ref;k.slot=j;k.generation=cod1MapTrees.generation;
 k.identity=m->tree;k.tree=cod1MapTrees.other[j+1].revision;k.record=r->revision;
 k.model=m->key.lease;k.topology=m->model.topologySerial;k.now=level.time;
 e=g_entities+ref->slot;
 if(!BodyPoseOwnerRead(&k,C1BODY_POSE_READY)||p->open||!p->frame||
    !((p->gameFrame==level.framenum&&r->tick==level.time)||
      (p->gameFrame==level.framenum-1&&r->tick==level.previousTime))||
    !e->r.linked||e->r.contents||e->r.bmodel||!(e->r.svFlags&SVF_NOCLIENT)||
    e->client||e->s.solid||e->s.number!=(int)ref->slot||
    e->clipmask!=0x820011||!VectorCompare(e->r.currentOrigin,e->s.pos.trBase)||
    !VectorCompare(e->r.currentAngles,e->s.apos.trBase)||
    (unsigned)e->s.cod1TurretActorGeneration!=ref->generation||
    (((uint64_t)(uint32_t)e->s.cod1TurretEpochHi<<32)|(uint32_t)e->s.cod1TurretEpochLo)!=ref->epoch||
    (e->s.cod1TurretActorTick!=level.previousTime&&e->s.cod1TurretActorTick!=level.time)||
    !C1SourcePoseWireValid(&e->s,level.time))return 0;
 return k.model;
}
