/* R194 explicit mode40 sound diagnostic. Native event/flag values stay in
 * semantic sidecars. The paired command calls the existing alias mixer. */
#include "../g_cod1_script_sound_core.h"
#include "../g_cod1_vehicle.h"
#include "../bg_cod1_sound_notify_packet.h"
#include "../bg_cod1_voice_packet.h"
typedef struct {
 GscTestQuakeScene scene;GscEntityRef owner,recipient;char alias[128],map[128];int argc,unregisteredVoice;GscSoundNotifyRequest request;
 Cod1SSPlan plan;Cod1SSDiagnostic diag;
} GscSoundCall;
typedef struct {GscEntityRef owner;Cod1ScriptSoundState state;C1NPending pending;uint64_t session,pendingVehicleLease;C1NPacket voicePacket;int voiceActive,voiced,loadedCaption,voiceFailed,voiceHasNotify,pendingSeparate,pendingAuto;} GscSoundOwner;
static GscSoundOwner gscSoundOwners[MAX_GENTITIES];
static C1VAutoStreams gscSoundAuto;
/* Positive until CGAME acknowledges this particular stream. The
 * deadline is in map time, so pauses cannot consume it. */
static int64_t gscSoundAutoReplyBy[C1V_AUTO_TRACKS];
static char gscSoundIndices[256][128];
static uint64_t gscSoundEpoch;
static uint32_t gscSoundRandom=1;
static int gscSoundStreamedSelected;
/* GAME owner-thread scratch; reset with sound/session or map lifetime. */
static Cod1SSAbsentCache56 gscSoundAbsence56;
#include "bg_cod1_sound_read56.inc"
static Cod1SSReadBuffer56 gscSoundRead56;
#ifdef COD1_SOUND_CATALOG_H
#include "g_cod1_sound_catalog.inc"
#else
#define GscCatalogResolve Cod1ScriptSoundResolveModeCached56
#define GscSoundCatalogReset() ((void)0)
#endif
static int GscSoundCurrent(void *user) {
 GscSoundCall *c=user;
 return c&&GscTestQuakeCurrent(&c->scene)&&G_Cod1EntitySameAllocation(&c->owner)&&
  c->owner.slot<MAX_GENTITIES&&GscTestQuakePlayerCurrent(&c->recipient)&&gscSoundEpoch==c->owner.epoch;
}
static int GscSoundList(void *user,char *out,size_t cap) {
 int count;(void)user;
 count=trap_FS_GetFileList("soundaliases",".csv",out,(int)cap);
 return count>=COD1_SS_TABLES?-1:count;
}
static int GscSoundRead(void *user,const char *path,char **out,size_t *size) {
 fileHandle_t f=0;int len,got;char *p;(void)user;
 len=trap_FS_FOpenFile(path,&f,FS_READ);
 if(!f||len<=0||len>(int)COD1_SS_TABLE_BYTES){if(f)trap_FS_FCloseFile(f);return 0;}
 p=Cod1SS_ReadAcquire56(&gscSoundRead56,(size_t)len);if(!p){trap_FS_FCloseFile(f);return 0;}
 got=trap_FS_ReadCount(p,len,f);trap_FS_FCloseFile(f);
 if(got!=len){Cod1SS_ReadRelease56(&gscSoundRead56,p);return 0;}
 *out=p;*size=(size_t)len;return 1;
}
static void GscSoundRelease(void *user,char *data){(void)user;Cod1SS_ReadRelease56(&gscSoundRead56,data);}
static int GscSoundExists(void *user,const char *path) {
 fileHandle_t f=0;int len;(void)user;len=trap_FS_FOpenFile(path,&f,FS_READ);if(f)trap_FS_FCloseFile(f);return len>0;
}
static int GscSoundAlias(void *user,char *out,size_t cap) {
 GscSoundCall *c=user;size_t n=strlen(c->alias);if(!GscSoundCurrent(c)||n>=cap)return 0;memcpy(out,c->alias,n+1);return 1;
}
static int GscSoundVoicePlan(const Cod1SSPlan*plan,int allowLoaded){
 unsigned i;
 if(!gscSoundStreamedSelected||!plan->count||plan->count>COD1_SS_VARIANTS)return 0;
 for(i=0;i<plan->count;i++){
  const Cod1SSVariant*v=&plan->variants[i];
  if(!Cod1SS_Equal(v->channel,"voice")||
     (!v->streamed&&(!allowLoaded||v->subtitle[0]||
                     gscSoundStreamedSelected!=COD1_SS_CAMPAIGN_VOICE_PROFILE)))return 0;
 }
 return 1;
}
static int GscSoundLoadedAutoPlan(const Cod1SSPlan*plan){
 unsigned i;
 if(!plan->count||plan->count>COD1_SS_VARIANTS)return 0;
 for(i=0;i<plan->count;i++){
  const Cod1SSVariant *v=plan->variants+i;
  if(v->streamed||!Cod1SS_Equal(v->channel,"auto")||v->subtitle[0]||
     v->mix_mode||v->slave_cap!=0)return 0;
 }
 return 1;
}
static int GscSoundAutoPlan(const Cod1SSPlan*plan){
 unsigned i;
 if(gscSoundStreamedSelected!=COD1_SS_CAMPAIGN_VOICE_PROFILE||
    !plan->count||plan->count>COD1_SS_VARIANTS)return 0;
 for(i=0;i<plan->count;i++){
  const Cod1SSVariant *v=plan->variants+i;
  if(!v->streamed||(!Cod1SS_Equal(v->channel,"auto")&&!Cod1SS_Equal(v->channel,"local"))||v->subtitle[0]||
     v->mix_mode||v->slave_cap!=0)return 0;
 }
 return 1;
}
/* An AC effect has no waiter. Either the new effect or the pending AD
 * can be automatic. Its drain need not coincide with the AD deadline. */
