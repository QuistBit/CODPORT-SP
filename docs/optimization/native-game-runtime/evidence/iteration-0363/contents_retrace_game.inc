static void contentsRetryCases(void) {
    const vec3_t end={21,20,30};
    GscEntityRef ref,old;
    cod1LocationTraceResult_t result,untouched;
    int i;

    memset(&untouched,0xa5,sizeof(untouched));
    for (i=0;i<9;++i) {
        ref=CacheReset();
        NativeGrenadeRegister(&ref);
        forecastFixture=0;
        targetRef=(GscEntityRef){ref.epoch,SLOT+1,19};
        g_entities[SLOT+1].r.contents=0x4000;
        assert(G_Cod1DisableGrenadeBounce(&targetRef));
        mode=CONTENTS_RETRY;
        result=untouched;
        if (i==1) mode=CONTENTS_REFUSE;
        if (i==2) mode=CONTENTS_REPLACE;
        if (i==3) mode=CONTENTS_CHANGED;
        if (i==4) mode=CONTENTS_OWNER_CHANGED;
        if (i==5) ++targetRef.generation;
        if (i==6) G_Cod1NativeGrenadeRetire(&ref);
        if (i==7) G_Cod1LocationImportSupport(0);
        if (i==8) g_entities[SLOT+1].r.contents=0;
        old=targetRef;

        assert(!!G_Cod1NativeGrenadeRetrace(&ref,end,SLOT+1,&result)==(i==0 || i==8));
        if (i==0 || i==8) {
            assert(sent.mask==0x0280e091 && sent.owner==OWNER && sent.suppressedEntity==SLOT+1);
            assert(VectorCompare(sent.start,g_entities[SLOT].r.currentOrigin) && VectorCompare(sent.end,end));
        } else {
            assert(!memcmp(&result,&untouched,sizeof(result)));
        }
        assert(traceCalls==(i<=4 || i==8 ? 1u : 0u));
        assert(g_entities[SLOT+1].r.contents==(i==2 || i==3 ? 0x8000 : i==8 ? 0 : 0x4000));
        assert((targetRef.generation!=old.generation)==(i==2));
    }
    puts("PASS native GAME contents retry cases=9; exact lifetime and restore boundaries");
}
