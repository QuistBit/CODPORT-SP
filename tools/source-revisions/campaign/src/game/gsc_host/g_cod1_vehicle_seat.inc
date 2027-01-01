/* GAME 3FB40, 3DFC0 and 3E180. The reciprocal owners are published
 * only after 44CE0 has installed the real tag_player edge. Do not enter
 * a vehicle frame lease here. The link host needs a public DObj read. */
#include "../bg_cod1_entity_link_math.h"
#include "../../qcommon/cod1_player_view_angles14.h"

/* GAME 3EF40. Reconstruct the driver bits from the actual reciprocal
 * seat, without interpreting donor eFlags or an arbitrary parent link.
 * Artillery and a blocked command slot remain eligible targets. */
int G_Cod1VehicleDriverCovered(const GscEntityRef*player){
    int occupied=0,covered=0,owner;
    if(!player||player->slot>=MAX_CLIENTS||!G_Cod1EntitySameAllocation(player)||
       !g_entities[player->slot].client||gscVehicleBusy||gscVehicleCancelled)return -1;
    owner=g_entities[player->slot].r.ownerNum;
    for(int i=0;i<32;++i){
        GscVehicleRow*r=gscVehicles+i;
        unsigned index;
        if(!r->present||((!r->driver.epoch||r->driver.slot!=player->slot)&&
           (int)r->owner.slot!=owner))continue;
        index=(unsigned)r->record.definition;
        if(occupied||!GscVehicleRef(&r->driver,player)||player->epoch!=gscVehicleBankEpoch||
           !GscVehicleCommitted(r,&r->owner,r->serial)||r->deleteAttempted||
           index>=gscVehicleBank.count||index>=C1V14_DEFINITIONS||
           !GscVehiclePrepared(r)||!GscVehicleSeatProof(r,NULL,NULL))return -1;
        occupied=1;
        covered=!r->driverBlocked&&gscVehicleBank.definitions[index].type!=4;
    }
    return covered;
}

typedef struct {
    const GscEntityUseRequest *input;
    GscEntityUseRequest q;
    GscVehicleRow *row,before;
    GscTreeModel model;
    uint64_t receiverSerial;
    cod1PlayerLifetime_t life;
    gentity_t *p;
    gclient_t *client;
    playerState_t state;
    usercmd_t command;
    float origin[3],angles[3];
    int playerHealth,owner,vehicleHealth,frame,script;
    int (*current)(void *);
    void *context;
    int checking,cancelled;
} GscVehicleSeat;
static GscVehicleSeat *gscSeat;
static void GscSeatRemember(GscVehicleSeat *s){
    s->state=s->client->ps;
    s->owner=s->p->r.ownerNum;
    memcpy(s->origin,s->p->r.currentOrigin,12);
    memcpy(s->angles,s->p->r.currentAngles,12);
}
static int GscSeatBase(const GscVehicleSeat *s){
    const GscEntityRef *q=&s->q.activator;
    cod1PlayerLifetime_t life={0};
    const GscVehicleRow *receiver;
    if(gscSeat!=s||s->cancelled||gscVehicleBusy||level.time!=s->q.game_time||
       level.framenum!=s->frame||G_Cod1ScriptFrameEntered()!=s->script||
       G_Cod1EntityMapEpoch()!=s->q.owner.epoch||s->q.owner.epoch!=gscVehicleBankEpoch||
       memcmp(s->input,&s->q,sizeof(s->q))||!G_Cod1EntitySameAllocation(&s->q.owner)||
       !G_Cod1EntitySameAllocation(q)||!G_Cod1PlayerLinkReady(q)||
       !G_Cod1PlayerLifetimeRead(q,&life)||life.completion!=s->life.completion||
       !GscVehicleRef(&life.entity,q)||s->client!=s->p->client||
       s->p->r.ownerNum!=s->owner||s->playerHealth!=s->p->health||
       memcmp(&s->state,&s->client->ps,sizeof(s->state))||
       memcmp(&s->command,&s->client->pers.cmd,sizeof(s->command))||
       memcmp(s->origin,s->p->r.currentOrigin,12)||memcmp(s->angles,s->p->r.currentAngles,12))return 0;
    receiver=GscVehicleFind(&s->q.owner);
    return GscVehicleCommitted(receiver,&s->q.owner,s->receiverSerial)&&
        receiver->program==s->q.program&&!receiver->broken&&!receiver->deleteAttempted&&
        !memcmp(s->row,&s->before,sizeof(s->before))&&
        GscVehiclePreparedAtHealth(s->row,s->vehicleHealth);
}
static int GscSeatCurrent(void *context){
    GscVehicleSeat *s=context;
    int ok;
    if(!s||gscSeat!=s)return 0;
    if(s->checking){s->cancelled=1;return 0;}
    s->checking=1;
    ok=GscSeatBase(s)&&s->current(s->context)==1&&GscSeatBase(s);
    s->checking=0;
    if(!ok)s->cancelled=1;
    return ok;
}
static int GscSeatTag(GscVehicleSeat *s,unsigned tag,float world[12]){
    const C1V14Record *v=&s->before.record;
    cod1ScriptTagResult_t result={0};
    return tag<C1VT14_COUNT&&v->tags[tag]>=0&&GscSeatCurrent(s)&&
        G_Cod1VehicleScriptTag(&s->before.owner,&s->model,gscVehicleTagName[tag],v->tags[tag],&result)==1&&
        GscSeatCurrent(s)&&result.index==v->tags[tag]&&result.hasMatrix==1&&
        C1EL_Parent(v->origin,v->angles,1,result.matrix,world);
}
/* 14270 operates on feet. The paired port stores a collision anchor
 * offset by -mins[2]. Preserve velocity, including on exit. */
