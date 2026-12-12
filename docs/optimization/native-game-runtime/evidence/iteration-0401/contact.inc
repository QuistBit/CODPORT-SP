/* C4 contents are not flags at +134. Keep a contact's allocation across
 * script callbacks, but read its current flags only when the script asks. */
static int ActorContactBind(unsigned slot,C1ContactOwner *out) {
    unsigned index;
    memset(out,0,sizeof(*out));
    if(slot==2047 || slot==2046)return 1;
    if(slot>=ENTITYNUM_WORLD)return 0;
    out->ref=(GscEntityRef){cod1EntityEpoch,slot,cod1EntityGeneration[slot]};
    if(!G_Cod1EntitySameAllocation(&out->ref))return 0;
    index=cod1ActorByEntity[slot];
    if(index){
        cod1ActorPathView_t actor;
        if(!G_Cod1ActorPathRead(&out->ref,&actor))return 0;
        out->actorSerial=actor.lease.serial;
    }
    return 1;
}
static int ActorContactCurrent(unsigned slot,const C1ContactOwner *owner) {
    C1ContactOwner now;
    return ActorContactBind(slot,&now) && now.actorSerial==owner->actorSerial &&
           !memcmp(&now.ref,&owner->ref,sizeof(now.ref));
}
static int ActorContactType(unsigned slot,const C1ContactOwner *owner,GscActorMethodReply *reply) {
    uint32_t flags=0;
    if(slot!=2047 && slot!=2046 && (!ActorContactCurrent(slot,owner) ||
        !G_Cod1ContactFlags(&owner->ref,&flags)))return 0;
    reply->kind=GSC_ACTOR_METHOD_RESULT_CONTACT;
    reply->integer=slot==2047?GSC_CONTACT_NONE:(flags&0x4000u)?GSC_CONTACT_OBSTACLE:GSC_CONTACT_WORLD;
    return 1;
}
/* GAME 698B0 -> E6F0. Store to binary32 before testing sign. A small
 * negative value may round to exactly 360 after addition. */
static float ActorContactYaw(float x,float y) {
    float a;
    if(x==0 && y==0)return 0;
    a=(float)(atan2(-(double)y,-(double)x)*180.0/3.1415927410125732421875);
    return a<0?a+360.f:a;
}
static const char *ActorContactRead(const GscActorMethodRequest *q,uint64_t frame,
                                    void *context,GscActorMethodReply *reply) {
    cod1ActorReadPhase_t first,after;
    cod1ActorPathView_t before,now;
    const cod1ActorRecord_t *a;
    const unsigned char *p;
    const char *unavailable="Actor contact owner unavailable";
    unsigned hit;
    float x,y;
    if(!q || !frame || !context || !reply || !cod1EntityReady ||
       q->now_ms!=level.time || !q->runtime_identity || cod1GenericOperation.busy ||
       !G_Cod1ActorPathRead(&q->entity,&before) ||
       !G_Cod1GscReservePhase(q->runtime_identity,frame,&first) ||
       !G_Cod1GamePredictionCurrent(q,frame,context) ||
       !cod1EntityReady || cod1GenericOperation.busy ||
       !G_Cod1GscReservePhase(q->runtime_identity,frame,&after) || memcmp(&first,&after,sizeof(first)) ||
       !G_Cod1ActorPathRead(&q->entity,&now) || before.lease.serial!=now.lease.serial ||
       now.lease.actorIndex!=before.lease.actorIndex || now.lease.sentientIndex!=before.lease.sentientIndex)
        return unavailable;
    if(!G_Cod1ActorReserveSettled()){
        C1GARecord *r=cod1ActorReserve.record;
        if(!r || r->runtime!=q->runtime_identity || r->lease.serial!=now.lease.serial ||
           !ActorRefEqual(&q->entity,&r->lease.entity) || !ActorReserveCurrent(r,frame))return unavailable;
    }
    a=cod1Actors+now.lease.actorIndex;
    if(!a->dataInitialized)return unavailable;
    p=(const unsigned char*)a->defaults.lifeWords;
    hit=a->defaults.lifeWords[0xf0/4];
    switch(q->method){
    case GSC_ACTOR_GET_GROUND_TYPE:
        if(!ActorContactType(a->defaults.lifeWords[6]&65535u,&a->contacts.ground,reply))return unavailable;
        break;
    case GSC_ACTOR_GET_HIT_TYPE:
        if(!ActorContactType(hit,&a->contacts.hit,reply))return unavailable;
        break;
    case GSC_ACTOR_GET_HIT_YAW:
        if(hit==2047)return "getHitYaw without a hit";
        /* The normal is stored on the receiver. No target dereference. */
        memcpy(&x,p+0xfc,4);memcpy(&y,p+0x100,4);
        if(hit>2046 || !isfinite(x) || !isfinite(y))return unavailable;
        reply->kind=GSC_ACTOR_METHOD_RESULT_YAW;
        reply->yaw=ActorContactYaw(x,y);
        break;
    case GSC_ACTOR_IS_DEFLECTED:
        reply->kind=GSC_ACTOR_METHOD_RESULT_INTEGER;
        reply->integer=p[0x105];
        break;
    default:return unavailable;
    }
    return NULL;
}
