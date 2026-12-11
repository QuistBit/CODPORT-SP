static void suppressEngineCases(void) {
    cod1LocationTraceRequest_t query={.version=COD1_LOCATION_TRACE_VERSION,
        .bytes=sizeof(query),.start={2.99f,.2f,.2f},.end={10,.2f,.2f},
        .owner=-1,.mask=0x0280e091,.priorities={1,3,3},.suppressedEntity=ACTOR};
    cod1LocationTraceResult_t result,untouched;
    intptr_t args[]={G_COD1_LOCATION_TRACE,(intptr_t)&query,(intptr_t)&result};
    unsigned i;

    memset(&untouched,0xa5,sizeof(untouched));
    for (i=0;i<7;++i) {
        init(0x10);
        gvm=currentVM=&authoredLocationVM;
        authoredLocationVM.dllHandle=(void *)1;
        authoredLocationVM.entryPoint=LocationMockEntry;
        entities[PRIMITIVE].s.number=PRIMITIVE;
        entities[PRIMITIVE].r.contents=1;
        entities[PRIMITIVE].r.ownerNum=ACTOR;
        VectorSet(entities[PRIMITIVE].r.absmin,-16,-16,-16);
        VectorSet(entities[PRIMITIVE].r.absmax,16,16,16);
        sv.svEntities[ACTOR].nextEntityInWorldSector=&sv.svEntities[PRIMITIVE];
        sv.svEntities[PRIMITIVE].nextEntityInWorldSector=NULL;
        primitiveHit.fraction=.75f;
        primitiveHit.contents=1;
        query.version=COD1_LOCATION_TRACE_VERSION;
        query.bytes=sizeof(query);
        query.suppressedEntity=ACTOR;
        result=untouched;

        if (i==1) query.suppressedEntity=ENTITYNUM_NONE;
        if (i==2) entities[ACTOR].r.contents=0x4000;
        if (i==3) query.suppressedEntity=sv.num_entities;
        if (i==4) {
            uint32_t version_one[15]={1,sizeof(version_one)};
            args[1]=(intptr_t)&version_one;
            assert(LocationGameDispatch(args)==COD1_SPATIAL_INVALID);
            args[1]=(intptr_t)&query;
        } else if (i==5) {
            /* The skipped procedural target doesn't need a pose provider. */
            frame.generation=0;
            assert(LocationGameDispatch(args)==COD1_SPATIAL_OK && !callbacks && primitiveCalls==1);
            assert(result.trace.entityNum==PRIMITIVE && !result.part.kind);
        } else if (i==6) {
            cod1SpatialActors[ACTOR].active=0;
            assert(LocationGameDispatch(args)==COD1_SPATIAL_OK && !callbacks && primitiveCalls==1);
            assert(result.trace.entityNum==PRIMITIVE && !result.part.kind);
        } else if (i<2) {
            int status=LocationGameDispatch(args);
            if (status!=COD1_SPATIAL_OK || primitiveCalls!=1)
                fprintf(stderr,"contents case %u status=%d primitive=%u callback=%u hit=%d\n",i,status,primitiveCalls,callbacks,result.trace.entityNum);
            assert(status==COD1_SPATIAL_OK && primitiveCalls==1);
            assert(result.trace.entityNum==(i ? ACTOR : PRIMITIVE));
            assert(callbacks==i && (unsigned)!!result.part.kind==i);
        } else {
            assert(LocationGameDispatch(args)==COD1_SPATIAL_INVALID);
        }
        if (i>=2 && i<=4)
            assert(!memcmp(&result,&untouched,sizeof(result)) && !callbacks && !primitiveCalls);
        assert(entities[ACTOR].r.contents==(i==2 ? 0x4000 : 0));
        assert(cod1SpatialActors[ACTOR].contents==0x4001);
    }
    puts("PASS native ENGINE exact suppressed slot cases=7; owned neighbor preserved");
}
