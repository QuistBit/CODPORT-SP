#include "../../qcommon/cod1_exact_bytes_r242.h"
#include "g_cod1_bsp_pages592.h"
#include "../g_cod1_spawner.h"
/* Explicit original-allocation BSP intake. No automatic actor dispatch. */
typedef struct {
    cod1PlacedActorSnapshot_t snapshot;
    C1BSP592_ALIGN unsigned short keyOffset[MAX_SPAWN_VARS];
    unsigned short valueOffset[MAX_SPAWN_VARS];
    unsigned short privateDecl[MAX_SPAWN_VARS],privateValue[MAX_SPAWN_VARS];
    char raw[MAX_SPAWN_VARS_CHARS];
    char originalClassname[128];
    uint64_t declarationReceipt;
} Cod1PlacedActorRecord;
static Cod1PlacedActorRecord cod1PlacedActors[MAX_GENTITIES];
typedef struct {int sealed;uint64_t receipt;const char *bytes;const unsigned short *keys,*values;size_t size,pairs;} C1Bsp592Match;
static C1Bsp592Match cod1PlacedFieldProof[MAX_GENTITIES];
_Static_assert(offsetof(Cod1PlacedActorRecord,keyOffset)==4096 && sizeof(Cod1PlacedActorRecord)%4096==0,"isolated placed BSP pages");
static size_t PlacedFieldPageBytes(void){return sizeof(Cod1PlacedActorRecord)-offsetof(Cod1PlacedActorRecord,keyOffset);}
static int PlacedFieldProofPrivate(const void*p,size_t n){return ActorOverlap(p,n,cod1PlacedFieldProof,sizeof(cod1PlacedFieldProof));}
static int PlacedFieldsUnseal(unsigned i){
 cod1PlacedFieldProof[i].receipt=0;
 if(cod1PlacedFieldProof[i].sealed&&!C1Bsp592Pages(cod1PlacedActors[i].keyOffset,PlacedFieldPageBytes(),1))return 0;
 memset(cod1PlacedFieldProof+i,0,sizeof(cod1PlacedFieldProof[i]));return 1;
}
static int PlacedFieldsUnsealAll(void){unsigned i;
 for(i=0;i<MAX_GENTITIES;i++)if(!PlacedFieldsUnseal(i))return 0;
 return 1;
}
static cod1BspFieldDeclarationHost_t cod1BspDeclarations;
static uint64_t cod1BspDeclarationEpoch;
static int cod1PlacedBusy;
static uint64_t cod1BspTextReceipt,cod1BspTextEpoch,cod1BspTextPending,cod1BspTextPendingEpoch;
static uint64_t cod1BspTextSerial;
static int cod1BspTextBusy;
static void ActorAitypeResourcesReset(void);
static struct {
    GscBspEntityField *fields;
    uint64_t epoch,receipt;
    uint32_t count,capacity;
    int consumed;
} cod1OrdinaryBsp;
static void ActorPlacedFieldsReset(void) {
    if(!PlacedFieldsUnsealAll()){G_Error("BSP field protection could not be released");return;}
    free(cod1OrdinaryBsp.fields);memset(&cod1OrdinaryBsp,0,sizeof(cod1OrdinaryBsp));
    memset(cod1PlacedActors,0,sizeof(cod1PlacedActors));
    memset(&cod1BspDeclarations,0,sizeof(cod1BspDeclarations));cod1BspDeclarationEpoch=0;
    cod1BspTextReceipt=cod1BspTextEpoch=cod1BspTextPending=cod1BspTextPendingEpoch=0;
    ActorAitypeResourcesReset();
}
static int PlacedTextEqual(const char *a,const char *b) {
    unsigned char x,y;do{x=(unsigned char)*a++;y=(unsigned char)*b++;
        if(x>='A'&&x<='Z')x=(unsigned char)(x+'a'-'A');
        if(y>='A'&&y<='Z')y=(unsigned char)(y+'a'-'A');
        if(x!=y)return 0;}while(x);return 1;
}
static int PlacedPlainText(const char *text) {
    size_t n;for(n=0;text[n];++n)if(n>=127||(unsigned char)text[n]<32||(unsigned char)text[n]>126||text[n]=='\\')return 0;
    return 1;
}
static int PlacedTokenBytes(const char *text,size_t *bytes) {
    uintptr_t base=(uintptr_t)level.spawnVarChars,p=(uintptr_t)text;size_t at,n;
    if(!text||level.numSpawnVarChars<0||level.numSpawnVarChars>MAX_SPAWN_VARS_CHARS||p<base)return 0;
    at=(size_t)(p-base);if(at>=(size_t)level.numSpawnVarChars)return 0;
    for(n=0;at+n<(size_t)level.numSpawnVarChars;++n)if(!text[n]){*bytes=n+1;return 1;}
    return 0;
}
static int PlacedRawEligible(const GscEntityRef *ref) {
    const gentity_t *e;
    if(!NativeStaticUnreserved(ref))return 0;
    e=&g_entities[ref->slot];
    return e->classname&&!strncmp(e->classname,"actor_",6)&&!(e->spawnflags&1)&&
        !e->r.linked&&!e->r.bmodel&&!e->r.contents&&!e->s.solid&&!e->neverFree;
}
static Cod1PlacedActorRecord *PlacedFind(const GscEntityRef *ref) {
    Cod1PlacedActorRecord *record;
    if(!ref||ref->slot>=MAX_GENTITIES||!ActorMapAvailable()||!G_Cod1EntitySameAllocation(ref))return NULL;
    record=&cod1PlacedActors[ref->slot];return ActorRefEqual(&record->snapshot.entity,ref)?record:NULL;
}
static int PlacedOriginalRaw(const GscEntityRef *ref) {
    Cod1PlacedActorRecord *record=PlacedFind(ref);cod1NativeStaticText_t classname;
    return record&&PlacedRawEligible(ref)&&NativeStaticTextCapture(g_entities[ref->slot].classname,&classname)&&
        classname.present&&!strcmp(classname.text,record->originalClassname);
}
static int PlacedDeclarationsCurrent(uint64_t receipt,uint64_t epoch) {
    int current;
    if(!epoch||epoch!=cod1EntityEpoch||epoch!=cod1BspDeclarationEpoch||receipt!=cod1BspDeclarations.receipt||!cod1BspDeclarations.current)return 0;
    current=cod1BspDeclarations.current(receipt);
    return current==1&&epoch==cod1EntityEpoch&&epoch==cod1BspDeclarationEpoch&&receipt==cod1BspDeclarations.receipt;
}
int G_Cod1EntitySelectBspFieldDeclarations(const cod1BspFieldDeclarationHost_t *input,char *error,size_t size) {
    cod1BspFieldDeclarationHost_t copy;uint64_t epoch;uint32_t i,j;int current;
    if(!input||!ActorArguments(input,sizeof(*input),NULL,0,error,size))return 0;
    if(cod1PlacedBusy||cod1BspDeclarationEpoch||!ActorMapAvailable()) {EntityError(error,size,"BSP declarations require an unbound current map");return 0;}
    copy=*input;
    if(copy.count>COD1_BSP_FIELD_DECLARATIONS_MAX||!copy.receipt||!copy.current)goto malformed;
    for(i=0;i<copy.count;++i){size_t n;cod1BspFieldDeclaration_t *field=&copy.fields[i];
        if(!memchr(field->name,0,sizeof(field->name))||!field->name[0]||(field->type!=1&&field->type!=4&&field->type!=5))goto malformed;
        for(n=0;field->name[n];++n)if(!((field->name[n]>='a'&&field->name[n]<='z')||(field->name[n]>='0'&&field->name[n]<='9')||field->name[n]=='_'))goto malformed;
        for(j=0;j<i;++j)if(!strcmp(field->name,copy.fields[j].name))goto malformed;
    }
    epoch=cod1EntityEpoch;cod1PlacedBusy=1;current=copy.current(copy.receipt);cod1PlacedBusy=0;
    if(current!=1||epoch!=cod1EntityEpoch||!ActorMapAvailable()||cod1BspDeclarationEpoch) {EntityError(error,size,"BSP declaration authority changed");return 0;}
    cod1BspDeclarations=copy;cod1BspDeclarationEpoch=epoch;return 1;
malformed:
    EntityError(error,size,"BSP declaration authority is malformed");return 0;
}
#include "g_cod1_bsp_declarations.inc"
static int PlacedNativeKey(const char *key) {
    static const char *const names[]={"classname","origin","spawnflags","model","speed","closespeed","target","targetname","message","popup","book","teamname","wait","random","count","health","light","dmg","angles","duration","rotate","degrees","time","_color","color","key","delay","radius","start_size","end_size","shard","spawnitem","track","groupname","export","script_noteworthy","maxhealth","anglelerprate"};
    size_t i;for(i=0;i<sizeof(names)/sizeof(names[0]);++i)if(PlacedTextEqual(key,names[i]))return 1;return 0;
}
#include "g_cod1_bsp_initial.inc"
/* 20040f70 handles the native names first. Only the remaining keys go
 * through the map's mounted declaration table. 20040ef0 passes the raw
 * string or the CRT numeric prefix, including zero on no conversion. */
