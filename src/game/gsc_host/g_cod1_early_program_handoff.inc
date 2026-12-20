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
 char values[sizeof(gscEarlyKeys)/sizeof(gscEarlyKeys[0])][MAX_CVAR_VALUE_STRING],path[MAX_CVAR_VALUE_STRING];
 char declarationTrees[C1DT45_READ_CAPACITY];
} gscTestEarlyProgram;
static int GscTestEarlySelected(void){
 return G_Cod1GscFeature47(C1CP47_F_ENABLE)==1&&
  GscTestEntityModeValue()==43&&G_Cod1GscFeature47(C1CP47_F_ACTOR_PREFIX)==1;
}
static int GscTestEarlyOwner(void){
 return gscTestEarlyProgram.attempted&&gscTestEarlyProgram.epoch==G_Cod1EntityMapEpoch()&&
  !gscTestEarlyProgram.cancelled&&gscTestEarlyProgram.current&&GscCampaignLane47()!=0&&
  gscTestEarlyProgram.current(gscTestEarlyProgram.user,gscTestEarlyProgram.epoch,gscTestEarlyProgram.receipt)==1&&GscCampaignLane47()!=0;
}
static int GscTestEarlyCurrent(void){
 char value[MAX_CVAR_VALUE_STRING],declarationTrees[C1DT45_READ_CAPACITY];unsigned i;int ok=1;
 if(gscTestEarlyProgram.busy){gscTestEarlyProgram.cancelled=1;return 0;}
 if(!GscTestEarlyOwner())return 0;
 gscTestEarlyProgram.busy=1;
 for(i=0;i<sizeof(gscEarlyKeys)/sizeof(gscEarlyKeys[0]);i++){
  if(gscEarlyKeys[i]==C1CP47_K_FLOAT32_RANDOMFLOAT&&!GscTestEarlyOwner()){ok=0;break;}
  memset(value,0,sizeof(value));GscConfigString47(gscEarlyKeys[i],value,sizeof(value));
  if(!memchr(value,0,sizeof(value))||strcmp(value,gscTestEarlyProgram.values[i])||
     (gscEarlyKeys[i]==C1CP47_K_FLOAT32_RANDOMFLOAT&&C1CP47_Float32RandomFloatValue(value)<0)||!GscTestEarlyOwner()){ok=0;break;}
 }
 if(ok){
  if(!GscTestEarlyOwner())ok=0;
  else{
   memset(declarationTrees,0xff,sizeof(declarationTrees));GscConfigString47(C1CP47_K_DECLARATION_TREES,declarationTrees,sizeof(declarationTrees));
   if(!memchr(declarationTrees,0,sizeof(declarationTrees))||strcmp(declarationTrees,gscTestEarlyProgram.declarationTrees)||!GscTestEarlyOwner())ok=0;
  }
 }
 if(!ok)gscTestEarlyProgram.cancelled=1;
 gscTestEarlyProgram.busy=0;return ok;
}
static int GscTestEarlyCapture(void){
 unsigned i;GscMapAnimationNames declarationNames;
 if(!GscTestEarlyOwner()||gscTestEarlyProgram.busy)return 0;
 gscTestEarlyProgram.busy=1;
 for(i=0;i<sizeof(gscEarlyKeys)/sizeof(gscEarlyKeys[0]);i++){
  if(gscEarlyKeys[i]==C1CP47_K_FLOAT32_RANDOMFLOAT&&!GscTestEarlyOwner()){
   gscTestEarlyProgram.cancelled=1;gscTestEarlyProgram.busy=0;return 0;
  }
  GscConfigString47(gscEarlyKeys[i],gscTestEarlyProgram.values[i],sizeof(gscTestEarlyProgram.values[i]));
  if(!memchr(gscTestEarlyProgram.values[i],0,sizeof(gscTestEarlyProgram.values[i]))||
     (gscEarlyKeys[i]==C1CP47_K_FLOAT32_RANDOMFLOAT&&C1CP47_Float32RandomFloatValue(gscTestEarlyProgram.values[i])<0)||!GscTestEarlyOwner()){
   gscTestEarlyProgram.cancelled=1;gscTestEarlyProgram.busy=0;return 0;
  }
 }
 if(!GscTestEarlyOwner()){gscTestEarlyProgram.cancelled=1;gscTestEarlyProgram.busy=0;return 0;}
 memset(gscTestEarlyProgram.declarationTrees,0xff,sizeof(gscTestEarlyProgram.declarationTrees));
 GscConfigString47(C1CP47_K_DECLARATION_TREES,gscTestEarlyProgram.declarationTrees,sizeof(gscTestEarlyProgram.declarationTrees));
 if((!C1DT45_Automatic(gscTestEarlyProgram.declarationTrees,sizeof(gscTestEarlyProgram.declarationTrees))&&
     !C1DT45_Parse(gscTestEarlyProgram.declarationTrees,sizeof(gscTestEarlyProgram.declarationTrees),&declarationNames))||!GscTestEarlyOwner()){
  gscTestEarlyProgram.cancelled=1;gscTestEarlyProgram.busy=0;return 0;
 }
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
 memset(&gscNativeProgram,0,sizeof(gscNativeProgram));
 if(GscCampaignLane47()!=1||!gscTestSession||!gscTestId||gscTestEarlyProgram.id!=gscTestId||
    !G_Cod1NativeProgramReader(gscTestEarlyProgram.current,gscTestEarlyProgram.user))return;
 for(i=0;i<sizeof(gscEarlyKeys)/sizeof(*gscEarlyKeys);i++)
  if(!C1CP47_MapOwnedKey(gscEarlyKeys[i]))gscNativeProgram.live[gscNativeProgram.count++]=i;
 memcpy(gscNativeProgram.image,&gscTestEarlyProgram,sizeof(gscTestEarlyProgram));
 gscNativeProgram.profile=gscCampaignOwner47.profile;gscNativeProgram.session=gscTestSession;
 gscNativeProgram.id=gscTestId;gscNativeProgram.epoch=gscTestEarlyProgram.epoch;
}
/* Every byte of the sealed declaration, including padding and strings, is
 * checked at both boundaries. This image is several KiB on Windows x86. */
