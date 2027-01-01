/* The Actor's +10F8 preference points to a Sentient. It is not the
 * observed enemy. Visibility and threat ranking consume the preference,
 * and Sentient retirement owns clearing the matching reference. */
static int ActorFavoriteCurrent(const GscEntityRef *owner,const GscEntityRef *target){
    return target->epoch==owner->epoch && target->generation && ScriptSentientOwner(target)!=NULL;
}
/* Called after the controller's current-owner check. The staged row must
 * still contain the registered preference. Legacy training has no target
 * selection pass capable of consuming a nonempty preference. */
static int ActorFavoriteTail(const cod1ActorLease_t *lease,const cod1ActorRecord_t *stage,int map){
    const GscEntityRef *target=&stage->favoriteEnemy10f8;
    if(!ActorRefEqual(target,&cod1Actors[lease->actorIndex].favoriteEnemy10f8))return 0;
    if(!target->epoch && !target->slot && !target->generation)return 1;
    return map && ActorFavoriteCurrent(&lease->entity,target);
}
static cod1ActorRecord_t *ActorFavoriteOwner(const GscEntityRef *owner,char *error,size_t size){
    cod1ActorLease_t lease;
    cod1ActorRecord_t *a;
    const GscEntityRef *previous;

    if(!owner || !cod1EntityReady || level.spawning || level.restarted ||
       cod1ActorEngineSceneBusyEpoch==owner->epoch ||
       (!ActorGoalLease(owner,&lease)&&!ActorRetainedFieldOwner(owner,"favoriteenemy",&lease))){
        EntityError(error,size,"favoriteenemy requires a current Actor");
        return NULL;
    }
    a=cod1Actors+lease.actorIndex;
    if(a->motion.busy){
        EntityError(error,size,"favoriteenemy during movement transaction");
        return NULL;
    }
    previous=&a->favoriteEnemy10f8;
    if((previous->epoch || previous->slot || previous->generation) &&
       !ActorFavoriteCurrent(owner,previous)){
        EntityError(error,size,"favoriteenemy has a retired Sentient");
        return NULL;
    }
    return a;
}
static int ActorRuntimeReadReference(void *user,const GscEntityRef *owner,const char *name,
    GscEntityRef *out,char *error,size_t size){
    const cod1ActorRecord_t *a;
    if(!name || Q_stricmp(name,"favoriteenemy"))
        return ActorScriptReadReference(user,owner,name,out,error,size);
    if(!owner || !out || !ActorArguments(owner,sizeof(*owner),out,sizeof(*out),error,size) ||
       ActorOverlap(owner,sizeof(*owner),out,sizeof(*out)) ||
       ActorOverlap(name,strlen(name)+1,out,sizeof(*out)) || ActorOverlap(name,strlen(name)+1,error,size) ||
       ScriptSentientProtected(out,sizeof(*out)) || ScriptSentientProtected(error,size))return 0;
    a=ActorFavoriteOwner(owner,error,size);
    if(!a)return 0;
    *out=a->favoriteEnemy10f8;
    return 1;
}
static int ActorRuntimeWriteReference(void *user,const GscEntityRef *owner,const char *name,
    const GscEntityRef *target,char *error,size_t size){
    cod1ActorRecord_t *a;
    (void)user;
    if(!owner || !target || !name || Q_stricmp(name,"favoriteenemy") ||
       !ActorArguments(owner,sizeof(*owner),target,sizeof(*target),error,size) ||
       ActorOverlap(name,strlen(name)+1,error,size) ||
       ScriptSentientProtected(owner,sizeof(*owner)) || ScriptSentientProtected(target,sizeof(*target)) ||
       ScriptSentientProtected(error,size))return 0;
    a=ActorFavoriteOwner(owner,error,size);
    if(!a)return 0;
    if(!ActorFavoriteCurrent(owner,target)){
        EntityError(error,size,"favoriteenemy requires a current Sentient target");
        return 0;
    }
    /* No trap or script dispatch separates the two ownership checks
     * from this single write. Slot zero is the connected player. */
    a->favoriteEnemy10f8=*target;
    return 1;
}
