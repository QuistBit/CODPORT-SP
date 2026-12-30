/* Map declaration and selected configuration only; no runtime certificate. */
static const unsigned gscEarlyKeys[]={
 C1CP47_F_ENABLE,
 C1CP47_F_MODE,
 C1CP47_F_ACTOR_PREFIX,
 C1CP47_F_AI_ARRAYS,
 C1CP47_F_DELETE,
 C1CP47_F_TURRET,
 C1CP47_F_SOUND,
 C1CP47_F_SOUND_NOTIFY,
 C1CP47_F_VOICE,
 C1CP47_F_CARBINE,
 C1CP47_F_FINALE,
 C1CP47_F_GRENADES,
 C1CP47_F_OPENING,
 C1CP47_K_DEVELOPER,
 C1CP47_K_SAVE,
 C1CP47_K_MAP,
 C1CP47_K_ROOT,
 C1CP47_F_BSP_CONSTRUCT,
 C1CP47_F_GRAPH_STARTUP,
 C1CP47_F_CLIENT_STARTUP,
 C1CP47_F_NATIVE_THREADS,
 C1CP47_F_PLACED_INIT,
 C1CP47_F_PLACED_STATE,
 C1CP47_F_PLACED_COHORT,
 C1CP47_K_FLOAT32_RANDOMFLOAT
};
static struct {
 uint64_t epoch,receipt,id;void*user;int(*current)(void*,uint64_t,uint64_t);
 int attempted,prepared,consumed,nodeSelected,busy,cancelled;
 int legacy;
 uint64_t declaration;
} gscTestEarlyProgram;
#if !defined(COD1_PROGRAM_VALUES_API)
typedef struct cod1ProgramValues_s cod1ProgramValues_t;
#endif

/* Only the short, revocable receipt above crosses into the Session. No
 * mutable view of the declaration survives capture. The selected root
 * also supplies the path on consume, after both compilation checks. */
typedef struct {
 char features[C1CP47_F_COUNT][3];
 char options[C1CP47_K_DECLARATION_TREES-C1CP47_K_ROOT][MAX_CVAR_VALUE_STRING];
 char declarationTrees[C1DT45_READ_CAPACITY];
} GscProgramText;
enum GscProgramAccess {
 GSC_TEXT_PUBLISH, GSC_TEXT_CURRENT, GSC_TEXT_COPY, GSC_TEXT_UNCHANGED
};
static int GscProgramTextAccess(enum GscProgramAccess op,GscProgramText *transfer){
 static GscProgramText text;
 static uint64_t generation;
 if(op==GSC_TEXT_PUBLISH){
  /* Publish once per map. A stale copy of the receipt cannot regain
   * ownership after another capture, including identical source text. */
  if(!transfer||!gscTestEarlyProgram.attempted||!gscTestEarlyProgram.busy||
     gscTestEarlyProgram.declaration||gscTestEarlyProgram.prepared||
     gscTestEarlyProgram.consumed||gscTestEarlyProgram.cancelled||generation==UINT64_MAX){
   gscTestEarlyProgram.cancelled=1;return 0;
  }
  memcpy(&text,transfer,sizeof(text));
  gscTestEarlyProgram.declaration=++generation;
  return 1;
 }
 if(!generation||generation!=gscTestEarlyProgram.declaration)return 0;
 if(op==GSC_TEXT_CURRENT)return 1;
 if(op==GSC_TEXT_COPY&&transfer){memcpy(transfer,&text,sizeof(text));return 1;}
 if(op==GSC_TEXT_UNCHANGED&&transfer)return !memcmp(transfer,&text,sizeof(text));
 return 0;
}
static int GscEarlyTextCopy(GscProgramText *out){
 return GscProgramTextAccess(GSC_TEXT_COPY,out);
}
static int GscEarlyTrees(char trees[C1DT45_READ_CAPACITY]){
 GscProgramText text;
 if(!GscEarlyTextCopy(&text))return 0;
 memcpy(trees,text.declarationTrees,sizeof(text.declarationTrees));
 return 1;
}
/* Legacy features can hold arbitrary live strings. Only the legacy
 * declaration owns this additional storage. Never bind a legacy image to
 * the native reader. Every seal covers the full active representation. */
