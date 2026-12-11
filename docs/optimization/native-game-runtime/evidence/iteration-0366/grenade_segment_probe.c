#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_gsc_event_payload.h"
#include "g_cod1_trigger_queue.h"
#include <assert.h>

enum { SHOT=99 };
gentity_t g_entities[MAX_GENTITIES];
level_locals_t level;
static uint32_t generations[MAX_GENTITIES];
#include "native_vector_compare.inc"
#include "native_damage_segment.inc"

typedef struct {
    int slot, marked, trigger, contact, flags, threshold, accumulate, health, due, mode;
    float wait, random;
} Spec;
static Spec specs[8], *pending;
static unsigned size,areas,exact,notified,queued,freed;
static int control, printing;
static C1TQ queue;
static const vec3_t start={30,5,-11},end={3,21,-4};

int G_Cod1EntityCapture(const gentity_t *entity,GscEntityRef *out) {
    unsigned slot=(unsigned)(entity-g_entities);
    if (slot>=MAX_GENTITIES || !generations[slot] || !entity->inuse)
        return 0;
    *out=(GscEntityRef){79,slot,generations[slot]};
    return 1;
}
int G_Cod1EntitySameAllocation(const GscEntityRef *ref) {
    return ref && ref->epoch==79 && ref->slot<MAX_GENTITIES && g_entities[ref->slot].inuse &&
        ref->generation && generations[ref->slot]==ref->generation;
}
static int Current(void *unused) { (void)unused; return 1; }
static int Live(void *unused,const GscEntityRef *ref) { (void)unused; return G_Cod1EntitySameAllocation(ref); }
static int QueueNotify(void *unused,const C1TQRecord *row) { (void)unused; (void)row; assert(0); return 0; }

int G_Cod1NativeTriggerQueueOffer(const GscEntityRef *trigger,const GscEntityRef *shot) {
    C1TQHost host={NULL,Current,Live,QueueNotify,NULL,NULL};
    assert(shot->slot==SHOT && G_Cod1EntitySameAllocation(shot) && G_Cod1EntitySameAllocation(trigger));
    assert(C1TQ_Offer(&queue,trigger,shot,&host));
    ++queued;
    if (printing) printf("queue %u %u\n",trigger->slot,shot->slot);
    return 1;
}

int trap_Cod1SpatialArea(const cod1SpatialAreaQuery_t *area,int *slots,int cap,int *count) {
    unsigned i;
    assert(area->version==COD1_SPATIAL_VERSION && area->bytes==sizeof(*area) && cap==MAX_GENTITIES);
    assert(area->contentsMask==CONTENTS_TRIGGER);
    assert(area->mins[0]==3 && area->mins[1]==5 && area->mins[2]==-11);
    assert(area->maxs[0]==30 && area->maxs[1]==21 && area->maxs[2]==-4);
    ++areas;
    if (printing) printf("area %.0f %.0f %.0f %.0f %.0f %.0f\n",area->mins[0],area->mins[1],
        area->mins[2],area->maxs[0],area->maxs[1],area->maxs[2]);
    for (i=0;i<size;++i)
        slots[i]=specs[i].slot;
    *count=(int)size;
    if (control==1) ++generations[SHOT];
    return COD1_SPATIAL_OK;
}

void trap_TraceUseEntity(trace_t *hit,const vec3_t a,const vec3_t b,int slot) {
    unsigned i;
    assert(VectorCompare(a,start) && VectorCompare(b,end));
    for (i=0;i<size && specs[i].slot!=slot;++i) {}
    assert(i<size);
    pending=specs+i;
    ++exact;
    if (printing) printf("contact %d\n",slot);
    hit->fraction=pending->contact ? .5f : 1;
}

int G_Cod1GscTestEntityEventWithPayload(gentity_t *entity,const char *event,
    const GscEventValue *values,size_t count,int *awakened) {
    assert(pending && entity==g_entities+pending->slot && !strcmp(event,"damage") && count==2);
    assert(values[0].kind==GSC_EVENT_NUMBER && values[0].number==250);
    assert(values[1].kind==GSC_EVENT_ENTITY && values[1].entity.slot==SHOT &&
        G_Cod1EntitySameAllocation(&values[1].entity));
    *awakened=1;
    ++notified;
    if (printing) printf("damage %d\n",entity->s.number);
    if (control==2) ++generations[specs[1].slot];
    if (control==3) ++generations[SHOT];
    return 1;
}

qboolean G_Cod1RngOwnerReady(void) { return qtrue; }
qboolean G_Cod1RngDraw15(uint32_t *out) {
    *out=8192;
    if (printing) printf("rng %u\n",*out);
    return qtrue;
}
void G_FreeEntity(gentity_t *entity) { ++freed; entity->inuse=qfalse; }
qboolean G_Script_ScriptRun(gentity_t *entity) { (void)entity; assert(0); return qfalse; }
void G_Cod1SpawnPointThink(gentity_t *entity) { (void)entity; assert(0); }
void QDECL G_Error(const char *format,...) { (void)format; abort(); }

#include "native_damage_think.inc"

