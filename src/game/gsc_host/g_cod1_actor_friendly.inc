/* GAME 1DA60 / 1DCA0. EndFrame owns the sight target, while weapon
 * processing only consumes the preceding snapshot's decision. Never
 * replace a target by another allocation which happens to use its slot. */
#include "../bg_cod1_friendly14.h"
#include "../bg_cod1_bullet_priority14.h"
#include "../g_cod1_gsc_event_payload.h"
#include "../g_cod1_campaign_api47.h"
extern vmCvar_t g_friendlyfireDist,g_friendlyfireUseDist,g_friendlyfireUseTime;
extern int G_Cod1FriendlyRay(gentity_t*,cod1LocationTraceRequest_t*);
extern int G_Cod1GscMapInitialTick(void);

typedef struct {
    cod1ActorLease_t player,actor;
    GscEntityRef focus;
    int flags,deadline;
} C1FriendlyFrame;
static C1FriendlyFrame cod1Friendly;

static int ActorFriendlyPlayer(gentity_t*e,cod1ActorLease_t*l){
    GscEntityRef ref;
    return e==g_entities&&level.clients&&e->client==level.clients&&e->inuse&&
        G_Cod1EntityCapture(e,&ref)&&SentientLeaseForEntity(&ref,l)&&
        l->kind==COD1_ACTOR_LEASE_PLAYER&&G_Cod1PlayerLifetimeOwnsSentient(&ref,l->serial);
}

static int ActorFriendlyHit(C1FriendlyFrame*next,const cod1LocationTraceResult_t*hit,
                            const float eye[3]){
    const int slot=hit->trace.entityNum;
    const cod1ActorRecord_t*a=NULL;
    const uint32_t contents=(uint32_t)hit->trace.contents;
    int team=0;
    GscEntityRef ref;
    C1FF14Aim aim;
    cod1ActorLease_t other={0};
    gentity_t*target;
    if(slot>=ENTITYNUM_WORLD||!(contents&0x4000u)||(hit->trace.surfaceFlags&SURF_NOIMPACT))return 1;
    if(slot<=0||slot>=level.num_entities)return 0;
    target=g_entities+slot;
    if(!G_Cod1EntityCapture(target,&ref))return 0;
    if(cod1SentientByEntity[slot]){
        if(!SentientLeaseForEntity(&ref,&other))return 0;
        team=cod1Sentients[other.sentientIndex].defaults.team;
        if(other.kind==COD1_ACTOR_LEASE_ACTOR){
            cod1SpatialActorKey_t key=ActorSpatialKey(&other);
            a=cod1Actors+other.actorIndex;
            if(!a->nativeDataInitialized||a->spatial.busy||!a->spatial.linked||
               a->dobj.busy||a->modelBusy||a->modelMethodBusy)return 0;
            if(hit->part.kind&&(!a->dobj.present||memcmp(&hit->part.actor,&key,sizeof(key))||
               hit->part.topology!=a->dobj.summary.topologySerial||
               hit->part.model>=a->dobj.summary.modelCount||hit->part.bone>=a->dobj.summary.boneCount))return 0;
        }
    }
    if(!a&&(cod1ActorByEntity[slot]||hit->part.kind))return 0;
    aim=C1FF14Classify(eye,target->r.currentOrigin,g_friendlyfireDist.value,
        contents,(uint32_t)hit->trace.surfaceFlags,cod1Sentients[next->player.sentientIndex].defaults.team,
        other.serial!=0,team,a!=NULL,a?a->nativeData.actor.dontavoidplayer:0,
        a?a->defaults.lifeWords[(0x2d0-0x26c)/4]:0);
    if(aim.focused){
        next->focus=ref;
        if(a)next->actor=other;
        next->flags=aim.flags;
    }
    return 1;
}

