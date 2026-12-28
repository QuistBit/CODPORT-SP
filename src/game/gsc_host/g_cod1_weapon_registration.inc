#include "../g_cod1_weapon_registration.h"
#include "../../qcommon/cod1_model_configstring_r50.h"
#ifndef COD1_REGISTRATION_EXTRA_STORAGE
#define COD1_REGISTRATION_EXTRA_STORAGE(p,n) 0
#endif
/* Persistent guard/staging survives item-scene reset. No dynamic allocation. */
static struct {int active,cancelled;uint64_t serial;} weaponRegistrationGuard;
static uint64_t weaponRegistrationSerial;
static cod1AmmoRegistryReceipt_t weaponRegistrationRegistry;
static cod1WeaponRegistrationReceipt_t weaponRegistrationStage,weaponRegistrationFresh;
typedef struct {GscTestItemScene scene;uint64_t serial;int logical_ms,server_time,privateReads;
    const cod1AmmoRegistryReceipt_t *publication;
} WeaponRegistrationLease;
static int WeaponRegistrationPrivate(const void *p,size_t n) {
    int i;const cwDef_t *definition;uintptr_t first=(uintptr_t)p;
    if(n && n>UINTPTR_MAX-first)return 1;
    /* An unclassifiable active client pool must refuse before diagnostics. */
    if(!level.clients || level.maxclients<=0 || level.maxclients>MAX_CLIENTS ||
       sizeof(gclient_t)*(size_t)level.maxclients>UINTPTR_MAX-(uintptr_t)level.clients)return 1;
    if(CAR_StorageProtected(p,n) || COD1_REGISTRATION_EXTRA_STORAGE(p,n) || G_Cod1EntityStorageProtected(p,n) ||
       CAR_Overlap(p,n,level.clients,sizeof(gclient_t)*(size_t)level.maxclients) ||
       CAR_Overlap(p,n,G_Cod1PlayerNativeHost(),sizeof(GscPlayerNativeHost)) ||
       CAR_Overlap(p,n,&gscTestItem,sizeof(gscTestItem)) ||
       CAR_Overlap(p,n,&gscTestItemBusy,sizeof(gscTestItemBusy)) ||
       CAR_Overlap(p,n,&gscTestItemInitialization,sizeof(gscTestItemInitialization)) ||
       CAR_Overlap(p,n,&gscTestSession,sizeof(gscTestSession)) ||
       CAR_Overlap(p,n,&gscTestId,sizeof(gscTestId)) ||
       CAR_Overlap(p,n,&gscTestMapEpoch,sizeof(gscTestMapEpoch)) ||
       CAR_Overlap(p,n,&gscTestActorPrefixEpoch,sizeof(gscTestActorPrefixEpoch)) ||
       CAR_Overlap(p,n,&gscTestBusy,sizeof(gscTestBusy)) ||
       CAR_Overlap(p,n,&gscTestStopRequested,sizeof(gscTestStopRequested)) ||
       CAR_Overlap(p,n,&gscTestCompleted,sizeof(gscTestCompleted)) ||
       CAR_Overlap(p,n,&gscTestEntityMode,sizeof(gscTestEntityMode)) ||
       CAR_Overlap(p,n,&gscTestEnabled,sizeof(gscTestEnabled)) ||
       CAR_Overlap(p,n,&gscTestScript,sizeof(gscTestScript)) ||
       CAR_Overlap(p,n,&gscTestEntities,sizeof(gscTestEntities)) ||
       CAR_Overlap(p,n,&gscTestAiArrays,sizeof(gscTestAiArrays)) ||
       CAR_Overlap(p,n,&gscTestActorPrefix,sizeof(gscTestActorPrefix)) ||
       CAR_Overlap(p,n,&gscTestDeleteTransactions,sizeof(gscTestDeleteTransactions)) ||
       CAR_Overlap(p,n,&gscTestDeleteTransactionsSelected,sizeof(gscTestDeleteTransactionsSelected)) ||
       CAR_Overlap(p,n,cod1ItemCompiled,sizeof(cod1ItemCompiled)) ||
       CAR_Overlap(p,n,&weaponRegistrationGuard,sizeof(weaponRegistrationGuard)) ||
       CAR_Overlap(p,n,&weaponRegistrationSerial,sizeof(weaponRegistrationSerial)) ||
       CAR_Overlap(p,n,&weaponRegistrationRegistry,sizeof(weaponRegistrationRegistry)) ||
       CAR_Overlap(p,n,&weaponRegistrationStage,sizeof(weaponRegistrationStage)) ||
       CAR_Overlap(p,n,&weaponRegistrationFresh,sizeof(weaponRegistrationFresh)))return 1;
    if(CW_Count()<0 || CW_Count()>CW_MAX_DEFS)return 1;
    for(i=0;i<CW_Count();++i){definition=CW_Get(i);if(!definition||CAR_Overlap(p,n,definition,sizeof(*definition)))return 1;}
    return 0;
}
static int WeaponRegistrationBuffers(const cod1AmmoRegistryReceipt_t *registry,
    cod1WeaponRegistrationReceipt_t *out,char *error,size_t size) {
    return !WeaponRegistrationPrivate(registry,sizeof(*registry)) &&
        !WeaponRegistrationPrivate(out,sizeof(*out)) && !WeaponRegistrationPrivate(error,size) &&
        !CAR_Overlap(registry,sizeof(*registry),out,sizeof(*out)) &&
        !CAR_Overlap(registry,sizeof(*registry),error,size) && !CAR_Overlap(out,sizeof(*out),error,size);
}
static int WeaponRegistrationScope(const WeaponRegistrationLease *lease) {
    GscSessionClockR50 clock;
    const cod1AmmoRegistryReceipt_t *table=lease->publication?lease->publication:&weaponRegistrationRegistry;
    return weaponRegistrationGuard.active && !weaponRegistrationGuard.cancelled &&
        weaponRegistrationGuard.serial==lease->serial && !gscTestItemBusy &&
        /* CAR validates every definition byte and its token ownership against
         * the full projection. Reuse its exact descriptor fingerprint here;
         * no callback intervenes before the scene identity check. */
        (lease->privateReads || CAR_Current(table)) &&
        GscTestItemCurrentClockChecked(&lease->scene,1,table->descriptorFingerprint,&clock) &&
        lease->scene.registry_revision && lease->scene.registry_revision==gscTestItem.registry_revision &&
        lease->scene.registry_revision==CW_RegistryRevision() &&
        lease->scene.registry_revision==table->registryRevision &&
        lease->scene.operation_id==gscTestItem.operation_id &&
        !memcmp(lease->scene.registered,gscTestItem.registered,sizeof(lease->scene.registered)) &&
        !memcmp(lease->scene.complete,gscTestItem.complete,sizeof(lease->scene.complete)) &&
        !memcmp(lease->scene.published,gscTestItem.published,sizeof(lease->scene.published)) &&
        level.time==lease->server_time &&
        clock.state==GSC_SESSION_RUNNING && clock.logical_ms==lease->logical_ms;
}
/* Only adjacent to a successful exact check on this stack. Between it
 * and this call there are only clock reads, private range tests and byte
 * comparisons. Keep the whole scope check, including the live guard and
 * session, and revoke the flag before returning to any caller. */
