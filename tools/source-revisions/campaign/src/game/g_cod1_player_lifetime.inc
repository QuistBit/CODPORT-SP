/* Sole production owner: g_client.c. No public begin/complete API, provider
 * registration, cvar success lane, save struct or VM builtin is added. */
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
#include <stdint.h>
#include <limits.h>
#include <string.h>
typedef struct {
 cod1PlayerShock_t shock;
 cod1PlayerLifetime_t receipt;
 GscEntityRef born;
 gclient_t*client;
 uint64_t pending,epoch,activity,connection;
 int connecting,beginEntered;
 int expect_birth,in_birth,birth_done,bound,spawn_entered,spawn_returned;
 int expected_spawn;
 uint32_t previous_generation;
 struct {
    uint64_t revision;
    float previous[3],scale[3];
 } link;
} C1PlayerLife;
static GscEntityRef cod1BeginEvent;
static cod1PlayerLifetime_t cod1BeginEventPlayer;
static C1PlayerLife cod1PlayerLife[MAX_CLIENTS];
static uint64_t cod1PlayerLifeTransaction,cod1PlayerLifeCompletion,cod1PlayerLifeActivity;
static int cod1PlayerLifeExhausted;
static int Cod1PlayerLifeOverlap(const void*a,size_t n,const void*b,size_t m){
 uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;return a&&b&&n&&m&&(x<=y?y-x<n:x-y<m);
}
int G_Cod1PlayerLifetimePrivate(const void*p,size_t n){
 return Cod1PlayerLifeOverlap(p,n,&cod1BeginEvent,sizeof(cod1BeginEvent))||
  Cod1PlayerLifeOverlap(p,n,&cod1BeginEventPlayer,sizeof(cod1BeginEventPlayer))||
  Cod1PlayerLifeOverlap(p,n,cod1PlayerLife,sizeof(cod1PlayerLife))||
  Cod1PlayerLifeOverlap(p,n,&cod1PlayerLifeTransaction,sizeof(cod1PlayerLifeTransaction))||
  Cod1PlayerLifeOverlap(p,n,&cod1PlayerLifeCompletion,sizeof(cod1PlayerLifeCompletion))||
  Cod1PlayerLifeOverlap(p,n,&cod1PlayerLifeActivity,sizeof(cod1PlayerLifeActivity))||
  Cod1PlayerLifeOverlap(p,n,&cod1PlayerLifeExhausted,sizeof(cod1PlayerLifeExhausted));
}
static int Cod1PlayerLifeSlot(const gentity_t*e){
 uintptr_t p=(uintptr_t)e,b=(uintptr_t)g_entities;size_t off;
 if(!e||p<b||(off=(size_t)(p-b))>=sizeof(gentity_t)*MAX_CLIENTS||off%sizeof(gentity_t))return -1;
 return (int)(off/sizeof(gentity_t));
}
static uint64_t Cod1PlayerLifeNext(uint64_t*counter){
 if(cod1PlayerLifeExhausted)return 0;
 if(*counter==UINT64_MAX){cod1PlayerLifeExhausted=1;memset(cod1PlayerLife,0,sizeof(cod1PlayerLife));return 0;}
 return ++*counter;
}
static int Cod1PlayerLifeRefEqual(const GscEntityRef*a,const GscEntityRef*b){
 return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;
}
static int Cod1PlayerLifeDomain(int slot){
 return !cod1PlayerLifeExhausted&&slot>=0&&slot<MAX_CLIENTS&&level.clients==g_clients&&
  level.maxclients>0&&level.maxclients<=MAX_CLIENTS&&slot<level.maxclients&&
  G_Cod1MapEntities()&&g_gametype.integer==GT_SINGLE_PLAYER&&G_Cod1EntityMapEpoch()&&
  !level.spawning&&!level.restarted;
}
void G_Cod1PlayerLifetimeRetire(gentity_t*e){
 int slot=Cod1PlayerLifeSlot(e);if(slot>=0)memset(cod1PlayerLife+slot,0,sizeof(cod1PlayerLife[slot]));
}
void G_Cod1PlayerLifetimeMapReset(void){
 /* Counter history/exhaustion are GAME-module-local and NEVER reset here.
  * All receipt consumers are private to that same module incarnation. */
 memset(cod1PlayerLife,0,sizeof(cod1PlayerLife));
}
void G_Cod1PlayerLifetimeActivity(gentity_t*e){
 int slot=Cod1PlayerLifeSlot(e);C1PlayerLife*r;uint64_t serial;
 if(slot<0)return;r=cod1PlayerLife+slot;
 if(!r->pending&&!r->receipt.completion)return;
 serial=Cod1PlayerLifeNext(&cod1PlayerLifeActivity);if(!serial)return;
 r->activity=serial;
}
/* An expected real G_InitGentity birth may retire the previous allocation
 * without erasing its private Connect/Begin transaction. A second birth, any
 * ordinary retirement or a nested begin cancels that transaction forever. */
