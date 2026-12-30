/* Included after E0353's actual GAME fixture. */
__declspec(dllexport) int GrenadeCacheFactoryProbe(const char *weapon,int bytes) {
    cod1NativeGrenadeForecast_t forecast={0}, cached;
    GscEntityRef first, legacy, second={0};
    gentity_t *entity;
    float observed[40];

    cachePremature=-1;
    G_Cod1LocationImportSupport(1);
    if (!GrenadeFactoryProbe(1,weapon,bytes,observed) || observed[0]!=1 ||
        observed[1]!=1 || cachePremature!=0)
        return 0;
    entity=g_entities+factorySlot;
    if (!G_Cod1EntityCapture(entity,&first) ||
        !G_Cod1NativeGrenadeCachedForecast(&first,&forecast) ||
        !VectorCompare(forecast.origin,factoryRequest.origin) ||
        forecast.returnTime!=level.time || forecast.sampleTime!=level.time)
        return 0;
    level.time+=50;
    G_Cod1LocationImportSupport(0);
    if (!G_Cod1NativeGrenadeCachedForecast(&first,&cached) ||
        memcmp(&forecast,&cached,sizeof(forecast)))
        return 0;
    G_Cod1LocationImportSupport(1);
    entity->s.eType=ET_GENERAL;
    G_FreeEntity(entity);
    if (entity->inuse || G_Cod1NativeGrenadeCachedForecast(&first,&cached))
        return 0;

    G_InitGentity(entity);
    entity->s.eType=ET_MISSILE;
    entity->clipmask=0x0280e091;
    if (!G_Cod1EntityCapture(entity,&legacy) || legacy.generation==first.generation ||
        G_Cod1NativeGrenadeCachedForecast(&legacy,&cached))
        return 0;
    G_FreeEntity(entity);
    if (entity->inuse)
        return 0;

    level.time+=1000;
    factoryRequest.origin[0]+=10;
    cachePremature=-1;
    if (!G_Cod1NativeGrenadeCreate(&factoryRequest,&second,FactoryCurrent,NULL) ||
        second.slot!=first.slot || second.generation==first.generation ||
        G_Cod1NativeGrenadeCachedForecast(&first,&cached) || cachePremature!=0 ||
        !G_Cod1NativeGrenadeCachedForecast(&second,&cached) ||
        !VectorCompare(cached.origin,factoryRequest.origin) ||
        cached.returnTime!=level.time || cached.sampleTime!=level.time)
        return 0;
    return 1;
}
