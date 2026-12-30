/* Actual GAME wire import, projectile ray producers and trajectory sampler.
 * The native missile allocation, medium lookup and ENGINE reply are controlled. */
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_native_grenade.h"
#include <assert.h>

gentity_t g_entities[MAX_GENTITIES];
level_locals_t level;
static int (QDECL *syscall)(int,...);
#include "location_import.inc"
#include "location_vector.inc"
#include "location_trajectory.inc"
#include "grenade_ray_support.inc"
#include "candidate-src/src/game/g_cod1_native_grenade_ray.inc"

enum { SLOT=MAX_CLIENTS+13, OWNER=0 };
enum { CLEAR, SIGNED_PART, MALFORMED_PART, MALFORMED_FLAGS,
       RETIRE_ON_MEDIUM, CHANGE_ON_TRACE, REFUSE_TRACE, SIGNED_WITHOUT_PART };

static GscEntityRef live;
static cod1LocationTraceRequest_t sent;
static unsigned worldCalls,traceCalls;
static int water,mode;

int G_Cod1EntitySameAllocation(const GscEntityRef *ref) {
    return ref && ref->epoch==live.epoch && ref->slot==live.slot && ref->generation==live.generation;
}
void QDECL Com_Error(int code,const char *format,...) { (void)code;(void)format; abort(); }

int trap_PointContents(const vec3_t at,int pass) {
    assert(pass==-1 && VectorCompare(at,g_entities[SLOT].r.currentOrigin));
    ++worldCalls;
    if (mode==RETIRE_ON_MEDIUM) ++live.generation;
    return water ? CONTENTS_WATER : 0;
}

static int QDECL observe(int op,...) {
    va_list args;
    const cod1LocationTraceRequest_t *request;
    cod1LocationTraceResult_t *out;
    static const unsigned char stock[20]={1,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,0,0};
    assert(op==G_COD1_LOCATION_TRACE);
    va_start(args,op);
    request=va_arg(args,const cod1LocationTraceRequest_t *);
    out=va_arg(args,cod1LocationTraceResult_t *);
    va_end(args);
    assert(request->bytes==60 && request->version==1 && request->owner==OWNER);
    assert(!memcmp(request->priorities,stock,sizeof(stock)));
    ++traceCalls;
    sent=*request;
    memset(out,0,sizeof(*out));
    out->version=COD1_LOCATION_TRACE_VERSION;
    out->bytes=sizeof(*out);
    out->trace.fraction=1;
    out->trace.entityNum=ENTITYNUM_NONE;
    VectorCopy(request->end,out->trace.endpos);
    if (mode==SIGNED_PART || mode==MALFORMED_PART) {
        out->trace.fraction=-.01640513725578785f;
        out->trace.entityNum=SLOT+1;
        out->part.kind=COD1_LOCATION_SURFACE;
        out->part.actor=(cod1SpatialActorKey_t){7,13,SLOT+1,19};
        out->part.topology=23;
        out->part.model=2;
        out->part.bone=1;
        if (mode==MALFORMED_PART) ++out->part.actor.slot;
    }
    if (mode==SIGNED_WITHOUT_PART) out->trace.fraction=-.1f;
    if (mode==MALFORMED_FLAGS) out->trace.allsolid=2;
    if (mode==CHANGE_ON_TRACE) ++g_entities[SLOT].nextthink;
    return mode==REFUSE_TRACE ? COD1_SPATIAL_UNAVAILABLE : COD1_SPATIAL_OK;
}

