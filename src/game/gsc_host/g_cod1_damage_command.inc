#include "../cod1_gsc/gsc_damage_command.h"
#include "../g_cod1_world_shot.h"
#include "g_cod1_actor_damage_owner.h"
/* The selecting Session is the only host. Its executing statement
 * is fenced separately from the native receiver allocation in GAME. */
typedef struct {
    GscSession *session;
    const GscDamageRequest *input;
    GscDamageRequest request;
    cod1DamageSource_t world;
    gentity_t *entity;
    uint64_t serial;
    int frame,mode;
} C1DamageCall;
static int C1DamageStable(const C1DamageCall *c){
    return gscTestBusy&&!gscTestCompleted&&!gscTestStopRequested&&
        gscTestSession==c->session&&gscTestId==c->request.session&&
        level.time==c->request.now_ms&&level.framenum==c->frame&&
        gscTestEntityMode==c->mode&&g_gametype.integer==GT_SINGLE_PLAYER&&
        !memcmp(c->input,&c->request,sizeof(c->request))&&
        c->world.kind==COD1_DAMAGE_SOURCE_WORLD&&c->world.worldEpoch==c->request.owner.epoch&&
        G_Cod1DamageSourceCurrent(&c->world)&&G_Cod1EntitySameAllocation(&c->request.owner)&&
        c->entity==g_entities+c->request.owner.slot&&
        (c->request.owner.slot?!c->entity->client:!!c->entity->client);
}
static int C1DamagePlayerFinal(void *opaque){
    C1DamageCall *c=opaque;
    return !c->request.owner.slot&&C1DamageStable(c)&&G_Cod1MapEntities()&&
           GscTestModuleReadCurrent()&&C1DamageStable(c);
}
static int C1DamageFinal(void *opaque){
    C1DamageCall *c=opaque;
    return C1DamageStable(c)&&G_Cod1MapEntities()&&GscTestModuleReadCurrent()&&C1DamageStable(c)&&
           c->serial&&
           G_Cod1DamageTableCurrent(c->request.owner.epoch)&&
           G_Cod1ActorDamageIdentity(c->request.owner)==c->serial;
}
static int GscTestDamageDispatch(void *user,const GscDamageRequest *q,GscDamageGate gate,uintptr_t token){
    C1DamageCall c={0};
    C1ScriptDamage plan;
    GscEntityRef captured;
    int killed,result;
    if(user!=gscTestSession||!q||!gate||!token||!gscTestSession||!q->session||q->owner.slot>=ENTITYNUM_WORLD)return 0;
    c.session=gscTestSession;c.input=q;c.request=*q;c.entity=g_entities+q->owner.slot;
    c.frame=level.framenum;c.mode=gscTestEntityMode;
    if(!G_Cod1DamageSourceCapture(g_entities+ENTITYNUM_WORLD,&c.world)||
       !G_Cod1EntityCapture(c.entity,&captured)||memcmp(&captured,&q->owner,sizeof(captured))||
       !C1DamageStable(&c))return 0;
    if(!q->owner.slot)return G_Cod1ScriptPlayerDamage(q,gate,token,C1DamagePlayerFinal,&c);
    if(!G_Cod1MapEntities()||!GscTestModuleReadCurrent()||!C1DamageStable(&c)||
       !G_Cod1DamageTableCurrent(c.request.owner.epoch)||!(c.serial=G_Cod1ActorDamageIdentity(c.request.owner))||
       !gate(token,q,DD_CHECK,0,C1DamageFinal,&c))return 0;
    result=G_Cod1ActorDamageApply(c.request.owner,c.serial,q->runtime,q->amount,q->point,&plan);
    if(result==C1_DAMAGE_IGNORED)return gate(token,q,DD_IGNORED,0,C1DamageFinal,&c);
    if(result!=C1_DAMAGE_APPLIED)return 0;
    if(!plan.take)return plan.prevented&&gate(token,q,DD_PREVENTED,0,C1DamageFinal,&c);
    SDInlineOrigin(&plan,c.request.inline_owner_origin,c.request.amount,c.entity->r.currentOrigin,c.request.point);
    /* Never roll back health onto a replacement owner. */
    if(!gate(token,q,DD_DAMAGE,plan.take,C1DamageFinal,&c)||
       !gate(token,q,DD_CHECK,0,C1DamageFinal,&c))return 0;
    killed=G_Cod1ActorDamageAfterNotify(c.request.owner,c.serial);
    if(killed<0)return 0;
    if(killed){
        if(!gate(token,q,DD_DEATH,0,C1DamageFinal,&c)||
           !gate(token,q,DD_CHECK,0,C1DamageFinal,&c))return 0;
    }
    return G_Cod1ActorDamageComplete(c.request.owner,c.serial,q->runtime,q->point,&plan,killed)==1&&
           gate(token,q,DD_CHECK,0,C1DamageFinal,&c);
}
/* Closed Actor visit, outside the interpreter and still inside GAME.
 * Pin the exact cursor, allocation and worldspawn before asking Session
 * to queue waiters. Never run a bucket or enter a script statement here. */
