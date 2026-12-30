/* Actor Benchmark, optional use-key replay. This controller only writes
 * user commands. All inventory, movement and item state are observations. */
enum { AB_USE_OFF, AB_USE_WAIT, AB_USE_WALK, AB_USE_PRESS, AB_USE_RELEASE,
       AB_USE_SELECT, AB_USE_READY, AB_USE_FAILED };
static struct {
    int stage,first,stable,wi,wo,slot,item,model,fromClip,fromStock,toClip,toStock;
    int clip,reserve,oldClip,oldReserve,pressTime,readyTime;
    int walk,edges,releases,commandAngles[2],hint,value;
    float range;
    vec3_t pressed;
    GscEntityRef player,source,replacement;
    vec3_t origin,angles;
} abUse;

static void ActorBenchmarkUseInit(const char *mode) {
    memset(&abUse,0,sizeof(abUse));
    if((!strcmp(mode,"combat")||!strcmp(mode,"damage")) &&
       trap_Cvar_VariableIntegerValue("ab_dropUse")==1 &&
       trap_Cvar_VariableIntegerValue("ab_dropTrace")==2 &&
       trap_Cvar_VariableIntegerValue("ab_dropView")==0 &&
       trap_Cvar_VariableIntegerValue("ab_count")==(!strcmp(mode,"combat")?2:1) &&
       trap_Cvar_VariableIntegerValue("ab_seed")==2003 &&
       trap_Cvar_VariableIntegerValue("ab_duration")==20000)
        abUse.stage=AB_USE_WAIT;
}

static void ActorBenchmarkUseFail(const char *why) {
    int stage=abUse.stage;
    abUse.stage=AB_USE_FAILED;
    G_Printf("[ABDrop] stage=refused tick=%d phase=%d reason=%s\n",level.time,stage,why);
}

/* Both cases have exactly one landed NPC weapon. Capture its generation
 * once. A later occupant of this slot cannot take over the command stream. */
static int ActorBenchmarkUseBind(gentity_t *p) {
    const playerState_t *ps=&p->client->ps;
    const gentity_t *it=NULL;
    int n,wi,wo=ps->weapon,slot;
    if(level.num_entities>MAX_GENTITIES || !G_Cod1EntityCapture(p,&abUse.player) ||
       abUse.player.slot!=0 || wo<=WP_NONE || wo>=WP_NUM_WEAPONS ||
       !COM_BitCheck(ps->weapons,wo) || !CW_WeaponDef(wo))return 0;
    for(n=MAX_CLIENTS;n<level.num_entities;n++){
        const gentity_t *e=&g_entities[n];
        if(!e->inuse || !e->r.linked || e->s.eType!=ET_ITEM || !e->cod1DroppedAmmo ||
           !e->item || e->item->giType!=IT_WEAPON || !e->s.otherEntityNum2)continue;
        if(it)return 0;
        it=e;
    }
    if(!it || !G_Cod1EntityCapture(it,&abUse.source) || abUse.source.slot>=ENTITYNUM_MAX_NORMAL ||
       it->s.pos.trType!=TR_STATIONARY || it->s.apos.trType!=TR_STATIONARY ||
       it->s.modelindex<=0 || it->s.modelindex>=bg_numItems || it->s.modelindex2<=0 ||
       it->s.modelindex2>=MAX_MODELS || it->item!=bg_itemlist+it->s.modelindex)return 0;
    wi=it->item->giTag;
    slot=CW_OccupiedSlot(ps,wo);
    if(wi<=WP_NONE || wi>=WP_NUM_WEAPONS || !CW_WeaponDef(wi) ||
       COM_BitCheck(ps->weapons,wi) || (slot!=CW_SLOT_PRIMARY&&slot!=CW_SLOT_PRIMARYB) ||
       CW_PickupSlot(ps,wi,qtrue)!=slot)return 0;
    abUse.fromClip=BG_FindClipForWeapon(wo);abUse.fromStock=BG_PlayerAmmoIndex(ps,wo);
    abUse.toClip=BG_FindClipForWeapon(wi);abUse.toStock=BG_PlayerAmmoIndex(ps,wi);
    if(abUse.fromClip<=0 || abUse.fromStock<=0 || abUse.toClip<=0 || abUse.toStock<=0 ||
       abUse.fromClip>=MAX_WEAPONS || abUse.fromStock>=MAX_WEAPONS ||
       abUse.toClip>=MAX_WEAPONS || abUse.toStock>=MAX_WEAPONS)return 0;
    abUse.wi=wi;abUse.wo=wo;abUse.slot=slot;
    abUse.item=it->s.modelindex;abUse.model=it->s.modelindex2;
    abUse.clip=it->cod1DropClip;abUse.reserve=it->cod1DropReserve;
    abUse.oldClip=ps->ammoclip[abUse.fromClip];abUse.oldReserve=ps->ammo[abUse.fromStock];
    VectorCopy(it->r.currentOrigin,abUse.origin);
    VectorCopy(it->r.currentAngles,abUse.angles);
    abUse.stage=AB_USE_WALK;
    abUse.first=level.time;
    return 1;
}

