/* GAME 24AAA -> 240xx/248xx. A linear shell uses the missile movement
 * and material rules. Only the grenade path owns observation and bounce. */
typedef struct {
    const cod1NativeGrenadeTurn_t *turn;
    C1VehicleProjectile captured;
    cod1GrenadeTerminal_t terminal;
    int type;
} C1VehicleFlight;

static int VehicleFlightCurrent(void *user) {
    C1VehicleFlight *f=user;
    const C1VehicleProjectile *p=&f->captured;
    const GscEntityRef *ref=G_Cod1MissileTurnCurrent(f->turn,f->type);
    const cwDef_t *weapon;
    const gentity_t *entity;
    if (!ref || ref->slot>=ENTITYNUM_WORLD || memcmp(ref,&p->ref,sizeof(*ref)) ||
        memcmp(p,cod1VehicleRounds+ref->slot,sizeof(*p)) || cod1VehicleLaunching ||
        !G_Cod1EntitySameAllocation(&p->owner) || p->lastFrame!=level.framenum ||
        !NativeGrenadeTerminalCurrent(&f->terminal,f->type) ||
        p->revision!=CW_RegistryRevision() || !(weapon=CW_Get(p->item-1)) || weapon->hash!=p->hash)
        return 0;
    entity=g_entities+ref->slot;
    if (f->type==ET_MISSILE)
        return VehicleRoundBody(p) && entity->r.linked;
    return entity->freeAfterEvent && entity->eventTime==f->terminal.now &&
        entity->r.eventTime==f->terminal.now && !entity->nextthink &&
        entity->parent==g_entities+p->owner.slot && entity->r.ownerNum==(int)p->owner.slot &&
        entity->s.otherEntityNum==(int)p->owner.slot && entity->s.weapon==WP_NONE;
}

static int VehicleFlightWater(void *user,const cod1NativeGrenadeWater_t *contact) {
    C1VehicleFlight *f=user;
    return contact && !memcmp(&contact->missile,&f->terminal.ref,sizeof(contact->missile)) &&
        VehicleFlightCurrent(f) && NativeProjectilePublishWater(contact) && VehicleFlightCurrent(f);
}

/* CS_QueryTrace can merge startsolid from a target without shortening
 * the clear world ray. 24AAA publishes that endpoint before zeroing
 * the fraction. There is a blast there, but no direct target. */
static int VehicleFlightSolidExit(const gentity_t *entity,const cod1NativeGrenadeMove_t *move,int now) {
    const trace_t *trace=&move->contact.trace;
    vec3_t end;
    if (trace->entityNum!=ENTITYNUM_NONE || !trace->startsolid || trace->allsolid ||
        trace->fraction!=0 || trace->contents || trace->surfaceFlags || CI_TraceBits(trace) ||
        !NativeGrenadeTrajectoryPosition(&entity->s.pos,now,end)) return 0;
    /* V59 computes even a full endpoint as start plus the float delta. */
    VectorSubtract(end,move->start,end);
    VectorAdd(move->start,end,end);
    return VectorCompare(trace->endpos,end);
}

static int VehicleFlightFinish(C1VehicleFlight *f,const cod1NativeGrenadeMove_t *move) {
    const C1VehicleProjectile *p=&f->captured;
    cod1GrenadeTerminal_t *terminal=&f->terminal;
    gentity_t *entity=g_entities+p->ref.slot;
    const GscEntityRef *hit=move&&move->target.epoch?&move->target:NULL;
    if (move) {
        const trace_t *trace=&move->contact.trace;
        int noMarks;
        vec3_t normal;
        if (hit ? (hit->slot>=ENTITYNUM_WORLD || trace->entityNum!=(int)hit->slot ||
                   !G_Cod1EntitySameAllocation(hit)) :
                  (trace->entityNum!=ENTITYNUM_WORLD && !VehicleFlightSolidExit(entity,move,terminal->now)))
            return 0;
        if (p->damage) {
            if (hit && (!G_Cod1VehicleDirectImpact(&p->owner,&p->ref,hit,move->published,
                    p->launch.velocity,p->damage) || !VehicleFlightCurrent(f))) return 0;
            if (!G_Cod1VehicleRoundTriggers(&p->ref,&p->owner,move->published,trace->endpos) ||
                !VehicleFlightCurrent(f)) return 0;
        }
        /* Vehicle rocket definitions have no inventory mapping. Deliver
         * their material/normal through the existing rocket receiver. */
        noMarks=(CI_TraceBits(trace)&CI_NOMARKS)||(trace->surfaceFlags&SURF_NOMARKS);
        VectorCopy(trace->plane.normal,normal);
        G_AddEvent(entity,noMarks?EV_COD1_ROCKET_EXPLODE_NOMARKS:EV_COD1_ROCKET_EXPLODE,DirToByte(normal));
        if (!VehicleFlightCurrent(f)) return 0;
        CR_WriteEvent(&entity->s,trace);
        NativeGrenadeTerminalState(terminal,trace->endpos);
        f->type=ET_GENERAL;
    } else {
        vec3_t previous,point;
        if (!NativeGrenadeTrajectoryPosition(&entity->s.pos,terminal->now,point)) return 0;
        VectorCopy(terminal->origin,previous);
        NativeGrenadeTerminalState(terminal,point);
        f->type=ET_GENERAL;
        if (!NativeProjectileExpireEvent(terminal,previous,1,VehicleFlightCurrent,f)) return 0;
    }
    if (!VehicleFlightCurrent(f)) return 0;
    if (p->inner && (!G_Cod1VehicleExplosion(&p->owner,hit,terminal->origin,p->radius,p->inner,
        p->outer,VehicleFlightCurrent,f) || !VehicleFlightCurrent(f))) return 0;
    trap_LinkEntity(entity);
    return VehicleFlightCurrent(f) && entity->r.linked;
}