static int GscSeatPlace(GscVehicleSeat *s,const float point[3]){
    float p[3];
    gentity_t *e=s->p;
    playerState_t *ps=&s->client->ps;
    memcpy(p,point,12);
    p[2]=(float)((double)p[2]+1);
    p[2]=(float)((double)p[2]-s->state.mins[2]);
    if(!C1EL_Finite(p,3)||!GscSeatCurrent(s))return 0;
    memcpy(ps->origin,p,12);
    ps->eFlags^=EF_TELEPORT_BIT;
    e->s.eFlags=(e->s.eFlags&~EF_TELEPORT_BIT)|(ps->eFlags&EF_TELEPORT_BIT);
    e->s.pos.trType=TR_INTERPOLATE;
    e->s.pos.trTime=e->s.pos.trDuration=0;
    memset(e->s.pos.trDelta,0,12);
    memcpy(e->s.pos.trBase,p,12);
    memcpy(e->r.currentOrigin,p,12);
    G_Cod1PlayerLifetimeActivity(e);
    GscSeatRemember(s);
    return 1;
}
static int GscSeatLink(GscVehicleSeat *s,int attach,char *error,size_t cap){
    const GscEntityLinkHost *links=G_Cod1EntityLinkHost();
    GscEntityLinkRequest q={0},expected;
    q.child=s->q.activator;q.now_ms=s->q.game_time;
    q.operation=attach?GSC_ENTITY_LINK_ATTACH:GSC_ENTITY_UNLINK;
    if(attach){
        q.argc=4;q.parent=s->before.owner;q.explicit_offsets=1;
        strcpy(q.tag,"tag_player");
    }
    expected=q;
    return links&&links->invoke&&GscSeatCurrent(s)&&
        links->invoke(links->user,&q,error,cap,GscSeatCurrent,s)==1&&
        !memcmp(&q,&expected,sizeof(q))&&GscSeatCurrent(s);
}
static int GscSeatEnter(GscVehicleSeat *s,char *error,size_t cap){
    GscVehicleRow *r=s->row;
    const GscEntityRef *q=&s->q.activator;
    playerState_t *ps=&s->client->ps;
    float seat[12],barrel[12],angles[3];
    uint32_t bits[3];
    int32_t delta[3];
    uint64_t binding;
    int type=gscVehicleBank.definitions[r->record.definition].type;
    if(s->owner!=ENTITYNUM_NONE||r->driver.epoch||r->driverBinding||r->driverLife||
       s->state.viewlocked||(s->state.pm_flags&PMF_COD1_PRONE)){
        GscTestError(error,cap,"vehicle seat occupied or player view constrained");return 0;
    }
    if(!GscSeatTag(s,C1VT14_PLAYER,seat)||!GscSeatTag(s,C1VT14_BARREL,barrel)||
       !C1EL_Angles(barrel,angles)){
        GscTestError(error,cap,"vehicle requires current tag_player and tag_barrel");return 0;
    }
    angles[2]=0;
    memcpy(bits,angles,12);
    if(!C1PVA14_Delta(bits,s->command.angles,delta)||!GscSeatPlace(s,seat+9))return 0;
    memcpy(ps->delta_angles,delta,12);memcpy(ps->viewangles,angles,12);
    memcpy(s->p->r.currentAngles,angles,12);
    GscSeatRemember(s);
    if(!GscSeatLink(s,1,error,cap)||!(binding=GscVehicleSeatEdge(r,q)))return 0;
    /* 3E0F1 disarms this target only. The first player weapon frame
     * will supersede any other target. Keep the port's inactive offset
     * invariant, since 3D2A0 always clears those three floats. */
    if(r->target.epoch&&GscVehicleRef(&r->target,q)){
        r->record.targetActive=0;r->record.targetEntity=2047;
        memset(r->record.values190+3,0,12);memset(&r->target,0,sizeof(r->target));
    }
    r->mode=2;r->driver=*q;r->driverLife=s->life.completion;r->driverBinding=binding;
    memset(&r->ejectedDriver,0,sizeof(r->ejectedDriver));r->ejectedLife=0;
    /* The original 0x20000, 0x40000, 0x80000 have unrelated meanings
     * in the donor protocol. The driver and command flags own them. */
    r->driverFollow=0;r->driverBlocked=0;
    g_entities[r->owner.slot].r.ownerNum=(int)q->slot;
    s->p->r.ownerNum=(int)r->owner.slot;
    if(r->weaponItem)ps->stats[STAT_COD1_MODE]|=COD1_VEHICLE_WEAPON;
    else ps->stats[STAT_COD1_MODE]&=~COD1_VEHICLE_WEAPON;
    ps->viewlocked_entNum=type==4?ENTITYNUM_NONE:(int)r->owner.slot;
    return 1;
}
static int GscSeatLeave(GscVehicleSeat *s,char *error,size_t cap){
    GscVehicleRow *r=s->row;
    const GscEntityRef *q=&s->q.activator;
    float world[12],*point=world+9;
    if(r->mode!=2||!GscVehicleRef(&r->driver,q)||r->driverLife!=s->life.completion||
       !r->driverBinding||GscVehicleSeatEdge(r,q)!=r->driverBinding||
       !GscSeatLink(s,0,error,cap)||G_Cod1EntityLinkPlayerBound(q))return 0;
    if(r->record.tags[C1VT14_DETACH]<0){
        memcpy(point,r->record.origin,12);
        point[2]=(float)((double)point[2]+150);
    }else if(!GscSeatTag(s,C1VT14_DETACH,world))return 0;
    if(!GscSeatPlace(s,point)||G_Cod1EntityLinkPlayerBound(q))return 0;
    g_entities[r->owner.slot].r.ownerNum=ENTITYNUM_NONE;
    s->p->r.ownerNum=s->client->ps.viewlocked_entNum=ENTITYNUM_NONE;
    s->client->ps.stats[STAT_COD1_MODE]&=~COD1_VEHICLE_WEAPON;
    memset(&r->driver,0,sizeof(r->driver));
    r->driverLife=r->driverBinding=0;r->driverFollow=r->driverBlocked=0;
    return 1; /* Mode two continues with neutral input. */
}
/* A second use may address a different vehicle. A seated player
 * always leaves their own vehicle. Ignore usability on this script path. */
