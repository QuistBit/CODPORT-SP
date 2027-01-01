/* Acquire only on the failed forced allocation, after the floor trace.
 * A protected row participates in the full-pool proof but never in a ray. */
#include "../bg_cod1_actor_eviction.h"
typedef struct {
    ActorProjectedEntryContext *projected;
    const GscEntityFieldInheritance *request;
    GscEntityRef viewer;
    cod1DirectFogVisibility_t fog;
    int now,previous,frame,count,wrapper,flags;
    uint64_t operation,intake;
    vec3_t eye,angles,position;
    unsigned index;
    cod1ActorLease_t leases[C1_EVICTION_CAPACITY];
    unsigned spawnFlags[C1_EVICTION_CAPACITY];
    c1EvictionActor actors[C1_EVICTION_CAPACITY];
} ActorRoom;

static int ActorRoomCurrent(const ActorRoom *room) {
    const C1ActorFactory *f=&cod1ActorFactory;
    const GscEntityFieldInheritance *q=room->request;
    const gentity_t *p;
    cod1DirectFogVisibility_t fog;
    vec3_t eye;
    if(level.time!=room->now||level.previousTime!=room->previous||level.framenum!=room->frame||
       level.spawning||level.restarted||!cod1EntityReady||!ActorMapAvailable()||
       !f->busy||f->phase!=1||f->cancelled||!f->program||f->lease.serial||
       f->operation!=room->operation||f->operation!=cod1ActorFactorySerial||
       !room->intake||f->intake!=room->intake||!ActorRefEqual(&q->source,&f->request.spawner)||
       f->session!=room->projected->session||f->id!=room->projected->session_id||
       !ActorProjectedCopyGuard(room->projected,q)||
       G_Cod1SpawnerIntakeIdentity(&q->source)!=room->intake||
       !gsc_session_spawn_unissued_current(f->session,f->id,&q->source,room->now,1)||
       g_entities[q->source.slot].count!=room->count||
       f->request.wrapper!=room->wrapper||g_entities[q->destination.slot].spawnflags!=room->flags||
       (!(room->flags&2)&&room->wrapper!=GSC_ACTOR_SPAWN_STALINGRAD)||
       memcmp(g_entities[q->destination.slot].r.currentOrigin,room->position,sizeof(vec3_t))||
       !(p=G_Cod1CompletedLocalPlayer())||!p->client||p!=g_entities+room->viewer.slot||
       !ActorPlayerEye(&room->viewer,eye)||memcmp(eye,room->eye,sizeof(eye))||
       memcmp(p->client->ps.viewangles,room->angles,sizeof(vec3_t))||
       !G_Cod1DirectFogVisibility(&fog)||memcmp(&room->fog,&fog,sizeof(fog)))return 0;
    return 1;
}
/* Keep a living mission ally that the script still addresses by name.
 * The protection bit is local to this selection, never set on the entity. */
