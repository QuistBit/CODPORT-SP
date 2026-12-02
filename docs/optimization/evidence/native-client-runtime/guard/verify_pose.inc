static void CheckPublic(const c1aa14Seal_t *seal,c1aa14Resource_t *raw,const cv14Transform *bones,unsigned n,const c1aa14Frame_t *reference){
    model_t model={0};
    cod1TurretActorModel_t *actor=calloc(1,sizeof(*actor));
    cod1TurretActorRenderState_t api={0};
    trRefEntity_t out={0}; unsigned i,s,j,duplicate=n,checked,rawChecks,partialChecks;
    static backEndData_t frame;
    FILE *sink;
    REQUIRE(actor);
    tr.registered=1; tr.numModels=2; tr.models[1]=&model; model.type=MOD_COD1_TURRET_ACTOR;model.cod1TurretActor=actor;
    backEndData[0]=&frame; tr.smpFrame=0; frame.cod1TurretArena.used=0;
    frame.cod1TurretArena.capacity=8*1024*1024; frame.cod1TurretArena.data=malloc(frame.cod1TurretArena.capacity);
    cod1ActorSkinScratch.capacity=8*1024*1024;cod1ActorSkinScratch.data=malloc(cod1ActorSkinScratch.capacity);
    REQUIRE(frame.cod1TurretArena.data&&cod1ActorSkinScratch.data);
    actor->resource=(c1aa14Resource_t*)seal->resource;actor->sealed=*seal;
    for(i=0;i<C1AA14_PARTS;i++)for(s=0;s<XM14_SURFS;s++)actor->shader[i][s]=(shader_t*)&model;
    api.size=sizeof(api);api.version=COD1_TURRET_ACTOR_RENDER_GENERIC_VERSION;api.hModel=1;
    api.ownerNum=221;api.epochLo=1;api.generation=1;api.sampleTick=42;api.boneCount=n;
    for(i=0;i<n;i++){
        memcpy(api.q[i],bones[i].q,16);memcpy(api.p[i],bones[i].p,12);
        if(seal->resource->topology.bones[i].duplicateBone>=0)duplicate=i;
    }
    REQUIRE(duplicate<n);
#if GUARD_COUNT
    cod1ActorSkinScratch.used=111; getterCount=0;predicates=0;
    api.p[2][0]=NAN;REQUIRE(!R_CaptureCod1TurretActor(&api,&out));
    REQUIRE(cod1ActorSkinScratch.used==111 && !getterCount && predicates==3);
    api.p[2][0]=bones[2].p[0];api.q[2][1]=2;
    REQUIRE(!R_CaptureCod1TurretActor(&api,&out));REQUIRE(cod1ActorSkinScratch.used==111 && !getterCount);
    api.q[2][1]=bones[2].q[1];api.p[2][0]=1000001;
    REQUIRE(!R_CaptureCod1TurretActor(&api,&out));REQUIRE(cod1ActorSkinScratch.used==111 && !getterCount);
    api.p[2][0]=bones[2].p[0];api.p[duplicate][0]+=1;
    REQUIRE(!R_CaptureCod1TurretActor(&api,&out));REQUIRE(!cod1ActorSkinScratch.used && !frame.cod1TurretArena.used);
    api.p[duplicate][0]=bones[duplicate].p[0];
    api.boneCount--;REQUIRE(!R_CaptureCod1TurretActor(&api,&out));REQUIRE(!frame.cod1TurretArena.used);api.boneCount++;
    actor->resource=raw;REQUIRE(!R_CaptureCod1TurretActor(&api,&out));REQUIRE(!frame.cod1TurretArena.used);
    actor->resource=(c1aa14Resource_t*)seal->resource;
    predicates=0;REQUIRE(R_CaptureCod1TurretActor(&api,&out));checked=predicates;
#else
    {
        LARGE_INTEGER start,end,frequency;
        unsigned successes=0;
        REQUIRE(QueryPerformanceFrequency(&frequency));
        for(j=0;j<12;j++){
            frame.cod1TurretArena.used=0;
            REQUIRE(R_CaptureCod1TurretActor(&api,&out));
        }
        REQUIRE(QueryPerformanceCounter(&start));
        for(j=0;j<GUARD_REPETITIONS;j++){
            frame.cod1TurretArena.used=0;
            successes+=R_CaptureCod1TurretActor(&api,&out);
        }
        REQUIRE(QueryPerformanceCounter(&end));
        REQUIRE(successes==GUARD_REPETITIONS);
        printf("timing %lld %lld %u\n",(long long)(end.QuadPart-start.QuadPart),
               (long long)frequency.QuadPart,successes);
    }
#endif
    {
        cod1TurretActorSubmission_t *shot=out.cod1TurretActorSubmission;
        REQUIRE(shot && shot->surfaces==reference->surfaceCount && !memcmp(reference->bounds,shot->bounds,24));
        REQUIRE(!memcmp(&shot->state,&api,sizeof(api)));
        sink=fopen("capture.bin","ab");REQUIRE(sink);
        REQUIRE(fwrite(&shot->state,sizeof(shot->state),1,sink)==1 && fwrite(shot->bounds,24,1,sink)==1);
        for(s=0;s<shot->surfaces;s++){
            const srfTriangles_t *tri=&shot->geometry[s];const c1aa14Surface_t *surface=&reference->surface[s];
            REQUIRE(tri->numVerts==surface->vertices && tri->numIndexes==surface->indexes);
            for(j=0;j<(unsigned)tri->numVerts;j++){
                REQUIRE(!memcmp(tri->verts[j].xyz,surface->vertex[j].xyz,12));
                REQUIRE(!memcmp(tri->verts[j].normal,surface->vertex[j].normal,12));
                REQUIRE(!memcmp(tri->verts[j].st,surface->vertex[j].uv,8));
            }
            for(j=0;j<(unsigned)tri->numIndexes;j++)REQUIRE(tri->indexes[j]==surface->index[j]);
            REQUIRE(fwrite(tri->verts,sizeof(*tri->verts),tri->numVerts,sink)==(size_t)tri->numVerts);
            REQUIRE(fwrite(tri->indexes,sizeof(*tri->indexes),tri->numIndexes,sink)==(size_t)tri->numIndexes);
        }
        REQUIRE(fclose(sink)==0);
    }
#if GUARD_COUNT
    frame.cod1TurretArena.used=0;memset(&actor->sealed,0,sizeof(actor->sealed));actor->resource=raw;
    predicates=0;REQUIRE(R_CaptureCod1TurretActor(&api,&out));rawChecks=predicates;REQUIRE(rawChecks==2*n);
    frame.cod1TurretArena.used=0;actor->sealed=*seal;actor->resource=(c1aa14Resource_t*)seal->resource;
    api.version=COD1_TURRET_ACTOR_RENDER_VERSION;api.boneCount=raw->part[0].source.skeleton.boneCount;
    predicates=0;REQUIRE(R_CaptureCod1TurretActor(&api,&out));partialChecks=predicates;
    REQUIRE(partialChecks>=2*(unsigned)api.boneCount);
    printf("guard %u %u %u %u\n",n,checked,rawChecks,partialChecks);
#endif
    free(cod1ActorSkinScratch.data);free(frame.cod1TurretArena.data);free(actor);
}