static int OrdinaryBspCurrent(uint64_t epoch,uint64_t receipt){
    return epoch&&epoch==cod1OrdinaryBsp.epoch&&receipt&&receipt==cod1OrdinaryBsp.receipt&&
        receipt==cod1BspTextReceipt&&epoch==cod1BspTextEpoch&&
        cod1BspDeclarations.current==BspOwnedDeclarationCurrent&&PlacedDeclarationsCurrent(receipt,epoch);
}
int G_Cod1BspFieldsBegin(void){
    if(cod1OrdinaryBsp.epoch||!level.spawning||level.restarted||cod1EntityReady||
       !cod1BspTextReceipt||cod1BspDeclarations.current!=BspOwnedDeclarationCurrent||
       !PlacedDeclarationsCurrent(cod1BspTextReceipt,cod1EntityEpoch))return 0;
    cod1OrdinaryBsp.epoch=cod1EntityEpoch;cod1OrdinaryBsp.receipt=cod1BspTextReceipt;
    return 1;
}
static int OrdinaryBspParse(const char *key,const char *value,const GscEntityRef *ref,cod1BspEntityRecord_t *record){
    const cod1BspFieldDeclaration_t *decl;GscBspEntityField *field;uint32_t i;
    if(PlacedNativeKey(key))return 1;
    for(i=0;i<cod1BspDeclarations.count;i++)if(PlacedTextEqual(key,cod1BspDeclarations.fields[i].name))break;
    if(i==cod1BspDeclarations.count)return 1;
    decl=&cod1BspDeclarations.fields[i];
    for(i=0;i<record->count;i++)if(!strcmp(record->fields[i].name,decl->name))break;
    if(i>=GSC_ENTITY_INITIAL_FIELDS_MAX)return 0;
    if(i==record->count)record->count++;
    field=&record->fields[i];memset(field,0,sizeof(*field));field->owner=*ref;
    if(strlen(decl->name)>=sizeof(field->name))return 0;
    strcpy(field->name,decl->name);
    return PlacedDeclaredValue(decl->type,value,&field->value);
}
/* Two native type-4 tokens, separate from declaration-backed VM values.
 * A partial BSP capture never certifies the entire native source of a clone. */