void G_Cod1PlayerLifetimeBeforeBirth(gentity_t*e,const GscEntityRef*previous){
 int slot=Cod1PlayerLifeSlot(e),captured;C1PlayerLife*r;GscEntityRef current;
 if(slot<0)return;r=cod1PlayerLife+slot;
 captured=G_Cod1EntityCapture(e,&current);
 if(!Cod1PlayerLifeDomain(slot)||!r->pending||!r->expect_birth||r->in_birth||r->birth_done||
    r->epoch!=G_Cod1EntityMapEpoch()||!previous||previous->epoch!=r->epoch||previous->slot!=(uint32_t)slot||
    previous->generation==UINT32_MAX||(captured?!Cod1PlayerLifeRefEqual(previous,&current):previous->generation!=0)){
  G_Cod1PlayerLifetimeRetire(e);return;
 }
 r->previous_generation=previous->generation;
 r->expect_birth=0;r->in_birth=1;G_Cod1PlayerLifetimeActivity(e);
}
void G_Cod1PlayerLifetimeAfterBirth(gentity_t*e){
 int slot=Cod1PlayerLifeSlot(e);C1PlayerLife*r;GscEntityRef ref;
 if(slot<0)return;r=cod1PlayerLife+slot;
 if(!r->pending||!r->in_birth)return;
 if(!Cod1PlayerLifeDomain(slot)||r->epoch!=G_Cod1EntityMapEpoch()||!G_Cod1EntityCapture(e,&ref)||
    ref.epoch!=r->epoch||ref.slot!=(uint32_t)slot||ref.generation!=r->previous_generation+1u){G_Cod1PlayerLifetimeRetire(e);return;}
 r->born=ref;r->in_birth=0;r->birth_done=1;
}
static uint64_t Cod1PlayerLifeBegin(gentity_t*e){
 int slot=Cod1PlayerLifeSlot(e);C1PlayerLife*r;uint64_t token,activity;
 G_Cod1PlayerLifetimeRetire(e);
 if(!Cod1PlayerLifeDomain(slot))return 0;
 token=Cod1PlayerLifeNext(&cod1PlayerLifeTransaction);activity=Cod1PlayerLifeNext(&cod1PlayerLifeActivity);
 if(!token||!activity)return 0;r=cod1PlayerLife+slot;
 r->pending=token;r->epoch=G_Cod1EntityMapEpoch();r->client=level.clients+slot;r->activity=activity;
 return token;
}
static void Cod1PlayerLifeExpectBirth(gentity_t*e,uint64_t token){
 int slot=Cod1PlayerLifeSlot(e);C1PlayerLife*r;
 if(slot<0)return;r=cod1PlayerLife+slot;
 if(!token||!Cod1PlayerLifeDomain(slot)||r->pending!=token||r->epoch!=G_Cod1EntityMapEpoch()||
    r->expect_birth||r->in_birth||r->birth_done){G_Cod1PlayerLifetimeRetire(e);return;}
 r->expect_birth=1;
}
static int Cod1PlayerLifeBound(gentity_t*e,C1PlayerLife*r,int slot){
 return Cod1PlayerLifeDomain(slot)&&r->pending&&r->bound&&r->birth_done&&!r->in_birth&&
  r->epoch==G_Cod1EntityMapEpoch()&&r->client==level.clients+slot&&e->client==r->client&&
  G_Cod1EntitySameAllocation(&r->born);
}
static void Cod1PlayerLifeBind(gentity_t*e,uint64_t token){
 int slot=Cod1PlayerLifeSlot(e);C1PlayerLife*r;
 if(slot<0)return;r=cod1PlayerLife+slot;
 if(!token||!Cod1PlayerLifeDomain(slot)||r->pending!=token||!r->birth_done||r->in_birth||r->expect_birth||
    r->epoch!=G_Cod1EntityMapEpoch()||r->client!=level.clients+slot||e->client!=r->client||
    !G_Cod1EntitySameAllocation(&r->born)){G_Cod1PlayerLifetimeRetire(e);return;}
 r->bound=1;
}
/* 14800 owns the local entity and its Sentient. This transaction crosses
 * ClientConnect -> ClientBegin. No VM, link or completed-player authority is
 * implied by a connection. An ordinary rebirth invalidates the transaction. */
