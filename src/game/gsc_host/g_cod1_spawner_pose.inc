/* Included by g_spawn.c after its registry/domain/prefix owners. The native
 * pose setters copy words. Only a linked body would need relinking.
 * This selected lane admits only an unlinked prototype, so every check and
 * the complete commit are pure. No caller/engine callback is hidden here. */
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
#include "../g_cod1_spawner_pose.h"
static GscEntityHost cod1SpawnerPoseHost, cod1SpawnerPoseBase;
static GscEntityControlHost cod1SpawnerPoseControl, cod1SpawnerPoseControlBase;
static int cod1SpawnerPoseHostReady;
static GscEntityAccessHost cod1SpawnerPoseAccess, cod1SpawnerPoseAccessBase;
enum { SPAWNER_ORIGIN, SPAWNER_CONTROL_ORIGIN, SPAWNER_ANGLES, SPAWNER_ORIGIN_FIELD };

static int SpawnerPosePrivate(const void *p,size_t n) {
    return G_Cod1EntityStorageProtected(p,n) || Cod1ActorPrefixPrivate(p,n) ||
        Cod1SpawnerOverlap(p,n,&g_gametype,sizeof(g_gametype)) ||
        Cod1SpawnerOverlap(p,n,&cod1AiDomainAccounted,sizeof(cod1AiDomainAccounted)) ||
        Cod1SpawnerOverlap(p,n,&cod1AiCoverage,sizeof(cod1AiCoverage)) ||
        Cod1SpawnerOverlap(p,n,&cod1SpawnerStorage,sizeof(cod1SpawnerStorage)) ||
        Cod1SpawnerOverlap(p,n,&cod1SpawnerEpoch,sizeof(cod1SpawnerEpoch)) ||
        Cod1SpawnerOverlap(p,n,&cod1SpawnerIntakeSerial,sizeof(cod1SpawnerIntakeSerial)) ||
        Cod1SpawnerOverlap(p,n,&cod1SpawnerPoseHost,sizeof(cod1SpawnerPoseHost)) ||
        Cod1SpawnerOverlap(p,n,&cod1SpawnerPoseBase,sizeof(cod1SpawnerPoseBase)) ||
        Cod1SpawnerOverlap(p,n,&cod1SpawnerPoseControl,sizeof(cod1SpawnerPoseControl)) ||
        Cod1SpawnerOverlap(p,n,&cod1SpawnerPoseControlBase,sizeof(cod1SpawnerPoseControlBase)) ||
        Cod1SpawnerOverlap(p,n,&cod1SpawnerPoseAccess,sizeof(cod1SpawnerPoseAccess)) ||
        Cod1SpawnerOverlap(p,n,&cod1SpawnerPoseAccessBase,sizeof(cod1SpawnerPoseAccessBase)) ||
        Cod1SpawnerOverlap(p,n,&cod1SpawnerPoseHostReady,sizeof(cod1SpawnerPoseHostReady));
}
/* Route by the exact retained record before considering mutable eligibility.
 * A known record whose body/class was changed must never fall back to the
 * ordinary script_origin writer and bypass this lane's stronger checks. */