static int GscSoundAutoOverlap(const GscSoundCall*c){
 const GscSoundOwner *side=gscSoundOwners+c->owner.slot;
 const C1NIdentity *id=&side->pending.identity;
 unsigned i;
 if(c->argc!=1||gscSoundStreamedSelected!=COD1_SS_CAMPAIGN_VOICE_PROFILE||
    !c->plan.count||c->plan.count>COD1_SS_VARIANTS||!side->pending.pending||side->voiceFailed||
    id->epoch!=c->scene.epoch||id->session!=gscTestId||id->entity!=c->owner.slot||
    id->generation!=c->owner.generation)return 0;
 if(GscSoundAutoPlan(&c->plan))return 1;
 if(!side->pendingAuto||!side->voiced)return 0;
 if(GscSoundVoicePlan(&c->plan,1))return 1;
 for(i=0;i<c->plan.count;i++)
  if(c->plan.variants[i].streamed||c->plan.variants[i].subtitle[0])return 0;
 return 1;
}
/* Native event AC plays the next voice without replacing the older AD
 * notification. Its deadline still belongs to the sample reported for AD,
 * even after the audio channel switches to the new voice. */
static int GscSoundIndependentVoice(const GscSoundCall *c){
 const GscSoundOwner *side=gscSoundOwners+c->owner.slot;
 C1NIdentity voice=C1N_PacketIdentity(&side->voicePacket);
 if(c->argc!=1||!side->pending.pending||
    !side->voiced || side->loadedCaption || side->voiceFailed ||
    side->pending.identity.epoch!=c->scene.epoch || side->pending.identity.session!=gscTestId ||
    side->pending.identity.entity!=c->owner.slot || side->pending.identity.generation!=c->owner.generation ||
    (!side->pendingSeparate&&(!C1N_SameOwner(&voice,&side->pending.identity)||
     side->voicePacket.sound.channel!=3||voice.sequence!=side->pending.identity.sequence)))return 0;
 return GscSoundVoicePlan(&c->plan,1);
}
/* Event AC carries no completion. CHAN_AUTO never replaces a stream,
 * and weapon/item use different mixer channels from CHAN_VOICE.
 * Keep the AD owner and its original deadline across those effects. */