int G_Cod1PlayerLifetimeConnecting(const GscEntityRef*ref){
    C1PlayerLife*r=cod1PlayerLife;
    return ref==&r->born && r->connecting && !r->connection && !r->beginEntered &&
        !r->spawn_entered && !r->spawn_returned && !r->receipt.completion &&
        Cod1PlayerLifeBound(g_entities,r,0) && r->client->pers.connected==CON_CONNECTING;
}
static int Cod1PlayerLifeConnect(gentity_t*e){
    uint64_t token,serial;
    C1PlayerLife*r=cod1PlayerLife;
    if(e!=g_entities || !Cod1PlayerLifeDomain(0) || e->client!=level.clients ||
       e->client->pers.connected!=CON_CONNECTING || e->inuse || e->r.linked ||
       (e->r.svFlags&(SVF_BOT|SVF_CASTAI)))return 0;
    token=Cod1PlayerLifeBegin(e);
    if(!token)return 0;
    Cod1PlayerLifeExpectBirth(e,token);
    G_InitGentity(e);
    Cod1PlayerLifeBind(e,token);
    if(!Cod1PlayerLifeBound(e,r,0) || r->pending!=token)return 0;
    r->connecting=1;
    serial=G_Cod1PlayerSentientConnect(&r->born);
    r->connecting=0;
    if(!serial || r->pending!=token || !Cod1PlayerLifeBound(e,r,0))return 0;
    r->connection=serial;
    return 1;
}
static int Cod1PlayerLifeBeginCurrent(gentity_t*e,uint64_t token){
    C1PlayerLife*r=cod1PlayerLife;
    return e==g_entities && token && token==r->pending && !r->connecting && r->beginEntered &&
        !r->spawn_entered && !r->spawn_returned && Cod1PlayerLifeBound(e,r,0) &&
        G_Cod1PlayerSentientCurrent(&r->born,r->connection);
}
static uint64_t Cod1PlayerLifeContinue(gentity_t*e){
    C1PlayerLife*r=cod1PlayerLife;
    if(e!=g_entities || !Cod1PlayerLifeDomain(0) || e->client!=level.clients ||
       e->client!=r->client || r->connecting || !r->connection ||
       !G_Cod1PlayerSentientCurrent(&r->born,r->connection))return 0;
    if(r->pending){
        if(r->beginEntered || e->client->pers.connected!=CON_CONNECTING)return 0;
    }else{
        /* A second Begin on the same connection uses its existing birth.
         * The completed spawn must still be the one being replaced. */
        GscEntityRef born=r->born;
        uint64_t serial=r->connection;
        if(!r->receipt.completion || !Cod1PlayerLifeRefEqual(&born,&r->receipt.entity) ||
           e->client->pers.connected!=CON_CONNECTED ||
           e->client->ps.persistant[PERS_SPAWN_COUNT]!=r->receipt.spawn_count ||
           !Cod1PlayerLifeBegin(e))return 0;
        r->born=born;r->birth_done=1;r->connection=serial;
        Cod1PlayerLifeBind(e,r->pending);
    }
    r->beginEntered=1;
    return Cod1PlayerLifeBeginCurrent(e,r->pending)?r->pending:0;
}
static uint64_t Cod1PlayerLifeSpawnEntered(gentity_t*e){
 int slot=Cod1PlayerLifeSlot(e),count;C1PlayerLife*r;uint64_t token;
 if(slot<0)return 0;r=cod1PlayerLife+slot;
 if((r->connection&&!r->beginEntered)||!Cod1PlayerLifeBound(e,r,slot)||r->spawn_entered||r->spawn_returned){G_Cod1PlayerLifetimeRetire(e);return 0;}
 count=e->client->ps.persistant[PERS_SPAWN_COUNT];
 if(count<0||count==INT_MAX){G_Cod1PlayerLifetimeRetire(e);return 0;}
 token=r->pending;r->expected_spawn=count+1;r->spawn_entered=1;G_Cod1PlayerLifetimeActivity(e);
 return cod1PlayerLifeExhausted?0:token;
}
static void Cod1PlayerLifeSpawnReturned(gentity_t*e,uint64_t token){
 int slot=Cod1PlayerLifeSlot(e);C1PlayerLife*r;
 if(slot<0)return;r=cod1PlayerLife+slot;
 if(!token||!Cod1PlayerLifeBound(e,r,slot)||r->pending!=token||!r->spawn_entered||r->spawn_returned||
    e->client->ps.persistant[PERS_SPAWN_COUNT]!=r->expected_spawn){G_Cod1PlayerLifetimeRetire(e);return;}
 r->spawn_returned=1;G_Cod1PlayerLifetimeActivity(e);
}
static int Cod1PlayerLifeSelection(const gentity_t*e,int slot){
 const gclient_t*c=e->client;
 return c==level.clients+slot&&c->pers.connected==CON_CONNECTED&&
  !(e->r.svFlags&(SVF_CASTAI|SVF_BOT))&&!e->aiCharacter&&!e->aiAttributes&&!e->AIScript_AlertEntity&&
  !e->aiInactive&&!c->ps.aiChar&&(!e->aiName||!strcmp(e->aiName,"player"));
}
static int Cod1PlayerLifeNormal(const gentity_t*e,int slot){
 return Cod1PlayerLifeSelection(e,slot)&&e->client->sess.sessionTeam!=TEAM_SPECTATOR&&
  e->client->ps.pm_type==PM_NORMAL&&e->health>0&&e->r.linked&&e->s.eType==ET_PLAYER;
}
static void Cod1PlayerLifeComplete(gentity_t*e,uint64_t token){
 int slot=Cod1PlayerLifeSlot(e);C1PlayerLife*r;uint64_t completed,activity;cod1PlayerLifetime_t result;
 if(slot<0)return;r=cod1PlayerLife+slot;
 if(!token||!Cod1PlayerLifeBound(e,r,slot)||r->pending!=token||!r->spawn_entered||!r->spawn_returned||
    !Cod1PlayerLifeNormal(e,slot)||e->client->ps.persistant[PERS_SPAWN_COUNT]!=r->expected_spawn){G_Cod1PlayerLifetimeRetire(e);return;}
 completed=Cod1PlayerLifeNext(&cod1PlayerLifeCompletion);activity=Cod1PlayerLifeNext(&cod1PlayerLifeActivity);
 if(!completed||!activity)return;
 memset(&result,0,sizeof(result));result.entity=r->born;result.completion=completed;result.activity=activity;
 result.spawn_count=r->expected_spawn;result.completed_time=level.time;
 r->pending=0;r->activity=activity;r->receipt=result;
 if(r->link.revision)G_Cod1EntityLinkPlayerBorn(&r->born);
}
static C1PlayerLife*Cod1PlayerLifeCompleted(const GscEntityRef*ref){
 C1PlayerLife*r;gentity_t*e;int slot;
 if(!ref||ref->slot>=MAX_CLIENTS)return NULL;slot=(int)ref->slot;r=cod1PlayerLife+slot;
 if(!r->receipt.completion||!Cod1PlayerLifeRefEqual(ref,&r->receipt.entity))return NULL;
 e=g_entities+slot;
 if(!Cod1PlayerLifeDomain(slot)||r->pending||!G_Cod1EntitySameAllocation(ref)||r->client!=level.clients+slot||
    e->client!=r->client||!Cod1PlayerLifeSelection(e,slot)||e->client->ps.persistant[PERS_SPAWN_COUNT]!=r->receipt.spawn_count){
  /* An observed broken lifetime cannot revive after bytes are restored. */
  G_Cod1PlayerLifetimeRetire(e);return NULL;
 }
 return r;
}
/* A second reservation can have the same entity generation. Require the
 * actual connection that owns the completed spawn, even for a field read. */