static GscEntityRef reset(float vertical,qboolean gravity) {
    gentity_t *rocket=&g_entities[SLOT];
    memset(rocket,0,sizeof(*rocket));
    memset(&live,0,sizeof(live));
    live.epoch=7; live.slot=SLOT; live.generation=9;
    level.time=550;
    rocket->r.ownerNum=OWNER;
    rocket->s.eType=ET_MISSILE;
    rocket->clipmask=COD1_GRENADE_TRACE_MASK;
    rocket->nextthink=650;
    rocket->s.pos.trType=gravity ? TR_GRAVITY : TR_LINEAR;
    rocket->s.pos.trTime=450;
    VectorSet(rocket->s.pos.trBase,10,20,30);
    VectorSet(rocket->s.pos.trDelta,100,0,vertical);
    VectorCopy(rocket->s.pos.trBase,rocket->r.currentOrigin);
    water=mode=0;
    worldCalls=traceCalls=0;
    G_Cod1LocationImportSupport(1);
    return live;
}

int main(void) {
    GscEntityRef handle;
    cod1LocationTraceResult_t result,untouched;
    const vec3_t a={22,30,40},b={23,31,42};
    int q;
    syscall=observe;
    memset(&untouched,0xa5,sizeof(untouched));
    handle=reset(30,qtrue);
    assert(G_Cod1NativeGrenadeFlightRay(&handle,&result)==1 && !worldCalls && traceCalls==1);
    assert(sent.mask==0x0280e091 && sent.end[2]==29.0f && sent.end[0]==20.0f);
    handle=reset(80,qtrue);
    assert(G_Cod1NativeGrenadeFlightRay(&handle,&result)==1 && worldCalls==1 && traceCalls==1);
    assert(sent.mask==0x0280e0b1 && sent.end[2]==34.0f);
    handle=reset(80,qtrue); water=1;
    assert(G_Cod1NativeGrenadeFlightRay(&handle,&result)==1 && worldCalls==1 && traceCalls==1);
    assert(sent.mask==0x0280e091);
    handle=reset(-31,qfalse);
    assert(G_Cod1NativeGrenadeFlightRay(&handle,&result)==1 && worldCalls==1 && traceCalls==1);
    assert(sent.mask==0x0280e0b1);
    handle=reset(80,qtrue); mode=SIGNED_PART;
    assert(G_Cod1NativeGrenadeForecastRay(&handle,a,b,&result)==1 && !worldCalls && traceCalls==1);
    assert(sent.mask==0x00802091 && VectorCompare(sent.start,a) && VectorCompare(sent.end,b));
    assert(result.trace.fraction<0 && result.part.bone==1 && result.part.topology==23);
    handle=reset(80,qtrue); G_Cod1LocationImportSupport(0);
    memcpy(&result,&untouched,sizeof(result));
    assert(G_Cod1NativeGrenadeFlightRay(&handle,&result)==-1 && !worldCalls && !traceCalls);
    assert(!memcmp(&untouched,&result,sizeof(result)));
    handle=reset(0,qfalse); g_entities[SLOT].s.pos.trDelta[0]=0;
    assert(G_Cod1NativeGrenadeFlightRay(&handle,&result)==0 && !worldCalls && !traceCalls);
    assert(!memcmp(&untouched,&result,sizeof(result)));
    handle=reset(80,qtrue); mode=RETIRE_ON_MEDIUM;
    assert(G_Cod1NativeGrenadeFlightRay(&handle,&result)==-1 && worldCalls==1 && !traceCalls);
    assert(!memcmp(&untouched,&result,sizeof(result)));
    for (q=MALFORMED_PART;q<=SIGNED_WITHOUT_PART;++q) {
        if (q==RETIRE_ON_MEDIUM) continue;
        handle=reset(80,qtrue); mode=q;
        assert(G_Cod1NativeGrenadeForecastRay(&handle,a,b,&result)==-1 && !worldCalls && traceCalls==1);
        assert(!memcmp(&untouched,&result,sizeof(result)));
    }
    handle=reset(80,qtrue); ++handle.generation;
    assert(G_Cod1NativeGrenadeForecastRay(&handle,a,b,&result)==-1 && !worldCalls && !traceCalls);
    assert(!memcmp(&untouched,&result,sizeof(result)));
    puts("PASS GAME flight and forecast producer cases=14 masks=0280e091/0280e0b1/00802091");
    return 0;
}