static int WeaponRegistrationAdjacentScope(WeaponRegistrationLease *lease) {
    int ok;
#if defined(COD1_REGISTRATION_READ_API)
    lease->privateReads=G_Cod1RegistrationReadsActive();
#endif
    ok=WeaponRegistrationScope(lease);
    lease->privateReads=0;
    return ok;
}
static int WeaponRegistrationGet(const WeaponRegistrationLease *lease,int slot,char *text,size_t size) {
    if(!WeaponRegistrationScope(lease))return 0;
    memset(text,0,size);trap_GetConfigstring(slot,text,(int)size);
    return WeaponRegistrationScope(lease) && memchr(text,0,size)!=NULL;
}
static int WeaponRegistrationMarker(const WeaponRegistrationLease *lease) {
    static const unsigned keys[6]={C1CP47_F_ENABLE,C1CP47_F_MODE,C1CP47_K_SAVE,C1CP47_F_ENABLE,C1CP47_K_SAVE,C1CP47_F_MODE};
    int values[6]={1,lease->scene.mode,0,1,0,lease->scene.mode},i,value;char text[MAX_STRING_CHARS];
    for(i=0;i<6;++i) {
        if(!WeaponRegistrationScope(lease))return 0;
        value=GscConfigInteger47(keys[i]);
        if(!WeaponRegistrationScope(lease)||value!=values[i])return 0;
        if(i==0||i==5) {
            value=trap_Cvar_VariableIntegerValue(COD1_AMBIENT_MODULE_CVAR);
            if(!WeaponRegistrationScope(lease)||(uint32_t)value!=lease->scene.module_id)return 0;
        }
    }
    return lease->scene.marker_ready &&
        WeaponRegistrationGet(lease,CS_COD1_ITEM_PRECACHE,text,sizeof(text)) &&
        !strcmp(text,lease->scene.published);
}
/* One callback-free server scan replaces a lease check around every slot.
 * Keep both outer fences, and retain the original read path when the native
 * provider reports that it is unavailable. No lookup result is cached. */
