/* 56CC0 and 56EA0 share the Actor's E8, cleared by its allocator. The
 * dispatcher has already checked the live receiver and exact VM request.
 * No getter, world operation or callback runs between the compare and store. */
static int ActorEyeMatrixOrigin(const float matrix[16],float origin[3]);
typedef struct {
    uint32_t revision;
    uint8_t asset;
    cod1ActorScriptStrings_t strings;
    float forward[3];
    GscEntityRef enemy;
    cod1ActorLease_t target;
    C1ActorEyeCache focus;
    C1ActorEyeCache eye;
    C1AMuzzle flash;
} C1ActorAction;

static int ActorActionAsset(C1ALCall *c,C1ActorAction *s){
    const cod1ActorRegisteredWeaponTable_t *table=&cod1ActorWeaponFields.table;
    unsigned i;
    const cwDef_t *def;
    if(!s->strings.weaponPresent||!memchr(s->strings.weapon,0,sizeof(s->strings.weapon))||
       !s->strings.weapon[0]||!s->revision||cod1ActorWeaponFields.receipt!=s->revision||
       cod1ActorWeaponFieldsEpoch!=c->entity.epoch||!cod1ActorWeaponFields.current||
       cod1ActorWeaponFieldsBusy||cod1ActorWeaponFields.current(s->revision)!=1||
       !ActorLookFence(c)||cod1ActorWeaponFieldsEpoch!=c->entity.epoch||
       cod1ActorWeaponFields.receipt!=s->revision||CW_RegistryRevision()!=s->revision||
       table->rowCount>COD1_ACTOR_REGISTERED_WEAPONS_MAX)return 0;
    for(i=0;i<table->rowCount;i++){
        const cod1ActorRegisteredWeaponRow_t *r=table->rows+i;
        if(!r->definitionPresent)return 0;
        if(!r->namePresent)continue;
        if(!memchr(r->name,0,sizeof(r->name)))return 0;
        if(!ActorWeaponTextEqual(s->strings.weapon,r->name))continue;
        if(!i||i>255)return 0;
        def=CW_Get(CW_Find(r->name));
        if(!def||def->hash!=r->resourceReceipt)return 0;
        s->asset=(uint8_t)i;
        return 1;
    }
    return 0;
}

static int ActorActionCurrent(C1ALCall *c,const C1ActorAction *s,unsigned cell){
    const cod1ActorRecord_t *a=cod1Actors+c->lease.actorIndex;
    const cod1SentientRecord_t *sent=cod1Sentients+c->lease.sentientIndex;
    if(!ActorLookFence(c)||a->nativeData.actor.lastActionTime!=c->now||
       a->nativeData.entity.cell0003!=cell||!sent->enemyKnown||
       memcmp(&s->enemy,&sent->enemy,sizeof(s->enemy))||
       memcmp(&a->scriptStrings,&s->strings,sizeof(s->strings))||
       memcmp(a->nativeData.orientation.lookforward,s->forward,12)||
       cod1ActorWeaponFieldsEpoch!=c->entity.epoch||!cod1ActorWeaponFields.current||
       cod1ActorWeaponFields.receipt!=s->revision||CW_RegistryRevision()!=s->revision)return 0;
    if(s->enemy.epoch){
        cod1ActorLease_t lease;
        if(!ActorGoalLease(&s->enemy,&lease)||memcmp(&lease,&s->target,sizeof(lease))||
           memcmp(&s->focus,cod1ActorEyes+lease.actorIndex,sizeof(s->focus)))return 0;
    }
    return 1;
}

/* The trace origin is the eye even on a tag_flash hit. Consume the same
 * allocation-bound caches as canShoot and GetEye. A failed matrix read
 * does not prove that the original model lacks a tag. */
