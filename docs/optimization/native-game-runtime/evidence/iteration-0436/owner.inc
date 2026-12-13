/* g_client.c only. A link view belongs to the player allocation, not to
 * the transient parent edge. Do not copy native flags into RTCW flags.
 * No permission to read the parent pose or publish a player is issued here. */
#include "bg_cod1_entity_link_math.h"

static void Cod1LinkPlayerSpawn(gentity_t *e,uint64_t token) {
    int slot=Cod1PlayerLifeSlot(e);
    C1PlayerLife *r;
    if(slot<0 || !token)return;
    r=cod1PlayerLife+slot;
    if(!Cod1PlayerLifeBound(e,r,slot) || token!=r->pending ||
       !r->spawn_entered || r->spawn_returned || r->link.revision ||
       e->client->ps.persistant[PERS_SPAWN_COUNT]!=r->expected_spawn ||
       !Cod1PlayerLifeSelection(e,slot) || e->client->sess.sessionTeam==TEAM_SPECTATOR)return;
    /* The enclosing lifetime is zeroed on every begin and retirement. */
    r->link.revision=1;
}

typedef struct {
    GscEntityRef entity;
    uint64_t completed,activity,revision;
    int frame,time;
} C1PlayerLinkRead;

static int Cod1LinkPlayerRead(const GscEntityRef *ref,C1PlayerLinkRead *out) {
    C1PlayerLife *r=Cod1PlayerLifeCompleted(ref);
    if(!out || !r || !r->link.revision || r->client->sess.sessionTeam==TEAM_SPECTATOR)return 0;
    out->entity=r->born;
    out->completed=r->receipt.completion;
    out->activity=r->activity;
    out->revision=r->link.revision;
    out->frame=level.framenum;
    out->time=level.time;
    return 1;
}

static C1PlayerLife *Cod1LinkPlayerCurrent(const C1PlayerLinkRead *read) {
    C1PlayerLinkRead live;
    if(!read || !Cod1LinkPlayerRead(&read->entity,&live) ||
       live.completed!=read->completed || live.activity!=read->activity ||
       live.revision!=read->revision || live.frame!=read->frame ||
       live.time!=read->time || live.revision==UINT64_MAX)return NULL;
    return cod1PlayerLife+live.entity.slot;
}

/* Only playerlinkto replaces the scale. Ordinary linkto and unlink do
 * not invoke this operation. Parameter validation precedes this write. */
static int Cod1LinkPlayerScale(const C1PlayerLinkRead *read,const float *scale) {
    C1PlayerLife *r=Cod1LinkPlayerCurrent(read);
    if(!r || (scale && !C1EL_Finite(scale,3)))return 0;
    if(scale)memcpy(r->link.scale,scale,sizeof(r->link.scale));
    else memset(r->link.scale,0,sizeof(r->link.scale));
    ++r->link.revision;
    return 1;
}

/* Native movement values only. RTCW pm_type has different semantics. */
enum { C1LINK_FREE=0, C1LINK_BOUND=1, C1LINK_NOCLIP=2, C1LINK_UFO=3,
       C1LINK_DEAD=4, C1LINK_DEAD_BOUND=5 };
static int Cod1LinkInputMode(int noclip,int ufo,int health,int linked) {
    if(noclip)return C1LINK_NOCLIP;
    if(ufo)return C1LINK_UFO;
    return (health>0?C1LINK_FREE:C1LINK_DEAD)+!!linked;
}
static int Cod1LinkTailMode(int previous,int noclip,int ufo,int health,int linked,int *sample) {
    *sample=0;
    if(noclip || ufo)return previous;
    if(!linked)return previous==C1LINK_BOUND || previous==C1LINK_DEAD_BOUND?previous-1:previous;
    *sample=1;
    return health>0?C1LINK_BOUND:C1LINK_DEAD_BOUND;
}

/* Commit the private history only after the caller has validated the
 * physical frame and both allocations and copied the world matrix.
 * There are no callbacks here. Position is an output, never a second owner. */
static int Cod1LinkPlayerApply(const C1PlayerLinkRead *read,const float world[12],
                               float height,float position[3]) {
    c1elPlayerView_t prior={0},next;
    C1PlayerLife *r=Cod1LinkPlayerCurrent(read);
    if(!r || !position)return 0;
    memcpy(prior.previous,r->link.previous,sizeof(prior.previous));
    memcpy(prior.accumulated,r->link.accumulated,sizeof(prior.accumulated));
    if(!C1EL_Player(world,height,r->link.scale,&prior,&next))return 0;
    memcpy(r->link.previous,next.previous,sizeof(next.previous));
    memcpy(r->link.accumulated,next.accumulated,sizeof(next.accumulated));
    ++r->link.revision;
    memcpy(position,next.position,sizeof(next.position));
    return 1;
}