int G_Cod1FriendlyFrame(gentity_t*ent){
    C1FriendlyFrame next={0};
    cod1LocationTraceRequest_t ray,sent;
    cod1LocationTraceResult_t hit={0};
    playerState_t*ps;
    int now=level.time,status,same;
    if(ent!=g_entities||!level.clients||ent->client!=level.clients)return 1;
    ps=&ent->client->ps;
    if(!G_Cod1GscNativeCampaignActive()||!ps->commandTime||now<=500||ent->health<=0||
       level.spawning||level.restarted||level.intermissiontime||G_Cod1GscMapInitialTick()){
        /* There are no animated hit volumes at script creation. Never
         * carry the previous map's sight target through that snapshot. */
        memset(&cod1Friendly,0,sizeof(cod1Friendly));
        ps->stats[STAT_COD1_EDGES]&=~C1FF14_KEEP;
        return 1;
    }
    if(!ActorFriendlyPlayer(ent,&next.player)||!G_Cod1FriendlyRay(ent,&ray))return 0;
    same=!memcmp(&next.player,&cod1Friendly.player,sizeof(next.player));
    if(same)next.deadline=cod1Friendly.deadline;
    sent=ray;
    status=trap_Cod1LocationTrace(&sent,&hit);
    if(status!=COD1_SPATIAL_OK||hit.version!=COD1_LOCATION_TRACE_VERSION||
       hit.bytes!=sizeof(hit)||(unsigned)hit.trace.entityNum>=MAX_GENTITIES||
       !isfinite(hit.trace.fraction)||hit.trace.fraction<0||hit.trace.fraction>1||
       memcmp(&sent,&ray,sizeof(ray))||level.time!=now||level.restarted||
       !ActorLeaseValid(&next.player)||ent->client!=level.clients||
       !G_Cod1PlayerLifetimeOwnsSentient(&next.player.entity,next.player.serial)||
       !ActorFriendlyHit(&next,&hit,ray.start)){
        G_Printf("[friendly] trace refused tick=%d status=%d slot=%d\n",now,status,hit.trace.entityNum);
        return 0;
    }
    if(!same||!cod1Friendly.actor.serial||!ActorLeaseValid(&cod1Friendly.actor))
        cod1Sentients[next.player.sentientIndex].rawGoal.node004c=0;
    if(g_debugMove.integer>1&&(next.flags!=cod1Friendly.flags||
       !ActorRefEqual(&next.focus,&cod1Friendly.focus))&&(next.flags||cod1Friendly.flags))
        G_Printf("[friendly] tick=%d focus=%u flags=%08x hit=%d\n",now,next.focus.slot,next.flags,hit.trace.entityNum);
    cod1Friendly=next;
    ps->stats[STAT_COD1_EDGES]=C1FF14Pack(ps->stats[STAT_COD1_EDGES],next.flags);
    return 1;
}

extern int G_Cod1CoverGive(uint64_t,int,int,uint64_t,unsigned,uint64_t,unsigned,int);
/* 4DD50 dispatches the first callback down the actual stack. Prepare
 * 59230, 5B6A0, 65640 or 5E990 before replacing either physical owner. */