int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*ref,uint64_t serial){
    C1PlayerLife *r;
    if(!ref || !serial || ref->slot)return 0;
    r=Cod1PlayerLifeCompleted(ref);
    return r && r->connection==serial && G_Cod1PlayerSentientCurrent(ref,serial);
}
int G_Cod1PlayerLifetimeRead(const GscEntityRef*input,cod1PlayerLifetime_t*out){
 GscEntityRef ref;C1PlayerLife*r;
 if(!input||!out||G_Cod1EntityStorageProtected(out,sizeof(*out))||G_Cod1PlayerLifetimePrivate(out,sizeof(*out))||
    Cod1PlayerLifeOverlap(out,sizeof(*out),g_entities,sizeof(gentity_t)*MAX_GENTITIES)||
    Cod1PlayerLifeOverlap(out,sizeof(*out),g_clients,sizeof(gclient_t)*MAX_CLIENTS)||
    Cod1PlayerLifeOverlap(out,sizeof(*out),&level,sizeof(level)))return 0;
 ref=*input;r=Cod1PlayerLifeCompleted(&ref);if(!r)return 0;*out=r->receipt;return 1;
}
/* No caller-provided destination is accepted here. Keep the public
 * pointer API's overlap guards and use the same retirement check. */
cod1PlayerLifetime_t G_Cod1PlayerLifetimeValue(const GscEntityRef*input){
 GscEntityRef ref;C1PlayerLife*r;cod1PlayerLifetime_t empty;
 if(input){
  ref=*input;r=Cod1PlayerLifeCompleted(&ref);
  if(r)return r->receipt;
 }
 memset(&empty,0,sizeof(empty));return empty;
}
gentity_t *G_Cod1CompletedLocalPlayer( void ) {
 GscEntityRef ref;

 if ( !G_Cod1EntityCapture( &g_entities[0], &ref ) || !Cod1PlayerLifeCompleted( &ref ) ) {
  return NULL;
 }
 return &g_entities[0];
}
int G_Cod1PlayerLifetimeSameCompleted(const cod1PlayerLifetime_t*input){
 cod1PlayerLifetime_t q;C1PlayerLife*r;
 if(!input)return 0;q=*input;r=Cod1PlayerLifeCompleted(&q.entity);
 return r&&q.completion==r->receipt.completion&&q.activity==r->receipt.activity&&
  q.spawn_count==r->receipt.spawn_count&&q.completed_time==r->receipt.completed_time;
}
/* GAME-only player fields. The projection is a copy of the exact committed
 * record. A callback retiring this spawn cannot write through its old token. */