static int OrdinaryBspNameMatches(const cod1NativeStaticText_t *a,const cod1NativeStaticText_t *b){
    return NativeStaticTextValid(a)&&a->present==b->present&&
        (!a->present||!strcmp(a->text,b->text));
}
static int OrdinaryBspNamesValid(const GscEntityRef *ref,const cod1BspEntityRecord_t *record){
    const cod1EntityNativeStaticRecord_t *row=NativeStaticFind(ref);
    if(!ActorRefEqual(ref,&record->owner)||!NativeStaticTextValid(&record->exportName)||
       !NativeStaticTextValid(&record->scriptNoteworthy))return 0;
    if(!row)return 1;
    if(row->bspNames)return 0;
    return !row->extrasPresent||
        (OrdinaryBspNameMatches(&row->stored.exportName,&record->exportName)&&
         OrdinaryBspNameMatches(&row->stored.scriptNoteworthy,&record->scriptNoteworthy));
}
static int OrdinaryBspPublishNames(const GscEntityRef *ref,const cod1BspEntityRecord_t *record){
    cod1EntityNativeStaticRecord_t *row=cod1EntityNativeStatic+ref->slot;
    /* No trap between validation, VM-field commit and this publication. */
    if(!ActorRefEqual(&row->owner,ref)){
        if(row->owner.epoch)memset(row,0,sizeof(*row));
        row->owner=*ref;
    }
    if(!row->extrasPresent){
        NativeStaticTextCopy(&row->stored.exportName,&record->exportName);
        NativeStaticTextCopy(&row->stored.scriptNoteworthy,&record->scriptNoteworthy);
    }
    row->bspNames=1;
    return 1;
}
int G_Cod1BspFieldsStage(const GscEntityRef *ref,int actor,cod1BspEntityRecord_t *record){
    int i;size_t keyBytes,valueBytes;
    if(!record)return 0;
    record->epoch=record->receipt=0;record->count=record->spawner=0;
    if(!cod1OrdinaryBsp.epoch)return 1;
    if(!ref||!OrdinaryBspCurrent(ref->epoch,cod1OrdinaryBsp.receipt)||cod1OrdinaryBsp.consumed||
       !level.spawning||level.restarted||cod1EntityReady||!G_Cod1EntitySameAllocation(ref)||
       level.numSpawnVars<0||level.numSpawnVars>MAX_SPAWN_VARS)return 0;
    if(actor){
        const gentity_t *entity=g_entities+ref->slot;
        /* Placed actors import through their own construction VM. The
         * unlinked spawn source is a different object, read by map script
         * before it can create a child. Stage its declarations here. */
        if(!entity->classname||strncmp(entity->classname,"actor_",6))return 0;
        record->spawner=(entity->spawnflags&1)!=0;
    }
    record->epoch=ref->epoch;record->receipt=cod1OrdinaryBsp.receipt;record->owner=*ref;
    memset(&record->exportName,0,sizeof(record->exportName));
    memset(&record->scriptNoteworthy,0,sizeof(record->scriptNoteworthy));
    for(i=0;i<level.numSpawnVars;i++){
        const char *key=level.spawnVars[i][0],*value=level.spawnVars[i][1];
        cod1NativeStaticText_t *native=NULL;
        if(!PlacedTokenBytes(key,&keyBytes)||!PlacedTokenBytes(value,&valueBytes))return 0;
        if(PlacedTextEqual(key,"script_noteworthy"))native=&record->scriptNoteworthy;
        else if(PlacedTextEqual(key,"export"))native=&record->exportName;
        if(native){
            if(!PlacedPlainText(value)||!NativeStaticTextCapture(value,native))return 0;
        }else if((!actor||record->spawner)&&!OrdinaryBspParse(key,value,ref,record))return 0;
    }
    return 1;
}
int G_Cod1BspFieldsCommit(const GscEntityRef *ref,const cod1BspEntityRecord_t *record){
    uint32_t i,needed,capacity;GscBspEntityField *grown;
    if(!record)return 0;
    if(!record->epoch)return record->count==0&&!record->spawner;
    if(!ref||record->count>GSC_ENTITY_INITIAL_FIELDS_MAX||record->epoch!=ref->epoch||
       !OrdinaryBspCurrent(record->epoch,record->receipt)||cod1OrdinaryBsp.consumed||
       !level.spawning||level.restarted||cod1EntityReady||!G_Cod1EntitySameAllocation(ref))return 0;
    /* Called after class dispatch and the BSP owner's terminal outcome.
     * A failed constructor or a retired source grants no field ownership. */
    if(record->spawner&&(!(g_entities[ref->slot].spawnflags&1)||
       !G_Cod1SpawnerIntakeIdentity(ref)))return 0;
    if(!OrdinaryBspNamesValid(ref,record))return 0;
    if(!record->count)return OrdinaryBspPublishNames(ref,record);
    for(i=0;i<record->count;i++)if(!ActorRefEqual(ref,&record->fields[i].owner))return 0;
    needed=cod1OrdinaryBsp.count+record->count;
    if(needed>GSC_STATE_FIELD_OWNED_LIMIT)return 0;
    if(needed>cod1OrdinaryBsp.capacity){
        capacity=cod1OrdinaryBsp.capacity?cod1OrdinaryBsp.capacity:128;
        while(capacity<needed)capacity*=2;
        grown=realloc(cod1OrdinaryBsp.fields,capacity*sizeof(*grown));if(!grown)return 0;
        cod1OrdinaryBsp.fields=grown;cod1OrdinaryBsp.capacity=capacity;
    }
    memcpy(cod1OrdinaryBsp.fields+cod1OrdinaryBsp.count,record->fields,record->count*sizeof(*grown));
    cod1OrdinaryBsp.count=needed;return OrdinaryBspPublishNames(ref,record);
}
static int OrdinaryBspBatchCurrent(const GscBspEntityBatch *batch){
    uint32_t i;
    if(!batch||!cod1EntityReady||level.spawning||level.restarted||!cod1OrdinaryBsp.consumed||
       !OrdinaryBspCurrent(batch->epoch,batch->receipt)||batch->fields!=cod1OrdinaryBsp.fields||
       batch->count!=cod1OrdinaryBsp.count||batch->current!=OrdinaryBspBatchCurrent)return 0;
    for(i=0;i<batch->count;i++)if(!G_Cod1EntitySameAllocation(&batch->fields[i].owner))return 0;
    return 1;
}
int G_Cod1BspFieldsTake(GscBspEntityBatch *out){
    uint32_t i,n=0;
    if(!out||!cod1EntityReady||level.spawning||level.restarted||cod1OrdinaryBsp.consumed||
       !OrdinaryBspCurrent(cod1OrdinaryBsp.epoch,cod1OrdinaryBsp.receipt))return 0;
    cod1OrdinaryBsp.consumed=1;
    /* Entity removal before deferred start drops its script object. Do not
     * rebind an old field to a new allocation at the same slot. */
    for(i=0;i<cod1OrdinaryBsp.count;i++){
        GscBspEntityField *field=&cod1OrdinaryBsp.fields[i];
        if(!G_Cod1EntitySameAllocation(&field->owner))continue;
        if(n!=i)cod1OrdinaryBsp.fields[n]=*field;
        n++;
    }
    cod1OrdinaryBsp.count=n;
    out->epoch=cod1OrdinaryBsp.epoch;out->receipt=cod1OrdinaryBsp.receipt;out->count=n;
    out->fields=cod1OrdinaryBsp.fields;out->current=OrdinaryBspBatchCurrent;
    return OrdinaryBspBatchCurrent(out);
}
static int PlacedInt32(const char *text,int32_t *out) {
    const unsigned char *p=(const unsigned char *)text;uint32_t n=0,limit;int negative=0;
    if(*p=='-'){negative=1;++p;}if(!*p||(*p=='0'&&p[1]))return 0;
    limit=negative?UINT32_C(2147483648):UINT32_C(2147483647);
    for(;*p;++p){uint32_t digit;if(*p<'0'||*p>'9')return 0;digit=(uint32_t)(*p-'0');if(n>(limit-digit)/10)return 0;n=n*10+digit;}
    *out=negative?(n==UINT32_C(2147483648)?INT32_MIN:-(int32_t)n):(int32_t)n;return 1;
}
int G_Cod1PlacedActorIntake(struct gentity_s *ent,char *error,size_t size) {
    Cod1PlacedActorRecord copy;cod1EntityNativeStaticRecord_t native;GscEntityRef ref;
    size_t used=0,kb,vb;int i;uint64_t epoch;int native_ok=1;
    if(ActorOverlap(ent,ent?sizeof(*ent):0,error,size)||ActorOverlap(&level,sizeof(level),error,size))return 0;
    if(!ent||cod1PlacedBusy||!ActorMapAvailable()||!level.spawning||level.numSpawnVars<0||level.numSpawnVars>MAX_SPAWN_VARS||
       !G_Cod1EntityCapture(ent,&ref)||!PlacedRawEligible(&ref)||PlacedFind(&ref)||!G_Cod1EntityNativeStaticInitialAuthorityAvailable(&ref)) {
        EntityError(error,size,"placed intake requires a fresh actor BSP allocation");return 0;
    }
    memset(&copy,0,sizeof(copy));memset(&native,0,sizeof(native));copy.snapshot.entity=ref;
    {cod1NativeStaticText_t classname;if(!NativeStaticTextCapture(ent->classname,&classname)||!classname.present)return 0;strcpy(copy.originalClassname,classname.text);}
    native.owner=ref;native.stored.entity=ref;native.stored.modelByteAuthoritative=1;native.stored.anglelerprateBits=UINT32_C(0x44070000);
    for(i=0;i<level.numSpawnVars;++i){const char *key=level.spawnVars[i][0],*value=level.spawnVars[i][1];
        if(!PlacedTokenBytes(key,&kb)||!PlacedTokenBytes(value,&vb)||kb+vb>sizeof(copy.raw)-used) {
            EntityError(error,size,"placed BSP token ownership or capacity is invalid");return 0;
        }
        copy.keyOffset[i]=(unsigned short)used;memcpy(copy.raw+used,key,kb);used+=kb;
        copy.valueOffset[i]=(unsigned short)used;memcpy(copy.raw+used,value,vb);used+=vb;
    }
    copy.snapshot.rawFieldCount=(uint32_t)level.numSpawnVars;copy.snapshot.rawBytes=(uint32_t)used;
    if(!NativeStaticCaptureLive(ent,&native.stored,error,size))native_ok=0;
    memcpy(native.stored.originBits,ent->s.origin,12);memcpy(native.stored.anglesBits,ent->s.angles,12);
    for(i=0;i<level.numSpawnVars;++i){const char *key=copy.raw+copy.keyOffset[i],*value=copy.raw+copy.valueOffset[i];cod1NativeStaticText_t *text=NULL;
        if(PlacedTextEqual(key,"teamname"))text=&native.stored.teamname;else if(PlacedTextEqual(key,"groupname"))text=&native.stored.groupname;
        else if(PlacedTextEqual(key,"export"))text=&native.stored.exportName;else if(PlacedTextEqual(key,"script_noteworthy"))text=&native.stored.scriptNoteworthy;
        else if(PlacedTextEqual(key,"maxhealth")){if(!PlacedInt32(value,&native.stored.maxhealth))native_ok=0;}
        else if(PlacedTextEqual(key,"anglelerprate"))native_ok=0;
        if(text&&(!PlacedPlainText(value)||!NativeStaticTextCapture(value,text)))native_ok=0;
    }
    copy.snapshot.privateFieldsAvailable=PlacedCollectFields(&copy);epoch=cod1EntityEpoch;
    cod1PlacedBusy=1;
    if(!PlacedDeclarationsCurrent(copy.declarationReceipt,epoch))copy.snapshot.privateFieldsAvailable=0;
    if(epoch!=cod1EntityEpoch||!PlacedRawEligible(&ref)||PlacedFind(&ref)||!G_Cod1EntityNativeStaticInitialAuthorityAvailable(&ref)) {
        cod1PlacedBusy=0;EntityError(error,size,"placed allocation changed during intake");return 0;
    }
    if(native_ok){cod1EntityNativeStaticSnapshot_t check=native.stored;
        if(!NativeStaticCaptureLive(ent,&check,error,size)){cod1PlacedBusy=0;return 0;}
        memcpy(check.originBits,ent->s.origin,12);memcpy(check.anglesBits,ent->s.angles,12);
        if(memcmp(&check,&native.stored,sizeof(check))){cod1PlacedBusy=0;EntityError(error,size,"placed native fields changed during intake");return 0;}
    }
    copy.snapshot.nativeStaticAvailable=native_ok;
    if(native_ok){cod1EntityNativeStaticRecord_t *record=&cod1EntityNativeStatic[ref.slot];native.extrasPresent=native.sourceCertified=native.published=1;*record=native;
        ent->classname=record->stored.classname.present?record->stored.classname.text:NULL;ent->target=record->stored.target.present?record->stored.target.text:NULL;
        ent->targetname=record->stored.targetname.present?record->stored.targetname.text:NULL;ent->message=record->stored.message.present?record->stored.message.text:NULL;
        ent->spawnitem=record->stored.spawnitem.present?record->stored.spawnitem.text:NULL;ent->track=record->stored.track.present?record->stored.track.text:NULL;
    }
    ent->s.eType=ET_GENERAL;ent->s.modelindex=0;ent->s.groundEntityNum=ENTITYNUM_NONE;
    ent->r.svFlags=SVF_USE_CURRENT_ORIGIN|SVF_NOCLIENT;ent->r.contents=0;ent->takedamage=qfalse;
    G_SetOrigin(ent,ent->s.origin);G_SetAngle(ent,ent->s.angles);
    if(!PlacedFieldsUnseal(ref.slot)){G_Error("BSP field replacement protection could not be released");cod1PlacedBusy=0;return 0;}
    cod1PlacedActors[ref.slot]=copy;
    cod1PlacedFieldProof[ref.slot].sealed=C1Bsp592Pages(cod1PlacedActors[ref.slot].keyOffset,PlacedFieldPageBytes(),0);
    cod1PlacedBusy=0;return 1;
}
int G_Cod1PlacedActorCapture(const struct gentity_s *ent,GscEntityRef *out) {
    GscEntityRef ref;if(!out||!G_Cod1EntityCapture(ent,&ref)||!PlacedFind(&ref))return 0;*out=ref;return 1;
}
int G_Cod1PlacedActorRead(const GscEntityRef *input,cod1PlacedActorSnapshot_t *out,char *error,size_t size) {
    GscEntityRef ref;Cod1PlacedActorRecord *record;
    if(!input||!out||!ActorArguments(input,sizeof(*input),out,sizeof(*out),error,size))return 0;
    ref=*input;record=PlacedFind(&ref);if(!record){EntityError(error,size,"placed allocation is unavailable");return 0;}
    *out=record->snapshot;return 1;
}
/* The two owners independently retained the ordered field spans. Read
 * live allocation state, bytes and offsets together without exporting the
 * private snapshot. A missing or replaced entity still fails PlacedFind. */
