/* This state is owned by the completed local player. The native mode
 * remains private until both consumers agree on a transport. */
int G_Cod1PlayerLinkReady(const GscEntityRef *ref) {
    C1PlayerLinkRead read;
    return Cod1LinkPlayerRead(ref,&read) && !g_entities[ref->slot].tagParent &&
        !g_entities[ref->slot].tagName && !g_entities[ref->slot].r.bmodel &&
        isfinite(g_entities[ref->slot].client->ps.mins[2]);
}
typedef struct {
    C1PlayerLinkRead read;
    uint64_t turn;
    int health,mode,target;
    float height,feet,prior[3],position[3];
    trajectory_t trajectory;
} C1PlayerTail;

static int Cod1PlayerTailCurrent(const C1PlayerTail *t) {
    C1PlayerLife *r=Cod1LinkPlayerCurrent(&t->read);
    const playerState_t *ps;
    if(!r || r->link.mode!=t->mode || r->client->noclip ||
       t->turn!=G_Cod1LinkReadStamp(&t->read.entity))return 0;
    ps=&r->client->ps;
    return ps->stats[STAT_HEALTH]==t->health && ps->cod1EyeTarget==t->target &&
        ps->cod1EyeHeight==t->height && ps->mins[2]==t->feet &&
        !memcmp(ps->origin,t->prior,sizeof(t->prior));
}

static int Cod1PlayerTailPublish(void *context,const float world[12]) {
    C1PlayerTail *t=context;
    gentity_t *e=g_entities+t->read.entity.slot;
    if(!Cod1PlayerTailCurrent(t) ||
       !Cod1LinkPlayerApply(&t->read,world,t->height,t->position))return 0;
    ++t->read.revision;
    /* Native origin is at the feet. Port PS and collision origin share
     * the RTCW anchor. Convert exactly once, after applying eye height. */
    t->position[2]-=t->feet;
    if(!C1EL_Finite(t->position,3))return 0;
    e->s.pos.trType=TR_INTERPOLATE;
    e->s.pos.trTime=e->s.pos.trDuration=0;
    memset(e->s.pos.trDelta,0,sizeof(e->s.pos.trDelta));
    memcpy(e->s.pos.trBase,t->position,sizeof(t->position));
    memcpy(e->r.currentOrigin,t->position,sizeof(t->position));
    t->trajectory=e->s.pos;
    trap_LinkEntity(e);
    return 1;
}

int G_Cod1PlayerLinkEndFrame(gentity_t *e) {
    int slot=Cod1PlayerLifeSlot(e),sample,linked;
    C1PlayerLife *r;
    C1PlayerTail t;
    playerState_t *ps;
    if(slot<0)return 1;
    r=cod1PlayerLife+slot;
    if(!r->receipt.completion || !r->link.revision)return 1;
    linked=G_Cod1EntityLinkPlayerBound(&r->born);
    if(!linked && r->link.mode!=C1LINK_BOUND && r->link.mode!=C1LINK_DEAD_BOUND)return 1;
    if(!Cod1LinkPlayerRead(&r->born,&t.read) ||
       !(t.turn=G_Cod1LinkReadStamp(&t.read.entity)))return 0;
    ps=&e->client->ps;
    t.health=ps->stats[STAT_HEALTH];
    /* The current port has no independent UFO flag. */
    t.mode=Cod1LinkTailMode(r->link.mode,e->client->noclip,0,t.health,linked,&sample);
    if(!sample){r->link.mode=t.mode;return 1;}
    t.height=ps->cod1EyeHeight;t.target=ps->cod1EyeTarget;t.feet=ps->mins[2];
    if(!t.target || !isfinite(t.height) || !isfinite(t.feet))return 0;
    memcpy(t.prior,ps->origin,sizeof(t.prior));
    r->link.mode=t.mode;
    if(!G_Cod1EntityLinkPlayerVisit(&t.read.entity,t.turn,Cod1PlayerTailPublish,&t) ||
       !Cod1PlayerTailCurrent(&t) || !e->r.linked ||
       memcmp(&e->s.pos,&t.trajectory,sizeof(t.trajectory)) ||
       memcmp(e->r.currentOrigin,t.position,sizeof(t.position)))return 0;
    memcpy(ps->origin,t.position,sizeof(t.position));
    return 1;
}