static int ActorBenchmarkUsePlayer(const gentity_t *p) {
    return p==g_entities && p->client && p->health>0 && !p->client->noclip &&
           p->client->ps.pm_type==PM_NORMAL && G_Cod1EntitySameAllocation(&abUse.player);
}

static void ActorBenchmarkUseCommand(gentity_t *p,unsigned elapsed,usercmd_t *cmd) {
    const playerState_t *ps=&p->client->ps;
    const gentity_t *it;
    vec3_t aim,angles;
    float distance;
    int i;
    /* Preserve the neutral flight, landing and late captures before moving. */
    if(elapsed<5600 || abUse.stage==AB_USE_FAILED)return;
    if(abUse.stage==AB_USE_WAIT&&!ActorBenchmarkUseBind(p)){ActorBenchmarkUseFail("bind");return;}
    if(!ActorBenchmarkUsePlayer(p)){ActorBenchmarkUseFail("player");return;}
    if(abUse.stage>=AB_USE_RELEASE){
        if(!COM_BitCheck(ps->weapons,abUse.wi)){ActorBenchmarkUseFail("lost-weapon");return;}
        cmd->weapon=(byte)abUse.wi;
        for(i=0;i<2;i++)cmd->angles[i]=abUse.commandAngles[i];
        return;
    }
    if(!G_Cod1EntitySameAllocation(&abUse.source)){ActorBenchmarkUseFail("stale-source");return;}
    it=g_entities+abUse.source.slot;
    if(!it->r.linked || it->s.eType!=ET_ITEM || it->s.modelindex!=abUse.item ||
       it->s.modelindex2!=abUse.model || it->item!=bg_itemlist+abUse.item ||
       it->item->giTag!=abUse.wi || !it->cod1DroppedAmmo || !it->s.otherEntityNum2 ||
       it->s.pos.trType!=TR_STATIONARY || it->s.apos.trType!=TR_STATIONARY ||
       !VectorCompare(it->r.currentOrigin,abUse.origin) || !VectorCompare(it->r.currentAngles,abUse.angles) ||
       it->cod1DropClip!=abUse.clip || it->cod1DropReserve!=abUse.reserve ||
       ps->weapon!=abUse.wo || COM_BitCheck(ps->weapons,abUse.wi) ||
       !COM_BitCheck(ps->weapons,abUse.wo)){ActorBenchmarkUseFail("changed-source");return;}
    for(i=0;i<3;i++)aim[i]=(it->r.absmin[i]+it->r.absmax[i])*.5f-ps->origin[i];
    distance=sqrtf(aim[0]*aim[0]+aim[1]*aim[1]);
    aim[2]-=ps->cod1EyeTarget?ps->cod1EyeHeight+ps->mins[2]:ps->viewheight;
    if(!(distance>=0 && distance<4096 && aim[2]>-512 && aim[2]<512)){
        ActorBenchmarkUseFail("position");return;
    }
    vectoangles(aim,angles);
    for(i=0;i<2;i++)cmd->angles[i]=(int)(((unsigned)ANGLE2SHORT(angles[i])-
                                          (unsigned)ps->delta_angles[i])&65535u);
    cmd->forwardmove=distance>100?127:distance>34?52:0;
    if(cmd->forwardmove)abUse.walk++;
    if(cmd->forwardmove || VectorLengthSquared(ps->velocity)>1.0f ||
       ps->serverCursorHint!=HINT_WEAPON || ps->serverCursorHintVal!=abUse.item){
        abUse.stable=0;return;
    }
    /* Leave several 100 ms cursor-hint updates visible to the client. */
    if(++abUse.stable<11)return;
    if(!abUse.walk || (p->client->buttons&BUTTON_ACTIVATE)){ActorBenchmarkUseFail("edge");return;}
    for(i=0;i<2;i++)abUse.commandAngles[i]=cmd->angles[i];
    abUse.hint=ps->serverCursorHint;abUse.value=ps->serverCursorHintVal;
    abUse.range=VectorLength(aim);
    VectorCopy(ps->origin,abUse.pressed);
    abUse.pressTime=level.time;
    abUse.stage=AB_USE_PRESS;
    cmd->buttons|=BUTTON_ACTIVATE;
}