static int WeaponRegistrationFindModelSlot(const WeaponRegistrationLease *lease,const char *name){
    char text[MAX_STRING_CHARS];int slot;
    if(!WeaponRegistrationScope(lease))return 0;
    slot=trap_Cod1FindModelConfigstringR50(name);
    if(!WeaponRegistrationScope(lease))return 0;
    if(slot>=0)return slot<MAX_MODELS?slot:0;
    for(slot=1;slot<MAX_MODELS;++slot){
        if(!WeaponRegistrationGet(lease,CS_MODELS+slot,text,sizeof(text)))return 0;
        if(!text[0])return 0;
        if(!strcmp(text,name))return slot;
    }
    return 0;
}
static int WeaponRegistrationModel(const WeaponRegistrationLease *lease,const char *name,
    cod1WeaponRegistrationModel_t *out) {
    char text[MAX_STRING_CHARS];int slot;
    cod1ModelResourceReference_t request,result,validated;
    slot=WeaponRegistrationFindModelSlot(lease,name);
    if(!slot)return 0;
    memset(&request,0,sizeof(request));request.version=COD1_MODEL_RESOURCE_REFERENCE_VERSION;
    request.bytes=sizeof(request);request.operation=COD1_MODEL_RESOURCE_QUERY;strcpy(request.name,name);
    if(!WeaponRegistrationScope(lease) || trap_Cod1ModelResourceReference(&request,&result)!=1 ||
       !WeaponRegistrationScope(lease))return 0;
    if(result.version!=request.version || result.bytes!=sizeof(result) || result.reserved ||
       result.operation!=COD1_MODEL_RESOURCE_QUERY || !result.scene ||
       result.slot<1 || result.slot>COD1_PRECACHE_MODELS ||
       !memchr(result.name,0,sizeof(result.name)) || strcmp(result.name,name))return 0;
    request=result;request.operation=COD1_MODEL_RESOURCE_VALIDATE;
    if(!WeaponRegistrationScope(lease) || trap_Cod1ModelResourceReference(&request,&validated)!=1 ||
       !WeaponRegistrationScope(lease) || memcmp(&request,&validated,sizeof(request)))return 0;
    out->configstringSlot=slot;out->resource=validated;
    return WeaponRegistrationGet(lease,CS_MODELS+slot,text,sizeof(text)) && !strcmp(text,name);
}
static int WeaponRegistrationReadRows(const WeaponRegistrationLease *lease,int selected,
    cod1WeaponRegistrationReceipt_t *out) {
    cod1ItemDescriptor_t descriptor;int index,i,j;unsigned char seen[CW_MAX_DEFS+1];
    const cod1AmmoRegistryReceipt_t *table=lease->publication?lease->publication:&weaponRegistrationRegistry;
    if(!WeaponRegistrationMarker(lease) ||
       selected<1 || selected>table->weaponCount)return 0;
    /* Only the public receipt owns a copy of the complete table. Private
     * projections initialize their header, marker and each reached row. */
    memset(out,0,lease->publication?offsetof(cod1WeaponRegistrationReceipt_t,registry):sizeof(*out));
    memset(seen,0,sizeof(seen));
    out->version=COD1_WEAPON_REGISTRATION_VERSION;out->bytes=sizeof(*out);
    out->sessionOwner=(uintptr_t)lease->scene.session;out->sessionId=lease->scene.id;
    out->mapEpoch=lease->scene.map_epoch;out->itemEpoch=lease->scene.epoch;
    out->incarnation=lease->scene.incarnation;out->operationId=lease->scene.operation_id;
    out->registryRevision=lease->scene.registry_revision;out->moduleId=lease->scene.module_id;
    out->fingerprint=lease->scene.fingerprint;out->selectedCAPIndex=selected;
    if(!lease->publication)out->registry=*table;
    memcpy(out->marker,lease->scene.published,sizeof(out->marker));
    index=table->weapons[selected].cwIndex+1;
    for(;;) {
        cod1WeaponRegistrationRow_t *row;
        if(index<1 || index>table->weaponCount || seen[index] ||
           out->count==CW_MAX_DEFS || !CI_Descriptor(index,&descriptor) || !descriptor.dynamic ||
           descriptor.type!=1 || descriptor.weapon_index!=index-1 ||
           !gscTestItem.registered[index] || !gscTestItem.complete[index])return 0;
        seen[index]=1;row=&out->rows[out->count++];
        if(lease->publication)memset(row,0,sizeof(*row));
        row->itemIndex=index;row->cwIndex=index-1;
        row->capIndex=0;
        for(i=1;i<=table->weaponCount;++i)
            if(table->weapons[i].cwIndex==row->cwIndex){row->capIndex=i;break;}
        if(!row->capIndex || strcmp(table->weapons[row->capIndex].name,descriptor.internal_name))return 0;
        row->descriptor=descriptor;
        if(!descriptor.linked_index || descriptor.linked_index==out->rows[0].itemIndex)break;
        index=descriptor.linked_index;
    }
    for(i=0;i<out->count;++i)for(j=0;j<2;++j)
        if(out->rows[i].descriptor.model_present[j] && out->rows[i].descriptor.models[j][0] &&
           !WeaponRegistrationModel(lease,out->rows[i].descriptor.models[j],&out->rows[i].models[j]))return 0;
    return WeaponRegistrationMarker(lease);
}
/* Share just the exact CAR comparison within ONE callback-free projection.
 * The output is private. CI_Descriptor, CW and the clock read synchronously,
 * and only the paired server guarantees the remaining reads. Retain every
 * control, time, cancellation, marker, model and ownership check. On every
 * exit discard this proof before any caller callback or publication. */