#if defined(_MSC_VER) && (defined(_M_X64) || (defined(_M_IX86_FP) && _M_IX86_FP>=2))
#include <emmintrin.h>
static int GscProgramImageEqual(const void*left,const void*right,size_t size){
 const unsigned char*l=left,*r=right;
 __m128i diff=_mm_setzero_si128();
 size_t i;
 for(i=0;size-i>=64;i+=64){
  __m128i a=_mm_xor_si128(_mm_loadu_si128((const __m128i*)(l+i)),_mm_loadu_si128((const __m128i*)(r+i)));
  __m128i b=_mm_xor_si128(_mm_loadu_si128((const __m128i*)(l+i+16)),_mm_loadu_si128((const __m128i*)(r+i+16)));
  __m128i c=_mm_xor_si128(_mm_loadu_si128((const __m128i*)(l+i+32)),_mm_loadu_si128((const __m128i*)(r+i+32)));
  __m128i d=_mm_xor_si128(_mm_loadu_si128((const __m128i*)(l+i+48)),_mm_loadu_si128((const __m128i*)(r+i+48)));
  diff=_mm_or_si128(diff,_mm_or_si128(_mm_or_si128(a,b),_mm_or_si128(c,d)));
 }
 return _mm_movemask_epi8(_mm_cmpeq_epi8(diff,_mm_setzero_si128()))==0xffff&&!memcmp(l+i,r+i,size-i);
}
#else
static int GscProgramImageEqual(const void*l,const void*r,size_t size){return !memcmp(l,r,size);}
#endif

