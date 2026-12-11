/* Actual current-VM case and native contents collector. Exact CM replies
 * are controlled so the test observes which candidates reach geometry. */
static unsigned pointWorldCalls,pointShapeCalls,pointInline,pointCapsule;
static unsigned pointSlots[4];
static uint32_t pointWorldContents;

int CM_PointContents(const vec3_t point,clipHandle_t handle) {
    assert(!handle && point[0]==1);
    ++pointWorldCalls;
    return (int)pointWorldContents;
}

int CM_NumInlineModels(void) { return 7; }

clipHandle_t CM_InlineModel(int handle) {
    assert(handle==2);
    ++pointInline;
    return handle;
}

clipHandle_t CM_TempBoxModelContents(const vec3_t mins,const vec3_t maxs,int capsule,int contents) {
    assert(CS_Bounds(mins,maxs) && contents!=0);
    pointCapsule+=capsule!=0;
    return capsule ? 510 : 511;
}

int CM_TransformedPointContents(const vec3_t point,clipHandle_t handle,
    const vec3_t origin,const vec3_t angles) {
    unsigned slot=(unsigned)origin[0];
    assert(point[0]==1 && pointShapeCalls<4 && slot<MAX_CLIENTS+8);
    assert(angles==entities[slot].r.currentAngles);
    assert(handle==2 || handle==510 || handle==511);
    pointSlots[pointShapeCalls++]=slot;
    if (slot==ACTOR)
        return 0x24;
    if (slot==PRIMITIVE)
        return 1;
    return 0;
}

static void pointMediumCases(void) {
    const unsigned int slots[]={ACTOR,PRIMITIVE,OWNER,OWNER+1};
    const int raw[]={32,1,32,32},counts[]={2,1,2,1,0,2,2,0,0,0,0,2};
    const uint32_t masks[]={32,32,32,1,0,32,32,32,32,32,32,32};
    const uint32_t expected[]={32,0,32,1,0,32,32};
    const unsigned firstSlots[]={ACTOR,OWNER+1,ACTOR,PRIMITIVE,0,ACTOR,ACTOR,0,0,0,0,ACTOR};
    cod1LocationPointRequest_t query;
    uint32_t out;
    intptr_t args[]={G_COD1_LOCATION_POINT,(intptr_t)&query,(intptr_t)&out};
    unsigned i,j,k;
    for (i=0;i<12;++i) {
        init(8);
        cod1SpatialActors[ACTOR].contents=32;
        for (j=0;j<sizeof(slots)/sizeof(slots[0]);++j) {
            sharedEntity_t *entity=&entities[slots[j]];
            entity->s.number=(int)slots[j];
            entity->r.contents=raw[j];
            entity->r.currentOrigin[0]=(float)slots[j];
            for (k=0;k<3;++k) {
                entity->r.absmin[k]=j==2 ? 20 : -4;
                entity->r.absmax[k]=j==2 ? 28 : 4;
                entity->r.mins[k]=-2;
                entity->r.maxs[k]=2;
            }
            sv.svEntities[slots[j]].nextEntityInWorldSector=
                j+1<sizeof(slots)/sizeof(slots[0]) ? &sv.svEntities[slots[j+1]] : NULL;
        }
        VectorCopy(entities[ACTOR].r.currentOrigin,cod1SpatialActors[ACTOR].origin);
        VectorCopy(entities[ACTOR].r.mins,cod1SpatialActors[ACTOR].mins);
        VectorCopy(entities[ACTOR].r.maxs,cod1SpatialActors[ACTOR].maxs);
        pointWorldContents=i==2?36u:i==4?33u:0u;
        pointWorldCalls=pointShapeCalls=pointInline=pointCapsule=0;
        memset(pointSlots,0,sizeof(pointSlots));
        query=(cod1LocationPointRequest_t){COD1_LOCATION_POINT_VERSION,sizeof(query),{1,0,0},
            i==1?ACTOR:i==6?ENTITYNUM_NONE:-1,masks[i]};
        out=0x5a5a5a5a;
        gvm=currentVM=&authoredLocationVM;
        authoredLocationVM.dllHandle=(void *)1;
        authoredLocationVM.entryPoint=LocationMockEntry;
        if (i==5) {
            cod1SpatialActors[ACTOR].flags|=COD1_SPATIAL_NATIVE_CAPSULE_FLAG;
            entities[ACTOR].r.currentAngles[1]=cod1SpatialActors[ACTOR].angles[1]=90;
            entities[OWNER+1].r.bmodel=qtrue;
            entities[OWNER+1].s.modelindex=2;
            entities[OWNER+1].r.currentAngles[0]=45;
        }
        args[2]=(intptr_t)&out;
        if (i==7) currentVM=&unrelatedLocationVM;
        if (i==8) query.point[2]=NAN;
        if (i==9) --query.bytes;
        if (i==10) args[2]=(intptr_t)&query;
        if (i==11) { entities[OWNER+1].r.bmodel=qtrue; entities[OWNER+1].s.modelindex=7; }
        if (i<7) {
            assert(LocationGameDispatch(args)==COD1_SPATIAL_OK && out==expected[i]);
            assert(pointWorldCalls==1 && pointShapeCalls==(unsigned)counts[i]);
            assert(!pointShapeCalls || pointSlots[0]==firstSlots[i]);
            assert(pointInline==(i==5?1u:0u) && pointCapsule==(i==5?1u:0u));
        } else {
            assert(LocationGameDispatch(args)==(i==7?COD1_SPATIAL_UNAVAILABLE:COD1_SPATIAL_INVALID));
            assert(out==0x5a5a5a5a && pointWorldCalls==(i==11?1u:0u));
            assert(pointShapeCalls==(i==11?1u:0u));
        }
    }
    puts("PASS native masked medium dispatch cases=12");
}