int G_Cod1PlacedActorMatchesFields(const GscEntityRef *ref,const char *bytes,size_t size,size_t pairs,
    const unsigned short *keys,const unsigned short *values){
 const Cod1PlacedActorRecord *record=PlacedFind(ref);C1Bsp592Match *proof;uint64_t receipt;int equal;
 if(!record || !bytes || !keys || !values || !size || size>sizeof(record->raw) ||
    !pairs || pairs>MAX_SPAWN_VARS)return 0;
 if(record->snapshot.rawBytes!=size || record->snapshot.rawFieldCount!=pairs ||
    !record->snapshot.startupConsumed || !record->snapshot.privateFieldsAvailable || !record->snapshot.nativeStaticAvailable)return 0;
 proof=&cod1PlacedFieldProof[ref->slot];
 receipt=proof->sealed?G_Cod1Bsp592FieldsSealed(bytes,size,pairs,keys,values):0;
 if(receipt&&proof->receipt==receipt&&proof->bytes==bytes&&proof->keys==keys&&proof->values==values&&proof->size==size&&proof->pairs==pairs)return 1;
 equal=R242ExactATRBytesEqual(record->keyOffset,keys,pairs*sizeof(*keys)) &&
    R242ExactATRBytesEqual(record->valueOffset,values,pairs*sizeof(*values)) && R242ExactATRBytesEqual(record->raw,bytes,size);
 /* No callback between the exact comparison and capture. Both actual byte
  * spans must remain in their respective owners' protected pages. */
 if(equal&&receipt){proof->receipt=receipt;proof->bytes=bytes;proof->keys=keys;proof->values=values;proof->size=size;proof->pairs=pairs;}
 return equal;
}
extern int G_Cod1BspBodyOwner(const cod1ActorLease_t*);
/* Keep the same sealed BSP fields across the transfer to a body.
 * Neither case can authorize a replacement entity in the same slot. */