static char gscEarlyLegacyFeatures[C1CP47_F_COUNT][MAX_CVAR_VALUE_STRING];
typedef struct {
 unsigned char program[sizeof(gscTestEarlyProgram)];
 unsigned char features[sizeof(gscEarlyLegacyFeatures)];
} GscEarlySeal;
static void GscEarlySealCapture(GscEarlySeal *out){
 memcpy(out->program,&gscTestEarlyProgram,sizeof(out->program));
 if(gscTestEarlyProgram.legacy)memcpy(out->features,gscEarlyLegacyFeatures,sizeof(out->features));
}
static int GscEarlySealed(const GscEarlySeal *seal){
 return !memcmp(seal->program,&gscTestEarlyProgram,sizeof(seal->program))&&
        (!gscTestEarlyProgram.declaration||GscProgramTextAccess(GSC_TEXT_CURRENT,NULL))&&
        (!gscTestEarlyProgram.legacy||!memcmp(seal->features,gscEarlyLegacyFeatures,sizeof(seal->features)));
}
static char *GscEarlyValue(GscProgramText *text,unsigned i){
 const unsigned key=gscEarlyKeys[i];
 if(key>=C1CP47_K_ROOT)return text->options[key-C1CP47_K_ROOT];
 return gscTestEarlyProgram.legacy?gscEarlyLegacyFeatures[key]:text->features[key];
}
static size_t GscEarlyCapacity(unsigned i){
 return gscEarlyKeys[i]<C1CP47_K_ROOT&&!gscTestEarlyProgram.legacy?
    sizeof(((GscProgramText*)0)->features[0]):MAX_CVAR_VALUE_STRING;
}
/* A caller with a just-checked lane and the exact native Actor reader
 * can reuse that lane across the synchronous owner read. Always call the
 * owner itself. Every other provider keeps both live lane checks. */
