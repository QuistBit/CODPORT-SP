/* Run the real SET operation once on the selected map tree. Check every
 * proposed row against the independently computed dense expectation. No
 * borrowed pointer or callback crosses the write boundary. */
static int ActorMapFinishPublish(C1FaceFrameCall*c,unsigned n,C1NormalRecord*next){
 C1ControllerOperation*o=&cod1ControllerOperation;
 const C1ControllerExpected*e;
 C1GARecord*r;
 unsigned i,k;
 c1XAnimTree_t*t;
 c1XAnimRow_t*leaf;
 C1MapSetReview check={0};
 c1XAnimTxn_t*tx=&check.tx;
 c1XAnimCommand_t cmd={C1XANIM_SET,n,0,0,1,.2f,1,0};
 int ok=0;
 if(!c||!next||!ActorMapUpdateFrame(c)||!ActorFaceFrameReadCurrent(c)||
    !ActorMapUpdateFrame(c)||!ActorMapFinishMark(next,n))return 0;
 i=c->lease.actorIndex;r=cod1GenericActors+i;t=&cod1ActorXAnim[i].tree;e=o->expected;
 if(!e||!e->committed||!e->present||e->readTreeRevision||e->recordPointer!=cod1NormalRecords[i]||
    e->generic.revision!=r->revision+1||!e->generic.notify||
    e->generic.notify->nameCount+1!=r->notify->nameCount||
    e->generic.notify->serial!=r->notify->serial||e->generic.notify->generation[n]||
    e->generic.notify->flags[n].token||e->generic.notify->flags[n].cursor!=-1||
    r->notify->pending[n]||r->notify->pendingTick[n])return 0;
 next->value.clip=0;
 {
  C1NormalRecord after=*next;
  ++after.revision;after.updated=c->now;
  if(memcmp(&after,&e->record,sizeof(after)))return 0;
 }
 check.items=check.local;check.capacity=sizeof(check.local)/sizeof(*check.local);
 if(!C1XAnimStart(tx,t)||!ActorMapReviewRows(&check,r,0)||check.names!=r->notify->nameCount||
    !C1XAnimCommandStage(tx,&cmd,cod1LocoResources.metadata)||!(leaf=C1XAnimEdit(tx,n))||
    leaf->generation!=next->endSlot||leaf->registrationGeneration!=next->endRegistration||
    leaf->flag.token||leaf->flag.cursor!=-1||leaf->flag.descendant||
    leaf->server.goalWeight!=1||leaf->server.rate!=1||
    leaf->server.phase!=r->nodes[n].phase||leaf->server.oldPhase!=r->nodes[n].oldPhase||
    leaf->server.cycle!=r->nodes[n].cycle||leaf->server.oldCycle!=r->nodes[n].oldCycle)goto done;
 leaf->registrationGeneration=0;
 for(k=0;k<tx->count;k++){
  const c1XAnimChange_t*edit=tx->changes+k;
  const unsigned ordinal=edit->ordinal;
  const c1XAnimRow_t*old=C1XAnimGet(t,ordinal);
  if(!old||!edit->present||edit->created||ordinal>=C1GA_COUNT||
     memcmp(&old->client,&edit->row.client,sizeof(old->client))||
     memcmp(&old->server,r->nodes+ordinal,sizeof(old->server))||
     memcmp(&old->flag,r->notify->flags+ordinal,sizeof(old->flag))||
     r->notify->pending[ordinal]||r->notify->pendingTick[ordinal])goto done;
 }
 for(k=1;k<=t->high;k++)if(t->rows[k].generation){
  const unsigned ordinal=t->rows[k].ordinal;
  const c1XAnimRow_t*row=C1XAnimRead(tx,ordinal);
  if(!row||row->generation!=t->rows[k].generation||
     row->registrationGeneration!=e->generic.notify->generation[ordinal]||
     memcmp(&row->flag,e->generic.notify->flags+ordinal,sizeof(row->flag))||
     memcmp(&row->server,e->generic.nodes+ordinal,sizeof(row->server)))goto done;
 }
 if(!ActorFaceFrameFence(c)||!ActorControllerScope(o)||!C1XAnimApply(tx))goto done;
 ActorXAnimFrameMirror(r,tx,0);
 ActorGenericNamedCancelCell(r,n);
 ActorFaceFramePublish(c,&c->frame);
 cod1MapTrees.projection[i].record=r->revision;
 cod1MapTrees.projection[i].tree=t->revision;
 o->map.tree=*t;
 ok=1;
done:
 C1XAnimDiscard(tx);
 if(check.items!=check.local)free(check.items);
 return ok;
}
