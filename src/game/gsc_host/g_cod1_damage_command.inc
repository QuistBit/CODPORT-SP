#include "../cod1_gsc/gsc_damage_command.h"
#include "g_cod1_actor_damage_owner.h"
/* The selecting Session is the only host. Its executing statement
 * is fenced separately from the native Actor allocation in GAME. */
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
        c->entity==g_entities+c->request.owner.slot&&!c->entity->client;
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
    int killed,result;int32_t after;
    if(user!=gscTestSession||!q||!gate||!token||!gscTestSession||!q->session||q->owner.slot>=ENTITYNUM_WORLD)return 0;
    c.session=gscTestSession;c.input=q;c.request=*q;c.entity=g_entities+q->owner.slot;
    c.frame=level.framenum;c.mode=gscTestEntityMode;
    if(!G_Cod1DamageSourceCapture(g_entities+ENTITYNUM_WORLD,&c.world)||
       !G_Cod1EntityCapture(c.entity,&captured)||memcmp(&captured,&q->owner,sizeof(captured))||
       !C1DamageStable(&c)||!G_Cod1MapEntities()||!GscTestModuleReadCurrent()||!C1DamageStable(&c)||
       !G_Cod1DamageTableCurrent(c.request.owner.epoch)||!(c.serial=G_Cod1ActorDamageIdentity(c.request.owner))||
       !gate(token,q,DD_CHECK,0,C1DamageFinal,&c))return 0;
    result=G_Cod1ActorDamageApply(c.request.owner,c.serial,q->runtime,q->amount,q->point,&plan);
    if(result==C1_DAMAGE_IGNORED)return gate(token,q,DD_IGNORED,0,C1DamageFinal,&c);
    if(result!=C1_DAMAGE_APPLIED)return 0;
    if(!plan.take)return plan.prevented&&gate(token,q,DD_PREVENTED,0,C1DamageFinal,&c);
    /* Never roll back health onto a replacement owner. */
    if(!gate(token,q,DD_DAMAGE,plan.take,C1DamageFinal,&c)||
       !gate(token,q,DD_CHECK,0,C1DamageFinal,&c))return 0;
    killed=SDDeath(c.entity->health,&after);
    if(killed<0)return 0;
    if(killed){
        if(after!=c.entity->health)c.entity->health=after;
        if(!gate(token,q,DD_DEATH,0,C1DamageFinal,&c)||
           !gate(token,q,DD_CHECK,0,C1DamageFinal,&c))return 0;
    }
    return G_Cod1ActorDamageComplete(c.request.owner,c.serial,q->runtime,q->point,&plan,killed)==1&&
           gate(token,q,DD_CHECK,0,C1DamageFinal,&c);
}
static int GscTestSelectScriptDamage(GscSession *s){
    GscDamageHost host={s,GscTestDamageDispatch};
    return gsc_session_select_damage(s,&host);
}