static int GscEarlyOwnerRead(int laneChecked){
 return gscTestEarlyProgram.attempted&&gscTestEarlyProgram.epoch==G_Cod1EntityMapEpoch()&&
  !gscTestEarlyProgram.cancelled&&gscTestEarlyProgram.current&&(laneChecked||GscCampaignLane47()!=0)&&
  gscTestEarlyProgram.current(gscTestEarlyProgram.user,gscTestEarlyProgram.epoch,gscTestEarlyProgram.receipt)==1&&
  (laneChecked||GscCampaignLane47()!=0);
}
static int GscTestEarlySelected(void){
 return G_Cod1GscFeature47(C1CP47_F_ENABLE)==1&&
  GscTestEntityModeValue()==43&&G_Cod1GscFeature47(C1CP47_F_ACTOR_PREFIX)==1;
}
static int GscTestEarlyOwner(void){
 return GscEarlyOwnerRead(0);
}
static int GscTestEarlyCurrent(void){
 char value[MAX_CVAR_VALUE_STRING],declarationTrees[C1DT45_READ_CAPACITY];unsigned i;int ok=1;
 GscProgramText text;
 if(gscTestEarlyProgram.busy){gscTestEarlyProgram.cancelled=1;return 0;}
 if(!GscTestEarlyOwner()||!GscEarlyTextCopy(&text))return 0;
 gscTestEarlyProgram.busy=1;
 for(i=0;i<sizeof(gscEarlyKeys)/sizeof(gscEarlyKeys[0]);i++){
  if(gscEarlyKeys[i]==C1CP47_K_FLOAT32_RANDOMFLOAT&&!GscTestEarlyOwner()){ok=0;break;}
  memset(value,0,sizeof(value));GscConfigString47(gscEarlyKeys[i],value,sizeof(value));
  if(!memchr(value,0,sizeof(value))||!memchr(GscEarlyValue(&text,i),0,GscEarlyCapacity(i))||strcmp(value,GscEarlyValue(&text,i))||
     (gscEarlyKeys[i]==C1CP47_K_FLOAT32_RANDOMFLOAT&&C1CP47_Float32RandomFloatValue(value)<0)||!GscTestEarlyOwner()){ok=0;break;}
 }
 if(ok){
  if(!GscTestEarlyOwner())ok=0;
  else{
   memset(declarationTrees,0xff,sizeof(declarationTrees));GscConfigString47(C1CP47_K_DECLARATION_TREES,declarationTrees,sizeof(declarationTrees));
   if(!memchr(declarationTrees,0,sizeof(declarationTrees))||strcmp(declarationTrees,text.declarationTrees)||!GscTestEarlyOwner())ok=0;
  }
 }
 if(ok&&!GscProgramTextAccess(GSC_TEXT_UNCHANGED,&text))ok=0;
 if(!ok)gscTestEarlyProgram.cancelled=1;
 gscTestEarlyProgram.busy=0;return ok;
}
static int GscTestEarlyCapture(void){
 unsigned i;GscMapAnimationNames declarationNames;
 GscProgramText text={0};
 char trees[C1DT45_READ_CAPACITY];
 if(gscTestEarlyProgram.declaration||gscTestEarlyProgram.prepared||gscTestEarlyProgram.consumed){
  gscTestEarlyProgram.cancelled=1;return 0;
 }
 if(!GscTestEarlyOwner()||gscTestEarlyProgram.busy)return 0;
 gscTestEarlyProgram.legacy=GscCampaignLane47()!=1;
 gscTestEarlyProgram.busy=1;
 for(i=0;i<sizeof(gscEarlyKeys)/sizeof(gscEarlyKeys[0]);i++){
  if(gscEarlyKeys[i]==C1CP47_K_FLOAT32_RANDOMFLOAT&&!GscTestEarlyOwner()){
   gscTestEarlyProgram.cancelled=1;gscTestEarlyProgram.busy=0;return 0;
  }
  /* Read the original width before accepting a compact feature. No
   * truncation can turn an unsupported value into a valid setting. */
  char compact[MAX_CVAR_VALUE_STRING]={0};
  const size_t capacity=GscEarlyCapacity(i);
  char *slot=GscEarlyValue(&text,i),*value=compact;
  GscConfigString47(gscEarlyKeys[i],value,sizeof(compact));
  if(!memchr(value,0,capacity)){
   gscTestEarlyProgram.cancelled=1;gscTestEarlyProgram.busy=0;return 0;
  }
  memcpy(slot,value,capacity);
  if((gscEarlyKeys[i]==C1CP47_K_FLOAT32_RANDOMFLOAT&&C1CP47_Float32RandomFloatValue(value)<0)||!GscTestEarlyOwner()){
   gscTestEarlyProgram.cancelled=1;gscTestEarlyProgram.busy=0;return 0;
  }
 }
 if(!GscTestEarlyOwner()){gscTestEarlyProgram.cancelled=1;gscTestEarlyProgram.busy=0;return 0;}
 memset(trees,0xff,sizeof(trees));
 GscConfigString47(C1CP47_K_DECLARATION_TREES,trees,sizeof(trees));
 if((!C1DT45_Automatic(trees,sizeof(trees))&&
     !C1DT45_Parse(trees,sizeof(trees),&declarationNames))||!GscTestEarlyOwner()){
  gscTestEarlyProgram.cancelled=1;gscTestEarlyProgram.busy=0;return 0;
 }
 memcpy(text.declarationTrees,trees,sizeof(trees));
 if(!GscProgramTextAccess(GSC_TEXT_PUBLISH,&text)){gscTestEarlyProgram.busy=0;return 0;}
 gscTestEarlyProgram.busy=0;return GscTestEarlyCurrent();
}

/* Native GAME and its BSP declaration reader are synchronous. Profile
 * values come from the immutable map table. Bind those bytes at handoff.
 * Every execution still reads every live engine value and the map owner.
 * The legacy callback path, including construction, remains separate. */
#if defined(COD1_CAMPAIGN_PROGRAM_READER)
extern int G_Cod1NativeProgramReader(int(*)(void*,uint64_t,uint64_t),void*);
static struct {
 unsigned char image[sizeof(gscTestEarlyProgram)];
 GscSession*session;
 uint64_t epoch,id;
 c1cp47Profile profile;
 unsigned live[sizeof(gscEarlyKeys)/sizeof(*gscEarlyKeys)],count;
} gscNativeProgram;

static void GscNativeProgramBind(void){
 unsigned i;
#if defined(COD1_PROGRAM_INPUT_API)
 G_Cod1ProgramInputFence();
#endif
 memset(&gscNativeProgram,0,sizeof(gscNativeProgram));
 if(gscTestEarlyProgram.legacy||!GscProgramTextAccess(GSC_TEXT_CURRENT,NULL)||
    GscCampaignLane47()!=1||!gscTestSession||!gscTestId||gscTestEarlyProgram.id!=gscTestId||
    !G_Cod1NativeProgramReader(gscTestEarlyProgram.current,gscTestEarlyProgram.user))return;
 for(i=0;i<sizeof(gscEarlyKeys)/sizeof(*gscEarlyKeys);i++)
  if(!C1CP47_MapOwnedKey(gscEarlyKeys[i]))gscNativeProgram.live[gscNativeProgram.count++]=i;
 memcpy(gscNativeProgram.image,&gscTestEarlyProgram,sizeof(gscTestEarlyProgram));
 gscNativeProgram.profile=gscCampaignOwner47.profile;gscNativeProgram.session=gscTestSession;
 gscNativeProgram.id=gscTestId;gscNativeProgram.epoch=gscTestEarlyProgram.epoch;
}
/* The receipt remains mutable. Check all of its bytes, including
 * padding. The declaration itself is private to GscProgramTextAccess. */