static int WeaponRegistrationProject(WeaponRegistrationLease *lease,int selected,
    cod1WeaponRegistrationReceipt_t *out) {
    int ok;
    if(!WeaponRegistrationScope(lease))return 0;
#if defined(COD1_REGISTRATION_READ_API)
    lease->privateReads=G_Cod1RegistrationReadsActive();
#endif
    ok=WeaponRegistrationReadRows(lease,selected,out);
    lease->privateReads=0;
    return ok && WeaponRegistrationScope(lease);
}
static int WeaponRegistrationOpen(WeaponRegistrationLease *lease,
    const cod1AmmoRegistryReceipt_t *publication) {
    const cod1AmmoRegistryReceipt_t *table=publication?publication:&weaponRegistrationRegistry;
    GscSessionClockR50 clock;
    if(weaponRegistrationGuard.active){weaponRegistrationGuard.cancelled=1;return 0;}
    if(weaponRegistrationSerial==UINT64_MAX)return 0;
    weaponRegistrationGuard.active=1;weaponRegistrationGuard.cancelled=0;
    weaponRegistrationGuard.serial=++weaponRegistrationSerial;
    memset(lease,0,sizeof(*lease));lease->serial=weaponRegistrationSerial;lease->publication=publication;
    lease->scene=gscTestItem;lease->server_time=level.time;
    if(!CAR_Current(table) ||
       !GscTestItemCurrentClockChecked(&lease->scene,1,table->descriptorFingerprint,&clock))return 0;
    lease->logical_ms=clock.logical_ms;return WeaponRegistrationAdjacentScope(lease);
}
static int WeaponRegistrationBegin(WeaponRegistrationLease *lease) {
    return WeaponRegistrationOpen(lease,NULL);
}
static void WeaponRegistrationEnd(void) {weaponRegistrationGuard.active=0;weaponRegistrationGuard.cancelled=0;}
/* Begin already validated the live registry. The very first projection
 * immediately follows it. Pass this fact into its entry check only. The
 * projection still does a full CAR check after the last external read.
 * Every later projection follows a caller callback and must read afresh. */