static cod1SpawnerRecord_t *SpawnerPoseRecord(const GscEntityRef *ref) {
    cod1SpawnerRecord_t *record;
    if(!ref || ref->slot>=MAX_GENTITIES)return NULL;
    record=&cod1Spawners[ref->slot];
    return ref->epoch && ref->generation &&
        record->snapshot.entity.epoch==ref->epoch &&
        record->snapshot.entity.slot==ref->slot &&
        record->snapshot.entity.generation==ref->generation ? record : NULL;
}
static int SpawnerPoseClass(const cod1SpawnerRecord_t *record,const char *name) {
    const char *original=NULL;int i;
    if(!record || !name || strncmp(name,"actor_",6) ||
       record->snapshot.rawFieldCount<0 || record->snapshot.rawFieldCount>MAX_SPAWN_VARS ||
       record->snapshot.rawBytes<0 || record->snapshot.rawBytes>MAX_SPAWN_VARS_CHARS)return 0;
    for(i=0;i<record->snapshot.rawFieldCount;++i) {
        size_t key=record->keyOffset[i],value=record->valueOffset[i];
        if(key>=(size_t)record->snapshot.rawBytes || value>=(size_t)record->snapshot.rawBytes ||
           !memchr(record->raw+key,0,(size_t)record->snapshot.rawBytes-key) ||
           !memchr(record->raw+value,0,(size_t)record->snapshot.rawBytes-value))return 0;
        if(!Q_stricmp(record->raw+key,"classname"))original=record->raw+value;
    }
    return original && !strcmp(original,name);
}
static int SpawnerPoseWrite(const GscEntityRef *input,
    const float value[3],char *error,size_t size,int field) {
    const int angular=field==SPAWNER_ANGLES;
    trajectory_t *trajectory;
    GscEntityRef ref;uint32_t bits[3];cod1SpawnerRecord_t *record;
    cod1EntityNativeStaticSnapshot_t source;gentity_t *ent;int i;
    /* An invalid active-client bound cannot safely classify diagnostics as
     * external storage. Refuse silently before any possible error write. */
    if(level.maxclients<0 || level.maxclients>MAX_CLIENTS ||
       ((level.maxclients>0)!=(level.clients!=NULL)))return 0;
    if((size&&!error) || SpawnerPosePrivate(error,size) ||
       Cod1SpawnerOverlap(input,sizeof(*input),error,size) ||
       Cod1SpawnerOverlap(value,sizeof(bits),error,size) ||
       SpawnerPosePrivate(input,sizeof(*input)) || SpawnerPosePrivate(value,sizeof(bits)))return 0;
    if(!input || !value)return Cod1SpawnerError(error,size,"spawner pose requires copied identity and vector");
    ref=*input;memcpy(bits,value,sizeof(bits));
    record=SpawnerPoseRecord(&ref);
    if(!record) {
        if(!cod1SpawnerPoseHostReady)return 0;
        if(angular)return cod1SpawnerPoseAccessBase.setangles(cod1SpawnerPoseAccessBase.user,input,value,error,size);
#ifdef GSC_ENTITY_CONTROL_ORIGIN_FIELD
        if(field==SPAWNER_ORIGIN_FIELD)
            return cod1SpawnerPoseControlBase.setorigin_field(cod1SpawnerPoseControlBase.user,input,value,error,size);
#endif
        if(field==SPAWNER_CONTROL_ORIGIN)
            return cod1SpawnerPoseControlBase.setorigin(cod1SpawnerPoseControlBase.user,input,value,error,size);
        return cod1SpawnerPoseBase.setorigin(cod1SpawnerPoseBase.user,input,value,error,size);
    }
    for(i=0;i<3;++i)if((bits[i]&UINT32_C(0x7f800000))==UINT32_C(0x7f800000))
        return Cod1SpawnerError(error,size,angular?"spawner angles require three finite binary32 values":
                                    "spawner origin requires three finite binary32 values");
    if(!record->intakeIdentity || !ref.epoch || ref.epoch==UINT64_MAX ||
       !G_Cod1EntityCollectionReady(ref.epoch,level.num_entities) || level.restarted || level.time<0 ||
       level.maxclients<0 || level.maxclients>MAX_CLIENTS || (level.maxclients&&!level.clients) ||
       !Cod1SpawnerFind(&ref))goto refuse;
    ent=&g_entities[ref.slot];
    if(!(ent->spawnflags&1) || ent->s.solid || ent->neverFree || ent->takedamage || ent->physicsObject ||
       ent->r.svFlags!=(SVF_USE_CURRENT_ORIGIN|SVF_NOCLIENT) ||
       ent->s.modelindex2 || ent->teamchain || ent->teammaster || ent->team ||
       ent->tagParent || ent->tagName || ent->touch || ent->use || ent->think || ent->nextthink)
        goto refuse;
    for(i=0;i<level.num_entities;++i)
        if(g_entities[i].inuse && g_entities[i].tagParent==ent)goto refuse;
    /* This pure capture additionally excludes Actor/Sentient/Ammo/foreign-AI
     * ownership and requires genuine current R175 native-static authority.
     * The actual training prototype has that complete export27 authority. */
    if(!G_Cod1EntityCaptureNativeStaticSource(&ref,&source,NULL,0) ||
       !source.classname.present || !SpawnerPoseClass(record,source.classname.text) ||
       source.modelByte || source.modelByteAuthoritative!=1 ||
       memcmp(ent->s.origin,record->snapshot.origin,sizeof(bits)) ||
       memcmp(ent->r.currentOrigin,record->snapshot.origin,sizeof(bits)) ||
       memcmp(ent->s.pos.trBase,record->snapshot.origin,sizeof(bits)) ||
       memcmp(ent->s.angles,record->snapshot.angles,sizeof(bits)) ||
       memcmp(ent->r.currentAngles,record->snapshot.angles,sizeof(bits)) ||
       memcmp(ent->s.apos.trBase,record->snapshot.angles,sizeof(bits)))goto refuse;
    /* Word copies preserve signed zero/subnormals and caller x87/MXCSR state.
     * s.origin and registry pose are explicit portable coherence caches; raw
     * ordered BSP fields and initial extras are deliberately not rewritten. */
    trajectory=angular?&ent->s.apos:&ent->s.pos;
    trajectory->trType=TR_STATIONARY;trajectory->trTime=0;trajectory->trDuration=0;
    memset(trajectory->trDelta,0,sizeof(trajectory->trDelta));
    memcpy(trajectory->trBase,bits,sizeof(bits));
    memcpy(angular?ent->r.currentAngles:ent->r.currentOrigin,bits,sizeof(bits));
    memcpy(angular?ent->s.angles:ent->s.origin,bits,sizeof(bits));
    memcpy(angular?record->snapshot.angles:record->snapshot.origin,bits,sizeof(bits));
    return 1;
refuse:
    return Cod1SpawnerError(error,size,angular?"spawner angles require a current hidden unreserved typed prototype":
                                "spawner origin requires its current hidden unreserved typed prototype");
}
static int SpawnerPoseSetOrigin(void *user,const GscEntityRef *ref,
    const float vector[3],char *error,size_t size) {
    (void)user;return SpawnerPoseWrite(ref,vector,error,size,SPAWNER_ORIGIN);
}
static int SpawnerPoseControlOrigin(void *user,const GscEntityRef *ref,
    const float vector[3],char *error,size_t size) {
    (void)user;return SpawnerPoseWrite(ref,vector,error,size,SPAWNER_CONTROL_ORIGIN);
}
#ifdef GSC_ENTITY_CONTROL_ORIGIN_FIELD
/* A prototype still owns both forms of the write. Only forward field
 * assignment after ruling out a spawner with this allocation. */