#include "../../qcommon/cod1_exact_bytes_r242.h"
static int GscProgramImageEqual(const void*left,const void*right,size_t size){
 return R242ExactATRBytesEqual(left,right,size);
}

static int GscNativeProgramScopeRead(uint64_t epoch,int laneActive){
 return epoch==gscNativeProgram.epoch&&gscNativeProgram.profile==gscCampaignOwner47.profile&&
    gscTestSession==gscNativeProgram.session&&gscTestId==gscNativeProgram.id&&
    !gscTestPreparingEarly&&!level.spawning&&!level.restarted&&!gscTestStopRequested&&
    (laneActive||GscCampaignLane47()==1)&&GscVehicleMapCurrent(epoch)&&
    GscProgramTextAccess(GSC_TEXT_CURRENT,NULL);
}
static int GscNativeProgramScope(uint64_t epoch){
 return GscNativeProgramScopeRead(epoch,0);
}
static int GscNativeProgramSame(uint64_t epoch){
 return GscNativeProgramScope(epoch)&&
    GscProgramImageEqual(&gscTestEarlyProgram,gscNativeProgram.image,sizeof(gscTestEarlyProgram));
}
/* Require equal live bytes through the first terminator within the
 * engine-provided capacity, including the empty value. Compare against
 * the current owner after the read, without retaining its old length. */
static int GscNativeTextEqual(const char *live,const char *owner,size_t capacity){
 size_t i;
 const char *end;
 /* Common map and control settings fit the short loop. Bound longer
  * comparisons by the terminator in the returned span as well. */
 for(i=0;i<capacity&&i<16;i++){
  if(live[i]!=owner[i])return 0;
  if(!live[i])return 1;
 }
 if(i==capacity)return 0;
 end=memchr(live+i,0,capacity-i);
 return end&&!memcmp(live+i,owner+i,(size_t)(end-(live+i))+1);
}
#if defined(COD1_PROGRAM_CONTROLS_API)
static int GscNativeProgramControlsSelected(void){
 return gscNativeProgram.count==4 &&
    gscEarlyKeys[gscNativeProgram.live[0]]==C1CP47_K_DEVELOPER &&
    gscEarlyKeys[gscNativeProgram.live[1]]==C1CP47_K_SAVE &&
    gscEarlyKeys[gscNativeProgram.live[2]]==C1CP47_K_MAP &&
    gscEarlyKeys[gscNativeProgram.live[3]]==C1CP47_K_FLOAT32_RANDOMFLOAT &&
    G_Cod1NativeProgramReader(gscTestEarlyProgram.current,gscTestEarlyProgram.user);
}
#endif
/* Permission always comes from a fresh owner and a complete receipt.
 * These two non-repeating identities describe the most recent matching
 * private declaration and the independently committed input in GAME. */
typedef struct {uint64_t declaration,packet;} GscProgramMatch;

/* Writable public buffers live only across an actual comparison. Keep
 * them off the common GAME stack, including in an optimized x86 build. */