static int GscNativeProgramSame(uint64_t epoch){
 return epoch==gscNativeProgram.epoch&&gscNativeProgram.profile==gscCampaignOwner47.profile&&
    gscTestSession==gscNativeProgram.session&&gscTestId==gscNativeProgram.id&&
    !gscTestPreparingEarly&&!level.spawning&&!level.restarted&&!gscTestStopRequested&&
    GscCampaignLane47()==1&&GscVehicleMapCurrent(epoch)&&
    GscProgramImageEqual(&gscTestEarlyProgram,gscNativeProgram.image,sizeof(gscTestEarlyProgram));
}
static int GscNativeProgramCurrent(uint64_t epoch){
 char value[MAX_CVAR_VALUE_STRING],trees[C1DT45_READ_CAPACITY];
 unsigned n;
 int now=level.time,count=level.num_entities,ok=1;
 if(gscTestEarlyProgram.busy){gscTestEarlyProgram.cancelled=1;return 0;}
 if(!GscNativeProgramSame(epoch)||!GscTestEarlyOwner())return 0;
 gscTestEarlyProgram.busy=1;
 for(n=0;n<gscNativeProgram.count;n++){
  unsigned i=gscNativeProgram.live[n],key=gscEarlyKeys[i];
  memset(value,0,sizeof(value));GscConfigString47(key,value,sizeof(value));
  if(!memchr(value,0,sizeof(value))||strcmp(value,gscTestEarlyProgram.values[i])||
     (key==C1CP47_K_FLOAT32_RANDOMFLOAT&&C1CP47_Float32RandomFloatValue(value)<0)||
     !GscTestEarlyOwner()){ok=0;break;}
 }
 if(ok){
  memset(trees,0xff,sizeof(trees));GscConfigString47(C1CP47_K_DECLARATION_TREES,trees,sizeof(trees));
  ok=memchr(trees,0,sizeof(trees))&&!strcmp(trees,gscTestEarlyProgram.declarationTrees)&&GscTestEarlyOwner();
 }
 if(!ok)gscTestEarlyProgram.cancelled=1;
 gscTestEarlyProgram.busy=0;
 return ok&&now==level.time&&count==level.num_entities&&GscNativeProgramSame(epoch);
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

static int GscTestScriptRootsCurrent(void*user,uint64_t epoch,uint64_t receipt){
 return user==&gscTestEarlyProgram&&epoch==gscTestEarlyProgram.epoch&&receipt==gscTestEarlyProgram.receipt&&GscTestEarlyCurrent();
}

/* Compilation resources belong to the captured declaration lifetime. During
 * BSP construction the program has been prepared but not consumed; afterward
 * both the early receipt and the ready physical world remain mandatory. */
typedef struct {
 unsigned char early[sizeof(gscTestEarlyProgram)];GscSession*session;uint64_t epoch,id;
 int preparing,spawning,now,count;
} GscCampaignProgramSeal;
static int GscCampaignProgramSealed(const GscCampaignProgramSeal*c){
 return c->epoch==G_Cod1EntityMapEpoch()&&g_gametype.integer==GT_SINGLE_PLAYER&&!level.restarted&&!gscTestStopRequested&&
  c->preparing==gscTestPreparingEarly&&c->spawning==level.spawning&&c->now==level.time&&c->count==level.num_entities&&c->session==gscTestSession&&c->id==gscTestId&&
  !memcmp(c->early,&gscTestEarlyProgram,sizeof(c->early));
}
static int GscCampaignProgramCurrent(uint64_t epoch){
 GscCampaignProgramSeal seal;int ok=0;
 if(!epoch||epoch!=G_Cod1EntityMapEpoch()||g_gametype.integer!=GT_SINGLE_PLAYER||level.restarted||gscTestStopRequested)return 0;
#if defined(COD1_CAMPAIGN_PROGRAM_READER)
 if(gscNativeProgram.epoch==epoch&&!level.spawning&&!gscTestPreparingEarly)
  return GscNativeProgramCurrent(epoch);
#endif
 memcpy(seal.early,&gscTestEarlyProgram,sizeof(seal.early));seal.session=gscTestSession;seal.id=gscTestId;seal.epoch=epoch;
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