static int ActorFriendlyPosition(const C1FriendlyFrame*f,int now){
    cod1ActorRecord_t*a=cod1Actors+f->actor.actorIndex;
    cod1SentientRecord_t*from=cod1Sentients+f->actor.sentientIndex;
    cod1SentientRecord_t*to=cod1Sentients+f->player.sentientIndex;
    const unsigned slot=from->rawGoal.node0040,previous=to->rawGoal.node0040;
    const int following=from->rawGoal.entityGoal.epoch&&(from->rawGoal.node004c||from->followPending);
    const float*pos=g_entities[f->actor.entity.slot].r.currentOrigin;
    unsigned char path[C1PF_BYTES];
    cod1ActorCriticalState_t queue;
    C1AC14Node node;
    int i,state=0,retire=0,reset=0,append=0;
    if(!slot)return !from->claimGraph&&!a->turretMount.claimedNode40;
    if((following&&(from->chainGraph!=from->claimGraph||!ActorFollowTarget(from)))||
       !ActorClaimRead(&f->actor,now,&node)||to->defaults.team!=from->defaults.team||
       (previous?to->claimGraph!=from->claimGraph:to->claimGraph!=0)||
       (unsigned)a->turretMount.currentTop>=6)return 0;
    for(i=a->turretMount.currentTop;i>=0;i--){
        int s=a->turretMount.currentStack[i];
        if(s==1||s==2||s==4||s==5){state=s;break;}
    }
    queue=ActorStateQueueKernel(a);
    if(!state||(unsigned)queue.top>=sizeof(queue.stack)/sizeof(queue.stack[0]))return 0;
    if(state==1)append=queue.stack[queue.top]==1;
    else if(state==2){
        retire=1;
        if(queue.stack[0]==2&&a->scriptedController.timer28==211){
            cod1ActorLease_t enemy;
            if(!SentientLeaseForEntity(&from->enemy,&enemy))return 0;
            append=(int32_t)a->observations.row[enemy.sentientIndex].word[7]>now;
            reset=1;
        }
    }else if(state==4){
        const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
        if(C1PFShort(p,0x380)>0&&C1PFFloat(p,0x38c)==node.position[0]&&
           C1PFFloat(p,0x390)==node.position[1]&&C1PFFloat(p,0x394)==node.position[2])retire=1;
    }else if((a->scriptedController.timer28==601||a->scriptedController.timer28==604)&&
             (!a->turretMount.blocker1164Known||a->turretMount.blocker1164||a->grenade1164.generation))return 0;
    if(append){
        if(!Cod1ActorCriticalAppend(&queue,1,1))return 0;
        queue.stack[queue.top]=1;
    }
    if(retire){
        if((a->pathGraphReceipt&&a->pathGraphReceipt!=from->claimGraph)||
           !C1PFRetire(path,(const unsigned char*)a->defaults.pathWords,pos))return 0;
        C1PFSetWord(path,0x380,0);
    }
    if(!G_Cod1CoverGive(from->claimGraph,from->defaults.team,now,f->actor.serial,slot,
                        f->player.serial,previous,state==5))return 0;
    to->claimGraph=from->claimGraph;to->rawGoal.node0040=to->rawGoal.node004c=slot;
    from->claimGraph=0;from->rawGoal.node0040=from->rawGoal.node004c=0;
    /* Giving the physical point to the player does not end a live
     * setgoalentity. Let the next formation pass choose its replacement. */
    if(following)from->followPending=1;
    a->turretMount.claimedNode40=0;a->combat.coverRoot=0;
    if(append)ActorStateQueueCommit(a,&queue);
    if(retire){memcpy(a->defaults.pathWords,path,sizeof(path));a->pathGraphReceipt=0;}
    if(state==2)a->defaults.cell0774=0;
    if(reset)ActorMapCombatTimer(&a->scriptedController,now,202);
    return 1;
}

/* Both commands wake the same script wait. Only the weapon request
 * above the USE latch may ask an ally to surrender a cover position. */
static int ActorFriendlyTrigger(const cod1ActorLease_t *player,const cod1ActorLease_t *actor,
                                int now,int direct){
    GscEventValue value={0};
    int awakened=0;
    cod1Friendly.deadline=now+g_friendlyfireUseTime.integer;
    value.kind=GSC_EVENT_ENTITY;value.entity=player->entity;
    if(!G_Cod1GscTestEntityEventWithPayload(g_entities+actor->entity.slot,"trigger",&value,1,&awakened)||
       !ActorLeaseValid(player)||!ActorLeaseValid(actor)||level.time!=now)return 0;
    if(g_debugMove.integer>1)
        G_Printf("[friendly use] tick=%d slot=%u awakened=%d deadline=%d direct=%d\n",
            now,actor->entity.slot,awakened,cod1Friendly.deadline,direct);
    return 1;
}

/* A linked campaign model may have zero legacy r.contents. Trace the fresh
 * activation segment against the same physical poses used for friendly
 * sight. The caller also keeps the earlier solid/body hit as a hard limit. */
int G_Cod1FriendlyUseTrace(gentity_t *ent,const float eye[3],const float end[3],
                           float limit,trace_t *result){
    const int now=level.time;
    C1FriendlyFrame focus={0};
    cod1LocationTraceRequest_t ray,sent;
    cod1LocationTraceResult_t hit={0};
    if(!G_Cod1GscNativeCampaignActive()||level.spawning||level.restarted||
       level.intermissiontime||now<cod1Friendly.deadline||
       !ActorFriendlyPlayer(ent,&focus.player)||
       memcmp(&focus.player,&cod1Friendly.player,sizeof(focus.player)))return 0;
    C1B14TraceRequest(&ray,ent->s.number,0,eye,end);
    ray.mask=UINT32_C(0x2280e001);
    sent=ray;
    if(trap_Cod1LocationTrace(&sent,&hit)!=COD1_SPATIAL_OK||
       hit.version!=COD1_LOCATION_TRACE_VERSION||hit.bytes!=sizeof(hit)||
       memcmp(&sent,&ray,sizeof(ray))||level.time!=now||level.restarted||
       !ActorLeaseValid(&focus.player)||hit.trace.startsolid||hit.trace.allsolid||
       !(hit.trace.fraction>=0&&hit.trace.fraction<limit)||
       (hit.part.kind!=COD1_LOCATION_BOX&&hit.part.kind!=COD1_LOCATION_SURFACE)||
       !ActorFriendlyHit(&focus,&hit,eye)||!focus.actor.serial)return 0;
    *result=hit.trace;
    return 1;
}

