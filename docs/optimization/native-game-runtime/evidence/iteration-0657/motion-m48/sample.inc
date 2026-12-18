/* Private synchronous value. Include after M44 first.inc and M47 host.inc. */
typedef struct {
    cod1ActorLease_t lease;
    C1AOClock clock;
    uint64_t serial;
    int bodyTick;
    uint32_t pair[2],base[3],goal,angles[3],trajectory[3],flags;
} M48Read;

static int M48Sample(const M47Identity *id,uint64_t stamp,M48Read *v){
    const cod1ActorRecord_t *a;
    const cod1ActorOrientationDefaults_t *o;
    const gentity_t *e;
    const uint32_t *b;
    M47Identity live;
    unsigned i=id->actor;
    memset(v,0,sizeof(*v));
    if(!stamp || !M47Identify((int)id->outer.slot,(int)id->subject.slot,&live) ||
       memcmp(id,&live,sizeof(live)) || G_Cod1LinkReadStamp(&id->subject)!=stamp ||
       !ActorGoalLease(&id->subject,&v->lease) ||
       i!=v->lease.actorIndex || id->serial!=v->lease.serial ||
       id->sentient!=v->lease.sentientIndex || id->now!=level.time ||
       id->frame!=level.framenum || cod1ActorLookOperation.busy)return 0;
    a=cod1Actors+i;o=&a->nativeData.orientation;
    e=g_entities+id->subject.slot;b=a->defaults.lifeWords;
    /* M38 short stationary input subset only. No contact or peer decision. */
    if((b[6]&65535u)!=2046 || b[60]!=2047 || b[27] || b[16] || b[17] || b[65] ||
       b[3] || b[4] || b[5] || b[11] || b[12] || b[13] ||
       (a->nativeData.entity.nativeEntityFlags&12u) ||
       !ActorContactCurrent(2046,&a->contacts.ground) ||
       !ActorContactCurrent(2047,&a->contacts.hit))return 0;
    v->flags=a->nativeData.entity.nativeEntityFlags;
    memcpy(&v->clock,cod1OrientationClocks+i,sizeof(v->clock));
    v->serial=cod1OrientationSerial;v->bodyTick=a->orientBodyTick;
    memcpy(v->pair,&o->lookPitch,4);memcpy(v->pair+1,&o->lookYaw,4);
    memcpy(v->base,&o->pitch,4);memcpy(v->base+1,&o->yaw,4);
    memcpy(v->base+2,&o->yawCopy,4);
    memcpy(&v->goal,&cod1Sentients[id->sentient].defaults.cell0020,4);
    memcpy(v->angles,e->r.currentAngles,12);
    memcpy(v->trajectory,e->s.apos.trBase,12);
    return 1;
}
M48Value M48Preview(M47Identity id,uint64_t stamp){
    M48Read x,y;
    M44Projection p;
    M48Value v={0};
    v.status=-1;
    if(!M48Sample(&id,stamp,&x))return v;
    p=M44FirstHeld(&x.lease,id.now,id.frame);
    v.status=-2;
    if(!M48Sample(&id,stamp,&y)||memcmp(&x,&y,sizeof(x)))return v;
    v.status=p.status;
    v.clockActive=x.clock.active;v.clockTick=x.clock.tick;
    v.clockLease=x.clock.lease.serial;v.clockRuntime=x.clock.runtime;
    v.clockCatalog=x.clock.catalog;v.bodyTick=x.bodyTick;
    v.f4=x.pair[0];v.f8=x.pair[1];v.oldPitch=x.base[0];v.oldYaw=x.base[1];
    v.copy=x.base[2];v.goal=x.goal;v.body=x.angles[1];
    if(p.status==M44_OK){
        v.valid=1;
        memcpy(&v.nextBody,&p.body.yaw,4);
        memcpy(&v.nextPitch,p.aim.look,4);memcpy(&v.nextYaw,p.aim.look+1,4);
    }
    return v;
}
