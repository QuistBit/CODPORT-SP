/* Failure already decided. Do not query the VM, server, or file system. */
static void LookReport577(char place,const GscEntityRef*ref,char*err,size_t cap){
    cod1ActorLease_t lease;
    const cod1ActorRecord_t*a;
    const C1GARecord*r;
    const C1ActorXAnim*owner;
    unsigned i,j,placed=0,last=0;
    if(!err||!cap||err[0]||!ref||ref->slot>=MAX_GENTITIES||
       !ActorGoalBuffers(ref,sizeof(*ref),NULL,0,err,cap)||ActorLookPrivate(err,cap)||
       ActorGenericPrivate(err,cap)||!G_Cod1EntitySameAllocation(ref))return;
    if(!ActorGoalLease(ref,&lease)){
        snprintf(err,cap,"E0577 %c%u slot=%u.%u notActor prior=%u/%u tag=%u/%u/%u born=%d",
            place,lookTrace577.phase,(unsigned)ref->slot,(unsigned)ref->generation,
            lookTrace577.accepts,lookTrace577.last,lookTrace577.origins,lookTrace577.angles,lookTrace577.tagSlot,
            !!scriptModelThreads[ref->slot].born);
        return;
    }
    i=lease.actorIndex;if(i>=COD1_ACTOR_CAPACITY)return;
    a=cod1Actors+i;r=cod1GenericActors+i;owner=cod1ActorXAnim+i;
    for(j=0;j<MAX_GENTITIES;++j){
        const ScriptModelThreadOwner*slot=scriptModelThreads+j;
        if(slot->born&&!slot->broken&&slot->kind==1&&slot->owner.epoch==ref->epoch&&
           slot->owner.generation==cod1EntityGeneration[j]&&slot->tree.key.lease&&slot->playback.space.definition){
            ++placed;last=j;
        }
    }
    snprintf(err,cap,"E0577 %c%u slot=%u.%u row=%u prior=%u/%u tag=%u/%u/%u tree=%u/%u live=%u/%u graph=%d/%llu time=%d/%d body=%d%d%d%d model=%d/%u/%u linked=%d%d attached=%u busy=%d%d%d%d born=%d",
        place,lookTrace577.phase,(unsigned)ref->slot,(unsigned)ref->generation,i,
        lookTrace577.accepts,lookTrace577.last,lookTrace577.origins,lookTrace577.angles,lookTrace577.tagSlot,
        placed,last,(unsigned)owner->tree.live,(unsigned)owner->tree.high,
        !!r->used,(unsigned long long)r->revision,r->tick,level.time,
        !!a->alive,!!a->nativeDataInitialized,!!a->dataInitialized,!!cod1FaceFrames[i].selected,
        !!a->dobj.present,(unsigned)a->assignedModel.registration.modelIndex,
        (unsigned)a->modelComposition.descriptorCount,!!a->spatial.linked,!!g_entities[ref->slot].r.linked,
        (unsigned)a->registeredAttachments.count,!!a->modelBusy,!!a->modelMethodBusy,
        !!a->spatial.busy,!!a->dobj.busy,!!scriptModelThreads[ref->slot].born);
}
