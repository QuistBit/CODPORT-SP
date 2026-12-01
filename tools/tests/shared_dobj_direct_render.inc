/* Exercise the opt-in renderer entry using the captured 723I A and B. The
 * fixture supplies a pre-render bank at B; all sampling, placement, fallback
 * and submission in this test go through CGFA4_Entity with membership A. */
static void VisualDirectRender(cgfa4Resource_t *resource,const cod1TurretActorRenderState_t *aPose,
                               const cod1TurretActorRenderState_t *bPose) {
    const entityState_t *b=cg.nextSnap->entities;
    entityState_t *a=cg.snap->entities;
    entityState_t saved=*a;
    centity_t *cent=cg_entities+a->number;
    cgspActor_t *slot=CGSP_Actor((unsigned)a->number);
    cgspClockOwner_t *owner;
    c1spObject_t o={0};
    c1spRow_t rows[C1ASB14_NODES+C1ASP14_MAX]={0};
    cod1TurretActorRenderState_t expected=*bPose;
    unsigned stage,start,attempts,accepts,shared,fallback,refused;
    CHECK(slot && a->number==b->number && a->cod1TurretActorGeneration==b->cod1TurretActorGeneration &&
          a->cod1TurretActorTick<b->cod1TurretActorTick);
    owner=&slot->clock;CHECK(!owner->rows);
    /* The independent current lookup has returned the newer retained handle.
     * VisualRows projects only numeric input clocks from the archive. */
    o.abi=C1SP_ABI;o.key.slot=(unsigned)b->number;o.key.generation=b->cod1TurretActorGeneration;
    o.key.epoch=((uint64_t)(uint32_t)b->cod1TurretEpochHi<<32)|(uint32_t)b->cod1TurretEpochLo;
    o.key.tree=88;o.key.topology=visualModels.topology;o.treeRevision=12;o.clockTransfer=2;
    o.version=b->cod1TurretActorVersion;o.actorTick=b->cod1TurretActorTick;o.config=b->cod1TurretActorConfig;
    o.frame=b->frame;o.flags=b->cod1TurretActorFlags;
    o.effect[0]=b->effect1Time;o.effect[1]=b->effect2Time;o.effect[2]=b->effect3Time;
    memcpy(o.origin,b->pos.trBase,12);memcpy(o.angles,b->apos.trBase,12);
    memcpy(o.overlayPhase,b->cod1TurretActorPhases[1]+10,sizeof(o.overlayPhase));
    o.count=VisualRows(b,rows,&o);
    snprintf(visualModels.models[0].model,sizeof(visualModels.models[0].model),"xmodel/%s",resource->definition.model[0]);
    cg.sharedDObjHost=1;cg_sharedDObj.integer=1;cg_sharedDObjCompare.integer=0;cg_sharedDObjRender.integer=1;
    cgspFrameMsec=16;cgspStep=100;
    owner->object=o;owner->current.session=50;owner->current.slot=o.key.slot;owner->current.epoch=o.key.epoch;
    owner->current.generation=o.key.generation;owner->current.actorTick=o.actorTick;owner->current.current=1;
    owner->valid=1;owner->lastStep=cgspStep;owner->rows=rows;owner->capacity=o.count;
    owner->checkedHandle=0;owner->checkedTopology=0;
    memcpy(expected.origin,a->pos.trBase,12);memcpy(expected.baseAngles,a->apos.trBase,12);
    cent->interpolate=qfalse;
    /* Acceptance, new generation, new epoch, then one renderer refusal with
     * a valid owner. Compare both pointer provenance and complete payload. */
    for(stage=0;stage<4;++stage) {
        cod1TurretActorRenderState_t legacy=*aPose;
        *a=saved;
        if(stage==1)++a->cod1TurretActorGeneration;
        if(stage==2)++a->cod1TurretEpochLo;
        cent->currentState=*a;
        legacy.generation=a->cod1TurretActorGeneration;legacy.epochLo=a->cod1TurretEpochLo;
        shared=cgspStats.submittedShared;fallback=cgspStats.renderFallback;refused=cgspStats.renderRefused;
        start=visualSubmissions;directExpected=&owner->visual;directRejectOnce=(stage==3);
        directCalls=directAccepted=0;
        CHECK(CGFA4_Entity(cent)==1);
        attempts=stage==3?2:1;accepts=1;
        CHECK(directCalls==attempts && directAccepted==accepts && visualSubmissions==start+accepts);
        CHECK(directSource[0]==(stage==0||stage==3) && directAcceptedFlag[0]==(stage!=3));
        if(stage==3)CHECK(!directSource[1] && directAcceptedFlag[1] && !directRejectOnce);
        CHECK(cgspStats.submittedShared==shared+(stage==0) && cgspStats.renderFallback==fallback+(stage!=0) &&
              cgspStats.renderRefused==refused+(stage==3));
        CHECK(!memcmp(&directPayload[0],stage==0||stage==3?&expected:&legacy,sizeof(legacy)));
        if(stage==3)CHECK(!memcmp(&directPayload[1],&legacy,sizeof(legacy)));
        CHECK(!memcmp(&visualSubmitted,stage==0?&expected:&legacy,sizeof(legacy)));
        directExpected=NULL;
    }
    directCaseCount++;directAttemptsTotal+=5;directAcceptedTotal+=4;
    *a=saved;cent->currentState=*a;owner->rows=NULL;owner->capacity=0;
    cg.sharedDObjHost=0;cg_sharedDObj.integer=0;cg_sharedDObjRender.integer=0;
    CGSP_Reset();
}