int G_Cod1BspLiveRows(const cod1BspLiveRow_t *rows,unsigned count,uint64_t receipt){
    unsigned i;
    if(!rows || !count || count>COD1_ACTOR_CAPACITY || !receipt || !ActorMapAvailable())return 0;
    for(i=0;i<count;i++){
        const cod1BspLiveRow_t *row=rows+i;
        const cod1ActorLease_t *lease=&row->lease;
        const GscEntityRef *ref=&lease->entity;
        const cod1PlacedActorSnapshot_t *placed;
        const C1Bsp592Match *proof;
        if(!G_Cod1EntitySameAllocation(ref)||lease->actorIndex>=COD1_ACTOR_CAPACITY)return 0;
        if(ActorLeaseRecordsValid(lease)){
            if(!ActorBspLinkedOwner(cod1Actors+lease->actorIndex))return 0;
        }else if(!G_Cod1BspBodyOwner(lease))return 0;
        placed=&cod1PlacedActors[ref->slot].snapshot;
        proof=cod1PlacedFieldProof+ref->slot;
        if(!ActorRefEqual(&placed->entity,ref) || !placed->startupConsumed ||
           !placed->privateFieldsAvailable || !placed->nativeStaticAvailable ||
           placed->rawBytes!=row->size || placed->rawFieldCount!=row->pairs ||
           !proof->sealed || proof->receipt!=receipt || proof->bytes!=row->bytes ||
           proof->keys!=row->keys || proof->values!=row->values ||
           proof->size!=row->size || proof->pairs!=row->pairs)return 0;
    }
    return 1;
}
int G_Cod1PlacedActorRawField(const GscEntityRef *input,size_t index,char *key,size_t key_size,char *value,size_t value_size,char *error,size_t size) {
    GscEntityRef ref;Cod1PlacedActorRecord *record;const char *k,*v;
    if(!input||!key||!value||ActorOverlap(key,key_size,value,value_size)||
       !ActorArguments(input,sizeof(*input),key,key_size,error,size)||!ActorArguments(NULL,0,value,value_size,error,size))return 0;
    ref=*input;record=PlacedFind(&ref);if(!record||index>=record->snapshot.rawFieldCount)return 0;
    k=record->raw+record->keyOffset[index];v=record->raw+record->valueOffset[index];
    if(strlen(k)+1>key_size||strlen(v)+1>value_size){EntityError(error,size,"placed raw output capacity is unavailable");return 0;}
    memcpy(key,k,strlen(k)+1);memcpy(value,v,strlen(v)+1);return 1;
}