int G_Cod1PlayerShockCommit(const cod1PlayerLifetime_t*input,int now,int index,int ms,cod1PlayerShock_t*out){
 cod1PlayerLifetime_t life;
 C1PlayerLife*r;
 if(!input||!out||index<0||index>=16||now<0||now!=level.time||ms<0||ms>60000||(!index&&ms)||
    G_Cod1PlayerLifetimePrivate(input,sizeof(*input))||G_Cod1PlayerLifetimePrivate(out,sizeof(*out))||
    G_Cod1EntityStorageProtected(out,sizeof(*out))||
    Cod1PlayerLifeOverlap(out,sizeof(*out),input,sizeof(*input))||
    Cod1PlayerLifeOverlap(out,sizeof(*out),g_entities,sizeof(gentity_t)*MAX_GENTITIES)||
    Cod1PlayerLifeOverlap(out,sizeof(*out),g_clients,sizeof(gclient_t)*MAX_CLIENTS)||
    Cod1PlayerLifeOverlap(out,sizeof(*out),&level,sizeof(level)))return 0;
 life=*input;
 if(!G_Cod1PlayerLifetimeSameCompleted(&life))return 0;
 r=cod1PlayerLife+life.entity.slot;
 r->shock.index=index;r->shock.start=index?now:0;r->shock.duration=ms;
 *out=r->shock;
 return 1;
}
static void Cod1BeginEventComplete(gentity_t *player,gentity_t *event){
 GscEntityRef ref;cod1PlayerLifetime_t current;
 if(player!=g_entities)return;
 memset(&cod1BeginEvent,0,sizeof(cod1BeginEvent));
 if(!event||!G_Cod1EntityCapture(player,&ref)||!G_Cod1PlayerLifetimeRead(&ref,&current)||
    !G_Cod1EntityCapture(event,&ref)||event->s.eType!=ET_EVENTS+EV_PLAYER_TELEPORT_IN||
    event->eventTime!=level.time||event->s.clientNum!=0)return;
 cod1BeginEvent=ref;cod1BeginEventPlayer=current;
}
/* RTCW allocates a transient entity solely to deliver the entry event.
 * Only this exact allocation and its completed client may be omitted
 * from the original startup node scan. Other temp events are unrelated. */
int G_Cod1StartupPlayerEvent(const GscEntityRef *ref){
 cod1PlayerLifetime_t current;gentity_t *e;
 if(!ref||ref->epoch!=cod1BeginEvent.epoch||ref->slot!=cod1BeginEvent.slot||
    ref->generation!=cod1BeginEvent.generation||!G_Cod1EntitySameAllocation(ref)||
    !G_Cod1StartupPlayerPath(&cod1BeginEventPlayer.entity,&current)||
    current.completion!=cod1BeginEventPlayer.completion)return 0;
 e=g_entities+ref->slot;
 return e->s.eType==ET_EVENTS+EV_PLAYER_TELEPORT_IN&&e->s.clientNum==0&&e->freeAfterEvent&&
  e->eventTime==current.completed_time&&e->r.eventTime==e->eventTime&&!e->r.contents&&!e->client;
}
int G_Cod1PlayerLifetimeUnadvanced(const cod1PlayerLifetime_t*input){
 cod1PlayerLifetime_t q;
 if(!input)return 0;q=*input;
 return G_Cod1PlayerLifetimeSameCompleted(&q)&&cod1PlayerLife[q.entity.slot].activity==q.activity;
}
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
    e->client->ps.cod1LinkMode=0;
    memset(e->client->ps.cod1LinkAngles,0,sizeof(e->client->ps.cod1LinkAngles));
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

int G_Cod1PlayerLinkScale(const GscEntityRef *ref,const float *scale) {
    C1PlayerLinkRead read;
    if(!ref || G_Cod1PlayerLifetimePrivate(ref,sizeof(*ref)) ||
       (scale && G_Cod1PlayerLifetimePrivate(scale,3*sizeof(float))) ||
       !G_Cod1PlayerLinkReady(ref) || !Cod1LinkPlayerRead(ref,&read) ||
       read.revision>=UINT64_MAX-1)return 0;
    return Cod1LinkPlayerScale(&read,scale);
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
    memcpy(prior.accumulated,r->client->ps.cod1LinkAngles,sizeof(prior.accumulated));
    if(!C1EL_Player(world,height,r->link.scale,&prior,&next))return 0;
    memcpy(r->link.previous,next.previous,sizeof(next.previous));
    memcpy(r->client->ps.cod1LinkAngles,next.accumulated,sizeof(next.accumulated));
    ++r->link.revision;
    memcpy(position,next.position,sizeof(next.position));
    return 1;
}

/* Suppressing the user's input must not switch a live native player to
 * the legacy movement format. ClientSpawn runs its first command between
 * creation of the link history and completion of the spawn transaction.
 * This check cannot grant a completed lifetime or permit a link read. */