#if defined(_MSC_VER)
__declspec(noinline)
#elif defined(__GNUC__)
__attribute__((noinline))
#endif
static int GscNativeProgramCollect(uint64_t epoch,cod1ProgramValues_t *values,
    int now,int count,int nativeOwner,int selected,GscProgramMatch *held){
#if defined(COD1_PROGRAM_VALUES_API)
 cod1ProgramValues_t live={0};
#if defined(COD1_PROGRAM_INPUT_API)
 uint64_t observedPacket=0;
#endif
#else
 (void)values;
#endif
 GscProgramText text;
 char value[MAX_CVAR_VALUE_STRING],trees[C1DT45_READ_CAPACITY];
 unsigned n;
 int ok=1,exported=0;
 (void)held;(void)nativeOwner;(void)selected;
#if defined(COD1_PROGRAM_CONTROLS_API)
 int readOnly=0,laneActive=0;
 /* A public comparison may issue an import or enter a callback. Check
  * owners on both sides and retain exported data through the last read. */
 _Static_assert(COD1_PROGRAM_CONTROLS_TREES==C1DT45_READ_CAPACITY,"tree buffer ABI");
 if(selected){
  int same;
  {
   if(!GscEarlyTextCopy(&text)){ok=0;goto checked;}
   exported=1;
   const char (*options)[MAX_CVAR_VALUE_STRING]=text.options;
   const char *randomFloat=options[C1CP47_K_FLOAT32_RANDOMFLOAT-C1CP47_K_ROOT];
   const char *developer=options[C1CP47_K_DEVELOPER-C1CP47_K_ROOT];
   const char *save=options[C1CP47_K_SAVE-C1CP47_K_ROOT];
   const char *map=options[C1CP47_K_MAP-C1CP47_K_ROOT];
#if defined(COD1_PROGRAM_VALUES_API)
#if defined(COD1_PROGRAM_INPUT_API)
   same=nativeOwner&&G_Cod1ProgramValuesActive()?
       G_Cod1ProgramInput(developer,save,map,randomFloat,text.declarationTrees,&live):-1;
   if(same==1)observedPacket=G_Cod1ProgramInputIdentity();
   if(same<0)
#endif
   if(values&&nativeOwner&&G_Cod1ProgramValuesActive()){
    same=trap_Cod1ProgramValues(developer,save,map,randomFloat,text.declarationTrees,&live,sizeof(live));
   }else
#endif
    same=trap_Cod1ProgramControls(developer,save,map,randomFloat,text.declarationTrees);
   if(same==1&&C1CP47_Float32RandomFloatValue(randomFloat)<0)same=0;
  }
  if(same!=-1){
   ok=same==1;
   if(ok&&nativeOwner&&G_Cod1ProgramControlsActive()==1&&
      G_Cod1NativeProgramReader(gscTestEarlyProgram.current,gscTestEarlyProgram.user)){
    /* Take a fresh lane after ENGINE. The exact Actor reader has no
     * callbacks. A legacy lane admits an owner but not a native scope. */
    const int lane=GscCampaignLane47();
    ok=lane!=0&&GscEarlyOwnerRead(1);
    laneActive=lane==1;
    readOnly=ok;
   }else{
    ok=ok&&GscTestEarlyOwner();
    readOnly=ok&&nativeOwner&&G_Cod1ProgramControlsActive()==1;
   }
   goto checked;
  }
 }
#endif
 if(!exported&&!GscEarlyTextCopy(&text))ok=0;
 for(n=0;ok&&n<gscNativeProgram.count;n++){
  unsigned i=gscNativeProgram.live[n],key=gscEarlyKeys[i];
  memset(value,0,sizeof(value));GscConfigString47(key,value,sizeof(value));
  if(!GscNativeTextEqual(value,text.options[key-C1CP47_K_ROOT],sizeof(value))||
     (key==C1CP47_K_FLOAT32_RANDOMFLOAT&&C1CP47_Float32RandomFloatValue(value)<0)||
     !GscTestEarlyOwner()){ok=0;break;}
 }
 if(ok){
  memset(trees,0xff,sizeof(trees));GscConfigString47(C1CP47_K_DECLARATION_TREES,trees,sizeof(trees));
  ok=GscNativeTextEqual(trees,text.declarationTrees,sizeof(trees))&&GscTestEarlyOwner();
 }
#if defined(COD1_PROGRAM_CONTROLS_API)
checked:
#endif
 if(!ok)gscTestEarlyProgram.cancelled=1;
 gscTestEarlyProgram.busy=0;
 if(!ok||now!=level.time||count!=level.num_entities)return 0;
#if defined(COD1_PROGRAM_CONTROLS_API)
 /* Retain every exported byte through the final owner and lane checks.
  * Only a comparison hit inside GAME avoided exporting any addresses. */
 if(readOnly){
  if(!GscNativeProgramScopeRead(epoch,laneActive)||
     (exported&&!GscProgramTextAccess(GSC_TEXT_UNCHANGED,&text)))return 0;
#if defined(COD1_PROGRAM_VALUES_API)
#if defined(COD1_PROGRAM_INPUT_API)
  /* Bind only an actual successful cold read, after checking every
   * returned byte and both live owners. Until the existing commit
   * changes ready to 2 this number cannot serve another consumer. */
  if(laneActive&&observedPacket&&observedPacket==G_Cod1ProgramInputIdentity()){
   held->declaration=gscTestEarlyProgram.declaration;held->packet=observedPacket;
  }
#endif
  /* Publish no value before BOTH owner checks and the fresh lane.
   * A legacy reader, size mismatch or lost offer keeps independent
   * integer queries. A live integer mismatch is a developer refusal,
   * never a change to the string comparison or its cancellation rules. */
  if(values&&laneActive&&live.bytes==sizeof(live)&&G_Cod1ProgramValuesActive())*values=live;
#endif
  return 1;
 }
#endif
 return GscNativeProgramSame(epoch)&&
    (!exported||GscProgramTextAccess(GSC_TEXT_UNCHANGED,&text));
}

