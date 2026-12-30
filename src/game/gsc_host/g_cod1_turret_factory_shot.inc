/* An unoccupied gun has a model and a firing team, but no Actor lease.
 * Sample the registered skeleton at its current link pose. Both the muzzle
 * and the ray use the same controls as the most recent turret turn. */
static int TurretFactoryShotPrepare(C1TSTicket*t){
 const cod1TurretFire_t*q=t->factory;
 const cod1TurretStep_t*step=&q->step;
 const gentity_t*e=g_entities+t->request.entity.slot;
 const c1mrResource_t*model;
 C1TRecord*r=&t->gun;
 if(!ActorGenericMapMatches(&cod1GenericMapOwner)||!step->modelIndex||e->s.modelindex!=step->modelIndex||
    step->record.team<1||step->record.team>3||q->serial>=INT_MAX||
    q->damage<=0||q->rifle!=1||q->fireMs<=0||q->fireMs>INT_MAX/3||
    !isfinite(q->accuracy)||q->accuracy<0||q->accuracy>1||
    G_Cod1TurretPlacedSlotBusy((unsigned)step->pool))return 0;
 t->attackerTeam=step->record.team;
 if(!TurretShotTicketCurrent(t,1))return 0;
 model=TurretScriptedModel(step,t->current,t->context);
 if(!model||!TurretShotTicketCurrent(t,1))return 0;
 r->owner=step->owner;r->modelIndex=step->modelIndex;
 r->tracking=step->tracking;r->tracking.flags=(uint32_t)step->record.flags;
 r->controls[0]=r->tracking.pitch;r->controls[1]=r->tracking.yaw;
 r->controls[2]=r->tracking.pitchCorrection;r->placed.weapon.fireMs=q->fireMs;
 t->state.owner=r->owner;t->state.used=1;t->state.serial=q->serial;
 t->state.accuracy=q->accuracy;t->state.rifle=q->rifle;t->state.damage=q->damage;
 return C1TP_BuildPose(model,r->controls,0,&r->pose)&&
    C1TP_WorldMuzzle(&r->pose,e->r.currentOrigin,e->r.currentAngles,&r->flash)&&
    TurretRegistered(&step->resource,t->current,t->context)&&TurretShotTicketCurrent(t,1);
}
int G_Cod1ScriptedTurretShoot(const cod1TurretFire_t*fire,const GscTurretRequest*q,
 GscTurretReply*out,char*error,size_t size,int(*current)(void*),void*ctx,uint32_t*flags){
 return fire&&q&&q->entity.slot<ENTITYNUM_WORLD&&current&&current(ctx)==1&&
    TurretShotInvokeCore(fire,flags,q,out,error,size,current,ctx);
}
void G_Cod1ScriptedTurretSample(const cod1TurretStep_t*step){
 entityState_t*s=&g_entities[step->owner.slot].s;
 s->cod1TurretVersion=COD1_TURRET_WIRE_VERSION;
 s->cod1TurretEpochLo=(uint32_t)step->owner.epoch;
 s->cod1TurretEpochHi=(uint32_t)(step->owner.epoch>>32);
 s->cod1TurretGeneration=step->owner.generation;
 s->cod1TurretTick=level.time;
 s->cod1TurretAngles[0]=step->tracking.pitch;
 s->cod1TurretAngles[1]=step->tracking.yaw;
 s->cod1TurretAngles[2]=step->tracking.pitchCorrection;
 s->loopSound=step->record.soundMsec>0;
}
int G_Cod1ScriptedTurretStop(const GscEntityRef*owner,uint32_t serial,int(*current)(void*),void*ctx){
 C1TSRecord last={0};
 GscEntityRef event={0};
 vec3_t point,zero={0};
 gentity_t*e;
 if(!owner||!serial||!current||cod1TurretShotBusyEpoch||!current(ctx)||
    !G_Cod1EntitySameAllocation(owner)||!G_Cod1TurretFactoryOwns(owner))return 0;
 last.owner=*owner;last.serial=serial;
 VectorCopy(g_entities[owner->slot].r.currentOrigin,point);
 e=TurretShotAllocate(point,&event);
 if(!e||!current(ctx)||!G_Cod1EntitySameAllocation(&event)){TurretShotDrop(&event);return 0;}
 TurretShotPacket(e,&last,level.time,C1TS_EVENT_STOP,point,zero,zero);
 trap_LinkEntity(e);
 return current(ctx)&&G_Cod1EntitySameAllocation(&event);
}