int G_Cod1GscMapDeferredEvent(const C1MCRequest*q,const C1MCPrepared*row,int action,int32_t take){
    GscWorldCombat b={0};
    GscWorldEvent event={0};
    int awakened;
    if(!q||!row||row->body||!row->lease.serial||row->lease.entity.slot>=ENTITYNUM_WORLD||
       !G_Cod1GscMapPoseCurrent(q,row)||!q->binding.key.runtime||
       (action!=DD_CHECK&&action!=DD_DAMAGE&&action!=DD_DEATH)||
       (action==DD_DAMAGE?take<=0:take!=0))return 0;
    event.owner=row->lease.entity;event.epoch=event.owner.epoch;
    event.damage=action==DD_DAMAGE;event.take=take;
    b.session=gscTestSession;b.id=gscTestId;b.frame=q->gameFrame;b.time=q->now;
    b.damage=event.damage;b.take=take;b.actorSerial=row->lease.serial;
    G_Cod1GscTestCombatCapture(g_entities+event.owner.slot,g_entities+ENTITYNUM_WORLD,&b.ticket);
    if(!GscTestWorldCurrent(&b,event)||!G_Cod1GscMapPoseCurrent(q,row))return 0;
    if(action==DD_CHECK)return 1;
    awakened=gsc_session_world_event(b.session,b.id,event,GscTestWorldCurrent,&b);
    if(awakened<0||!GscTestWorldCurrent(&b,event)||!G_Cod1GscMapPoseCurrent(q,row))return 0;
    if(g_debugMove.integer)
        G_Printf("[deferred hit] owner=%u tick=%d damage=%d take=%d awakened=%d\n",
            event.owner.slot,q->now,event.damage,take,awakened);
    return 1;
}
typedef struct {
    GscSession *session;
    const GscShotRequest *input;
    GscShotRequest request;
    cod1DamageSource_t source;
    int frame;
    const GscVehicleShot *volley;
} C1ShotCommand;
static int GscTestShotCurrent(void *opaque){
    const C1ShotCommand *c=opaque;
    const GscEntityRef *owner=&c->request.vehicle;
    if(owner->epoch){
        if(!c->request.program||owner->epoch!=c->request.epoch||!owner->slot||owner->slot>=ENTITYNUM_WORLD||
           c->source.kind!=COD1_DAMAGE_SOURCE_ENTITY||!GscVehicleRef(owner,&c->source.entity)||
           (c->volley&&!GscVehicleShotLive(c->volley)))return 0;
    }else if(c->source.kind!=COD1_DAMAGE_SOURCE_WORLD||c->source.worldEpoch!=c->request.epoch)return 0;
    return gscTestBusy&&gscTestSession==c->session&&gscTestId==c->request.session&&
        level.time==c->request.now_ms&&level.framenum==c->frame&&
        g_gametype.integer==GT_SINGLE_PLAYER&&!memcmp(c->input,&c->request,sizeof(c->request))&&
        G_Cod1DamageSourceCurrent(&c->source)&&G_Cod1DamageTableCurrent(c->request.epoch)&&
        GscMapTriggerSelected()&&G_Cod1MapEntities()&&GscTestModuleReadCurrent()&&
        gscTestSession==c->session&&gscTestId==c->request.session&&
        level.time==c->request.now_ms&&level.framenum==c->frame&&GscMapTriggerSelected()&&
        (!c->volley||GscVehicleShotLive(c->volley));
}
/* Only a top-level vehicle check enters the statement gate. During a
 * damage notification its physical fence can check the pinned row directly. */
static int GscTestVolleyCurrent(void *user){
    return C1WSPost(user,SH_CHECK,NULL,0);
}
static int GscTestVolleyBarrel(void *user,int item,const C1VFire14Muzzle *m,
                               int (*current)(void *),void *lease){
    const cod1WorldShot_t *shot=user;
    C1ShotCommand *c=shot->user;
    int ok;
    if(c->volley||!current(lease))return 0;
    c->volley=lease;
    ok=G_Cod1VehicleBarrel(shot,item,m->axis,m->origin)&&current(lease);
    c->volley=NULL;
    return ok;
}
static int GscTestVolleyEvent(void *user,int item,int event,const C1VFire14Muzzle *m,int count,
                              int (*current)(void *),void *lease){
    const cod1WorldShot_t *shot=user;
    C1ShotCommand *c=shot->user;
    int ok;
    if(c->volley||!current(lease))return 0;
    c->volley=lease;
    ok=G_Cod1VehicleFireEvent(shot,item,event,m,count)&&current(lease);
    c->volley=NULL;
    return ok;
}
static int GscTestShotDispatch(void *user,const GscShotRequest *q,GscShotGate gate,uintptr_t token,
                               char *error,size_t cap){
    C1ShotCommand c={0};
    cod1WorldShot_t shot={q,gate,token,GscTestShotCurrent,&c,NULL};
    if(!user||user!=gscTestSession||!q||!q->runtime||!q->session||!gate||!token)return 0;
    c.session=gscTestSession;c.input=q;c.request=*q;c.frame=level.framenum;
    if(q->vehicle.epoch){
        GscVehicleShotHost h={&shot,GscTestVolleyCurrent,GscTestVolleyBarrel,GscTestVolleyEvent};
        if(!q->program||q->valid_vectors||q->weapon[0]||!q->vehicle.slot||q->vehicle.slot>=ENTITYNUM_WORLD||
           !G_Cod1DamageSourceCapture(g_entities+q->vehicle.slot,&c.source)||!GscTestShotCurrent(&c))return 0;
        return GscVehicleDischarge(&q->vehicle,q->program,&h,error,cap)&&
               GscTestShotCurrent(&c)&&C1WSPost(&shot,SH_DISCHARGE,NULL,0)&&GscTestShotCurrent(&c);
    }
    return G_Cod1DamageSourceCapture(g_entities+ENTITYNUM_WORLD,&c.source)&&GscTestShotCurrent(&c)&&
           G_Cod1WorldShotFire(&shot,error,cap)&&GscTestShotCurrent(&c);
}
static int GscTestSelectScriptDamage(GscSession *s){
    GscDamageHost host={s,GscTestDamageDispatch};
    GscShotHost shot={s,GscTestShotDispatch};
    return gsc_session_select_damage(s,&host)&&gsc_session_select_magicbullet(s,&shot);
}