static int WeaponRegistrationInitialProject(WeaponRegistrationLease *lease,int selected,
    cod1WeaponRegistrationReceipt_t *out) {
    int ok;
    if(!WeaponRegistrationBegin(lease))return 0;
#if defined(COD1_REGISTRATION_READ_API)
    lease->privateReads=G_Cod1RegistrationReadsActive();
#endif
    ok=WeaponRegistrationProject(lease,selected,out);
    lease->privateReads=0;
    return ok;
}
static int WeaponRegistrationDropBuffers(cod1WeaponRegistrationRow_t *row,char *error,size_t size) {
    return row && !WeaponRegistrationPrivate(row,sizeof(*row)) &&
        !WeaponRegistrationPrivate(error,size) && !CAR_Overlap(row,sizeof(*row),error,size);
}
/* The private legacy caller proved the table address via GAME. Its bytes
 * are still compared to the full snapshot around each callback. Public
 * callers keep all the original receipt and input range checks. */
static int WeaponRegistrationReadBuffers(const cod1AmmoRegistryReceipt_t *input,
    cod1WeaponRegistrationReceipt_t *out,char *error,size_t size,cod1WeaponRegistrationRow_t *row) {
    return row?(!out && WeaponRegistrationDropBuffers(row,error,size)):
        WeaponRegistrationBuffers(input,out,error,size);
}
static void WeaponRegistrationSelect(int selected,cod1WeaponRegistrationRow_t *row) {
    int i;
    memset(row,0,sizeof(*row));
    for(i=0;i<weaponRegistrationStage.count;i++)
        if(weaponRegistrationStage.rows[i].cwIndex==selected-1)
            *row=weaponRegistrationStage.rows[i];
}
static int WeaponRegistrationRead(const cod1AmmoRegistryReceipt_t *input,int selected,
    cod1WeaponRegistrationReceipt_t *out,char *error,size_t size,int (*current)(void *),void *context,
    cod1WeaponRegistrationRow_t *row) {
    WeaponRegistrationLease lease;int phase,ok=0;
    if(!WeaponRegistrationReadBuffers(input,out,error,size,row) || !input || (!out && !row) || !current)return 0;
    if(weaponRegistrationGuard.active){weaponRegistrationGuard.cancelled=1;return 0;}
    weaponRegistrationRegistry=*input;
    if(!WeaponRegistrationInitialProject(&lease,selected,&weaponRegistrationStage))goto done;
    for(phase=0;phase<2;++phase) {
        if(!WeaponRegistrationReadBuffers(input,out,error,size,row) || memcmp(input,&weaponRegistrationRegistry,sizeof(*input)) ||
           !WeaponRegistrationAdjacentScope(&lease) || current(context)!=1 ||
           !WeaponRegistrationReadBuffers(input,out,error,size,row) || memcmp(input,&weaponRegistrationRegistry,sizeof(*input)) ||
           !WeaponRegistrationProject(&lease,selected,&weaponRegistrationFresh) ||
           memcmp(&weaponRegistrationFresh,&weaponRegistrationStage,sizeof(weaponRegistrationStage)))goto done;
    }
    if(!WeaponRegistrationReadBuffers(input,out,error,size,row) || memcmp(input,&weaponRegistrationRegistry,sizeof(*input)) ||
       !WeaponRegistrationAdjacentScope(&lease))goto done;
    if(row)WeaponRegistrationSelect(selected,row);
    else memcpy(out,&weaponRegistrationStage,sizeof(*out));
    ok=1;
done:
    WeaponRegistrationEnd();
    if(!ok && WeaponRegistrationReadBuffers(input,out,error,size,row))
        GscTestError(error,size,"completed dynamic weapon registration is unavailable or changed");
    return ok;
}
int G_Cod1ReadWeaponRegistration(const cod1AmmoRegistryReceipt_t *input,int selected,
    cod1WeaponRegistrationReceipt_t *out,char *error,size_t size,int (*current)(void *),void *context) {
    return WeaponRegistrationRead(input,selected,out,error,size,current,context,NULL);
}
#ifdef G_COD1_DROP_REGISTRATION_H
int G_Cod1ReadLegacyDropRegistration(const cod1AmmoRegistryReceipt_t *table,int selected,
    cod1WeaponRegistrationRow_t *row,char *error,size_t size,int (*current)(void *)) {
    if(!row || !G_Cod1OwnsDropRegistration(table,selected,current))return 0;
    return WeaponRegistrationRead(table,selected,NULL,error,size,current,NULL,row);
}
#endif
int G_Cod1WeaponRegistrationCurrent(const cod1WeaponRegistrationReceipt_t *input) {
    WeaponRegistrationLease lease;int ok=0;
    if(!input || WeaponRegistrationPrivate(input,sizeof(*input)))return 0;
    if(weaponRegistrationGuard.active){weaponRegistrationGuard.cancelled=1;return 0;}
    weaponRegistrationStage=*input;weaponRegistrationRegistry=weaponRegistrationStage.registry;
    if(WeaponRegistrationInitialProject(&lease,weaponRegistrationStage.selectedCAPIndex,&weaponRegistrationFresh) &&
       !memcmp(&weaponRegistrationFresh,&weaponRegistrationStage,sizeof(weaponRegistrationStage)) &&
       !WeaponRegistrationPrivate(input,sizeof(*input)) && !memcmp(input,&weaponRegistrationStage,sizeof(*input)) &&
       WeaponRegistrationAdjacentScope(&lease))ok=1;
    WeaponRegistrationEnd();return ok;
}

