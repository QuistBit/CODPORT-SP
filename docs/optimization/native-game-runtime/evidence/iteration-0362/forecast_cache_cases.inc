/* Production cache, driven through the same controlled projectile and trace
 * boundary as the E0363 trajectory comparison. */
static GscEntityRef CacheReset(void) {
    GscEntityRef ref=reset(0,qfalse);

    G_Cod1NativeGrenadeRetire(&ref);
    g_entities[SLOT].s.pos.trTime=level.time;
    VectorSet(g_entities[SLOT].r.currentOrigin,90,60,30);
    forecastCount=0;
    forecastFixture=1;
    return ref;
}

static void CacheForecast(const char *name,int duration,int bounce,int contact,int axis) {
    GscEntityRef ref=CacheReset();
    C1GrenadeForecastOwner *owner;
    cod1NativeGrenadeForecast_t out={0};
    gentity_t before;

    NativeGrenadeRegister(&ref);
    owner=NativeGrenadeForecastOwner(&ref);
    if (axis>=0) {
        owner->forecast.origin[axis]=(float)(axis+1);
        owner->forecast.returnTime=2001;
        owner->forecast.sampleTime=2002;
    }
    g_entities[SLOT].nextthink=level.time+duration;
    g_entities[SLOT].s.eFlags=bounce ? EF_BOUNCE : 0;
    if (contact) {
        forecastCount=1;
        forecastRules[0]=(C1ForecastRule){.fraction=.5f,.normal={1,0,0},
            .flags=contact==3 ? SURF_NOIMPACT : 0,.startsolid=contact==1};
    }
    memcpy(&before,g_entities+SLOT,sizeof(before));
    assert(G_Cod1NativeGrenadeCachedForecast(&ref,&out));
    assert(!memcmp(&before,g_entities+SLOT,sizeof(before)) && !worldCalls);
    assert(!memcmp(&out,&owner->forecast,sizeof(out)));
    printf("%s %d %d %.9g %.9g %.9g %u\n",name,out.returnTime,out.sampleTime,
        out.origin[0],out.origin[1],out.origin[2],traceCalls);
}

static void CacheOriginalCases(void) {
    CacheForecast("cache_axis_0",250,0,0,0);
    CacheForecast("cache_axis_1",250,0,0,1);
    CacheForecast("cache_axis_2",250,0,0,2);
    CacheForecast("duration_100",100,0,0,-1);
    CacheForecast("duration_101",101,0,0,-1);
    CacheForecast("duration_250",250,0,0,-1);
    CacheForecast("bounce_flag_return_tick_without_impact",250,1,0,-1);
    CacheForecast("start_solid_uses_current_origin_and_tick",250,0,1,-1);
    CacheForecast("non_bouncing_impact_writes_both_ticks",250,0,2,-1);
    CacheForecast("no_impact_surface_uses_current_origin_and_tick",250,0,3,-1);
}

static void CacheLifecycle(void) {
    GscEntityRef ref=CacheReset(),stale;
    cod1NativeGrenadeForecast_t out,saved,untouched;
    C1GrenadeForecastOwner *owner;
    gentity_t *rocket=&g_entities[SLOT];

    memset(&untouched,0xa5,sizeof(untouched));
    out=untouched;
    assert(!G_Cod1NativeGrenadeCachedForecast(&ref,&out));
    assert(!memcmp(&out,&untouched,sizeof(out)) && !traceCalls);
    NativeGrenadeRegister(&ref);
    owner=NativeGrenadeForecastOwner(&ref);
    assert(!G_Cod1NativeGrenadeCachedForecast(&ref,&owner->forecast));
    assert(!G_Cod1NativeGrenadeCachedForecast(&ref,(cod1NativeGrenadeForecast_t *)rocket));
    assert(!G_Cod1NativeGrenadeCachedForecast(&ref,(cod1NativeGrenadeForecast_t *)g_clients));
    assert(!G_Cod1NativeGrenadeCachedForecast(&ref,(cod1NativeGrenadeForecast_t *)&level));
    assert(!traceCalls);

    rocket->nextthink=800;
    mode=CACHE_REENTER;
    assert(G_Cod1NativeGrenadeCachedForecast(&ref,&out) && traceCalls==4);
    saved=out;
    mode=REFUSE_TRACE;
    level.time+=50;
    rocket->nextthink+=100;
    rocket->s.pos.trBase[0]+=7;
    G_Cod1LocationImportSupport(0);
    assert(G_Cod1NativeGrenadeCachedForecast(&ref,&out) && traceCalls==4);
    assert(!memcmp(&out,&saved,sizeof(out)));
    G_Cod1LocationImportSupport(1);
    G_Cod1NativeGrenadeRetire(&ref);
    out=untouched;
    assert(!G_Cod1NativeGrenadeCachedForecast(&ref,&out));
    assert(!memcmp(&out,&untouched,sizeof(out)));

    ref=CacheReset();
    NativeGrenadeRegister(&ref);
    VectorClear(rocket->s.pos.trBase);
    VectorClear(rocket->s.pos.trDelta);
    rocket->nextthink=800;
    assert(G_Cod1NativeGrenadeCachedForecast(&ref,&out) && !out.origin[0] && traceCalls==4);
    rocket->s.pos.trBase[0]=42;
    traceCalls=0;
    assert(G_Cod1NativeGrenadeCachedForecast(&ref,&out) && out.origin[0]==42 && traceCalls==4);

    ref=CacheReset();
    rocket->nextthink=800;
    NativeGrenadeRegister(&ref);
    mode=CHANGE_ON_TRACE;
    out=untouched;
    assert(!G_Cod1NativeGrenadeCachedForecast(&ref,&out) && traceCalls==1);
    assert(!memcmp(&out,&untouched,sizeof(out)));
    assert(!NativeGrenadeForecastOwner(&ref)->calculating);
    mode=CLEAR;
    traceCalls=0;
    assert(G_Cod1NativeGrenadeCachedForecast(&ref,&out) && traceCalls==4);
    assert(out.sampleTime==801);

    ref=CacheReset();
    rocket->nextthink=800;
    NativeGrenadeRegister(&ref);
    mode=CACHE_REPLACE;
    out=untouched;
    assert(!G_Cod1NativeGrenadeCachedForecast(&ref,&out) && traceCalls==1);
    stale=ref;
    assert(!memcmp(&out,&untouched,sizeof(out)) && !NativeGrenadeForecastOwner(&stale));
    assert(!G_Cod1NativeGrenadeCachedForecast(&stale,&out));
    G_Cod1NativeGrenadeRetire(&stale);
    assert(NativeGrenadeForecastOwner(&live));
    mode=CLEAR;
    traceCalls=0;
    assert(G_Cod1NativeGrenadeCachedForecast(&live,&out) && out.origin[0]==62 && !traceCalls);

    stale=live;
    ++live.epoch;
    assert(!G_Cod1NativeGrenadeCachedForecast(&live,&out));
    NativeGrenadeRegister(&live);
    G_Cod1NativeGrenadeRetire(&stale);
    assert(G_Cod1NativeGrenadeCachedForecast(&live,&out) && out.origin[0]==62);
    rocket->s.eType=ET_GENERAL;
    assert(!G_Cod1NativeGrenadeCachedForecast(&live,&out));
    puts("PASS native cache owner, storage, reentry, dead slot, epoch and empty sentinel");
}