static int ActorActionPose(C1ALCall *c,C1ActorAction *s,C1ActorPoseRead *read,unsigned cell){
    int i=c->lease.actorIndex;
    int flash,eye;
    float matrix[16],check[3];
    s->flash=cod1ActorMuzzles[i];s->eye=cod1ActorEyes[i];
    flash=s->flash.valid&&s->flash.tick==c->now&&s->flash.epoch==c->entity.epoch&&
          s->flash.lease==c->lease.serial;
    eye=s->eye.valid&&s->eye.tick==c->now&&!memcmp(&s->eye.lease,&c->lease,sizeof(c->lease));
    if((!flash||!eye)&&(!ActorLookPrepareQuery(c,read)||!ActorActionCurrent(c,s,cell)))return 0;
    if(!flash){
        if(!ActorLookTagMatrix(c,"tag_flash",matrix)||!ActorActionCurrent(c,s,cell)||
           !ActorEyeMatrixOrigin(matrix,check))return 0;
        memset(&s->flash,0,sizeof(s->flash));s->flash.valid=1;s->flash.epoch=c->entity.epoch;
        s->flash.lease=c->lease.serial;s->flash.tick=c->now;
        memcpy(s->flash.origin,check,12);memcpy(s->flash.forward,matrix,12);
    }
    if(!eye){
        if(!ActorLookTagMatrix(c,"BIP01 HEAD",matrix)||!ActorActionCurrent(c,s,cell)||
           !ActorEyeMatrixOrigin(matrix,check))return 0;
        memset(&s->eye,0,sizeof(s->eye));s->eye.valid=1;s->eye.tick=c->now;s->eye.lease=c->lease;
        memcpy(s->eye.origin,check,12);
    }
    return 1;
}

/* 0E030 rounds the squared length, square root and inverse separately. */
static int ActorActionRay(const C1ActorAction *s,cod1LocationTraceRequest_t *request){
    static const unsigned char priorities[COD1_LOCATION_PRIORITIES]={
        1,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,0,0
    };
    float v[3];
    int i;
    memcpy(request->priorities,priorities,sizeof(priorities));
    for(i=0;i<3;i++){
        request->start[i]=s->eye.origin[i];
        if(!isfinite(request->start[i])||!isfinite(s->forward[i]))return 0;
        v[i]=s->enemy.epoch?s->focus.origin[i]-request->start[i]:s->forward[i];
        if(!isfinite(v[i]))return 0;
    }
    if(s->enemy.epoch){
        volatile float n=(float)(((double)v[0]*v[0]+(double)v[1]*v[1])+(double)v[2]*v[2]);
        volatile float len=(float)sqrt((double)n);
        if(!isfinite(len))return 0;
        if(len!=0){
            volatile float inv=1.0f/len;
            for(i=0;i<3;i++)v[i]*=inv;
        }
    }
    for(i=0;i<3;i++){
        request->end[i]=(float)((double)request->start[i]+64.*v[i]);
        if(!isfinite(request->end[i]))return 0;
    }
    return 1;
}
/* 44170 walks the box of the actual returned segment, including misses.
 * trigger_damage brushes here carry CONTENTS_TRIGGER, unlike GAME's 400000.
 * No segment with a pending trigger or impact may report a completed action. */
static int ActorActionArea(C1ALCall *c,const C1ActorAction *s,
                           const float start[3],const float end[3]){
    cod1SpatialAreaQuery_t q={0},sent;
    int slots[MAX_GENTITIES],count=-1,i;
    q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
    q.contentsMask=UINT32_C(0x00400000)|CONTENTS_TRIGGER;
    for(i=0;i<3;i++){
        q.mins[i]=start[i]<end[i]?start[i]:end[i];
        q.maxs[i]=start[i]>end[i]?start[i]:end[i];
    }
    sent=q;
    if(trap_Cod1SpatialArea(&sent,slots,MAX_GENTITIES,&count)!=COD1_SPATIAL_OK||
       memcmp(&sent,&q,sizeof(q))||count<0||count>MAX_GENTITIES||
       !ActorActionCurrent(c,s,s->asset))return 0;
    for(i=0;i<count;i++){
        const gentity_t *e;
        int n=slots[i];
        if(n<0||n>=ENTITYNUM_WORLD||n>=level.num_entities)return 0;
        e=g_entities+n;
        if(!e->inuse||!e->r.linked||e->s.number!=n||!e->classname||
           !Q_stricmp(e->classname,"trigger_damage"))return 0;
    }
    return 1;
}

