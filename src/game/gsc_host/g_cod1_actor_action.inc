/* 56CC0 and 56EA0 share the Actor's E8, cleared by its allocator. The
 * dispatcher has already checked the live receiver and exact VM request.
 * No getter, world operation or callback runs between the compare and store. */
static int ActorEyeMatrixOrigin(const float matrix[16],float origin[3]);
typedef struct {
    uint32_t revision;
    uint8_t asset;
    int definition;
    cod1ActorScriptStrings_t strings;
    float forward[3];
    GscEntityRef enemy;
    cod1ActorLease_t target;
    int falling;
    C1MapEyeRead targetFrame;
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
        s->definition=CW_Find(r->name);
        def=CW_Get(s->definition);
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
        if(s->target.kind==COD1_ACTOR_LEASE_PLAYER){
            float eye[3];int team;
            return c->mapEye&&TurretShotSentient(&s->enemy,&lease,&team)&&
                !memcmp(&lease,&s->target,sizeof(lease))&&ActorPlayerEye(&s->enemy,eye)&&
                !memcmp(eye,s->focus.origin,sizeof(eye));
        }
        if(s->falling){
            C1MapEyeRead frame=s->targetFrame;
            if(c->mapEye!=2||c->mapCommand||!ActorMapDeathSightLease(&s->enemy,&lease)||
               memcmp(&lease,&s->target,sizeof(lease))||
               !ActorMapShotTargetRead(&lease,c->now,&frame,1))return 0;
        }else if(!ActorGoalLease(&s->enemy,&lease))return 0;
        if(memcmp(&lease,&s->target,sizeof(lease))||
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
        char flashTag[]="tag_flash";
        if(!ActorLookTagMatrix(c,flashTag,matrix)||!ActorActionCurrent(c,s,cell)||
           !ActorEyeMatrixOrigin(matrix,check))return 0;
        memset(&s->flash,0,sizeof(s->flash));s->flash.valid=1;s->flash.epoch=c->entity.epoch;
        s->flash.lease=c->lease.serial;s->flash.tick=c->now;
        memcpy(s->flash.origin,check,12);memcpy(s->flash.forward,matrix,12);
    }
    if(!eye){
        char headTag[]="BIP01 HEAD";
        if(!ActorLookTagMatrix(c,headTag,matrix)||!ActorActionCurrent(c,s,cell)||
           !ActorEyeMatrixOrigin(matrix,check))return 0;
        memset(&s->eye,0,sizeof(s->eye));s->eye.valid=1;s->eye.tick=c->now;s->eye.lease=c->lease;
        memcpy(s->eye.origin,check,12);
        /* Melee can be the first consumer this tick. Keep the heading
         * from the same head matrix for the following sight query. */
        s->eye.direction=ActorEyeHeading(matrix,s->eye.forward);
    }
    return 1;
}

/* 0E030 rounds the squared length, square root and inverse separately. */
static int ActorActionRay(const C1ActorAction *s,cod1LocationTraceRequest_t *request,float direction[3]){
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
        direction[i]=v[i];
        request->end[i]=(float)((double)request->start[i]+64.*v[i]);
        if(!isfinite(request->end[i]))return 0;
    }
    return 1;
}
/* 44170 walks the box of the actual returned segment, including misses.
 * trigger_damage brushes here carry CONTENTS_TRIGGER, unlike GAME's 400000.
 * Area overlap only supplies candidates. Test each inline model against
 * the clipped segment before deciding whether a damage event is due. */
extern int G_Cod1DamageTriggerThreadCurrent(const GscEntityRef *,uint64_t);
extern int G_Cod1MeleeBrushHit(int(*)(void*),void*,const GscActorLookRequest*,
                               const GscEntityRef*,int);