static int ActorBenchmarkUseExchanged(const playerState_t *ps) {
    return COM_BitCheck(ps->weapons,abUse.wi)&&!COM_BitCheck(ps->weapons,abUse.wo)&&
           ps->cod1Slots[abUse.slot]==abUse.wi&&
           ps->ammoclip[abUse.toClip]==abUse.clip && ps->ammo[abUse.toStock]==abUse.reserve&&
           !ps->ammoclip[abUse.fromClip]&&!ps->ammo[abUse.fromStock]&&
           !G_Cod1EntitySameAllocation(&abUse.source);
}

/* Observe the outgoing weapon after the actual Cmd_Activate_f transaction,
 * including its own slot, definition, pose, clip and stock. */
static const gentity_t *ActorBenchmarkUseExchange(void) {
    const gentity_t *swap=NULL;
    const cwDef_t *def=CW_WeaponDef(abUse.wo);
    const char *name=def?CW_String(def,"radiantName"):NULL;
    int i;
    if(!name||!*name||level.num_entities>MAX_GENTITIES)return NULL;
    for(i=MAX_CLIENTS;i<level.num_entities;i++){
        const gentity_t *e=&g_entities[i];
        if(!e->inuse || !e->r.linked || e->s.eType!=ET_ITEM || !e->cod1DroppedAmmo ||
           !e->item || e->item->giType!=IT_WEAPON || e->item->giTag!=abUse.wo ||
           e->cod1DropOwner!=0)continue;
        if(swap)return NULL;
        swap=e;
    }
    if(!swap || !G_Cod1EntityCapture(swap,&abUse.replacement) ||
       abUse.replacement.slot==abUse.source.slot || !swap->classname || strcmp(swap->classname,name) ||
       swap->s.pos.trType!=TR_STATIONARY || swap->s.apos.trType!=TR_STATIONARY ||
       !VectorCompare(swap->r.currentOrigin,abUse.origin) || !VectorCompare(swap->r.currentAngles,abUse.angles) ||
       swap->cod1DropClip!=abUse.oldClip || swap->cod1DropReserve!=abUse.oldReserve)return NULL;
    return swap;
}
static void ActorBenchmarkUseResult(gentity_t *p,const usercmd_t *cmd) {
    const gclient_t *cl;
    const playerState_t *ps;
    if(abUse.stage==AB_USE_WAIT || abUse.stage==AB_USE_FAILED)return;
    if(!ActorBenchmarkUsePlayer(p)){ActorBenchmarkUseFail("player-after");return;}
    cl=p->client;ps=&cl->ps;
    if(abUse.stage==AB_USE_WALK){
        if(level.time==abUse.first)
            G_Printf("[ABDrop] stage=walk tick=%d ent=%u gen=%u wp=%d item=%d model=%d old=%d slot=%d "
                     "oldClip=%d oldReserve=%d target=%.3f,%.3f,%.3f xyz=%.3f,%.3f,%.3f\n",
                     level.time,abUse.source.slot,abUse.source.generation,abUse.wi,abUse.item,abUse.model,
                     abUse.wo,abUse.slot,abUse.oldClip,abUse.oldReserve,
                     abUse.origin[0],abUse.origin[1],abUse.origin[2],ps->origin[0],ps->origin[1],ps->origin[2]);
        return;
    }
    if(abUse.stage==AB_USE_PRESS){
        const gentity_t *swap;
        const char *world;
        if(!(cmd->buttons&BUTTON_ACTIVATE) || !(cl->buttons&BUTTON_ACTIVATE) ||
           (cl->oldbuttons&BUTTON_ACTIVATE) || !(cl->latched_buttons&BUTTON_ACTIVATE)){
            ActorBenchmarkUseFail("not-latched");return;
        }
        ++abUse.edges;
        if(!ActorBenchmarkUseExchanged(ps)){ActorBenchmarkUseFail("inventory");return;}
        swap=ActorBenchmarkUseExchange();
        if(!swap){ActorBenchmarkUseFail("replacement");return;}
        world=CW_String(CW_WeaponDef(abUse.wo),"worldModel");
        abUse.stage=AB_USE_RELEASE;
        G_Printf("[ABDrop] stage=press tick=%d hint=%d value=%d wp=%d old=%d slot=%d "
                 "range=%.3f xyz=%.3f,%.3f,%.3f\n"
                 "[ABDrop] stage=exchange tick=%d source=%u wp=%d clip=%d reserve=%d held=%d "
                 "ent=%u gen=%u old=%d oldClip=%d oldReserve=%d item=%d model=%d marked=%d class=%s world=%s "
                 "xyz=%.3f,%.3f,%.3f\n",abUse.pressTime,abUse.hint,abUse.value,abUse.wi,abUse.wo,
                 abUse.slot,abUse.range,abUse.pressed[0],abUse.pressed[1],abUse.pressed[2],
                 level.time,abUse.source.slot,abUse.wi,
                 ps->ammoclip[abUse.toClip],ps->ammo[abUse.toStock],ps->weapon,abUse.replacement.slot,
                 abUse.replacement.generation,abUse.wo,swap->cod1DropClip,swap->cod1DropReserve,swap->s.modelindex,
                 swap->s.modelindex2,swap->s.otherEntityNum2,swap->classname,world&&*world?world:"-",
                 swap->r.currentOrigin[0],swap->r.currentOrigin[1],swap->r.currentOrigin[2]);
        return;
    }
    if((cmd->buttons&BUTTON_ACTIVATE) || (cl->buttons&BUTTON_ACTIVATE) ||
       (cl->latched_buttons&BUTTON_ACTIVATE) || cmd->weapon!=abUse.wi ||
       !ActorBenchmarkUseExchanged(ps) || !G_Cod1EntitySameAllocation(&abUse.replacement)){
        ActorBenchmarkUseFail("post-exchange");return;
    }
    if(abUse.stage==AB_USE_RELEASE){
        if(!(cl->oldbuttons&BUTTON_ACTIVATE)){ActorBenchmarkUseFail("release");return;}
        ++abUse.releases;abUse.stage=AB_USE_SELECT;
        G_Printf("[ABDrop] stage=release tick=%d requested=%d\n",level.time,cmd->weapon);
    }
    if(abUse.stage==AB_USE_SELECT && ps->weapon==abUse.wi &&
       ps->weaponstate==WEAPON_READY && ps->weaponTime<=0){
        abUse.stage=AB_USE_READY;abUse.readyTime=level.time;
        G_Printf("[ABDrop] stage=ready tick=%d weapon=%d slot=%d clip=%d reserve=%d\n",
                 level.time,ps->weapon,abUse.slot,ps->ammoclip[abUse.toClip],ps->ammo[abUse.toStock]);
    }
}
static void ActorBenchmarkUseReport(void) {
    if(abUse.stage==AB_USE_WALK && ActorBenchmarkUsePlayer(g_entities)){
        const playerState_t *ps=&g_entities[0].client->ps;
        G_Printf("[ABDrop] stage=refused reason=approach-timeout hint=%d value=%d stable=%d "
                 "xyz=%.3f,%.3f,%.3f pitch=%.3f yaw=%.3f\n",ps->serverCursorHint,
                 ps->serverCursorHintVal,abUse.stable,ps->origin[0],ps->origin[1],ps->origin[2],
                 ps->viewangles[PITCH],ps->viewangles[YAW]);
    }
    if(abUse.stage)
        G_Printf("[ABDrop] stage=summary ready=%d walked=%d edges=%d releases=%d pressed=%d raised=%d\n",
                 abUse.stage==AB_USE_READY,abUse.walk,abUse.edges,abUse.releases,abUse.pressTime,abUse.readyTime);
}