static int VehicleFlightStep(C1VehicleFlight *f) {
    const C1VehicleProjectile *p=&f->captured;
    C1GrenadeTraceOwner ray;
    cod1NativeGrenadeMove_t move={0};
    int status;
    if (!VehicleFlightCurrent(f) || !NativeGrenadeRayOwner(&p->ref,&ray)) return 0;
    status=NativeGrenadeLinkMove(&ray,VehicleFlightWater,f,&move);
    if (status==COD1_NATIVE_GRENADE_RAY_READY) {
        VectorCopy(move.published,f->terminal.origin);
        if (!VehicleFlightCurrent(f) ||
            !G_Cod1VehicleRoundTriggers(&p->ref,NULL,move.start,move.published) ||
            !VehicleFlightCurrent(f)) return 0;
        if (move.contact.trace.fraction!=1) {
            if (move.contact.trace.surfaceFlags&SURF_NOIMPACT) {
                G_FreeEntity(g_entities+p->ref.slot);
                return !G_Cod1EntitySameAllocation(&p->ref);
            }
            return VehicleFlightFinish(f,&move);
        }
    } else if (status!=COD1_NATIVE_GRENADE_RAY_STILL || !VehicleFlightCurrent(f)) return 0;
    return f->terminal.now<p->launch.due || VehicleFlightFinish(f,NULL);
}

/* Once recognized, even a failed turn consumes this dispatch. Do not
 * enter the other missile handler or apply an already committed hit again. */
static int VehicleProjectileFrame(gentity_t *entity) {
    C1VehicleFlight f={0};
    int slot=(int)(entity-g_entities),ok;
    C1VehicleProjectile *p;
    if (slot<0 || slot>=ENTITYNUM_WORLD) return 0;
    p=cod1VehicleRounds+slot;
    if (!p->ref.epoch || p->ref.slot!=(unsigned)slot || !G_Cod1EntitySameAllocation(&p->ref))
        return entity->s.eType==ET_MISSILE && entity->s.weapon==WP_NONE && C1VO14_Item(entity->s.time2,0)!=0;
    if (p->busy || p->failed || p->lastFrame==level.framenum || cod1VehicleLaunching) return 1;
    f.turn=G_Cod1NativeGrenadeEnter(&p->ref);
    if (!f.turn) return 1;
    if (!G_Cod1EntitySameAllocation(&p->owner)) {
        G_FreeEntity(entity);
        return 1;
    }
    p->busy=1;p->lastFrame=level.framenum;
    memcpy(&f.captured,p,sizeof(*p));
    f.terminal.ref=p->ref;f.terminal.launcher=p->owner;
    f.terminal.now=level.time;f.type=ET_MISSILE;
    VectorCopy(entity->r.currentOrigin,f.terminal.origin);
    ok=VehicleFlightStep(&f);
    if (!memcmp(&f.captured,p,sizeof(*p))) {
        p->busy=0;
        if (!ok) {
            p->failed=1;
            G_Printf("[CoD vehicle] shell %d owner %u refused at %d\n",slot,p->owner.slot,f.terminal.now);
            if (G_Cod1EntitySameAllocation(&f.captured.ref) && entity->s.eType==ET_MISSILE)
                G_FreeEntity(entity);
        }
    }
    return 1;
}
