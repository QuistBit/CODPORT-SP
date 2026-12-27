/* Included in the same TU as the ordinary map factory. The test owns one
 * private program, one registration lease and the VM's exact ticket. It
 * never installs a campaign session, grants or map execution certificate. */
#include "../g_cod1_render_vehicle.h"
static struct {
    const rtVehicleExample_t *selection;
    GscProgram *program;
    GscRuntime *vm;
    GscVehicleSpawnTicket ticket;
    uint64_t epoch,token,soundEpoch;
    int start,tick,frame,busy,cancelled,bank,committed;
    char sound[256][128];
} rtFactory;
typedef struct { int (*current)(void *); void *context; } rtVehicleCall_t;

static int RT_FactoryExclusive(void) {
    return !gscTestSession && !gscTestId && !gscVehicleFramesSelected &&
           !gscOrdinaryBspSelected && !gscPlacedVehicleCount;
}
static int RT_FactoryEmpty(void) {
    int i;
    for (i=0;i<C1V14_CAPACITY;i++) if (gscVehicles[i].present) return 0;
    return 1;
}
static int RT_FactoryCurrent(void *user) {
    return user==&rtFactory && rtFactory.busy && !rtFactory.cancelled &&
           rtFactory.selection && G_RenderTestVehicleSelection()==rtFactory.selection &&
           RT_FactoryExclusive() && G_Cod1ScriptFrameEntered() && G_Cod1MapEntities() &&
           !level.spawning && !level.restarted && level.time==rtFactory.tick &&
           level.framenum==rtFactory.frame && g_gametype.integer==GT_SINGLE_PLAYER &&
           rtFactory.epoch && G_Cod1EntityMapEpoch()==rtFactory.epoch &&
           (!rtFactory.bank || (gscVehicleBankEpoch==rtFactory.epoch && gscSoundEpoch==rtFactory.epoch)) &&
           (!rtFactory.token || (rtFactory.vm && gsc_runtime_program_identity(rtFactory.vm)==rtFactory.token));
}
static int RT_FactoryCall(void *user) {
    rtVehicleCall_t *c=user;
    return RT_FactoryCurrent(&rtFactory) && c && c->current && c->current(c->context)==1 &&
           RT_FactoryCurrent(&rtFactory);
}
static int RT_FactoryPrepare(void *user,const GscVehicleSpawnRequest *q,GscVehicleSpawnTicket *t,
                             char *error,size_t n,int (*current)(void *),void *context) {
    rtVehicleCall_t c={current,context};
    const rtVehicleExample_t *s=rtFactory.selection;
    int ok;
    if (user!=&rtFactory || !RT_FactoryCall(&c) || !q || !t || rtFactory.ticket.operation ||
        !rtFactory.token || q->program!=rtFactory.token || q->precache_operation || q->now_ms ||
        strcmp(q->definition,s->definition) || strcmp(q->targetname,"rt_vehicle") ||
        strncmp(q->model,"xmodel/",7) || strcmp(q->model+7,s->model) ||
        q->origin[0]!=s->x || q->origin[1]!=s->y || q->origin[2]!=s->z ||
        q->angles[0]!=0 || q->angles[1]!=s->yaw || q->angles[2]!=0) return 0;
    ok=gscVehicleHost.prepare(gscVehicleHost.user,q,t,error,n,RT_FactoryCall,&c);
    if (t->operation && t->program==rtFactory.token && t->entity.epoch==rtFactory.epoch)
        rtFactory.ticket=*t;
    return ok==1 && rtFactory.ticket.operation && RT_FactoryCall(&c);
}
static int RT_FactoryFinish(void *user,const GscVehicleSpawnTicket *t,int commit,
                            char *error,size_t n,int (*current)(void *),void *context) {
    rtVehicleCall_t c={current,context};
    if (user!=&rtFactory || !rtFactory.busy || !t || !t->operation ||
        t->program!=rtFactory.token || t->operation!=rtFactory.ticket.operation ||
        !GscVehicleRef(&t->entity,&rtFactory.ticket.entity) ||
        (commit && (rtFactory.committed || !RT_FactoryCall(&c)))) return 0;
    if (gscVehicleHost.finish(gscVehicleHost.user,t,commit,error,n,RT_FactoryCall,&c)!=1) return 0;
    rtFactory.committed=commit;
    return !commit || RT_FactoryCall(&c);
}
static int RT_FactoryNotify(void *user,const GscEntityRef *owner,const char *event) {
    int awakened=0;
    return RT_FactoryCurrent(user) && GscVehicleRef(owner,&rtFactory.ticket.entity) &&
           gsc_notify_entity(rtFactory.vm,owner,event,&awakened)==1 && RT_FactoryCurrent(user);
}
static int RT_FactoryRejectFog(void *user,const GscFogEvent *event) {
    (void)user; (void)event;
    return 0;
}
static GscVehicleRow *RT_FactoryRow(void) {
    GscVehicleSpawnTicket *t=&rtFactory.ticket;
    GscVehicleRow *r=GscVehicleFind(&t->entity);
    if (!rtFactory.committed || !GscVehicleCommitted(r,&t->entity,t->operation) ||
        r->program!=rtFactory.token || t->program!=rtFactory.token ||
        r->mode || r->driver.epoch || !GscVehiclePrepared(r)) return NULL;
    return r;
}
int G_RenderTestVehicleClose(void) {
    GscVehicleRow *r;
    GscVehicleSpawnTicket *t=&rtFactory.ticket;
    if (rtFactory.busy) { rtFactory.cancelled=1; return 0; }
    if (!rtFactory.selection) return 1;
    if (gscVehicleBusy) return 0;
    rtFactory.busy=1;
    r=t->operation ? GscVehicleFind(&t->entity) : NULL;
    if (r && r->serial==t->operation && r->program==t->program &&
        !GscVehicleDestroy(r,1)) { rtFactory.busy=0; return 0; }
    if (rtFactory.vm) gsc_runtime_free(rtFactory.vm);
    if (rtFactory.program) gsc_program_free(rtFactory.program);
    /* Restore only the registry the range actually installed. The bank
     * is shared GAME state. Never sweep map-owned objects or other rows. */
    if (rtFactory.bank && rtFactory.epoch==gscVehicleBankEpoch &&
        RT_FactoryExclusive() && RT_FactoryEmpty()) {
        if (gscSoundEpoch==rtFactory.epoch && rtFactory.epoch==G_Cod1EntityMapEpoch() &&
            !memcmp(gscSoundIndices,gscVehicleBank.aliases,sizeof(rtFactory.sound))) {
            memcpy(gscSoundIndices,rtFactory.sound,sizeof(rtFactory.sound));
            gscSoundEpoch=rtFactory.soundEpoch;
        }
        memset(&gscVehicleBank,0,sizeof(gscVehicleBank));
        memset(&gscVehicleScratch,0,sizeof(gscVehicleScratch));
        gscVehicleBankEpoch=0;
    }
    memset(&rtFactory,0,sizeof(rtFactory));
    return 1;
}
const char *G_RenderTestVehicleOpen(GscEntityRef *out) {
    const rtVehicleExample_t *s=G_RenderTestVehicleSelection();
    GscVehicleSpawnHost factory={&rtFactory,RT_FactoryPrepare,RT_FactoryFinish};
    char script[384],error[384]={0};
    const C1V14Definition *d;
    const char *failure="vehicle-scope";
    int index;
    if (rtFactory.busy) { rtFactory.cancelled=1; return failure; }
    if (!s || !out || level.time<0 || rtFactory.selection || gscVehicleBusy ||
        gscVehicleBankEpoch || !RT_FactoryExclusive() || !RT_FactoryEmpty()) return failure;
    rtFactory.busy=1;
    rtFactory.selection=s;
    rtFactory.epoch=G_Cod1EntityMapEpoch();
    rtFactory.frame=level.framenum;
    rtFactory.tick=rtFactory.start=level.time;
    if (!RT_FactoryCurrent(&rtFactory)) goto done;
    failure="vehicle-resources";
    rtFactory.soundEpoch=gscSoundEpoch;
    memcpy(rtFactory.sound,gscSoundIndices,sizeof(rtFactory.sound));
    if (!GscVehicleResourcesBegin()) goto done;
    rtFactory.bank=1;
    if (!RT_FactoryCurrent(&rtFactory)) goto done;
    failure="unsupported";
    index=C1VR14_Definition(&gscVehicleBank,gscSoundIndices,s->definition);
    if (index<0 || (unsigned)index>=gscVehicleBank.count || index>=C1V14_DEFINITIONS) goto done;
    d=gscVehicleBank.definitions+index;
    if (!memchr(d->turretWeapon,0,sizeof(d->turretWeapon)) ||
        (*d->turretWeapon && Q_stricmp(d->turretWeapon,"none"))) goto done;
    /* Only the selected, validated static example contributes literals.
     * This small diagnostic program has no filesystem or campaign entry. */
    Com_sprintf(script,sizeof(script),
        "main(){v=spawnVehicle(\"xmodel/%s\",\"rt_vehicle\",\"%s\",(%d,%d,%d),(0,%d,0));}",
        s->model,s->definition,s->x,s->y,s->z,s->yaw);
    failure="vehicle-program";
    rtFactory.program=gsc_program_create_with_names();
    if (!rtFactory.program || !gsc_program_select_vehicle_spawn(rtFactory.program) ||
        !gsc_module_compile(rtFactory.program,"render_probe",script,error,sizeof(error)) ||
        !gsc_program_link_with_names(rtFactory.program,"render_probe",error,sizeof(error))) goto done;
    rtFactory.vm=gsc_runtime_new_with_names(rtFactory.program,RT_FactoryRejectFog,NULL,
        G_Cod1EntityHost(),G_Cod1EntityAccessHost(),G_Cod1EntityControlHost(),
        NULL,NULL,NULL,error,sizeof(error));
    if (!rtFactory.vm || !(rtFactory.token=gsc_runtime_program_identity(rtFactory.vm)) ||
        !gsc_runtime_select_vehicle_spawn(rtFactory.vm,&factory)) goto done;
    failure="spawnVehicle";
    if (!RT_FactoryCurrent(&rtFactory) || !gsc_start(rtFactory.vm) ||
        !RT_FactoryCurrent(&rtFactory) || !RT_FactoryRow()) goto done;
    *out=rtFactory.ticket.entity;
    failure=NULL;
done:
    if (failure && (*error || (rtFactory.vm && *gsc_runtime_error(rtFactory.vm))))
        G_Printf("[render_test] stage=vehicle_error reason=%s detail=%s\n",
                 failure,*error?error:gsc_runtime_error(rtFactory.vm));
    rtFactory.busy=0;
    if (failure) G_RenderTestVehicleClose();
    return failure;
}
int G_RenderTestVehicleStep(const GscEntityRef *owner,int *settled) {
    GscVehicleRow *r;
    int ok=0;
    if (rtFactory.busy) { rtFactory.cancelled=1; return 0; }
    if (!owner || !settled || !rtFactory.vm || !GscVehicleRef(owner,&rtFactory.ticket.entity) ||
        level.time<rtFactory.tick || level.framenum<rtFactory.frame || gscVehicleBusy) return 0;
    rtFactory.tick=level.time;
    rtFactory.frame=level.framenum;
    rtFactory.busy=1;
    if (RT_FactoryCurrent(&rtFactory) && (r=RT_FactoryRow()) &&
        gsc_advance(rtFactory.vm,rtFactory.tick-rtFactory.start)==1 &&
        RT_FactoryCurrent(&rtFactory) && r==RT_FactoryRow() &&
        GscVehicleFrameOne(r,rtFactory.tick,RT_FactoryCurrent,&rtFactory,RT_FactoryNotify,&rtFactory) &&
        RT_FactoryCurrent(&rtFactory) && r==RT_FactoryRow()) {
        *settled=!r->firstThink;
        ok=1;
    }
    rtFactory.busy=0;
    return ok;
}