/* +activate uses the allocation captured before its own trace, including
 * when the player is unarmed. The previous weapon focus is not a USE ray. */
int G_Cod1FriendlyActivate(gentity_t *ent,const GscEntityRef *playerRef,const GscEntityRef *hit){
    cod1ActorLease_t player,actor;
    const cod1ActorRecord_t *a;
    const int now=level.time;
    if(!hit||!playerRef||hit->slot>=ENTITYNUM_WORLD||!cod1ActorByEntity[hit->slot]||
       !G_Cod1GscNativeCampaignActive()||level.spawning||level.restarted||level.intermissiontime||
       !ActorFriendlyPlayer(ent,&player)||!ActorRefEqual(&player.entity,playerRef)||
       memcmp(&player,&cod1Friendly.player,sizeof(player))||
       !SentientLeaseForEntity(hit,&actor)||actor.kind!=COD1_ACTOR_LEASE_ACTOR||
       cod1Sentients[player.sentientIndex].defaults.team!=COD1_ACTOR_TEAM_ALLIES||
       cod1Sentients[actor.sentientIndex].defaults.team!=COD1_ACTOR_TEAM_ALLIES)return 0;
    a=cod1Actors+actor.actorIndex;
    if(!a->alive||!a->nativeDataInitialized||a->nativeData.entity.health<=0||
       a->nativeData.actor.useable!=1||a->spatial.busy||!a->spatial.linked||
       a->dobj.busy||a->modelBusy||a->modelMethodBusy||
       now<0||now<cod1Friendly.deadline||g_friendlyfireUseTime.integer>INT_MAX-now||
       !C1FF14Range(g_entities[hit->slot].r.currentOrigin,ent->r.currentOrigin,
                    g_friendlyfireUseDist.value,1))return 0;
    /* Once sent, do not fall through to a possibly replaced legacy target. */
    if(!ActorFriendlyTrigger(&player,&actor,now,1))
        G_Printf("[friendly use] direct trigger lost its owner tick=%d slot=%u\n",now,hit->slot);
    return 1;
}

int G_Cod1FriendlyConsume(gentity_t*ent){
    const C1FriendlyFrame frame=cod1Friendly;
    cod1ActorLease_t current;
    cod1ActorRecord_t*a;
    gentity_t*target;
    int now=level.time;
    if(ent!=g_entities||!level.clients||ent->client!=level.clients||
       !C1FF14Consume(&ent->client->ps.stats[STAT_COD1_EDGES]))return 1;
    if(!frame.actor.serial||!G_Cod1GscNativeCampaignActive()||ent->health<=0)return 1;
    if(!ActorFriendlyPlayer(ent,&current)||memcmp(&current,&frame.player,sizeof(current))||
       !ActorLeaseValid(&frame.actor)||!ActorRefEqual(&frame.focus,&frame.actor.entity))return 1;
    a=cod1Actors+frame.actor.actorIndex;
    target=g_entities+frame.focus.slot;
    if(!a->alive||!C1FF14Request(frame.flags,1,a->nativeData.entity.health,now,frame.deadline,
       ent->r.currentOrigin,target->r.currentOrigin,g_friendlyfireUseDist.value))return 1;
    /* Pmove runs before ClientThink latches +activate. Let a simultaneous
     * keydown use the current direct trace, without transferring cover. */
    if(a->nativeDataInitialized&&a->nativeData.actor.useable==1&&
       (ent->client->pers.cmd.buttons&~ent->client->buttons&BUTTON_ACTIVATE))return 1;
    if(!a->nativeDataInitialized||a->modelBusy||a->modelMethodBusy||a->spatial.busy||
       now<0||g_friendlyfireUseTime.integer>INT_MAX-now||
       !ActorFriendlyPosition(&frame,now))return 0;
    return ActorFriendlyTrigger(&current,&frame.actor,now,0);
}
