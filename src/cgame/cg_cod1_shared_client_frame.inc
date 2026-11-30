/* ENGINE 430F10 selects the latest published client DObj. Historical
 * snapshot A determines membership and may still render an earlier pose. */
static int CGSP_Reserve(c1spRow_t **rows, unsigned *capacity, unsigned count) {
    c1spRow_t *grown;
    if (count <= *capacity) return 1;
    grown = realloc(*rows,count*sizeof(*grown));
    if (!grown) return 0;
    *rows = grown;
    *capacity = count;
    return 1;
}

static int CGSP_ApplyPublication(cgspClockOwner_t *owner, const c1spRead_t *q, const c1spObject_t *o) {
    c1spObject_t checked;
    int sameTree = owner->valid == 1 && owner->current.session == q->session &&
                   C1SP_ClientSameTree(&owner->object,o);
    int transfer = !sameTree || owner->object.clockTransfer != o->clockTransfer;
    c1spRow_t *previous;
    unsigned previousCapacity;
    if (!o->count || o->count > C1ASP14_CATALOG ||
        (sameTree && o->clockTransfer < owner->object.clockTransfer)) return 0;
    if (sameTree && CGSP_SameTransfer(&owner->object,o)) {
        owner->current = *q;
        owner->object = *o;
        return 1;
    }
    if (!CGSP_Reserve(&cgspSeed,&cgspSeedCapacity,o->count) ||
        !CGSP_Reserve(&cgspNext,&cgspNextCapacity,o->count) ||
        !trap_C1SP_Read(q,&checked,cgspSeed,o->count) ||
        checked.count != o->count || !CGSP_SameTransfer(&checked,o) ||
        !C1SP_ClientRebaseRows(cgspNext,cgspSeed,o->count,
            sameTree ? owner->rows : NULL,sameTree ? owner->object.count : 0,
            transfer,cgspMatches,C1ASP14_CATALOG)) return 0;
    if (!sameTree) owner->checkedTopology = 0;
    previous = owner->rows;
    previousCapacity = owner->capacity;
    owner->rows = cgspNext;
    owner->capacity = cgspNextCapacity;
    cgspNext = previous;
    cgspNextCapacity = previousCapacity;
    owner->object = *o;
    owner->current = *q;
    owner->valid = 1;
    ++cgspStats.clientInputs;
    return 1;
}

void CGSP_UpdateSnapshotClocks(const snapshot_t *snap) {
    int i;
    if (!CGSP_Enabled() || !snap || cgspFrameMsec < 0 || cgspStep == cgspProcessedStep) return;
    cgspProcessedStep = cgspStep;
    for (i=0; i<snap->numEntities; ++i) {
        unsigned slot = (unsigned)snap->entities[i].number;
        c1spRead_t q;
        c1spObject_t o;
        cgspActor_t *actor;
        cgspClockOwner_t *owner;
        c1spClientEvent_t events[256];
        c1spEventQueue_t queue = {events,256,0};
        if (slot >= MAX_GENTITIES || !trap_C1SP_Current(slot,&q,&o)) continue;
        actor = CGSP_Actor(slot);
        if (!actor) { ++cgspStats.clockRefused; continue; }
        owner = &actor->clock;
        if (owner->lastStep == cgspStep) continue;
        if (owner->valid == 1 && owner->lastStep && cgspStep > owner->lastStep+1 &&
            owner->current.session == q.session && C1SP_ClientSameTree(&owner->object,&o))
            ++cgspStats.skippedDraws;
        if (!CGSP_ApplyPublication(owner,&q,&o) ||
            !C1SP_AdvanceClient(owner->rows,o.count,cgspFrameMsec*.001f,CGSP_NoteLookup,NULL,&queue)) {
            ++cgspStats.clockRefused;
            owner->valid = -1;
            continue;
        }
        owner->lastStep = cgspStep;
        ++cgspStats.steps;
        cgspStats.zeroSteps += cgspFrameMsec==0;
        cgspStats.clientEvents += queue.count;
    }
}