static GscEntityRef Reset(const Spec *input,unsigned count) {
    unsigned i;
    GscEntityRef shot;
    gentity_t *missile=g_entities+SHOT;

    memset(g_entities,0,sizeof(g_entities));
    memset(generations,0,sizeof(generations));
    memset(nativeDamageTriggers,0,sizeof(nativeDamageTriggers));
    memset(cod1DamageTriggerRefs,0,sizeof(cod1DamageTriggerRefs));
    memset(cod1DamageTriggerOwned,0,sizeof(cod1DamageTriggerOwned));
    memset(grenadeTouchOwner,0,sizeof(grenadeTouchOwner));
    memset(&queue,0,sizeof(queue));
    assert(C1TQ_Bind(&queue,79,91));
    size=count;
    if (count) memcpy(specs,input,count*sizeof(*specs));
    areas=exact=notified=queued=freed=0;
    pending=NULL;
    control=0;
    missile->inuse=qtrue;
    missile->s.number=SHOT;
    missile->s.eType=ET_MISSILE;
    missile->damage=250;
    VectorCopy(end,missile->r.currentOrigin);
    generations[SHOT]=3;
    assert(G_Cod1EntityCapture(missile,&shot));
    level.time=550;

    for (i=0;i<count;++i) {
        const Spec *s=input+i;
        const int slot=s->slot;
        gentity_t *receiver=g_entities+slot;
        receiver->inuse=qtrue;
        receiver->s.number=slot;
        receiver->s.eType=ET_INVISIBLE;
        receiver->r.bmodel=receiver->r.linked=qtrue;
        receiver->r.contents=CONTENTS_TRIGGER;
        receiver->r.svFlags=SVF_NOCLIENT;
        receiver->s.modelindex=5;
        receiver->classname=s->trigger ? "trigger_damage" : "trigger_multiple";
        receiver->health=s->health ? s->health : 100;
        receiver->spawnflags=s->flags;
        receiver->nextthink=s->due;
        receiver->wait=s->wait;
        receiver->random=s->random;
        generations[slot]=4;
        assert(G_Cod1EntityCapture(receiver,cod1DamageTriggerRefs+slot));
        nativeDamageTriggers[slot]=(cod1NativeDamageTrigger_t){s->threshold,s->accumulate,qtrue,s->mode==9};
        if (s->mode)
            receiver->think=G_Cod1NativeDamageTriggerThink;
        cod1DamageTriggerOwned[slot]=1;
        if (s->marked)
            assert(G_Cod1EnableGrenadeTouchDamage(cod1DamageTriggerRefs+slot));
    }
    return shot;
}

static void Replay(const char *name,const Spec *cases,unsigned n) {
    const GscEntityRef ref=Reset(cases,n);
    unsigned i;
    puts(name);
    printing=1;
    assert(G_Cod1NativeGrenadeSegment(&ref,start,end));
    printing=0;
    assert(queue.count==queued);
    for (i=0;i<size;++i) {
        const int slot=specs[i].slot;
        const gentity_t *receiver=g_entities+slot;
        const int mode=receiver->think ? nativeDamageTriggers[slot].retire ? 9 : 15 : 0;
        printf("receiver %d %d %d %d\n",slot,receiver->nextthink,mode,receiver->health);
    }
    puts("end");
}

int main(void) {
    const Spec two[]={{.slot=125,.trigger=1,.marked=1,.contact=1},{.slot=122,.trigger=1,.marked=1,.contact=1}};
    const Spec ordered[]={
        {.slot=125,.trigger=1,.marked=1,.contact=1},{.slot=122},
        {.slot=123,.trigger=1},{.slot=124,.trigger=1,.marked=1},
        {.slot=121,.trigger=1,.marked=1,.contact=1,.wait=.25f}};
    const Spec filtered[]={
        {.slot=125,.trigger=1,.marked=1,.contact=1,.flags=4},
        {.slot=124,.trigger=1,.marked=1,.contact=1,.threshold=251},
        {.slot=123,.trigger=1,.marked=1,.contact=1,.due=999,.mode=9},
        {.slot=122,.trigger=1,.marked=1,.contact=1,.due=701,.mode=15},
        {.slot=121,.trigger=1,.marked=1,.contact=1,.threshold=250}};
    const Spec accumulated[]={
        {.slot=125,.trigger=1,.marked=1,.contact=1,.accumulate=30000,.health=100},
        {.slot=124,.trigger=1,.marked=1,.contact=1,.accumulate=30000,.health=3000}};
    const Spec varied[]={{.slot=125,.trigger=1,.marked=1,.contact=1,.wait=.5f,.random=.125f}};
    GscEntityRef shot;

    Replay("empty",NULL,0);
    Replay("ordered",ordered,5);
    Replay("filter_threshold_and_pending",filtered,5);
    Replay("accumulated_health",accumulated,2);
    Replay("random_delay",varied,1);

    shot=Reset(two,2);control=1;
    assert(!G_Cod1NativeGrenadeSegment(&shot,start,end) && areas==1 && !exact && !notified && !queued);
    shot=Reset(two,2);control=2;
    assert(G_Cod1NativeGrenadeSegment(&shot,start,end) && exact==1 && notified==1 && queued==1);
    shot=Reset(two,2);control=3;
    assert(!G_Cod1NativeGrenadeSegment(&shot,start,end) && exact==1 && notified==1 && !queued);

    shot=Reset(two,2);
    level.time=16777218;
    assert(G_Cod1NativeGrenadeSegment(&shot,start,end) && queued==2 && g_entities[125].nextthink==16777318);
    level.time=16777317;
    G_RunThink(g_entities+125);
    assert(!freed && g_entities[125].nextthink==16777318);
    ++level.time;
    G_RunThink(g_entities+125);
    assert(freed==1 && !g_entities[125].inuse && g_entities[125].nextthink==0);

    shot=Reset(varied,1);
    assert(G_Cod1NativeGrenadeSegment(&shot,start,end) && g_entities[125].nextthink==987);
    level.time=987;
    G_RunThink(g_entities+125);
    assert(!freed && g_entities[125].inuse && g_entities[125].nextthink==0);
    puts("PASS native segment lifetime refusals, integer deadline, expiry and rearm");
    return 0;
}
