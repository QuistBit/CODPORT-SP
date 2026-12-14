#include "entity.inc"
#include "pair.inc"
extern int mode;
void open_world(void);
int current_handle(GscSession*,GscActorCallable,const char*);
static cod1ActorLease_t player,actor;
static GscEntityRef slot;
static cod1ActorRecord_t*a;
static cod1ActorCriticalState_t prior;
static GscActorCallable previous;
static cod1ActorTurretMount_t current;
static uint32_t*mask;
int current_player(GscEntityRef*out){
    if(!G_Cod1PlayerSentientCurrent(&player.entity,player.serial))return 0;
    *out=player.entity;return 1;
}
void begin_test(void){
    open_world();setup();
    G_InitGentity(g_entities+144);G_InitGentity(g_entities+144);G_InitGentity(g_entities+144);
    assert(G_Cod1EntityCapture(g_entities+144,&slot));
    assert(slot.slot==144 && slot.generation==3 && slot.epoch==77);
}
void bind_owner(void){
    const Sample*p=sample+mode;
    level.previousTime=17000;level.time=17050;level.framenum=42;
    player=connect_player(0);ClientBegin(0);
    assert(G_Cod1CompletedLocalPlayer()==g_entities);
    assert(G_Cod1ActorReserve(&slot,&actor,NULL,0));
    a=cod1Actors+actor.actorIndex;
    assert(active()==2 && !a->dataInitialized && !a->custom244.runtime && !a->customLabel248[0]);
    if(mode!=138)assert(G_Cod1ActorInitializeLocalDefaults(&actor,NULL,0));
    mask=a->defaults.lifeWords+(0x2d0-0x26c)/4;
    assert(*mask==(mode==138?0u:0x02820011u));
    if(mode<112)*mask=p->before;
    if(mode==139){a->critical.top=5;for(int j=0;j<6;j++)a->critical.stack[j]=1;}
    else{
        a->critical.top=p->initialTop;
        memcpy(a->critical.stack,p->initial,sizeof(p->initial));
    }
    if(mode==140)a->criticalBusy=1;
    if(mode==143)a->scriptedController.runtime=UINT64_MAX;
    current=a->turretMount;
    prior=ActorStateQueueKernel(a);
}
void perturb(int k){
    if(k==141){
        uint64_t serial=actor.serial;
        ActorRetireEntity(&slot);assert(!ActorLeaseValid(&actor));
        assert(G_Cod1ActorReserve(&slot,&actor,NULL,0) && serial!=actor.serial);
        assert(G_Cod1ActorInitializeLocalDefaults(&actor,NULL,0));
        a=cod1Actors+actor.actorIndex;
        mask=a->defaults.lifeWords+(0x2d0-0x26c)/4;
        current=a->turretMount;prior=ActorStateQueueKernel(a);
    }else if(k==142)++level.framenum;
}
void check_owner(GscSession*s,int k){
    const Sample*p=sample+k;
    cod1ActorCriticalState_t planned=ActorStateQueueKernel(a);
    assert(ActorLeaseValid(&actor));
    assert(!memcmp(&current,&a->turretMount,sizeof(current)));
    assert(*mask==(k==138?0u:p->after));
    if(p->function[0]){
        GscActorCallable wrong=a->custom244;
        assert(planned.top==p->finalTop && planned.command_count==p->commands);
        assert(!memcmp(planned.commands,p->queue,p->commands*8));
        assert(!memcmp(planned.stack,p->finalStack,(p->finalTop+1)*4));
        assert(!strcmp(a->customLabel248,"<custom>"));
        assert(current_handle(s,a->custom244,p->function));
        assert(!current_handle(s,a->custom244,!strcmp(p->function,"first")?"second":"first"));
        if(previous.program)assert(!current_handle(s,previous,p->function));
        wrong.program++;assert(!current_handle(s,wrong,p->function));wrong=a->custom244;
        wrong.runtime++;assert(!current_handle(s,wrong,p->function));wrong=a->custom244;
        wrong.module++;assert(!current_handle(s,wrong,p->function));wrong=a->custom244;
        wrong.function=-1;assert(!current_handle(s,wrong,p->function));
        previous=a->custom244;
    }else{
        assert(!memcmp(&prior,&planned,sizeof(prior)));
        assert(!a->custom244.program && !a->customLabel248[0]);
    }
    assert(!a->scriptedController.currentSource && !a->scriptedController.entered);
    printf("observed %d %08x %d %d %s\n",k,*mask,planned.top,planned.command_count,p->function[0]?p->function:"-");
}
void retired(void){
    a->criticalBusy=0;
    ActorRetireEntity(&slot);
    assert(!ActorLeaseValid(&actor) && !a->custom244.runtime && !a->customLabel248[0]);
    ClientDisconnect(0);
    assert(!active());ActorPoolReset();
}