static int GscNativeProgramCurrent(uint64_t epoch,cod1ProgramValues_t *values){
 static GscProgramMatch held;
 int now=level.time,count=level.num_entities,nativeOwner=0,selected=0;
 if(gscTestEarlyProgram.busy){gscTestEarlyProgram.cancelled=1;return 0;}
 if(!GscNativeProgramSame(epoch))return 0;
#if defined(COD1_PROGRAM_CONTROLS_API)
 /* Establish the exact reader before invoking the first owner. A matching
  * reply alone cannot vouch for a substitute or an earlier callback. */
 nativeOwner=G_Cod1ProgramControlsActive()==1&&
     G_Cod1NativeProgramReader(gscTestEarlyProgram.current,gscTestEarlyProgram.user);
#endif
 /* GscNativeProgramSame has just checked the live campaign lane. */
 if(!GscEarlyOwnerRead(nativeOwner))return 0;
 gscTestEarlyProgram.busy=1;
#if defined(COD1_PROGRAM_CONTROLS_API)
 selected=GscNativeProgramControlsSelected();
#if defined(COD1_PROGRAM_INPUT_API) && defined(COD1_PROGRAM_VALUES_API)
 /* The only recognized native reader is Cod1ActorProgramCurrent(NULL).
  * It reads the local Actor prefix. Observe runs synchronously, increments
  * the use count and copies the private reply, without an import, Cvar
  * lookup, external pointer or callback. No state protected by the open
  * can change on this path. Verify builds and misses use Collect. */
 if(selected&&nativeOwner&&G_Cod1ProgramValuesActive()&&
    held.declaration==gscTestEarlyProgram.declaration){
  cod1ProgramValues_t live={0};
  if(G_Cod1ProgramInputObserve(held.packet,&live)){
   gscTestEarlyProgram.busy=0;
   if(now!=level.time||count!=level.num_entities)return 0;
   if(values&&live.bytes==sizeof(live)&&G_Cod1ProgramValuesActive())*values=live;
   return 1;
  }
 }
#endif
#endif
 return GscNativeProgramCollect(epoch,values,now,count,nativeOwner,selected,&held);
}
#endif

static int GscTestEarlyConsume(const GscSessionSnapshot*s,uint64_t id,int spawning,int restarted){
 if(!s||!gscTestEarlyProgram.prepared||gscTestEarlyProgram.consumed||spawning||restarted||
    !GscTestEarlyCurrent()||s->state!=GSC_SESSION_COMPILED||s->busy||!s->has_program||(s->has_runtime&&G_Cod1GscFeature47(C1CP47_F_BSP_CONSTRUCT)!=1)||
    s->session_id!=gscTestEarlyProgram.id||id!=gscTestEarlyProgram.id||!id){
  gscTestEarlyProgram.cancelled=1;return 0;
 }
 gscTestEarlyProgram.consumed=1;
#if defined(COD1_CAMPAIGN_PROGRAM_READER)
 GscNativeProgramBind();
#endif
 return 1;
}

uint64_t G_Cod1GscTestEarlyProgramIdentity(uint64_t epoch,uint64_t receipt){
 uint64_t program;
 if(!gscTestEarlyProgram.prepared||gscTestEarlyProgram.consumed||!level.spawning||level.restarted||
    epoch!=gscTestEarlyProgram.epoch||receipt!=gscTestEarlyProgram.receipt||
    !gscTestSession||gscTestId!=gscTestEarlyProgram.id||!GscTestEarlyCurrent())return 0;
 program=gsc_session_prepared_program_identity(gscTestSession,gscTestId);
 return program&&GscTestEarlyOwner()?program:0;
}
static int GscTestEarlyPending(void){
 return gscTestEarlyProgram.attempted&&gscTestEarlyProgram.prepared&&!gscTestEarlyProgram.consumed&&
  gscTestEarlyProgram.epoch==G_Cod1EntityMapEpoch();
}

