static c1spObject_t *mockMounted;
static c1spRow_t *mockMountedRows;

static void VisualMountedModes(cgta2Lease_t *lease,cgta2Resource_t *resource,c1spObject_t *o,
                               c1spRow_t *rows,unsigned frame){
    const entityState_t original=lease->actor;
    static cod1TurretActorRenderState_t priorWire[2],priorPool[2];
    entityState_t *s=cg.snap->entities+1;
    cgspActor_t *a=CGSP_Actor(o->key.slot);
    cgspClockOwner_t *owner=&a->clock;
    c1spObject_t mounted=*o;
    unsigned v,j;
    CHECK(a&&o->count==98);
    cg.sharedDObjHost=1;cg_sharedDObj.integer=1;cgspStep=1;cgspFrameMsec=0;
    cg.sharedDObjSnapshot[0].session=50;cg.sharedDObjSnapshot[0].message=(int)frame+100;
    visualModels.count=resource->definition.partCount;visualModels.bones=resource->bank.bones;visualModels.topology=o->key.topology=9;
    for(j=0;j<visualModels.count;j++){
        snprintf(visualModels.models[j].model,sizeof(visualModels.models[j].model),"xmodel/%s",resource->definition.model[j]);
        strcpy(visualModels.models[j].tag,resource->definition.tag[j]);
    }
    for(v=2;v<=3;v++){
        unsigned s0=cgspStats.legacySubmissions,e0=cgspStats.endpoints,f0=cgspStats.frames;
        *s=original;
        if(v==3){
            s->cod1TurretActorVersion=3;s->cod1TurretActorFlags=COD1_UNMOUNTED_MG_FLAGS;
            s->cod1TurretActorGun=-1;s->cod1TurretActorGunGeneration=0;
            o->mg.kind=C1SP_MG_DETACHED;o->mg.sampleTick=o->actorTick-50;
            o->flags=s->cod1TurretActorFlags;o->version=3;
        }
        mockMounted=o;mockMountedRows=rows;lease->actor=*s;
        owner->object=*o;owner->valid=1;owner->lastStep=1;
        owner->current.session=50;owner->current.message=cg.sharedDObjSnapshot[0].message;
        owner->current.slot=o->key.slot;owner->current.epoch=o->key.epoch;owner->current.generation=o->key.generation;
        owner->current.actorTick=o->actorTick;owner->current.current=1;
        owner->rows=rows;owner->capacity=o->count;
        CHECK(CGTA2_Current(lease));cg_sharedDObjCompare.integer=0;
        CGSP_Receive(cg.snap,0);
        CHECK(CGTA2_Entity(s,qfalse)==1&&cgspStats.legacySubmissions==s0+1&&cgspStats.frames==f0+1&&cgspStats.endpoints==e0);
        cg_sharedDObjCompare.integer=1;CGSP_Receive(cg.snap,0);
        CHECK(CGTA2_Entity(s,qfalse)==1&&cgspStats.legacySubmissions==s0+2&&cgspStats.frames==f0+2&&cgspStats.endpoints==e0+1);
        CHECK(!cgspStats.endpointMismatch&&!cgspStats.blendMismatch&&!cgspStats.clockRefused&&!cgspStats.changedPoses);
        {
            const cod1TurretActorRenderState_t *pool=CGSP_MountedEndpoint(lease,resource,&visualSubmitted);
            unsigned which=v-2,blend0=cgspStats.blends;
            CHECK(pool);
            if(frame){
                cod1TurretActorRenderState_t submitted=priorWire[which];
                cg.frameInterpolation=.375f;
                CG_BlendActorPose(&submitted,&visualSubmitted,cg.frameInterpolation);
                CGSP_MountedRender(lease,resource,&priorPool[which],pool,1,&submitted);
                CHECK(cgspStats.blends==blend0+1&&!cgspStats.blendMismatch);
            }
            priorPool[which]=*pool;priorWire[which]=visualSubmitted;
        }
        owner->rows=NULL;owner->capacity=0;
    }
    *o=mounted;*s=original;lease->actor=original;mockMounted=NULL;mockMountedRows=NULL;
    cg.sharedDObjHost=0;cg_sharedDObj.integer=0;
}