int G_Cod1PlayerPauseMovement(gentity_t *e) {
    int slot=Cod1PlayerLifeSlot(e);
    C1PlayerLife *r;
    if(slot<0 || g_reloading.integer!=RELOAD_SAVEGAME ||
       !Cod1PlayerLifeDomain(slot) || !e->client ||
       !Cod1PlayerLifeSelection(e,slot) ||
       e->client->sess.sessionTeam==TEAM_SPECTATOR ||
       e->client->cameraPortal || e->client->noclip)return 0;
    r=cod1PlayerLife+slot;
    if(!r->link.revision)return 0;
    /* The death fade also suppresses input. The verified passenger
     * command must keep its stance format until the link is released.
     * No action, requested direction or pending spawn is restored. */
    if(e->client->ps.pm_type==PM_DEAD)
        return !slot&&e->inuse&&!r->pending&&e->health<=0&&
            e->client->ps.stats[STAT_HEALTH]<=0&&e->client->ps.cod1LinkMode==C1LINK_DEAD_BOUND&&
            Cod1PlayerLifeCompleted(&r->born)==r&&G_Cod1EntityLinkPlayerBound(&r->born);
    if(e->client->ps.pm_type!=PM_NORMAL || e->health<=0 ||
       e->client->ps.stats[STAT_HEALTH]<=0)return 0;
    if(!r->pending)return Cod1PlayerLifeCompleted(&r->born)==r;
    return Cod1PlayerLifeBound(e,r,slot) && r->spawn_entered && !r->spawn_returned &&
        e->client->ps.persistant[PERS_SPAWN_COUNT]==r->expected_spawn;
}

/* A server command cannot infer a link from restored PS bytes. */
int G_Cod1PlayerLinkInput(gentity_t *e) {
    int slot=Cod1PlayerLifeSlot(e);
    C1PlayerLife *r;
    C1PlayerLinkRead read;
    int linked;
    if(slot<0 || !e->client)return 1;
    r=cod1PlayerLife+slot;
    if(!r->receipt.completion || !r->link.revision ||
       !Cod1LinkPlayerRead(&r->born,&read)){
        /* Normal AI and the pre-completion spawn path have no player
         * binding. A failed lifetime must not turn a bound command free. */
        if(e->client->ps.cod1LinkMode==C1LINK_BOUND ||
           e->client->ps.cod1LinkMode==C1LINK_DEAD_BOUND)return 0;
        return !G_Cod1PlayerLinkOccupied(slot);
    }
    linked=G_Cod1EntityLinkPlayerBound(&read.entity);
    if(linked!=G_Cod1PlayerLinkOccupied(slot) || !Cod1LinkPlayerCurrent(&read))return 0;
    e->client->ps.cod1LinkMode=Cod1LinkInputMode(e->client->noclip,0,
        e->client->ps.stats[STAT_HEALTH],linked);
    return 1;
}

/* The stack record survives one synchronous call only. It never crosses
 * the VM, a save record or a snapshot. PS mode alone cannot mint it. */
typedef struct {
    C1PlayerLinkRead life;
    cod1CommandEdge_t edge;
    int health,mode,frozen;
    pmove_t *move;
    playerState_t *ps;
} C1CommandRead;
static int Cod1CommandCurrent(void *opaque){
    const C1CommandRead *read=opaque;
    C1PlayerLife *r=Cod1LinkPlayerCurrent(&read->life);
    cod1CommandEdge_t live;
    if(!r || r->client->noclip || read->move->ps!=read->ps ||
       read->ps!=&r->client->ps || read->ps->clientNum!=(int)read->life.entity.slot ||
       read->ps->pm_type!=(read->frozen?PM_FREEZE:(read->health>0?PM_NORMAL:PM_DEAD)) ||
       read->ps->stats[STAT_HEALTH]!=read->health || read->ps->cod1LinkMode!=read->mode ||
       !G_Cod1PlayerLinkEdge(&read->life.entity,&live))return 0;
    if(read->frozen){
        const usercmd_t *cmd=&read->move->cmd;
        /* ClientThink suppresses the complete command during a camera
         * or mission fade. A frozen PS alone cannot authorize this path. */
        if((!r->client->cameraPortal &&
            !(g_reloading.integer&(RELOAD_NEXTMAP_WAITING|RELOAD_ENDGAME))) ||
           cmd->forwardmove || cmd->rightmove || cmd->upmove ||
           cmd->buttons || cmd->wbuttons || cmd->wolfkick)return 0;
    }
    return Cod1PlayerLifeRefEqual(&live.parent,&read->edge.parent) &&
           live.binding==read->edge.binding && live.revision==read->edge.revision;
}
extern int PM_Cod1BoundRun(pmove_t *,int (*)(void *),void *);
#include "g_cod1_player_trail.h"
static c1TrailOwner_t cod1TrailOwner;
extern vmCvar_t g_playerTrailTime;
static uint64_t cod1TrailConnection,cod1TrailCompletion;
static int Cod1PlayerTrailRecord(const C1PlayerLife*r,const GscEntityRef*ref,const playerState_t*ps){
    if(!r->connection||!r->receipt.completion||!Cod1PlayerLifeRefEqual(ref,&r->receipt.entity))return 0;
    if(cod1TrailConnection!=r->connection||cod1TrailCompletion!=r->receipt.completion){
        cod1TrailOwner.epoch=0;
        cod1TrailConnection=r->connection;
        cod1TrailCompletion=r->receipt.completion;
    }
    if(ps->pm_type==PM_DEAD&&(!G_Cod1DeadPlayer(g_entities+ref->slot)||
       ps->stats[STAT_HEALTH]>0||g_entities[ref->slot].health>0))return 0;
    return C1TrailAdvance(&cod1TrailOwner,ref->epoch,level.time,g_playerTrailTime.integer,
                          g_entities[ref->slot].r.currentOrigin,ps,
                          ps->cod1LinkMode==C1LINK_DEAD_BOUND)>=0;
}