static int ActorMeleeBase(const C1ActorAction*s,int*base){
    const cwDef_t*def=CW_Get(s->definition);
    double value;
    if(!def||!CW_String(def,"meleeDamage")[0])return 0;
    value=CW_Number(def,"meleeDamage");
    if(!(value>=0&&value<=INT_MAX-4)||(int)value!=value)return 0;
    *base=(int)value;
    return 1;
}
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
        if(!e->inuse||!e->r.linked||e->s.number!=n||!e->classname)return 0;
        if(!Q_stricmp(e->classname,"trigger_damage")){
            GscEntityRef ref={0};
            trace_t contact={0};
            int model=e->s.modelindex;
            vec3_t origin,angles,from,to;
            if(!G_Cod1EntityCapture(e,&ref)||ref.slot!=(uint32_t)n||
               !G_Cod1DamageTriggerThreadCurrent(&ref,ref.generation))return 0;
            VectorCopy(e->r.currentOrigin,origin);VectorCopy(e->r.currentAngles,angles);
            VectorCopy(start,from);VectorCopy(end,to);
            contact.fraction=-1;
            trap_TraceUseEntity(&contact,from,to,n);
            if(!ActorActionCurrent(c,s,s->asset)||!G_Cod1DamageTriggerThreadCurrent(&ref,ref.generation)||
               model!=e->s.modelindex||!VectorCompare(origin,e->r.currentOrigin)||
               !VectorCompare(angles,e->r.currentAngles)||memcmp(start,from,12)||memcmp(end,to,12)||
               !(contact.fraction>=0&&contact.fraction<=1))return 0;
            if(contact.fraction<1||contact.startsolid||contact.allsolid){
                int base;
                if(contact.entityNum!=n||!c->mapEye||c->bytes!=sizeof(GscActorLookRequest)||
                   !ActorMeleeBase(s,&base)||
                   !G_Cod1MeleeBrushHit(c->current,c->ctx,c->source,&ref,base)||
                   !ActorActionCurrent(c,s,s->asset))return 0;
            }else if(contact.entityNum!=ENTITYNUM_NONE||memcmp(end,contact.endpos,12))return 0;
        }
    }
    return 1;
}

/* The ray can reach a different body from the one used for aiming.
 * Bind damage to that exact physical contact. A friendly body stops
 * the swing and is still rechecked across event allocation. */
static int ActorMeleeBody(C1ALCall*c,C1ActorBulletContact*v,const cod1LocationTraceResult_t*result,
                          const float dir[3],int base,uint32_t*seed){
    const trace_t*tr=&result->trace;
    const cod1LocationPart_t*hit=&result->part;
    cod1ActorLease_t target;
    GscEntityRef ref;
    C1ActorBulletStrike*h=v->struck;
    int team;
    if((hit->kind!=COD1_LOCATION_BOX&&hit->kind!=COD1_LOCATION_SURFACE)||
       tr->entityNum<=0||tr->entityNum>=level.num_entities||tr->entityNum>=ENTITYNUM_WORLD||
       (unsigned)tr->entityNum==c->entity.slot||hit->actor.slot!=(unsigned)tr->entityNum||
       !ActorRefEqual(&c->entity,&c->lease.entity)||c->lease.kind!=COD1_ACTOR_LEASE_ACTOR||
       !G_Cod1EntityCapture(g_entities+tr->entityNum,&ref)||!SentientLeaseForEntity(&ref,&target)||
       !ActorRefEqual(&ref,&target.entity)||target.kind!=COD1_ACTOR_LEASE_ACTOR||
       !ActorLeaseValid(&target))return 0;
    team=cod1Sentients[c->lease.sentientIndex].defaults.team;
    if(ActorBulletAlly(&target,hit,team)){
        v->attackerTeam=team;v->allies=1;v->ally[0]=target;v->part[0]=*hit;
        v->allyAlive[0]=cod1Actors[target.actorIndex].alive;
        return 1;
    }
    h->source=c->lease;h->victim=target;h->part=*hit;
    h->incident=base;
    if(cod1Actors[target.actorIndex].nativeData.entity.takedamage)
        h->incident+=(int)(C1TB_Draw(seed)%5u);
    memcpy(h->point,tr->endpos,sizeof(h->point));
    memcpy(h->direction,dir,sizeof(h->direction));
    if(!ActorBulletStrikePlan(h))return 0;
    v->strikes=1;
    return 1;
}

/* GAME 48900 emits event 166 for a sentient and 167 on world impact.
 * Only damageable targets consume the one modulo-five draw. */
