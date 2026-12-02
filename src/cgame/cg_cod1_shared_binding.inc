/* A verified endpoint can be reused by any pose provider until its input
 * snapshot or renderer binding changes. The independent .93 owner is keyed
 * by the latest client handle, even when CG interpolates older endpoints. */
static int CGSP_ValidateModel(const c1spRead_t *read, uint64_t topology,
                              const cod1TurretActorResourceState_t *definition, unsigned bones, int baseOnly) {
    c1spModels_t models;
    return trap_C1SP_Model(read,&models) && models.topology==topology &&
           CGSP_MatchesComposition(&models,definition,bones,baseOnly);
}

static cgspEndpoint_t *CGSP_BorrowEndpoint(const snapshot_t *snap,const entityState_t *wire,
        const cod1TurretActorResourceState_t *def,int handle,unsigned bones,int baseOnly) {
    cgspActor_t *actor;
    cgspEndpoint_t *ep;
    c1spObject_t object;
    c1spRow_t *rows;
    int side;
    if ((unsigned)wire->number>=MAX_GENTITIES || !(actor=cgspActors[wire->number])) return NULL;
    if (snap==cg.activeSnapshots) side=0;
    else if (snap==cg.activeSnapshots+1) side=1;
    else return NULL;
    ep=actor->endpoint+side;
    if (!ep->read.session || ep->read.session!=cg.sharedDObjSnapshot[side].session ||
        ep->read.message!=cg.sharedDObjSnapshot[side].message || ep->read.time!=snap->serverTime ||
        ep->read.actorTick!=wire->cod1TurretActorTick || ep->read.slot!=(unsigned)wire->number ||
        ep->read.generation!=(unsigned)wire->cod1TurretActorGeneration || ep->object.version!=wire->cod1TurretActorVersion ||
        ep->read.epoch!=(((uint64_t)(uint32_t)wire->cod1TurretEpochHi<<32)|(uint32_t)wire->cod1TurretEpochLo)) return NULL;
    if (ep->loaded && ep->boundHandle==handle) return ep->loaded>0 ? ep : NULL;
    ep->loaded=-1; ep->sampled=0; ep->boundHandle=handle;
    if (!CGSP_ValidateModel(&ep->read,ep->object.key.topology,def,bones,baseOnly)) {
        ++cgspStats.modelMismatch; return NULL;
    }
    rows=realloc(ep->rows,ep->object.count*sizeof(*rows));
    if (!rows) { ++cgspStats.refused; return NULL; }
    ep->rows=rows;
    if (!trap_C1SP_Read(&ep->read,&object,rows,ep->object.count) || object.count!=ep->object.count ||
        !CGSP_SameTransfer(&object,&ep->object)) { ++cgspStats.refused; return NULL; }
    ep->loaded=1;
    return ep;
}

static cgspClockOwner_t *CGSP_BorrowCurrent(const entityState_t *actor,
        const cod1TurretActorResourceState_t *def,int handle,unsigned bones,int baseOnly) {
    cgspActor_t *slot;
    cgspClockOwner_t *owner;
    if ((unsigned)actor->number>=MAX_GENTITIES || cgspFrameMsec<0 || !(slot=cgspActors[actor->number])) return NULL;
    owner=&slot->clock;
    if (owner->valid!=1 || owner->lastStep!=cgspStep) return NULL;
    if (owner->current.generation!=(unsigned)actor->cod1TurretActorGeneration ||
        owner->current.epoch!=(((uint64_t)(uint32_t)actor->cod1TurretEpochHi<<32)|(uint32_t)actor->cod1TurretEpochLo)) {
        ++cgspStats.waitingModels; return NULL;
    }
    if (owner->checkedTopology!=owner->object.key.topology || owner->checkedHandle!=handle ||
        owner->checkedBaseOnly!=baseOnly || owner->checkedBones!=bones) {
        owner->modelMatches=CGSP_ValidateModel(&owner->current,owner->object.key.topology,def,bones,baseOnly);
        owner->checkedHandle=handle; owner->checkedTopology=owner->object.key.topology;
        owner->checkedBaseOnly=baseOnly; owner->checkedBones=bones;
    }
    if (!owner->modelMatches) { ++cgspStats.waitingModels; return NULL; }
    return owner;
}
