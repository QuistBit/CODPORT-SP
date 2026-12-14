/* Drop the survivor and really recycle its entity number before the
 * publication boundary. No registration of a replacement model. */
void RetireNew(void){
 assert(BodyReleaseValid(&key)&&G_Cod1EntitySameAllocation(&second.entity)&&unlinks==1);
 G_FreeEntity(g_entities+145);
 assert(unlinks==2&&!g_entities[145].inuse&&cod1MapTrees.detached[0]);
 G_InitGentity(g_entities+145);
 assert(g_entities[145].inuse&&cod1EntityGeneration[145]==4);
 assert(!G_Cod1EntitySameAllocation(&second.entity)&&!BodyReleaseValid(&key));
 assert(!BodyReleaseDeferred(&key,switched,NULL)&&cod1MapTrees.deferred[1].used);
}

/* Only the diagnostic driver chooses the handoff point. This does not
 * install a caller in GAME or authorize publication in a live session. */
void ProjectBank(c1spObject_t*object,c1spRow_t*rows){
 unsigned j=object->key.slot==144?0:1;
 const cod1ActorLease_t*l=j?&second:&lease;
 c1XAnimTree_t*t=cod1MapTrees.other+1;
 uint16_t index[C1GA_COUNT];
 assert(BodyMemberAt(0,&l->entity)&&G_Cod1EntitySameAllocation(&l->entity));
 assert(!G_Cod1ActorLeaseCurrent(l)&&!cod1GenericActors[j].used);
 assert(object->key.tree==cod1MapTrees.body->notify->ownerIdentity&&object->key.topology==cod1MapTrees.models->model.topologySerial);
 assert(object->count==t->live&&object->treeRevision==t->revision&&!object->clockTransfer);
 assert(!j||BodyReleaseValid(&key));
 assert(C1XAnimPublish(t)&&t->revision==object->treeRevision+1);
 if(j){
    assert(!BodyReleaseValid(&key));
    key.tree=t->revision;
    assert(BodyReleaseValid(&key));
 }
 object->treeRevision=t->revision;
 object->clockTransfer=j+1;
 assert(C1SP_ExportRows(t,rows,10,index,ActorSharedClip));
 for(unsigned i=0;i<t->live;i++){
    const c1atl14Node_t*a=&rows[i].server,*b=&rows[i].client;
    assert(a->oldPhase==b->phase&&a->oldCycle==b->cycle&&a->goalWeight==b->goalWeight);
    assert(a->rate==b->rate&&a->remaining==b->remaining&&a->currentWeight==b->currentWeight);
 }
}