static int ActorRoomFlags(const ActorRoom *room,unsigned i,unsigned *flags) {
    const cod1ActorLease_t *l=room->leases+i;
    const ActorProjectedEntryContext *c=room->projected;
    const cod1ActorRecord_t *a=cod1Actors+i;
    *flags=(unsigned)g_entities[l->entity.slot].spawnflags;
    if(!(*flags&4u)&&a->alive&&cod1Sentients[l->sentientIndex].defaults.team==2){
        int held=gsc_session_spawn_level_ref(c->session,c->session_id,&room->request->source,
                                             &l->entity,room->now);
        if(held<0)return 0;
        if(held)*flags|=4u;
    }
    /* A second forced spawn can run before the first scripted PUSH
     * enters MAIN. The factory cannot retire that pending command.
     * Recheck its INIT owner, queue and link on every pool read. */
    if(!(*flags&4u)&&a->spawnCompletion.operation&&
       a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED&&ActorMapQueuedInitGoal(l,a))
        *flags|=4u;
    return 1;
}
static int ActorRoomCandidate(const ActorRoom *room,unsigned i) {
    const cod1ActorLease_t *l=room->leases+i;
    const gentity_t *e;
    unsigned flags;
    if(!ActorLeaseValid(l))return 0;
    e=g_entities+l->entity.slot;
    return (unsigned)e->spawnflags==room->spawnFlags[i]&&
        ActorRoomFlags(room,i,&flags)&&flags==room->actors[i].flags&&
        !memcmp(e->r.currentOrigin,room->actors[i].point,sizeof(vec3_t));
}
static int ActorRoomSample(void *ctx,const float eye[3],const float sample[3],int *blocked) {
    const ActorRoom *room=ctx;
    cod1SpatialTraceQuery_t trace={0};
    trace.version=COD1_SPATIAL_VERSION;trace.bytes=sizeof(trace);trace.contentsMask=1;
    trace.passEntity[0]=(int)room->viewer.slot;
    trace.passEntity[1]=(int)room->leases[room->index].entity.slot;
    VectorCopy(eye,trace.start);VectorCopy(sample,trace.end);
    return ActorPointBlocked(&trace,blocked)&&ActorRoomCurrent(room)&&ActorRoomCandidate(room,room->index);
}
static c1TeleportResult ActorRoomSight(void *ctx,unsigned i,const float eye[3],const float point[3]) {
    ActorRoom *room=ctx;
    room->index=i;
    if(!ActorRoomCandidate(room,i))return C1_TELEPORT_UNAVAILABLE;
    return C1TeleportVisible(eye,point,room->fog.squared,ActorRoomSample,room);
}
static int ActorProjectedRoom(ActorProjectedEntryContext *c,const GscEntityFieldInheritance *q,
                              char *error,size_t size) {
    ActorRoom room={0};
    c1EvictionChoice choice;
    const gentity_t *p;
    const cod1ActorLease_t *victim;
    unsigned i;
    int selected;
    /* A mandatory scripted spawn can have only the spawner bit in BSP.
     * Make room for it through the same full-pool search as flag 2.
     * Ordinary unforced spawns continue to the usual no-slot refusal. */
    room.flags=g_entities[q->destination.slot].spawnflags;
    room.wrapper=cod1ActorFactory.request.wrapper;
    if(!(room.flags&2)&&room.wrapper!=GSC_ACTOR_SPAWN_STALINGRAD)return 1;
    if(gsc_session_model_starting(c->session,c->session_id,level.time)){
        EntityError(error,size,"no free Actor during level startup");return 0;
    }
    room.projected=c;room.request=q;room.now=level.time;
    room.frame=level.framenum;room.previous=level.previousTime;
    room.count=g_entities[q->source.slot].count;
    room.intake=cod1ActorFactory.intake;room.operation=cod1ActorFactory.operation;
    VectorCopy(g_entities[q->destination.slot].r.currentOrigin,room.position);
    p=G_Cod1CompletedLocalPlayer();
    if(COD1_ACTOR_CAPACITY!=C1_EVICTION_CAPACITY||!p||!p->client||
       !G_Cod1EntityCapture(p,&room.viewer)||!ActorPlayerEye(&room.viewer,room.eye)||
       !G_Cod1DirectFogVisibility(&room.fog))goto changed;
    VectorCopy(p->client->ps.viewangles,room.angles);
    if(!ActorRoomCurrent(&room))goto changed;
    for(i=0;i<C1_EVICTION_CAPACITY;++i){
        const cod1ActorRecord_t *a=cod1Actors+i;
        const gentity_t *e;
        cod1ActorLease_t *l=room.leases+i;
        l->entity=a->owner;l->serial=a->serial;l->kind=COD1_ACTOR_LEASE_ACTOR;
        l->actorIndex=i;l->sentientIndex=a->sentientIndex;
        if(!ActorLeaseValid(l))goto changed;
        e=g_entities+l->entity.slot;
        VectorCopy(e->r.currentOrigin,room.actors[i].point);
        room.spawnFlags[i]=(unsigned)e->spawnflags;
        if(!ActorRoomFlags(&room,i,&room.actors[i].flags))goto changed;
    }
    selected=C1EvictionSelect(0,room.actors,room.eye,room.angles,ActorRoomSight,&room,&choice);
    if(selected<0||!ActorRoomCurrent(&room))goto changed;
    for(i=0;i<C1_EVICTION_CAPACITY;++i)if(!ActorRoomCandidate(&room,i))goto changed;
    if(!selected){
        EntityError(error,size,"all Actors protected from forced eviction");return 0;
    }
    victim=room.leases+choice.index;
    if(!gsc_session_spawn_retire(c->session,c->session_id,q,&victim->entity,room.now)){
        EntityError(error,size,"forced Actor eviction could not retire its chosen owner");return 0;
    }
    if(!ActorRoomCurrent(&room)||
       !G_Cod1EntityDeleteRetiredIdentity(&victim->entity,victim)||
       ActorPickActor()!=(int)choice.index)goto changed;
    for(i=0;i<C1_EVICTION_CAPACITY;++i)
        if(i!=choice.index&&!ActorRoomCandidate(&room,i))goto changed;
    return 1;
changed:
    EntityError(error,size,"forced Actor eviction lost its caller, input or allocation");return 0;
}