/* 863D records the eye on command completion before the new origin is
 * linked. The bound movement path already does so inside its transaction. */
int G_Cod1PlayerFreeTrail(gentity_t*e,int previous){
    C1PlayerLife*r=cod1PlayerLife;
    const playerState_t*ps;
    if(e!=g_entities||!e->client||!r->receipt.completion)return 1;
    ps=&e->client->ps;
    if(ps->commandTime==previous||ps->cod1LinkMode==C1LINK_BOUND||
       ps->cod1LinkMode==C1LINK_DEAD_BOUND)return 1;
    if(!Cod1PlayerLifeCompleted(&r->born))return 0;
    /* A camera or the changelevel fade can consume a command with
     * PM_FREEZE. Pmove retires the free stance in this case. Keep the
     * last physical eye samples until movement resumes or the map ends. */
    if(ps->pm_type==PM_FREEZE&&(e->client->cameraPortal||
       (g_reloading.integer&(RELOAD_NEXTMAP_WAITING|RELOAD_ENDGAME))))return 1;
    return Cod1PlayerTrailRecord(r,&r->born,ps);
}

int G_Cod1PlayerTrailPrevious(const GscEntityRef*ref,uint64_t serial,float eye[3],int*stamp){
    return G_Cod1PlayerLifetimeOwnsSentient(ref,serial)&&serial==cod1TrailConnection&&
        cod1PlayerLife[0].receipt.completion==cod1TrailCompletion&&
        C1TrailPrevious(&cod1TrailOwner,ref->epoch,eye,stamp);
}

int G_Cod1LinkCommand(pmove_t *move){
    int initial;
    C1CommandRead read;
    C1PlayerLife *r;
    int slot,status;
    if(!move || !move->ps || (slot=move->ps->clientNum)<0 ||
       slot>=MAX_CLIENTS || !level.clients || slot>=level.maxclients ||
       move->ps!=&level.clients[slot].ps)return -1;
    r=cod1PlayerLife+slot;
    if(!Cod1LinkPlayerRead(&r->born,&read.life) ||
       !G_Cod1PlayerLinkEdge(&read.life.entity,&read.edge))return -1;
    read.move=move;read.ps=move->ps;
    read.health=read.ps->stats[STAT_HEALTH];
    read.mode=Cod1LinkInputMode(0,0,read.health,1);
    read.frozen=read.ps->pm_type==PM_FREEZE;
    if(!Cod1CommandCurrent(&read))return -1;
    initial=read.ps->commandTime;
    status=PM_Cod1BoundRun(move,Cod1CommandCurrent,&read);
    if(status)return status;
    if(!Cod1CommandCurrent(&read))return -3;
    /* Command end precedes entity packing. Origin belongs to the last
     * link. Eye height already includes this command's posture change. */
    if(!read.frozen && read.ps->commandTime!=initial &&
       !Cod1PlayerTrailRecord(r,&read.life.entity,read.ps))
        return -3;
    return 0;
}

/* GAME 158C0 -> 14270 is a player method. The ordinary origin field
 * (38980) writes a stationary trajectory and only relinks a linked entity.
 * Inputs and GAME coordinates differ by the player hull's feet offset. */