static int GscSoundSeparateEffect(const GscSoundCall *c){
 const GscSoundOwner*side=gscSoundOwners+c->owner.slot;
 unsigned i;
 if(c->argc!=1||!c->plan.count)return 0;
 for(i=0;i<c->plan.count;i++){
  const Cod1SSVariant*v=&c->plan.variants[i];
  if(v->streamed||v->subtitle[0])return 0;
  if(Cod1SS_Equal(v->channel,"body")||Cod1SS_Equal(v->channel,"local")||
     Cod1SS_Equal(v->channel,"announcer"))continue;
  if(!Cod1SS_Equal(v->channel,"auto")&&!Cod1SS_Equal(v->channel,"weapon")&&
     !Cod1SS_Equal(v->channel,"item"))return 0;
  if(gscSoundStreamedSelected!=COD1_SS_CAMPAIGN_VOICE_PROFILE||!side->pending.pending||
     !side->voiced||side->loadedCaption||side->voiceFailed||
     side->pending.identity.epoch!=c->scene.epoch||side->pending.identity.session!=gscTestId||
     side->pending.identity.entity!=c->owner.slot||side->pending.identity.generation!=c->owner.generation||
     side->voicePacket.sound.channel!=3)return 0;
  if(side->pendingSeparate){
   /* A later one-shot line can own the audible voice channel while the
    * first line still owns its notification. The weapon channel touches
    * neither. Pin both identities and require strictly ordered packets. */
   C1NIdentity voice=C1N_PacketIdentity(&side->voicePacket);
   if(side->pendingSeparate!=1||side->voiceHasNotify||side->pendingAuto||
      !C1N_SameOwner(&voice,&side->pending.identity)||voice.sequence<=side->pending.identity.sequence)return 0;
  }else if(side->voicePacket.sound.sequence!=side->pending.identity.sequence)return 0;
 }
 return 1;
}
static int GscSoundResolve(void *user,const char *alias) {
 GscSoundCall *c=user;Cod1SSFiles files;int status;
 memset(&files,0,sizeof(files));files.user=c;files.current=GscSoundCurrent;files.list=GscSoundList;
 files.read=GscSoundRead;files.release=GscSoundRelease;files.exists=GscSoundExists;
 int profile=gscSoundStreamedSelected;
 /* face::PlayFaceThread supplies the original third argument (true).
  * C1N_Begin owns its replacement policy and the mixer reports duration. */
 if(profile==2 && (c->argc==2 || (c->argc==3 && c->request.mode_valid && c->request.mode==1)) &&
    c->request.notify_valid &&
    G_Cod1GscFeature47(C1CP47_F_CAPTIONS)==1)
  profile=COD1_SS_LOADED_CAPTION_PROFILE;
 status=GscCatalogResolve(&files,alias,c->map,&c->plan,&c->diag,profile,0,&gscSoundAbsence56);
 if(status==COD1_SS_RESOURCE_READY){unsigned i;if(c->argc==1&&gscSoundOwners[c->owner.slot].pending.pending&&(gscSoundOwners[c->owner.slot].voiced||gscSoundOwners[c->owner.slot].loadedCaption||c->plan.variants[0].streamed)&&!GscSoundIndependentVoice(c)&&!GscSoundSeparateEffect(c)&&!GscSoundAutoOverlap(c)){c->diag.reason=COD1_SS_REASON_UNSUPPORTED;return -1;}for(i=1;i<c->plan.count;i++)if(c->plan.variants[i].streamed!=c->plan.variants[0].streamed || !!c->plan.variants[i].subtitle[0]!=!!c->plan.variants[0].subtitle[0]){c->diag.reason=COD1_SS_REASON_UNSUPPORTED;return -1;}}
 return status==COD1_SS_RESOURCE_READY?1:status==COD1_SS_RESOURCE_NONE?0:-1;
}
static int GscSoundIndexGet(void *user,unsigned i,char *out,size_t cap) {
 if(!GscSoundCurrent(user)||i<1||i>255||cap<128)return 0;memcpy(out,gscSoundIndices[i],128);return 1;
}
static int GscSoundIndexSet(void *user,unsigned i,const char *alias) {
 if(!GscSoundCurrent(user)||i<1||i>255)return 0;strcpy(gscSoundIndices[i],alias);return 1;
}
static int GscSoundCount(void *user,uint32_t *out) {
 GscSoundCall *c=user;if(!GscSoundCurrent(c))return 0;*out=(uint32_t)c->argc;return 1;
}
static float GscSoundUnit(void) {
 gscSoundRandom=gscSoundRandom*1664525u+1013904223u;
 return (gscSoundRandom>>8)*(1.0f/16777216.0f);
}
/* A vehicle can still follow its path and issue repeated effects after
 * lethal damage. Only a committed script hull owns those completions.
 * The entity allocation and model lease survive pose changes, whereas a
 * retained collision body has no script snapshot. */
static uint64_t GscSoundVehicleLease(const GscEntityRef *owner){
 GscTreeModel model={0};
 if(!G_Cod1VehicleScriptSnapshot(owner,&model,NULL)||!model.topology||
    model.key.epoch!=owner->epoch||model.key.slot!=owner->slot||
    model.key.generation!=owner->generation)return 0;
 return model.key.lease;
}
typedef struct {C1NIdentity identity;char notify[128];GscEntityRef owner;uint64_t vehicleLease;} GscSoundEvent;
static GscSoundEvent gscSoundEvents[128];static unsigned gscSoundEventCount;static int gscSoundNativeCall,gscSoundNotifySelected;
static int GscVehicleSoundCurrent(const GscEntityRef*);
static int GscSoundNotifyCurrent(void *user,const C1NIdentity *id){
 GscSoundOwner *side;uint64_t lease=0;
 if(!id||id->entity>=MAX_GENTITIES||!gscTestSession||gscTestStopRequested||gscTestCompleted||
    !gscTestId||gscTestId!=id->session||!GscTestQuakeCurrent(&gscTestQuake)||gscTestQuake.epoch!=id->epoch)return 0;
 side=&gscSoundOwners[id->entity];
 if(side->session!=id->session||side->owner.slot!=id->entity||
    side->owner.generation!=id->generation||!G_Cod1EntitySameAllocation(&side->owner))return 0;
 /* Begin checks its candidate before publishing it. A replaced waiter,
  * duration reply or queued event must use its own published lease. */
 if(user)lease=*(const uint64_t*)user;
 else if(id->sequence==side->pending.identity.sequence&&C1N_SameOwner(id,&side->pending.identity))
  lease=side->pendingVehicleLease;
 if(lease)return GscSoundVehicleLease(&side->owner)==lease;
 return !g_entities[id->entity].takedamage||g_entities[id->entity].health>0||
    (g_entities[id->entity].health==0&&GscVehicleSoundCurrent(&side->owner));
}
static int GscSoundNotifyQueue(void *user,const C1NIdentity *id,const char *name){
 GscSoundEvent *event;int awakened;char error[384];(void)user;
 if(!GscSoundNotifyCurrent(NULL,id)||!C1N_Text(name)||gscSoundEventCount>=128)return 0;
 const GscSoundOwner *side=&gscSoundOwners[id->entity];
 if(id->sequence!=side->pending.identity.sequence||!C1N_SameOwner(id,&side->pending.identity))return 0;
 /* Replacement notifies only registrations present now, before the new
  * script wait can register. The selected native event marks tasks but does
  * not reenter the scheduler. Completion from frame uses the normal queue. */
 if(gscSoundNativeCall){awakened=0;return gsc_session_sound_notify_native(gscTestSession,id->session,
    &gscSoundOwners[id->entity].owner,name,&awakened,error,sizeof(error));}
 event=&gscSoundEvents[gscSoundEventCount++];memset(event,0,sizeof(*event));event->identity=*id;
 /* A different completion can start a new sound before this delivery.
  * Retain the old sample's vehicle even after the waiter changes. */
 event->owner=side->owner;event->vehicleLease=side->pendingVehicleLease;
 strcpy(event->notify,name);return 1;
}
static C1NOps GscSoundNotifyOps(void){C1NOps ops;memset(&ops,0,sizeof(ops));ops.current=GscSoundNotifyCurrent;ops.notify=GscSoundNotifyQueue;return ops;}
/* 1EF10 can deliver a named event while the device is still draining.
 * A client failure may retire that stream but cannot revoke a successful
 * delivery. Check the same waiter and stream on both sides of the VM call.
 * The automatic channel, overlapping effects and captions have other owners. */