static int ActorMeleeImpact(C1ALCall*c,const C1ActorAction*s,cod1LocationTraceResult_t*result,
                            const float dir[3],const cod1VehicleBullet_t*obstacle,GscActorLookReply*out){
    C1ActorBulletContact v={0};
    trace_t*tr=&result->trace;
    uint32_t previous=cod1TurretShotRandom.crt,seed=previous;
    GscEntityRef event={0};
    gentity_t*e;
    const int world=tr->entityNum==ENTITYNUM_WORLD;
    int damage=0;
    if(!c->mapEye||!ActorActionCurrent(c,s,s->asset))return 0;
    if(result->part.kind){
        if(!ActorMeleeBase(s,&damage)||!ActorMeleeBody(c,&v,result,dir,damage,&seed))return 0;
        damage=v.strikes?v.struck[0].plan.take:0;
    }else if(obstacle->serial){
        /* Pin the receiver across event allocation. This is a surface
         * impact only, never commit the vehicle's bullet damage plan. */
        if(obstacle->owner.slot!=(unsigned)tr->entityNum||!G_Cod1VehicleBulletCurrent(obstacle))return 0;
        v.hull=*obstacle;
    }else if(!world){
        if(!ActorPlayerContactBegin(c,&v,tr->entityNum)||!ActorMeleeBase(s,&damage))return 0;
        damage+=(int)(C1TB_Draw(&seed)%5u);
        if(!ActorPlayerContactDamage(&v,dir,damage))return 0;
        damage=v.damage;
    }
    e=TurretShotAllocate(tr->endpos,&event);
    if(!e||!G_Cod1EntitySameAllocation(&event)||previous!=cod1TurretShotRandom.crt||
       !ActorActionCurrent(c,s,s->asset)||!ActorBulletContactCurrent(&v))goto failed;
    if(v.strikes){
        const C1ActorBulletStrike*h=v.struck;
        if(h->plan.take&&(!MapSessionActorBullet(c->current,c->ctx,c->source,&h->victim.entity,
              h->plan.take,h->plan.after<=0,0,h->gunPain.stop?&h->gunPain.gun:NULL,0)||
           !ActorActionCurrent(c,s,s->asset)||!ActorBulletContactCurrent(&v)||
           !G_Cod1EntitySameAllocation(&event)||previous!=cod1TurretShotRandom.crt))goto failed;
        if(!ActorBulletStrikeCommit(h))goto failed;
    }
    if(v.damage&&v.after.remaining<=0&&!(v.flags&FL_GODMODE)){
        if(!ActorBulletPlayerDeath(c,&v)||!ActorActionCurrent(c,s,s->asset)||
           !ActorBulletContactCurrent(&v)||!G_Cod1EntitySameAllocation(&event)||
           previous!=cod1TurretShotRandom.crt)goto failed;
    }
    cod1TurretShotRandom.crt=seed;
    ActorBulletContactCommit(&v,&c->entity,out);
    if(G_Cod1EntitySameAllocation(&event)){
        e=g_entities+event.slot;
        e->s.eType=ET_EVENTS+EV_COD1_MELEE_HIT;
        e->s.otherEntityNum=tr->entityNum;e->s.otherEntityNum2=c->entity.slot;
        e->s.eventParm=s->definition+1;e->s.time2=DirToByte(tr->plane.normal);
        e->r.svFlags&=~SVF_NOCLIENT;trap_LinkEntity(e);
    }
    if(g_debugMove.integer)
        G_Printf("[actor melee] owner=%u tick=%d target=%d definition=%d damage=%d remaining=%d\n",
            c->entity.slot,c->now,tr->entityNum,s->definition,damage,
            v.strikes?g_entities[tr->entityNum].health:v.after.remaining);
    return 1;
failed:
    TurretShotDrop(&event);
    return 0;
}

