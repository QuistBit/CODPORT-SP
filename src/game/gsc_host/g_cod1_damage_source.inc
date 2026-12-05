/* Actual GAME worldspawn initializes the reserved native object without
 * G_Cod1EntityBorn/inuse/allocation generation. Do not invent those fields. */
static int DamageSourceWorldCurrent(uint64_t epoch){
    const gentity_t*world=&g_entities[ENTITYNUM_WORLD];
    return epoch&&epoch!=UINT64_MAX&&cod1EntityActive&&cod1EntityReady&&
        epoch==cod1EntityEpoch&&!level.spawning&&!level.restarted&&
        world->s.number==ENTITYNUM_WORLD&&world->classname&&
        !strcmp(world->classname,"worldspawn");
}
int G_Cod1DamageSourceCapture(const struct gentity_s*input,cod1DamageSource_t*out){
    cod1DamageSource_t copy;
    if(!out)return 0;memset(&copy,0,sizeof(copy));
    if(input==&g_entities[ENTITYNUM_WORLD]){
        if(!DamageSourceWorldCurrent(cod1EntityEpoch))return 0;
        copy.kind=COD1_DAMAGE_SOURCE_WORLD;copy.worldEpoch=cod1EntityEpoch;
    }else if(input){
        if(!G_Cod1EntityCapture(input,&copy.entity)||copy.entity.slot>=ENTITYNUM_WORLD)return 0;
        copy.kind=COD1_DAMAGE_SOURCE_ENTITY;
    }
    *out=copy;return 1;
}
int G_Cod1DamageSourceCurrent(const cod1DamageSource_t*input){
    cod1DamageSource_t copy;GscEntityRef zero={0};
    if(!input)return 0;copy=*input;
    switch(copy.kind){
    case COD1_DAMAGE_SOURCE_NONE:return !copy.worldEpoch&&!memcmp(&copy.entity,&zero,sizeof(zero));
    case COD1_DAMAGE_SOURCE_ENTITY:return !copy.worldEpoch&&copy.entity.slot<ENTITYNUM_WORLD&&G_Cod1EntitySameAllocation(&copy.entity);
    case COD1_DAMAGE_SOURCE_WORLD:return !memcmp(&copy.entity,&zero,sizeof(zero))&&DamageSourceWorldCurrent(copy.worldEpoch);
    default:return 0;
    }
}