#ifdef G_COD1_DROP_REGISTRATION_H
/* The pending publication is selected by the real actor-drop owner. There
 * is no caller-provided function or token claiming to be a safe reader.
 * Compare only initialized fields. Both projections use one immutable CAR
 * for this interval and validate every linked item and both model slots. */
static int WeaponRegistrationSameClosure(const cod1WeaponRegistrationReceipt_t *a,
    const cod1WeaponRegistrationReceipt_t *b) {
    return a->count>0 && a->count<=CW_MAX_DEFS && a->count==b->count &&
        !memcmp(a,b,offsetof(cod1WeaponRegistrationReceipt_t,registry)) &&
        !memcmp(a->marker,b->marker,sizeof(a->marker)) &&
        !memcmp(a->rows,b->rows,a->count*sizeof(a->rows[0]));
}
int G_Cod1ReadDropWeaponRegistration(cod1WeaponRegistrationRow_t *row,char *error,size_t size) {
    const cod1DropPublication_t *owner=G_Cod1PendingDropPublication();
    WeaponRegistrationLease lease;
    int phase,ok=0;
    if(!owner || !WeaponRegistrationDropBuffers(row,error,size))return 0;
    if(weaponRegistrationGuard.active){weaponRegistrationGuard.cancelled=1;return 0;}
    if(!WeaponRegistrationOpen(&lease,owner->table))goto done;
    /* All three ordered live projections still execute. Both current reads
     * dispatch through the exact native actor reader, never through an
     * arbitrary external callback. The ordinary public API stays separate. */
    lease.privateReads=1;
    for(phase=0;phase<3;phase++) {
        cod1WeaponRegistrationReceipt_t *projection=phase?&weaponRegistrationFresh:&weaponRegistrationStage;
        if(phase && (!WeaponRegistrationDropBuffers(row,error,size) ||
           !WeaponRegistrationScope(&lease) || !G_Cod1DropPublicationFence(owner) ||
           !WeaponRegistrationDropBuffers(row,error,size)))goto done;
        if(G_Cod1PendingDropPublication()!=owner || owner->table!=lease.publication ||
           !WeaponRegistrationScope(&lease) ||
           !WeaponRegistrationReadRows(&lease,owner->selected,projection))goto done;
        /* Before either current pair or release, even a provider breaking
         * its read-only offer cannot pass a changed registry image. */
        lease.privateReads=0;
        if(!WeaponRegistrationScope(&lease) ||
           (phase && !WeaponRegistrationSameClosure(projection,&weaponRegistrationStage)))goto done;
        lease.privateReads=1;
    }
    if(G_Cod1PendingDropPublication()!=owner || owner->table!=lease.publication ||
       !WeaponRegistrationDropBuffers(row,error,size) || !WeaponRegistrationScope(&lease))goto done;
    /* CAP and CW order need not match. Retain the selected CW row from
     * the verified dependency closure, including a possible linked row. */
    WeaponRegistrationSelect(owner->selected,row);
    ok=1;
done:
    WeaponRegistrationEnd();
    if(!ok && WeaponRegistrationDropBuffers(row,error,size))
        GscTestError(error,size,"completed dynamic weapon registration is unavailable or changed");
    return ok;
}
#endif