static int ActorActionWorld(C1ALCall *c,const C1ActorAction *s){
    cod1LocationTraceRequest_t q={0},sent;
    cod1LocationTraceResult_t result={0};
    cod1LocationPart_t none={0};
    trace_t *tr=&result.trace;
    int i;
    q.version=COD1_LOCATION_TRACE_VERSION;q.bytes=sizeof(q);
    q.owner=c->entity.slot;q.suppressedEntity=ENTITYNUM_NONE;q.mask=UINT32_C(0x0280e031);
    if(!ActorActionRay(s,&q))return 0;
    sent=q;
    if(trap_Cod1LocationTrace(&sent,&result)!=COD1_SPATIAL_OK||
       memcmp(&q,&sent,sizeof(q))||!ActorActionCurrent(c,s,s->asset)||
       result.version!=COD1_LOCATION_TRACE_VERSION||result.bytes!=sizeof(result)||
       !isfinite(tr->fraction)||tr->fraction<0||tr->fraction>1||
       !isfinite(tr->plane.dist)||tr->startsolid||tr->allsolid||
       memcmp(&none,&result.part,sizeof(none)))return 0;
    for(i=0;i<3;i++)if(!isfinite(tr->endpos[i])||!isfinite(tr->plane.normal[i]))return 0;
    if(tr->fraction==1){
        if(tr->entityNum!=ENTITYNUM_NONE||memcmp(tr->endpos,q.end,12))return 0;
    }else if(tr->entityNum!=ENTITYNUM_WORLD||!(tr->surfaceFlags&0x10))return 0;
    return ActorActionArea(c,s,q.start,tr->endpos);
}

static int ActorMelee(C1ALCall *c,C1ActorPoseRead *read,GscActorLookReply *out){
    cod1ActorRecord_t *a=cod1Actors+c->lease.actorIndex;
    const cod1SentientRecord_t *sent=cod1Sentients+c->lease.sentientIndex;
    C1ActorAction s={0};
    uint8_t prior=a->nativeData.entity.cell0003;
    if(!sent->enemyKnown)return 0;
    s.strings=a->scriptStrings;s.enemy=sent->enemy;s.revision=CW_RegistryRevision();
    memcpy(s.forward,a->nativeData.orientation.lookforward,12);
    if(s.enemy.epoch){
        /* An Actor target can supply a previously computed 732F0 eye sample.
         * Client lean and cold target acquisition have independent owners. */
        if(!ActorGoalLease(&s.enemy,&s.target))return 0;
        s.focus=cod1ActorEyes[s.target.actorIndex];
        if(!s.focus.valid||s.focus.tick!=c->now||
           memcmp(&s.focus.lease,&s.target,sizeof(s.target)))return 0;
    }else if(s.enemy.slot||s.enemy.generation)return 0;
    if(!ActorActionAsset(c,&s)||!ActorActionCurrent(c,&s,prior)||
       !ActorActionPose(c,&s,read,prior)||!ActorActionCurrent(c,&s,prior))return 0;
    a->nativeData.entity.cell0003=s.asset;
    if(!ActorActionWorld(c,&s)){
        if(ActorLeaseValid(&c->lease)&&a->nativeData.actor.lastActionTime==c->now&&
           a->nativeData.entity.cell0003==s.asset)a->nativeData.entity.cell0003=prior;
        return 0;
    }
    cod1ActorEyes[c->lease.actorIndex]=s.eye;
    cod1ActorMuzzles[c->lease.actorIndex]=s.flash;
    out->kind=GSC_ACTOR_LOOK_RESULT_VOID;
    return 1;
}

static int ActorAction(C1ALCall *c,const GscActorLookRequest *q,C1ActorPoseRead *read,
                       GscActorLookReply *out,char *error,size_t cap){
    cod1ActorRecord_t *a=cod1Actors+c->lease.actorIndex;
    int old,ok;
    if(!ActorLookFence(c)||!a->nativeDataInitialized)return 0;
    old=a->nativeData.actor.lastActionTime;
    if(old==c->now){out->kind=GSC_ACTOR_LOOK_RESULT_VOID;return 1;}
    a->nativeData.actor.lastActionTime=c->now;
    if(q->method==GSC_ACTOR_LOOK_SHOOT)ok=ActorShoot(c,q,out,error,cap);
    else{
        ok=ActorMelee(c,read,out);
        if(!ok&&error&&cap)snprintf(error,cap,"melee: current pose, registry, trace or effect owner unavailable");
    }
    /* No effect was committed on refusal. Never restore into a recycled slot. */
    if(!ok&&ActorLeaseValid(&c->lease)&&a->nativeData.actor.lastActionTime==c->now)
        a->nativeData.actor.lastActionTime=old;
    return ok;
}
