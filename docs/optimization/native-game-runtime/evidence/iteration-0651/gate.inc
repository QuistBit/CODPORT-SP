/* Record existing projection identities and predicates. No owner calls. */
static void E0653Gate(const C1MCPrepared*row,int now,uint64_t generation){
 unsigned i=row->lease.actorIndex,k;
 const cod1ActorRecord_t*a;
 const C1GARecord*r;
 const C1FActorTagResource*t;
 unsigned entries=0,epoch=0,full=0,models=0;
 if(generation!=1||i>=COD1_ACTOR_CAPACITY||!cod1Actors[i].placedInitAttempted)return;
 for(k=0;k<i;k++)if(cod1Actors[k].activation>=0&&cod1Actors[k].placedInitAttempted)return;
 a=cod1Actors+i;r=cod1GenericActors+i;
 if(!cod1FaceTagBusy&&!cod1FaceTagOperation){
  for(t=cod1FaceTagResources;t&&entries<1024;t=t->next){
   entries++;
   if(t->epoch!=row->lease.entity.epoch)continue;
   epoch++;
   if(!t->full||!t->full->assembly)continue;
   full++;
   models+=!memcmp(&t->composition,&a->modelComposition,sizeof(t->composition));
  }
 }
 G_Printf("[E0653 GATE] t=%d slot=%u lease=%llu actor=%u initial=%d target=%d task=%d enabled=%d dobj=%d count=%u desc=%u skipped=%u tagBusy=%d entries=%u current=%u full=%u models=%u eye=%d tick=%d heading=%d used=%d graph=%llu pubGraph=%llu tree=%llu pubTree=%llu owner=%d recordTime=%d end=%d outside=%d\n",
  now,(unsigned)row->lease.entity.slot,(unsigned long long)row->lease.serial,i,!!a->initialized,
  !!a->placedTargetApplied,!!a->scriptedController.initTask,!!cod1NativeDObjEnabled,
  !!a->dobj.present,(unsigned)a->dobj.summary.modelCount,(unsigned)a->modelComposition.descriptorCount,
  (unsigned)a->dobj.summary.skippedCount,!!(cod1FaceTagBusy||cod1FaceTagOperation),
  entries,epoch,full,models,!!cod1ActorEyes[i].valid,(int)cod1ActorEyes[i].tick,!!cod1ActorEyes[i].direction,
  !!r->used,(unsigned long long)r->revision,(unsigned long long)cod1MapTrees.projection[i].record,
  (unsigned long long)cod1ActorXAnim[i].tree.revision,(unsigned long long)cod1MapTrees.projection[i].tree,
  row->identity==cod1ActorXAnim[i].identity,(int)r->tick,!!cod1FaceFrames[i].done,!cod1MapActorCall);
}