static int GscVehicleSeatChange(const GscEntityUseRequest *input,GscVehicleRow *receiver,
                                char *error,size_t cap,int(*current)(void*),void *context,int killed){
    GscVehicleSeat s={0};
    GscVehicleRow *r=NULL;
    int leave,ok=0;
    unsigned i;
    if(gscSeat){gscSeat->cancelled=1;return 0;}
    if(!input||!current||!receiver||gscVehicleBusy||input->activator.slot>=MAX_CLIENTS||
       !GscVehicleCommitted(receiver,&input->owner,receiver->serial)||receiver->deleteAttempted||
       receiver->program!=input->program||!GscVehiclePrepared(receiver))return 0;
    s.input=input;s.q=*input;s.receiverSerial=receiver->serial;
    s.script=G_Cod1ScriptFrameEntered();
    if(!s.script&&!killed)return 0;
    s.frame=level.framenum;s.current=current;s.context=context;
    s.p=g_entities+s.q.activator.slot;
    s.playerHealth=s.p->health;s.client=s.p->client;
    if(!s.client||!G_Cod1PlayerLinkReady(&s.q.activator)||
       !G_Cod1PlayerLifetimeRead(&s.q.activator,&s.life)||!s.life.completion)return 0;
    for(i=0;i<C1V14_CAPACITY;i++)if(gscVehicles[i].present&&
       GscVehicleRef(&gscVehicles[i].driver,&s.q.activator)){
        if(r)return 0;
        r=gscVehicles+i;
    }
    leave=r!=NULL;
    if(killed&&(!leave||r!=receiver||GscVehicleHealth(r)>0))return 0;
    if(!leave)r=receiver;
    if(!GscVehicleCommitted(r,&r->owner,r->serial)||r->program!=s.q.program||r->deleteAttempted||
       (unsigned)r->record.definition>=gscVehicleBank.count||gscVehicleBank.count>C1V14_DEFINITIONS||
       !G_Cod1VehicleScriptTree(&r->owner,&s.model))return 0;
    s.row=r;s.before=*r;s.vehicleHealth=GscVehicleHealth(r);
    s.command=s.client->pers.cmd;
    GscSeatRemember(&s);
    gscSeat=&s;
    if(GscSeatCurrent(&s)&&(leave?GscSeatLeave(&s,error,cap):GscSeatEnter(&s,error,cap))){
        s.before=*r;GscSeatRemember(&s);
        ok=GscSeatCurrent(&s)&&(leave?!G_Cod1EntityLinkPlayerBound(&s.q.activator):
           GscVehicleSeatEdge(r,&s.q.activator)==r->driverBinding);
    }
    gscSeat=NULL;
    return ok;
}
/* GAME 3F762 and 3FB70. A player death is checked on the next vehicle
 * think. A lethal hit on the vehicle ejects after the death notification
 * in that same damage call, including an impact on a missile turn. */
