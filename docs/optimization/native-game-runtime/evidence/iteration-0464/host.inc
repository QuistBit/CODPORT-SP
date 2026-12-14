#include "../cod1_gsc/gsc_damage_command.h"
#include "g_cod1_script_damage_plan.h"
/* The provider owns Actor eligibility, the current table and the handler.
 * No default provider or map selection. A player needs a separate handler. */
typedef struct {
    uint64_t serial;
    float coefficient;
    int allow;
    cod1ActorCriticalState_t prospective;
} C1DamageInputs;
typedef struct {
    int (*acquire)(GscEntityRef,C1DamageInputs *);
    int (*current)(GscEntityRef,uint64_t);
    int (*finish)(GscEntityRef,uint64_t,const C1ScriptDamage *,int);
} C1DamageProvider;
typedef struct {
    GscSession *session;
    const GscDamageRequest *input;
    GscDamageRequest request;
    const C1DamageProvider *provider;
    C1DamageProvider host;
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
        c->provider->acquire==c->host.acquire&&c->provider->current==c->host.current&&
        c->provider->finish==c->host.finish&&!memcmp(c->input,&c->request,sizeof(c->request))&&
        c->world.kind==COD1_DAMAGE_SOURCE_WORLD&&c->world.worldEpoch==c->request.owner.epoch&&
        G_Cod1DamageSourceCurrent(&c->world)&&G_Cod1EntitySameAllocation(&c->request.owner)&&
        c->entity==g_entities+c->request.owner.slot&&!c->entity->client;
}
static int C1DamageFinal(void *opaque){
    C1DamageCall *c=opaque;
    return C1DamageStable(c)&&G_Cod1MapEntities()&&GscTestModuleReadCurrent()&&C1DamageStable(c)&&
           c->serial&&c->host.current(c->request.owner,c->serial)==1&&C1DamageStable(c);
}
static int GscTestDamageDispatch(void *user,const GscDamageRequest *q,GscDamageGate gate,uintptr_t token){
    C1DamageCall c={0};
    C1DamageInputs borrowed={0},input;
    C1ScriptDamage plan;
    GscEntityRef captured;
    int before,killed;int32_t after;
    if(!user||!q||!gate||!token||!gscTestSession||!q->session||q->owner.slot>=ENTITYNUM_WORLD)return 0;
    c.session=gscTestSession;c.input=q;c.request=*q;c.entity=g_entities+q->owner.slot;
    c.provider=user;c.host=*c.provider;c.frame=level.framenum;c.mode=gscTestEntityMode;
    if(!c.host.acquire||!c.host.current||!c.host.finish||
       !G_Cod1DamageSourceCapture(g_entities+ENTITYNUM_WORLD,&c.world)||
       !G_Cod1EntityCapture(c.entity,&captured)||memcmp(&captured,&q->owner,sizeof(captured))||
       !C1DamageStable(&c)||!G_Cod1MapEntities()||!GscTestModuleReadCurrent()||!C1DamageStable(&c)||
       c.host.acquire(c.request.owner,&borrowed)!=1||!borrowed.serial)return 0;
    input=borrowed;c.serial=input.serial;
    if(!gate(token,q,DD_CHECK,0,C1DamageFinal,&c)||!c.entity->takedamage)return 0;
    before=c.entity->health;
    if(!SDPlan(SD_ACTOR,q->amount,c.entity->r.currentOrigin,q->point,before,input.allow,
               input.coefficient,&input.prospective,&plan))return 0;
    if(!plan.take)return plan.prevented&&gate(token,q,DD_PREVENTED,0,C1DamageFinal,&c);
    /* There is no callback between the last scope check and the write.
     * A later refusal never rolls back health onto a replacement owner. */
    c.entity->health=plan.after;
    if(!gate(token,q,DD_DAMAGE,plan.take,C1DamageFinal,&c)||
       !gate(token,q,DD_CHECK,0,C1DamageFinal,&c))return 0;
    killed=SDDeath(c.entity->health,&after);
    if(killed<0)return 0;
    if(killed){
        if(after!=c.entity->health)c.entity->health=after;
        if(!gate(token,q,DD_DEATH,0,C1DamageFinal,&c)||
           !gate(token,q,DD_CHECK,0,C1DamageFinal,&c))return 0;
    }
    return c.host.finish(c.request.owner,c.serial,&plan,killed)==1&&
           gate(token,q,DD_CHECK,0,C1DamageFinal,&c);
}
static int GscTestSelectScriptDamage(GscSession *s,C1DamageProvider *p){
    GscDamageHost host={p,GscTestDamageDispatch};
    return p&&p->acquire&&p->current&&p->finish&&gsc_session_select_damage(s,&host);
}