static int ActorActionWorld(C1ALCall *c,const C1ActorAction *s,GscActorLookReply*out){
    float dir[3];
    cod1LocationTraceRequest_t q={0},sent;
    cod1LocationTraceResult_t result={0};
    cod1LocationPart_t none={0};
    cod1VehicleBullet_t obstacle={0};
    trace_t *tr=&result.trace;
    int i;
    q.version=COD1_LOCATION_TRACE_VERSION;q.bytes=sizeof(q);
    q.owner=c->entity.slot;q.suppressedEntity=ENTITYNUM_NONE;q.mask=UINT32_C(0x0280e031);
    if(!ActorActionRay(s,&q,dir))return 0;
    sent=q;
    if(trap_Cod1LocationTrace(&sent,&result)!=COD1_SPATIAL_OK||
       memcmp(&q,&sent,sizeof(q))||!ActorActionCurrent(c,s,s->asset)||
       result.version!=COD1_LOCATION_TRACE_VERSION||result.bytes!=sizeof(result)||
       !isfinite(tr->fraction)||tr->fraction<0||tr->fraction>1||
        !isfinite(tr->plane.dist)||
       (!result.part.kind&&memcmp(&none,&result.part,sizeof(none))))return 0;
    for(i=0;i<3;i++)if(!isfinite(tr->endpos[i])||!isfinite(tr->plane.normal[i]))return 0;
    if(tr->allsolid){
        /* A passenger can start a swing while both ends are still
         * inside a vehicle box. CM has no entry plane or travel in
         * that case. Authenticate the hull without staging a bullet,
         * an impact event or a damage trigger for a zero-length ray. */
        GscEntityRef ref;
        cod1VehicleBullet_t hull;
        const gentity_t*e;
        if(tr->allsolid!=qtrue||tr->startsolid!=qtrue||tr->fraction!=0||
           result.part.kind||tr->entityNum<=0||tr->entityNum>=level.num_entities||
           tr->entityNum>=ENTITYNUM_WORLD||tr->entityNum==q.owner||
           tr->contents||tr->surfaceFlags||tr->plane.dist||tr->plane.type||
           tr->plane.signbits||memcmp(tr->endpos,q.start,sizeof(q.start)))return 0;
        e=g_entities+tr->entityNum;
        if(!e->inuse||!e->r.linked||e->r.bmodel||e->s.number!=tr->entityNum||
           e->s.eType!=ET_GENERAL||e->s.density!=COD1_VEHICLE_NET_MARKER||
           !(e->r.contents&q.mask)||!G_Cod1EntityCapture(e,&ref)||
           !G_Cod1VehicleBulletRead(&ref,0,&hull))return 0;
        for(i=0;i<3;i++){
            float start=q.start[i]-e->r.currentOrigin[i],end=q.end[i]-e->r.currentOrigin[i];
            if(tr->plane.normal[i]||!(start>=e->r.mins[i]&&start<=e->r.maxs[i]&&
                                     end>=e->r.mins[i]&&end<=e->r.maxs[i]))return 0;
        }
        return 1;
    }
    if(result.part.kind){
        if(tr->fraction==1||tr->entityNum<=0||tr->entityNum>=level.num_entities||
           tr->entityNum>=ENTITYNUM_WORLD||tr->entityNum==q.owner||
           result.part.actor.slot!=(unsigned)tr->entityNum||
           (result.part.kind!=COD1_LOCATION_BOX&&result.part.kind!=COD1_LOCATION_SURFACE))return 0;
        /* A losing box can set startsolid while a different bone wins
         * the trace. Require the exact interpolated contact that the
         * location provider published, followed by the usual body checks. */
        if(tr->startsolid){
            int normal=0;
            if(tr->startsolid!=qtrue||tr->fraction<=0)return 0;
            for(i=0;i<3;i++){
                float point=(float)((double)q.start[i]+(double)tr->fraction*((double)q.end[i]-q.start[i]));
                if(tr->endpos[i]!=point)return 0;
                if(tr->plane.normal[i]!=0)normal=1;
            }
            if(!normal||!memcmp(q.start,tr->endpos,12))return 0;
        }
    }else if(tr->fraction==1){
        /* Leaving a box contributes startsolid even when no surface
         * wins the trace. Keep the full segment for damage triggers. */
        if((tr->startsolid!=qfalse&&tr->startsolid!=qtrue)||
           tr->entityNum!=ENTITYNUM_NONE||memcmp(tr->endpos,q.end,12))return 0;
    }else{
        /* Leaving another volume can set startsolid before a later
         * player capsule or world face wins the melee ray. Check the
         * winning contents, plane and float endpoint just as for shots.
         * A DObj contact above uses the location provider's double step. */
        if(tr->startsolid&&(tr->startsolid!=qtrue||!ActorBulletLocation(&q,&result)))return 0;
        if(tr->entityNum!=ENTITYNUM_WORLD&&tr->entityNum!=0){
            GscEntityRef ref;
            const gentity_t*e;
            int normal=0;
            if(tr->entityNum<0||tr->entityNum>=level.num_entities||tr->entityNum>=ENTITYNUM_WORLD||
               tr->entityNum==q.owner||tr->surfaceFlags||!(tr->contents&q.mask)||
               (tr->contents&CONTENTS_BODY))return 0;
            e=g_entities+tr->entityNum;
            if(!e->inuse||!e->r.linked||e->r.bmodel||e->s.number!=tr->entityNum||
               e->s.eType!=ET_GENERAL||e->s.density!=COD1_VEHICLE_NET_MARKER||
               e->r.contents!=tr->contents||!G_Cod1EntityCapture(e,&ref)||
               !G_Cod1VehicleBulletRead(&ref,0,&obstacle))return 0;
            for(i=0;i<3;i++){
                volatile float delta=q.end[i]-q.start[i];
                volatile float step=tr->fraction*delta;
                volatile float at=q.start[i]+step;
                if(at!=tr->endpos[i])return 0;
                if(tr->plane.normal[i]){
                    if(normal||fabsf(tr->plane.normal[i])!=1||tr->plane.normal[i]*delta>=0)return 0;
                    normal=1;
                }
            }
            if(!normal)return 0;
        }
    }
    if(!ActorActionArea(c,s,q.start,tr->endpos))return 0;
    return tr->fraction==1||(tr->surfaceFlags&0x10)||ActorMeleeImpact(c,s,&result,dir,&obstacle,out);
}