static int GscSoundDeliveryVoice(const GscSoundEvent *event){
 const C1NIdentity *id=&event->identity;
 const GscSoundOwner *side;
 C1NIdentity voice;
 /* The sound scene advances on every audio reset. Entity allocations
  * advance on map changes. Match each epoch to its own authority. */
 if(id->entity>=MAX_GENTITIES||event->owner.slot!=id->entity||
    !event->owner.epoch||event->owner.generation!=id->generation)return 0;
 side=&gscSoundOwners[id->entity];
 if(side->owner.epoch!=event->owner.epoch||side->owner.slot!=event->owner.slot||
    side->owner.generation!=event->owner.generation||side->session!=id->session||
    id->epoch!=gscTestQuake.epoch)return 0;
 if(!side->voiceActive||!side->voiced||!side->voiceHasNotify||side->voiceFailed||
    side->loadedCaption||side->pendingAuto||side->pendingSeparate||
    side->pending.pending||side->pending.busy||side->pending.cancelled||
    !C1N_SameOwner(id,&side->pending.identity)||id->sequence!=side->pending.identity.sequence)return 0;
 voice=C1N_PacketIdentity(&side->voicePacket);
 return C1N_SameOwner(id,&voice)&&voice.sequence==id->sequence;
}
static void GscSoundStopPacket(C1NIdentity id){
 C1DReport report={0};char command[C1D_CAPACITY];
 report.identity=id;
 if(C1V_ControlEncode(command,sizeof(command),&report,'x'))trap_SendServerCommand(0,command);
}
static void GscSoundVoiceStop(GscSoundOwner *side){
 if(!side->voiceActive)return;
 side->voiceActive=0;
 GscSoundStopPacket(C1N_PacketIdentity(&side->voicePacket));
}
static void GscSoundAutoSweep(int all){
 unsigned i;
 for(i=0;i<gscSoundAuto.used;i++){
  C1NIdentity id=gscSoundAuto.slot[i];
  if(!id.sequence)continue;
  if(all||!GscSoundNotifyCurrent(NULL,&id)){
   if(C1V_AutoClose(&gscSoundAuto,&id))GscSoundStopPacket(id);
  }else if(gscSoundAutoReplyBy[i]&&level.time>=gscSoundAutoReplyBy[i]){
   /* Without a mixer, a stream reset can be unavailable for an
    * entire mission. Retire only the unanswered reservation. The
    * original waiter still belongs to C1N_Frame. No stop or extra
    * script event is warranted without an acknowledged start. */
   C1V_AutoClose(&gscSoundAuto,&id);
  }
 }
}
static void GscSoundNotifyReset(void){unsigned i;GscSoundAutoSweep(1);GscSoundCatalogReset();Cod1SS_ReadReset56(&gscSoundRead56);Cod1SS_AbsentReset56(&gscSoundAbsence56);gscSoundNotifySelected=0;gscSoundStreamedSelected=0;for(i=0;i<MAX_GENTITIES;i++)GscSoundVoiceStop(&gscSoundOwners[i]);memset(gscSoundOwners,0,sizeof(gscSoundOwners));memset(gscSoundEvents,0,sizeof(gscSoundEvents));gscSoundEventCount=0;}
static int GscSoundNotifyFlush(int now,char *error,size_t cap){
 unsigned i,count;int awakened;C1NOps ops=GscSoundNotifyOps();GscSoundEvent event;
 GscSoundAutoSweep(0);
 for(i=0;i<MAX_GENTITIES;i++){
  GscSoundOwner *side=&gscSoundOwners[i];C1NPending *pending=&side->pending;
  if(side->voiceActive){C1NIdentity id=C1N_PacketIdentity(&side->voicePacket);if(!GscSoundNotifyCurrent(NULL,&id)){GscSoundVoiceStop(side);C1N_Reset(pending);continue;}}
  if(pending->pending&&!GscSoundNotifyCurrent(NULL,&pending->identity)){GscSoundVoiceStop(side);C1N_Reset(pending);continue;}
  if(side->voiceFailed){GscTestError(error,cap,"voice client failed/cancelled; no dialog_done generated");return 0;}
  /* 1EF10 owns script time for all pending AD events. A matching
   * 16E50 report supplies the duration, otherwise C1N_Frame applies
   * the native unknown-duration deadline. The stream can drain later:
   * keep its packet until CG reports completion, cancellation or reuse. */
  if(pending->pending&&(side->voiced||side->loadedCaption)&&pending->duration==0){
   if(side->pendingAuto){
    if(C1V_AutoClose(&gscSoundAuto,&pending->identity))GscSoundStopPacket(pending->identity);
   }else GscSoundVoiceStop(side);
   C1N_Reset(pending);
   GscTestError(error,cap,"invalid zero voice duration; no completion generated");return 0;
  }
  if(pending->pending&&!C1N_Frame(pending,now,&ops)){GscTestError(error,cap,"sound completion frame refused");return 0;}
 }
 count=gscSoundEventCount;
 for(i=0;i<count;i++){
  event=gscSoundEvents[i];
  if(!GscSoundNotifyCurrent(&event.vehicleLease,&event.identity)||!G_Cod1EntitySameAllocation(&event.owner))continue;
  int voice=GscSoundDeliveryVoice(&event);
  awakened=0;if(!gsc_session_notify_entity(gscTestSession,event.identity.session,&event.owner,event.notify,&awakened,error,cap))return 0;
  if(voice&&GscSoundNotifyCurrent(&event.vehicleLease,&event.identity)&&GscSoundDeliveryVoice(&event))
   gscSoundOwners[event.identity.entity].voiceHasNotify=0;
  G_Printf("[sound completion] owner=%u tick=%d seq=%llu event=%s woken=%d\n",event.owner.slot,now,(unsigned long long)event.identity.sequence,event.notify,awakened);
 }
 memset(gscSoundEvents,0,sizeof(gscSoundEvents));gscSoundEventCount=0;return 1;
}
void G_Cod1GscSoundDurationReply(int clientNum){
 char copied[C1D_ARGC][32];const char *argv[C1D_ARGC];C1DReport report;C1NOps ops;int i;
 if(clientNum!=0||gscTestBusy||!gscTestSession||!g_entities[0].client||g_entities[0].client->pers.connected!=CON_CONNECTED||trap_Argc()!=C1D_ARGC)return;
 for(i=0;i<C1D_ARGC;i++){memset(copied[i],0,sizeof(copied[i]));trap_Argv(i,copied[i],sizeof(copied[i]));argv[i]=copied[i];}
 if(!C1D_Decode(C1D_ARGC,argv,&report)||!GscSoundNotifyCurrent(NULL,&report.identity))return;
 /* Even an optional effect or a superseded waiter may still be
  * audible. Keep that identity until a drain, stop or owner change. */
 i=C1V_AutoFind(&gscSoundAuto,&report.identity);
 if(i>=0&&report.duration>0)gscSoundAutoReplyBy[i]=0;
 ops=GscSoundNotifyOps();(void)C1N_Report(&gscSoundOwners[report.identity.entity].pending,&report.identity,report.duration,level.time,&ops);
}
void G_Cod1GscVoiceReply(int clientNum){
 char copied[C1D_ARGC][32];const char *argv[C1D_ARGC];C1DReport report;C1NIdentity expected;GscSoundOwner *side;int i;
 if(clientNum!=0||gscTestBusy||!gscTestSession||!gscSoundStreamedSelected||!g_entities[0].client||g_entities[0].client->pers.connected!=CON_CONNECTED||trap_Argc()!=C1D_ARGC)return;
 for(i=0;i<C1D_ARGC;i++){memset(copied[i],0,sizeof(copied[i]));trap_Argv(i,copied[i],sizeof(copied[i]));argv[i]=copied[i];}
 if(!C1V_ControlDecode(C1D_ARGC,argv,&report,'f')||!GscSoundNotifyCurrent(NULL,&report.identity))return;
 side=&gscSoundOwners[report.identity.entity];
 if(C1V_AutoFind(&gscSoundAuto,&report.identity)>=0){
  int waiting=side->pending.pending&&side->pendingAuto&&
     side->pending.identity.sequence==report.identity.sequence&&
     C1N_SameOwner(&side->pending.identity,&report.identity);
  if(waiting&&report.duration&&side->pending.duration>0&&side->pending.duration!=report.duration)return;
  C1V_AutoClose(&gscSoundAuto,&report.identity);
  if(!report.duration){
   G_Printf("[stream auto] cancelled owner=%u generation=%u seq=%llu waiting=%d\n",
     report.identity.entity,report.identity.generation,(unsigned long long)report.identity.sequence,waiting);
   if(waiting){side->voiceFailed=1;C1N_Reset(&side->pending);}
  }
  return;
 }
 expected=C1N_PacketIdentity(&side->voicePacket);
 if(!side->voiceActive||memcmp(&expected,&report.identity,sizeof(expected)))return;
 /* A previous voice can drain or be cancelled while an independent
  * automatic event owns the only script waiter. */
 if(side->pendingAuto&&side->pending.identity.sequence!=expected.sequence){
  side->voiceActive=0;return;
 }
 /* A loaded one-shot has one start result and never reports a stream drain. */
 if(side->loadedCaption && (report.duration || !side->pending.pending || side->pending.duration>=0))return;
 if(!report.duration){
  side->voiceActive=0;
  /* Ordinary playsound has no completion dependency (native event 0xAC).
   * Release this stream; never consume a pending notification from this owner. */
  if(!side->voiceHasNotify && (!side->pending.pending||side->pendingSeparate)){
   G_Printf("[R227] voice cancelled owner=%u sequence=%llu, no live waiter\n",
       (unsigned)expected.entity,(unsigned long long)expected.sequence);
   return;
  }
#ifdef COD1_VOICE_TRACE
  G_Printf("[R227 GAME] cancelled owner=%u gen=%u seq=%llu waiting=%d notify=%d tick=%d\n",
      expected.entity,expected.generation,(unsigned long long)expected.sequence,side->pending.pending,side->voiceHasNotify,level.time);
#endif
  side->voiceFailed=1;C1N_Reset(&side->pending);return;
 }
 if(!side->voiceHasNotify && side->pendingSeparate){side->voiceActive=0;return;}
 if(side->pending.pending&&(!side->voiced||side->pending.duration!=report.duration))return;
 side->voiceActive=0;
}
static int GscSoundMode(void *user,int32_t *out){GscSoundCall *c=user;if(!GscSoundCurrent(c)||!c->request.mode_valid)return 0;*out=c->request.mode;return 1;}
static int GscSoundNotifyName(void *user,uint32_t *out){GscSoundCall *c=user;if(!GscSoundCurrent(c)||!c->request.notify_valid||!C1N_Text(c->request.notify))return 0;*out=1;return 1;}
static int GscSoundPending(void *user,unsigned index,uint32_t notify,int32_t mode){
 GscSoundCall *c=user;C1NIdentity id;C1NOps ops=GscSoundNotifyOps();(void)index;(void)notify;
 if(!GscSoundCurrent(c)||!gscTestId||gscTestQuake.sequence==UINT64_MAX)return 0;
 memset(&id,0,sizeof(id));id.epoch=c->scene.epoch;id.session=gscTestId;id.entity=c->owner.slot;id.generation=c->owner.generation;id.sequence=gscTestQuake.sequence+1;
 {GscSoundOwner *side=&gscSoundOwners[c->owner.slot];int conflict=0;
 uint64_t lease=mode==1&&GscSoundLoadedAutoPlan(&c->plan)?GscSoundVehicleLease(&side->owner):0;
 ops.user=&lease;
 int ok=C1N_BeginResult(&side->pending,&id,c->request.notify,mode,level.time,&ops,&conflict);
 if(conflict&&side->voiced&&(GscSoundVoicePlan(&c->plan,0)||GscSoundAutoPlan(&c->plan))){
  /* GAME 466A0 signalled the former waiter and declined the new name.
   * The AD event was already emitted, and the script method returns. */
  c->unregisteredVoice=1;
  /* The first waiter was delivered in C1N_BeginResult. An automatic
   * second stream leaves the previous voice audible but without a waiter. */
  side->voiceHasNotify=0;
  side->pendingSeparate=0;
  G_Printf("[voice] second notification declined owner=%u old=%s new=%s\n",
    id.entity,side->pending.notify,c->request.notify);
  return 1;
 }
 if(ok){side->voiced=c->plan.count&&c->plan.variants[0].streamed;
  side->pendingVehicleLease=lease;
  side->pendingAuto=0;
 side->loadedCaption=c->plan.count&&!side->voiced&&c->plan.variants[0].subtitle[0];side->voiceFailed=0;side->pendingSeparate=0;}return ok;}
}
static int GscSoundInvokeSelected(void *user,const GscEntityRef *owner,const char *alias,int argc,const GscSoundNotifyRequest *request,char *error,size_t cap) {
 GscSoundCall c;GscSoundOwner *side;Cod1ScriptSoundOps ops;Cod1ScriptSoundResult result;
 Cod1SoundPacket packet;Cod1SSVariant *v;char command[C1V_CAPACITY],actual[MAX_STRING_CHARS],marker[32];
 float total=0,draw;unsigned i,pick=0;uint64_t next;int channel;
 C1NIdentity autoId={0};
 (void)user;memset(&c,0,sizeof(c));c.scene=gscTestQuake;
 if(!owner||!alias||!Cod1ScriptSoundText(alias)||!Cod1SS_Token(alias,128)||
    !GscTestQuakeCurrent(&c.scene)||!c.scene.marker_ready||!G_Cod1EntitySameAllocation(owner)||owner->slot>=MAX_GENTITIES)goto refuse;
 c.owner=*owner;strcpy(c.alias,alias);c.argc=argc;if(request)c.request=*request;
 if(!G_Cod1EntityCapture(&g_entities[0],&c.recipient)||!GscTestQuakePlayerCurrent(&c.recipient))goto refuse;
 if(gscSoundEpoch!=owner->epoch){GscSoundCatalogReset();Cod1SS_ReadReset56(&gscSoundRead56);Cod1SS_AbsentReset56(&gscSoundAbsence56);GscSoundAutoSweep(1);gscSoundEpoch=owner->epoch;memset(gscSoundIndices,0,sizeof(gscSoundIndices));memset(gscSoundOwners,0,sizeof(gscSoundOwners));gscSoundRandom=1;}
 trap_Cvar_VariableStringBuffer("mapname",c.map,sizeof(c.map));if(!GscSoundCurrent(&c))goto refuse;
 side=&gscSoundOwners[owner->slot];
 if(side->owner.epoch!=owner->epoch||side->owner.generation!=owner->generation){GscSoundVoiceStop(side);memset(side,0,sizeof(*side));side->owner=*owner;}
 if(side->session!=gscTestId){GscSoundVoiceStop(side);C1N_Reset(&side->pending);side->session=gscTestId;}
 side->state.has_client=g_entities[owner->slot].client!=NULL;
 memset(&ops,0,sizeof(ops));ops.user=&c;ops.read_alias=GscSoundAlias;ops.alias_exists=GscSoundResolve;
 ops.get_index=GscSoundIndexGet;ops.set_index=GscSoundIndexSet;ops.read_count=GscSoundCount;
 if(request){ops.read_mode=GscSoundMode;ops.read_notify=GscSoundNotifyName;ops.notify=GscSoundPending;}
 result=Cod1ScriptSoundInvoke(&side->state,1,(uint32_t)level.time,&ops);
 if(result!=COD1_SS_OK||(!request&&argc!=1)||!GscSoundCurrent(&c)) {
  snprintf(error,cap,"sound core=%d resource=%d line=%u alias=%s; selected sound invocation refused",(int)result,(int)c.diag.reason,c.diag.line,c.alias);return 0;
 }
 /* Reject unsupported mixer ranges rather than clamp or substitute resources. */
 for(i=0;i<c.plan.count;++i){v=&c.plan.variants[i];
  if(v->volume_max>C1S_GAIN_MAX/C1S_ALIAS_GAIN||v->pitch_max>4||(v->dist_max!=0&&v->dist_max<v->dist_min)||!CQ_Finite(total+v->probability))goto refuse;
  total+=v->probability;
 }
 if(!(total>0))goto refuse;draw=GscSoundUnit()*total;
 for(i=0;i<c.plan.count;++i){if(c.plan.variants[i].probability>0)pick=i;draw-=c.plan.variants[i].probability;if(draw<0)break;}
 v=&c.plan.variants[pick];memset(&packet,0,sizeof(packet));
 packet.epoch=c.scene.epoch;next=gscTestQuake.sequence;
 if(next==UINT64_MAX)goto refuse;packet.sequence=next+1;packet.entity=owner->slot;
 channel=Cod1SS_Equal(v->channel,"body")?1:Cod1SS_Equal(v->channel,"weapon")?2:Cod1SS_Equal(v->channel,"voice")?3:Cod1SS_Equal(v->channel,"item")?4:Cod1SS_Equal(v->channel,"local")?5:
         Cod1SS_Equal(v->channel,"announcer")?C1S_ANNOUNCER:0;
 packet.channel=(uint32_t)channel;strcpy(packet.path,v->path);
 memcpy(packet.origin,g_entities[owner->slot].r.currentOrigin,sizeof(packet.origin));
 packet.gain=C1S_ALIAS_GAIN*(v->volume_min+(v->volume_max-v->volume_min)*GscSoundUnit());
 packet.pitch=v->pitch_min+(v->pitch_max-v->pitch_min)*GscSoundUnit();packet.dist_min=v->dist_min;packet.dist_max=v->dist_max;
 if(v->streamed){C1VPacket p;memset(&p,0,sizeof(p));p.sound.sound=packet;p.sound.session=gscTestId;p.sound.generation=owner->generation;strcpy(p.subtitle,v->subtitle);p.mix_mode=v->mix_mode;p.slave_cap=v->slave_cap;
  if(!gscSoundStreamedSelected||!C1V_EncodePacket(command,sizeof(command),&p))goto refuse;
  /* Local effects have independent playback and completion records.
   * They must not replace the speaker's voice or its subtitle. */
  if(!channel||channel==5){
   autoId=C1N_PacketIdentity(&p.sound);
   if(request&&!c.unregisteredVoice)side->pendingAuto=1;
  }else{
   if(GscSoundIndependentVoice(&c)){
    side->pendingSeparate=1;
    if(g_debugMove.integer)G_Printf("[voice overlap] owner=%u old=%llu new=%llu start=%d duration=%d\n",
      owner->slot,(unsigned long long)side->pending.identity.sequence,(unsigned long long)packet.sequence,
      (int)side->pending.start,side->pending.duration);
   }
   side->voicePacket=p.sound;side->voiceHasNotify=argc>=2&&!c.unregisteredVoice;side->loadedCaption=0;side->voiceActive=1;side->voiceFailed=0;
  }
 }else if(v->subtitle[0]){
  C1VPacket caption={0};
  caption.sound.sound=packet;caption.sound.session=gscTestId;caption.sound.generation=owner->generation;
  strcpy(caption.subtitle,v->subtitle);
  if(!request || !side->loadedCaption || !C1V_EncodeLoadedCaption(command,sizeof(command),&caption))goto refuse;
  GscSoundVoiceStop(side);
  side->voicePacket=caption.sound;side->voiceHasNotify=1;side->voiceActive=1;
 }else{
  /* Event AC replaces the audible channel, retaining an older AD deadline.
   * Its completion still uses that original sample's positive duration. */
  if(GscSoundIndependentVoice(&c))side->pendingSeparate=1;
  if(!GscSoundSeparateEffect(&c)&&(channel==3||!GscSoundAutoOverlap(&c)))GscSoundVoiceStop(side);
  if(request){C1NPacket p;memset(&p,0,sizeof(p));p.sound=packet;p.session=gscTestId;p.generation=owner->generation;
  if(!C1N_EncodePacket(command,sizeof(command),&p))goto refuse;
 }else if(!C1S_Encode(command,sizeof(command),&packet))goto refuse;}
 if(!CQ_EncodeMetadata(marker,sizeof(marker),c.scene.epoch)||
    !GscSoundCurrent(&c)||!GscTestQuakeAdmission(&c.scene))goto refuse;
 trap_GetConfigstring(CS_COD1_SCRIPT_EFFECTS,actual,sizeof(actual));
 if(!GscSoundCurrent(&c)||strcmp(actual,marker)||gscTestQuake.sequence!=next)goto refuse;
 if(autoId.sequence){
  int index=C1V_AutoOpen(&gscSoundAuto,&autoId);
  if(index<0)goto refuse;
  gscSoundAutoReplyBy[index]=(int64_t)level.time+C1N_FALLBACK_MS;
 }
 gscTestQuake.sequence=packet.sequence;trap_SendServerCommand(0,command);
 if(!GscSoundCurrent(&c)||gscTestQuake.sequence!=packet.sequence)goto refuse;
 if(side->voiceActive && side->pending.pending && GscSoundSeparateEffect(&c))
  G_Printf("[voice/body] owner=%u generation=%u tick=%d voice=%llu body=%s\n",owner->slot,owner->generation,level.time,(unsigned long long)side->pending.identity.sequence,alias);
 if(v->streamed && request)
  G_Printf("[voice start] owner=%u tick=%d seq=%llu alias=%s channel=%d\n",owner->slot,level.time,(unsigned long long)packet.sequence,alias,channel);
 if(!v->streamed && v->mix_mode && g_debugMove.integer)
  G_Printf("[loaded play] owner=%u tick=%d seq=%llu alias=%s channel=%d role=%u gain=%.3f pitch=%.3f range=%.1f/%.1f\n",
    owner->slot,level.time,(unsigned long long)packet.sequence,alias,channel,v->mix_mode,
    packet.gain,packet.pitch,packet.dist_min,packet.dist_max);
 G_DPrintf("[R194] SOUND_SENT alias=%s path=%s owner=%u\n",alias,packet.path,owner->slot);
 return GscSoundCurrent(&c);
refuse:
 GscTestError(error,cap,"playsound owner/resource/mixer or map lease refused");return 0;
}

static int GscSoundInvoke(void *user,const GscEntityRef *owner,const char *alias,int argc,char *error,size_t cap){
 return GscSoundInvokeSelected(user,owner,alias,argc,NULL,error,cap);
}
static int GscSoundNotifyInvoke(void *user,const GscSoundNotifyRequest *r,char *error,size_t cap){
 if(!r){GscTestError(error,cap,"missing sound request");return 0;}
 {int ok;if(gscSoundNativeCall){GscTestError(error,cap,"sound native callback reentered");return 0;}
  gscSoundNativeCall=1;ok=GscSoundInvokeSelected(user,&r->owner,r->alias,r->argc,r,error,cap);gscSoundNativeCall=0;return ok;}
}
