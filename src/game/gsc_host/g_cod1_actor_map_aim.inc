/* Map AimAtPos has the same six writes as the dense provider. Accumulate
 * them in a single sparse journal so no failing operand can leak an edit. */
static int ActorMapAimStage(c1XAnimTxn_t*tx,const unsigned nodes[6],const float weights[3],
 const c1anm14Metadata_t*const*metadata){
 c1XAnimCommand_t cmd={0};
 unsigned j;
 cmd.blend=.1f;cmd.rate=1;
 for(j=0;j<6;j++){
  cmd.kind=j<3?C1XANIM_SET:C1XANIM_SET_WEIGHT;
  cmd.target=nodes[j];cmd.weight=weights[j%3];
  if(!C1XAnimCommandStage(tx,&cmd,metadata))return 0;
 }
 return 1;
}
static int ActorMapAimClips(const unsigned nodes[6],uint64_t epoch,C1MapClipRead saved[6],int verify){
 unsigned j;
 if(!ActorMapAimNodes(nodes))return 0;
 for(j=0;j<6;j++){
  C1MapClipRead clip={0};
  if(!ActorMapClipRead(nodes[j],epoch,&clip))return 0;
  if(verify){if(memcmp(saved+j,&clip,sizeof(clip)))return 0;}
  else memcpy(saved+j,&clip,sizeof(clip));
 }
 return 1;
}
/* A resumed AimAtPos reads TAG_EYE and stages its six targets against
 * one committed pose. Sampling must not drive the next actor step. */
static int ActorMapAimClockCurrent(const C1ALCall*c,int tick){
 const C1ActorMapCommand*m=c->aimCommand;
 const C1ActorPoseRead*p=c->poseRead;
 if(!m||m->q||!m->lookNodes||m->lookNodes!=c->source||c->mapEye!=2||
    m->triggerPose!=p||m->now!=c->now||c->eye.tick!=tick||
    memcmp(&m->lease,&c->lease,sizeof(m->lease)))return 0;
 if(!p)return tick==c->now;
 return tick<c->now&&p->phase.previousTime==tick&&
        ActorMapTriggerPoseCurrent(m,cod1GenericActors+c->lease.actorIndex);
}
static int ActorMapAimBindPose(C1ALCall*c,C1ActorPoseRead*prior){
 C1ActorMapCommand*m=c->aimCommand;
 if(!m||m->triggerPose||c->poseRead||c->eye.tick>c->now)return 0;
 if(c->eye.tick<c->now){
  if(!ActorMapTriggerAim(m)||!G_Cod1ActorReserveSettled())return 0;
  cod1ActorLookOperation.readStage=prior;cod1ActorLookOperation.readBytes=sizeof(*prior);
  if(!ActorPoseReadBeginMode(&c->entity,c->now,prior,!cod1Actors[m->lease.actorIndex].alive))return 0;
  c->poseRead=m->triggerPose=prior;
 }
 return ActorMapAimClockCurrent(c,cod1GenericActors[c->lease.actorIndex].tick);
}
/* ClearGoal (47D440) leaves a sync group's last selected leaf intact.
 * It carries no delivery once the token, cursor and registration have
 * gone. Require a real leaf of that group and keep it for normal XAnim
 * command processing, including ancestor promotion. */
static int ActorMapAimAvailable(const c1XAnimRow_t*row,const c1agt14Definition_t*defs,
 unsigned count,unsigned node){
 unsigned leaf=row->flag.descendant;
 if(row->flag.token||row->flag.clientType||row->flag.cursor!=-1||row->registrationGeneration)return 0;
 return !leaf||(leaf<count&&defs[node].children&&(defs[node].flags&3)&&
   !defs[leaf].children&&C1AGT14_Descendant(defs,leaf,node));
}
static int ActorMapAimTransaction(C1AimPosition*pos,char*error,size_t cap){
 C1ALCall*c=pos->call;
 C1ActorMapCommand*m=c->aimCommand;
 C1MapSetReview a={0};
 C1ActorXAnimCommand edit={0};
 const unsigned i=c->lease.actorIndex;
 C1GARecord*r=cod1GenericActors+i;
 unsigned j,p,nodes[6];
 C1MapClipRead clips[6];
 int live,ok=0,stage=0;
 if(!m||m->current!=c->current||m->ctx!=c->ctx||
    !ActorMapAimClockCurrent(c,pos->graph.tick)||!ActorAimScope(pos)||!ActorMapReviewOwner(m,&a,0)||
    !ActorMapPathCommandCurrent(m,0))goto done;
 /* A pending name belongs to its original animation. No implicit
  * cancellation or cursor transfer on the six affected paths. */
 stage=1;
 for(j=0;j<6;j++)nodes[j]=pos->actor.aimNodes154[j];
 if(!ActorMapAimNodes(nodes))goto done;
 for(j=0;j<6;j++){
  for(p=nodes[j];;p=cod1GenericDefinitions[p].parent){
   const c1XAnimRow_t*row=C1XAnimGet(&cod1ActorXAnim[i].tree,p);
   if(row&&(!ActorMapAimAvailable(row,cod1GenericDefinitions,C1GA_COUNT,p)||
      r->notify->pending[p]||ActorGenericName(r,p)[0]))goto done;
   if(!p)break;
  }
 }
 if(!ActorMapAimClips(nodes,c->epoch,clips,0))goto done;
 stage=2;
 edit.owner=cod1ActorXAnim+i;edit.source=edit.stage=r;edit.direct=1;
 edit.identity=edit.owner->identity;edit.revision=r->revision;
 a.items=a.local;a.capacity=sizeof(a.local)/sizeof(a.local[0]);
 if(!C1XAnimStart(&a.tx,&edit.owner->tree)||
    !ActorMapAimStage(&a.tx,nodes,pos->weights,cod1LocoResources.metadata)||
    !ActorMapReviewRows(&a,r,0))goto done;
 stage=3;
 cod1MapReview=&a;cod1GenericOperation.busy=1;
 live=c->current(c->ctx)==1;
 cod1GenericOperation.busy=0;cod1MapReview=NULL;
 if(!live||!ActorAimScope(pos)||!ActorMapAimClockCurrent(c,pos->graph.tick)||!ActorMapReviewOwner(m,&a,1)||!ActorMapReviewRows(&a,r,1)||
    !ActorMapAimClips(nodes,c->epoch,clips,1)||!ActorMapPathCommandCurrent(m,1)||!C1XAnimApply(&a.tx))goto done;
 edit.tx=a.tx;
 ActorXAnimPublishRows(&edit);ActorMapFaceProject(i);ok=1;
done:
 if(!ok&&error&&cap&&!error[0])snprintf(error,cap,"map AimAtPos rejected at stage %d",stage);
 C1XAnimDiscard(&a.tx);if(a.items!=a.local)free(a.items);
 return ok;
}