/* Authored nodes have no gentity allocation. Resolve their non-native
 * fields against the same mounted declarations and CRT conversions as
 * ordinary BSP entities, with the entity map epoch (not the node serial). */
int G_Cod1BspNodeField(uint64_t epoch,const char *key,const char *text,GscNodeFieldValue *out){
    GscStringCastValue value;GscNodeFieldValue staged={0};uint32_t i;
    if(!key||!text||!out||!OrdinaryBspCurrent(epoch,cod1BspTextReceipt))return 0;
    for(i=0;i<cod1BspDeclarations.count;i++)if(PlacedTextEqual(key,cod1BspDeclarations.fields[i].name))break;
    if(i==cod1BspDeclarations.count||!PlacedDeclaredValue(cod1BspDeclarations.fields[i].type,text,&value))return 0;
    switch(value.type){
    case 1:
        if(strlen(value.string)>=sizeof(staged.text))return 0;
        staged.kind=GSC_NODE_VALUE_STRING;strcpy(staged.text,value.string);break;
    case 4:staged.kind=GSC_NODE_VALUE_FLOAT;staged.number=value.number;break;
    case 5:staged.kind=GSC_NODE_VALUE_INT32;staged.integer=value.integer;break;
    default:return 0;
    }
    *out=staged;return 1;
}