/* Session requires a stable callback identity, never an address into
 * the mutable binding or the declaration. Epoch and BSP receipt remain
 * the live authorities for this root selection. */
static unsigned char gscEarlyRootIdentity;
static int GscTestScriptRootsCurrent(void*user,uint64_t epoch,uint64_t receipt){
 return user==&gscEarlyRootIdentity&&epoch==gscTestEarlyProgram.epoch&&receipt==gscTestEarlyProgram.receipt&&GscTestEarlyCurrent();
}

/* Compilation resources belong to the captured declaration lifetime. During
 * BSP construction the program has been prepared but not consumed; afterward
 * both the early receipt and the ready physical world remain mandatory. */
typedef struct {
 GscEarlySeal early;GscSession*session;uint64_t epoch,id;
 int preparing,spawning,now,count;
} GscCampaignProgramSeal;
static int GscCampaignProgramSealed(const GscCampaignProgramSeal*c){
 return c->epoch==G_Cod1EntityMapEpoch()&&g_gametype.integer==GT_SINGLE_PLAYER&&!level.restarted&&!gscTestStopRequested&&
  c->preparing==gscTestPreparingEarly&&c->spawning==level.spawning&&c->now==level.time&&c->count==level.num_entities&&c->session==gscTestSession&&c->id==gscTestId&&
  GscEarlySealed(&c->early);
}
/* Keep the large legacy callback seal off the native x86 stack. */
#if defined(_MSC_VER)
__declspec(noinline)
#elif defined(__GNUC__) || defined(__clang__)
__attribute__((noinline))
#endif
static int GscCampaignProgramOrdered(uint64_t epoch){
 GscCampaignProgramSeal seal;int ok=0;
 GscEarlySealCapture(&seal.early);seal.session=gscTestSession;seal.id=gscTestId;seal.epoch=epoch;
 seal.preparing=gscTestPreparingEarly;seal.spawning=level.spawning;seal.now=level.time;seal.count=level.num_entities;
 if(gscTestEarlyProgram.attempted){
  /* A retired declaration cannot fall back to an unrelated ordinary map. */
  if(gscTestEarlyProgram.epoch!=epoch||!GscTestEarlyCurrent()||!GscCampaignProgramSealed(&seal))return 0;
  if(seal.spawning)ok=!gscTestEarlyProgram.consumed&&
   (seal.preparing||(gscTestEarlyProgram.prepared&&seal.session&&seal.id==gscTestEarlyProgram.id));
  else ok=gscTestEarlyProgram.prepared&&gscTestEarlyProgram.consumed&&GscVehicleMapCurrent(epoch)&&GscCampaignProgramSealed(&seal)&&GscTestEarlyCurrent();
 }else ok=!seal.preparing&&GscVehicleMapCurrent(epoch);
 return ok&&GscCampaignProgramSealed(&seal);
}
static int GscCampaignProgramRead(uint64_t epoch,cod1ProgramValues_t *values){
 int ok=0;
 if(!epoch||epoch!=G_Cod1EntityMapEpoch()||g_gametype.integer!=GT_SINGLE_PLAYER||level.restarted||gscTestStopRequested)return 0;
#if defined(COD1_CAMPAIGN_PROGRAM_READER)
 if(gscNativeProgram.epoch==epoch&&!level.spawning&&!gscTestPreparingEarly){
  ok=GscNativeProgramCurrent(epoch,values);
#if defined(COD1_PROGRAM_INPUT_API)
  /* Owner, time, entity count and campaign scope are checked before
   * the reply can serve a second consumer. Never retain failed reads. */
  if(ok)G_Cod1ProgramInputCommit();else G_Cod1ProgramInputFence();
#endif
  return ok;
 }
#if defined(COD1_PROGRAM_INPUT_API)
 G_Cod1ProgramInputFence();
#endif
#endif
 return GscCampaignProgramOrdered(epoch);
}
static int GscCampaignProgramCurrent(uint64_t epoch){
 return GscCampaignProgramRead(epoch,NULL);
}