typedef struct {
    GscEntityRef owner;
    uint64_t serial,program;
    int health;
} GscVehicleKill;
static int GscVehicleKillCurrent(void *user){
    const GscVehicleKill *k=user;
    GscVehicleRow *r=GscVehicleFind(&k->owner);
    return GscVehicleCommitted(r,&k->owner,k->serial)&&r->program==k->program&&
        !r->deleteAttempted&&GscVehiclePreparedAtHealth(r,k->health);
}
static int GscVehicleEject(GscVehicleRow *r,int killed,int (*current)(void *),void *context){
    GscEntityUseRequest q={0};
    if(!r->driver.epoch)return 1;
    q.program=r->program;q.owner=r->owner;q.activator=r->driver;q.game_time=level.time;
    if(!q.program||q.activator.slot>=MAX_CLIENTS||!GscVehicleDriverCurrent(r,g_entities+r->owner.slot))return 0;
    if(!killed&&g_entities[q.activator.slot].health>0)return 1;
    return GscVehicleSeatChange(&q,r,NULL,0,current,context,killed)&&!r->driver.epoch;
}
int G_Cod1VehicleAfterDeath(const GscEntityRef *owner){
    GscVehicleRow *r=GscVehicleFind(owner);
    GscVehicleKill k;
    GscEntityRef driver;
    uint64_t life;
    if(!r||!r->driver.epoch)return 1;
    driver=r->driver;life=r->driverLife;
    k.owner=r->owner;k.serial=r->serial;k.program=r->program;k.health=GscVehicleHealth(r);
    if(k.health>0||!GscVehicleKillCurrent(&k)||!GscVehicleEject(r,1,GscVehicleKillCurrent,&k)||
       !GscVehicleKillCurrent(&k))return 0;
    /* A pending reload waiter can run after damage unlinks the player.
     * Record only the completed lethal exit, never an ordinary dismount. */
    r->ejectedDriver=driver;r->ejectedLife=life;
    return 1;
}

/* The VM has already enqueued trigger(activator). No use function is
 * installed on the ordinary script model/origin. Never call a donor
 * function pointer as a substitute for an unimplemented GAME handler. */
static int GscGameUseBy(void *user,const GscEntityUseRequest *input,char *error,size_t cap,
                        int (*current)(void *),void *context){
    const gentity_t *e;
    GscVehicleRow *r;
    GscEntityUseRequest q;
    (void)user;
    if(!input||!current||(cap&&!error)||GscVehiclePrivate(input,sizeof(*input))||
       GscVehiclePrivate(error,cap)||C1V14_Overlap(input,sizeof(*input),error,cap))return 0;
    q=*input;
    if(!q.program||q.now_ms<0||!q.owner.epoch||q.owner.epoch!=q.activator.epoch||
       !G_Cod1ScriptFrameEntered()||q.game_time!=level.time||current(context)!=1||
       !G_Cod1ScriptFrameEntered()||q.game_time!=level.time||
       memcmp(input,&q,sizeof(q))||!G_Cod1EntitySameAllocation(&q.owner)||
       !G_Cod1EntitySameAllocation(&q.activator))return 0;
    r=GscVehicleFind(&q.owner);e=g_entities+q.owner.slot;
    if(!r){
        if(!e->use&&!e->client&&!e->aiCharacter&&!e->r.bmodel&&e->classname&&
           (!strcmp(e->classname,"script_origin")||!strcmp(e->classname,"script_model"))&&
           C1SM_ScriptHull(e))return 1;
        GscTestError(error,cap,"useBy requires a supported GAME use function");return 0;
    }
    if(!g_entities[q.activator.slot].client)
        return GscVehicleCommitted(r,&q.owner,r->serial)&&r->program==q.program&&
            !r->deleteAttempted&&GscVehiclePrepared(r);
    return GscVehicleSeatChange(input,r,error,cap,current,context,0);
}