int G_Cod1PlayerSetOrigin(const GscEntityRef *ref,const float *origin,int method) {
    C1PlayerLinkRead read;
    C1PlayerLife *r;
    gentity_t *e=g_entities;
    playerState_t *ps;
    vec3_t position;
    if(!ref || ref->slot || !origin || (method!=0 && method!=1) ||
       G_Cod1PlayerLifetimePrivate(ref,sizeof(*ref)) ||
       G_Cod1PlayerLifetimePrivate(origin,sizeof(position)) ||
       !G_Cod1PlayerLinkReady(ref) || !Cod1LinkPlayerRead(ref,&read) ||
       !(r=Cod1LinkPlayerCurrent(&read)))return 0;
    ps=&r->client->ps;
    if(ps->clientNum!=0 || !C1EL_Finite(origin,3))return 0;
    memcpy(position,origin,sizeof(position));
    if(method){
        /* Retail first stores binary32 z+1 at the feet. */
        volatile float raised=position[2]+1.0f;
        position[2]=raised;
    }
    position[2]-=ps->mins[2];
    if(!isfinite(position[2]))return 0;
    /* Invalidate an in-flight PMove/tail observation, never detach, reset
     * the input clock, consume a command or manufacture a trail sample. */
    G_Cod1PlayerLifetimeActivity(e);
    if(!r->activity || r->activity==read.activity)return 0;
    read.activity=r->activity;
    if(method){
        memcpy(ps->origin,position,sizeof(position));
        ps->eFlags^=EF_TELEPORT_BIT;
        /* 018C0 preserves fractional position and angles. No link syscall. */
        BG_PlayerStateToEntityState(ps,&e->s,qfalse);
        memcpy(e->r.currentOrigin,ps->origin,sizeof(position));
        return 1;
    }
    G_SetOrigin(e,position);
    if(!e->r.linked)return 1;
    trap_LinkEntity(e);
    return Cod1LinkPlayerCurrent(&read) && G_Cod1PlayerLinkReady(&read.entity) &&
        e->r.linked && !memcmp(e->r.currentOrigin,position,sizeof(position)) &&
        e->s.pos.trType==TR_STATIONARY && !memcmp(e->s.pos.trBase,position,sizeof(position));
}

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
    float height,feet,prior[3],position[3],angles[3];
    trajectory_t trajectory;
} C1PlayerTail;

static int Cod1PlayerTailCurrent(const C1PlayerTail *t) {
    C1PlayerLife *r=Cod1LinkPlayerCurrent(&t->read);
    const playerState_t *ps;
    if(!r || r->client->ps.cod1LinkMode!=t->mode || r->client->noclip ||
       t->turn!=G_Cod1LinkReadStamp(&t->read.entity))return 0;
    ps=&r->client->ps;
    return ps->stats[STAT_HEALTH]==t->health && ps->cod1EyeTarget==t->target &&
        ps->cod1EyeHeight==t->height && ps->mins[2]==t->feet &&
        !memcmp(ps->cod1LinkAngles,t->angles,sizeof(t->angles)) &&
        !memcmp(ps->origin,t->prior,sizeof(t->prior));
}

static int Cod1PlayerTailPublish(void *context,const float world[12]) {
    C1PlayerTail *t=context;
    gentity_t *e=g_entities+t->read.entity.slot;
    if(!Cod1PlayerTailCurrent(t) ||
       !Cod1LinkPlayerApply(&t->read,world,t->height,t->position))return 0;
    ++t->read.revision;
    memcpy(t->angles,e->client->ps.cod1LinkAngles,sizeof(t->angles));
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
    if(!e->client || r->client!=e->client || e->client!=level.clients+slot)return 0;
    linked=G_Cod1EntityLinkPlayerBound(&r->born);
    if(!linked && r->client->ps.cod1LinkMode!=C1LINK_BOUND && r->client->ps.cod1LinkMode!=C1LINK_DEAD_BOUND)return 1;
    if(!Cod1LinkPlayerRead(&r->born,&t.read) ||
       !(t.turn=G_Cod1LinkReadStamp(&t.read.entity)))return 0;
    ps=&e->client->ps;
    t.health=ps->stats[STAT_HEALTH];
    /* The current port has no independent UFO flag. */
    t.mode=Cod1LinkTailMode(r->client->ps.cod1LinkMode,e->client->noclip,0,t.health,linked,&sample);
    if(!sample){r->client->ps.cod1LinkMode=t.mode;return 1;}
    t.height=ps->cod1EyeHeight;t.target=ps->cod1EyeTarget;t.feet=ps->mins[2];
    if(!t.target || !isfinite(t.height) || !isfinite(t.feet))return 0;
    memcpy(t.angles,ps->cod1LinkAngles,sizeof(t.angles));
    memcpy(t.prior,ps->origin,sizeof(t.prior));
    r->client->ps.cod1LinkMode=t.mode;
    if(!G_Cod1EntityLinkPlayerVisit(&t.read.entity,t.turn,Cod1PlayerTailPublish,&t) ||
       !Cod1PlayerTailCurrent(&t) || !e->r.linked ||
       memcmp(&e->s.pos,&t.trajectory,sizeof(t.trajectory)) ||
       memcmp(e->r.currentOrigin,t.position,sizeof(t.position)))return 0;
    memcpy(ps->origin,t.position,sizeof(t.position));
    return 1;
}
#endif