static int SpawnerPoseOriginField(void *user,const GscEntityRef *ref,
    const float vector[3],char *error,size_t size) {
    (void)user;return SpawnerPoseWrite(ref,vector,error,size,SPAWNER_ORIGIN_FIELD);
}
#endif
static int SpawnerPoseSetAngles(void *user,const GscEntityRef *ref,
    const float vector[3],char *error,size_t size) {
    (void)user;return SpawnerPoseWrite(ref,vector,error,size,SPAWNER_ANGLES);
}
static int SpawnerPoseInitialize(void) {
    if(!cod1SpawnerPoseHostReady) {
        const GscEntityHost *base=G_Cod1EntityHost();
        const GscEntityControlHost *controls=G_Cod1EntityControlHost();
        if(!base || !base->setorigin || !controls || !controls->setorigin)return 0;
        cod1SpawnerPoseBase=*base;cod1SpawnerPoseHost=*base;
        cod1SpawnerPoseControlBase=*controls;cod1SpawnerPoseControl=*controls;
        cod1SpawnerPoseControl.setorigin=SpawnerPoseControlOrigin;
#ifdef GSC_ENTITY_CONTROL_ORIGIN_FIELD
        if(controls->setorigin_field)cod1SpawnerPoseControl.setorigin_field=SpawnerPoseOriginField;
#endif
        cod1SpawnerPoseHost.setorigin=SpawnerPoseSetOrigin;cod1SpawnerPoseHostReady=1;
    }
    return 1;
}
const GscEntityHost *G_Cod1SpawnerPoseEntityHost(void) {
    return SpawnerPoseInitialize()?&cod1SpawnerPoseHost:NULL;
}
const GscEntityControlHost *G_Cod1SpawnerPoseControlHost(void) {
    return SpawnerPoseInitialize()?&cod1SpawnerPoseControl:NULL;
}
const GscEntityAccessHost *G_Cod1SpawnerPoseAccessHost(void) {
    const GscEntityAccessHost *base=G_Cod1EntityAccessHost();
    if(!base || !base->setangles || !SpawnerPoseInitialize())return NULL;
    if(!cod1SpawnerPoseAccess.setangles){
        cod1SpawnerPoseAccessBase=*base;
        cod1SpawnerPoseAccess=*base;
        cod1SpawnerPoseAccess.setangles=SpawnerPoseSetAngles;
    }
    return &cod1SpawnerPoseAccess;
}
#endif