static int CGSP_SameModel(const cgspEndpoint_t *ep,const cgspClockOwner_t *owner) {
    const c1spKey_t *a, *b;
    if (!ep || !ep->read.session || ep->read.session != owner->current.session) return 0;
    a=&ep->object.key; b=&owner->object.key;
    return a->epoch==b->epoch && a->slot==b->slot && a->generation==b->generation && a->topology==b->topology;
}

static void CGSP_CompareCurrentPose(const cgfa4Lease_t *lease, cgfa4Resource_t *resource,
                                    const cgspEndpoint_t *a, const cgspEndpoint_t *b) {
    cgspClockOwner_t *owner = &cgspActors[lease->actor.number]->clock;
    const cgspEndpoint_t *endpoint;
    const cod1TurretActorRenderState_t *reference;
    cod1TurretActorRenderState_t serverPose,clientPose;
    int profile;
    if (owner->valid != 1 || owner->lastStep != cgspStep || cgspFrameMsec<0) return;
    endpoint = CGSP_SameModel(b,owner) && b->read.message==owner->current.message ? b : a;
    profile = owner->object.version==COD1_SOURCE_POSE_WIRE_VERSION ? COD1_SCRIPTED_ACTOR_WIRE_VERSION : owner->object.version;
    if (profile!=resource->version || !CGSP_SameModel(endpoint,owner)) {
        ++cgspStats.waitingModels;
        return;
    }
    if (owner->current.message!=a->read.message) ++cgspStats.newerThanA;
    if (!CGSP_Sample(lease,resource,&owner->object,owner->rows,1,&clientPose)) {
        ++cgspStats.clockRefused;
        return;
    }
    if (endpoint->read.message == owner->current.message) {
        reference = &endpoint->serverPose;
    } else {
        if (!CGSP_Sample(lease,resource,&owner->object,owner->rows,0,&serverPose)) {
            ++cgspStats.clockRefused;
            return;
        }
        reference = &serverPose;
    }
    ++cgspStats.frames;
    if (!CGSP_Compare(&clientPose,reference,&cgspStats.clientMaxPos,&cgspStats.clientMaxQuat))
        ++cgspStats.changedPoses;
}

/* Quiet shadow. The renderer still consumes the legacy pose. Resolve the
 * immutable model binding once per handle and generation, then sample only
 * the current client bank. Numerical endpoint and interpolation checks run
 * in the separate comparison mode. */
static void CGSP_SampleCurrentPose(const cgfa4Lease_t *lease,cgfa4Resource_t *r) {
    const entityState_t *actor=&lease->actor;
    cgspActor_t *slot=cgspActors[actor->number];
    cgspClockOwner_t *owner;
    cod1TurretActorRenderState_t pose;
    int profile;
    if (!slot || cgspFrameMsec<0) return;
    owner=&slot->clock;
    if (owner->valid!=1 || owner->lastStep!=cgspStep) return;
    profile=owner->object.version==COD1_SOURCE_POSE_WIRE_VERSION ? COD1_SCRIPTED_ACTOR_WIRE_VERSION : owner->object.version;
    if (owner->current.generation!=(unsigned)actor->cod1TurretActorGeneration ||
        owner->current.epoch!=(((uint64_t)(uint32_t)actor->cod1TurretEpochHi<<32)|(uint32_t)actor->cod1TurretEpochLo) ||
        profile!=r->version) {
        ++cgspStats.waitingModels;
        return;
    }
    if (owner->checkedTopology!=owner->object.key.topology || owner->checkedHandle!=r->handle) {
        c1spModels_t models;
        if (!trap_C1SP_Model(&owner->current,&models)) { ++cgspStats.clockRefused; return; }
        owner->modelMatches=CGSP_MatchesComposition(&models,&r->definition,r->resource->assembly->topology.boneCount,0);
        owner->checkedTopology=models.topology;
        owner->checkedHandle=r->handle;
    }
    if (!owner->modelMatches) { ++cgspStats.waitingModels; return; }
    if (!CGSP_Sample(lease,r,&owner->object,owner->rows,1,&pose)) { ++cgspStats.clockRefused; return; }
    ++cgspStats.frames;
    ++cgspStats.legacySubmissions;
}