/* The victim may still own the preceding pose when CatchMeleeNote
 * runs. Another attacker can also kill the target during the swing.
 * Until Sentient detach the same head read as a shot is valid. Only
 * the actual contact trace can choose a damage recipient. */
static int ActorMeleePeerEye(C1ALCall*c,const cod1ActorLease_t*target,C1ActorEyeCache*out){
    C1ActorFire peer={0};
    cod1ActorLease_t live;
    if(c->mapEye!=2||c->mapCommand||target->kind!=COD1_ACTOR_LEASE_ACTOR||
       target->sentientIndex==c->lease.sentientIndex||
       !ActorMapOpponentLease(&target->entity,&live)||memcmp(&live,target,sizeof(live))||
       !ActorMapShotTargetRead(target,c->now,&peer.frame,0))return 0;
    peer.target=*target;peer.stamp=c->now;
    memcpy(peer.origin,g_entities[target->entity.slot].r.currentOrigin,12);
    if(!ActorFirePeerEye(c,&peer)||!ActorFirePeerCurrent(&peer)||
       !ActorMapOpponentLease(&target->entity,&live)||memcmp(&live,target,sizeof(live)))return 0;
    *out=peer.peer;return 1;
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
        if(!s.enemy.slot&&c->mapEye){
            int team;
            if(!TurretShotSentient(&s.enemy,&s.target,&team)||
               s.target.kind!=COD1_ACTOR_LEASE_PLAYER||!s.target.serial||
               !ActorPlayerEye(&s.enemy,s.focus.origin))return 0;
        }else{
            if(!ActorGoalLease(&s.enemy,&s.target)){
                if(c->mapEye!=2||c->mapCommand||!ActorMapDeathSightLease(&s.enemy,&s.target)||
                   !ActorMapShotTargetRead(&s.target,c->now,&s.targetFrame,0))return 0;
                s.falling=1;
            }
            s.focus=cod1ActorEyes[s.target.actorIndex];
            if((s.falling||!s.focus.valid||s.focus.tick!=c->now)&&
               !ActorMeleePeerEye(c,&s.target,&s.focus))return 0;
            if(!s.focus.valid||s.focus.tick!=c->now||
               memcmp(&s.focus.lease,&s.target,sizeof(s.target)))return 0;
        }
    }else if(s.enemy.slot||s.enemy.generation)return 0;
    if(!ActorActionAsset(c,&s)||!ActorActionCurrent(c,&s,prior)||
       !ActorActionPose(c,&s,read,prior)||!ActorActionCurrent(c,&s,prior))return 0;
    a->nativeData.entity.cell0003=s.asset;
    out->kind=GSC_ACTOR_LOOK_RESULT_VOID;
    if(!ActorActionWorld(c,&s,out)){
        if(ActorLeaseValid(&c->lease)&&a->nativeData.actor.lastActionTime==c->now&&
           a->nativeData.entity.cell0003==s.asset)a->nativeData.entity.cell0003=prior;
        return 0;
    }
    cod1ActorEyes[c->lease.actorIndex]=s.eye;
    cod1ActorMuzzles[c->lease.actorIndex]=s.flash;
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
