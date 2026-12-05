/* Initial registration belongs to one synchronous Session start, not a
 * legacy scene mode or the whole map lifetime. Close on success and failure;
 * serials never reset, so a saved operation cannot gain a later window. */
typedef struct {
 GscSession*session;uint64_t id,epoch,serial;int now,active;
 uint32_t revision,descriptor,metadata;
} GscModelRegistrationScope;
static GscModelRegistrationScope gscModelRegistration;
static uint64_t gscModelRegistrationSerial;
static int GscModelRegistrationIdentity(const GscModelRegistrationScope*s){
 return s&&s->active&&s->serial&&gscModelRegistration.active&&
  !memcmp(s,&gscModelRegistration,sizeof(*s))&&gscTestBusy&&!gscTestStopRequested&&!gscTestCompleted&&
  !level.spawning&&!level.restarted&&level.time==s->now&&s->session==gscTestSession&&s->id==gscTestId&&
  s->epoch&&s->epoch==gscTestMapEpoch&&s->epoch==G_Cod1EntityMapEpoch()&&
  gscMapItems.selected&&gscMapItems.ready&&!gscMapItems.constructing&&
  gscMapItems.session==s->session&&gscMapItems.id==s->id&&gscMapItems.epoch==s->epoch&&
  s->revision==gscMapItems.registry.registryRevision&&s->descriptor==gscMapItems.registry.descriptorFingerprint&&
  s->metadata==gscMapItems.registry.metadataFingerprint;
}
/* Pure phase predicate shared by admission and the final post-callback fence. */
static int GscModelRegistrationViewCurrent(const GscModelRegistrationScope*s,const GscSessionSnapshot*view,int ending){
 if(!view||view->session_id!=s->id||!view->has_runtime||view->error[0])return 0;
 if(ending){
  if(view->busy||(view->state!=GSC_SESSION_RUNNING&&view->state!=GSC_SESSION_COMPLETED))return 0;
 }else if(view->state==GSC_SESSION_PREPARED){
  if(view->busy||view->active_threads)return 0;
  return GscModelRegistrationIdentity(s);
 }else if(view->state!=GSC_SESSION_RUNNING||!view->busy)return 0;
 return view->origin_host_ms==s->now&&view->last_host_ms==s->now&&view->logical_ms==0&&GscModelRegistrationIdentity(s);
}
static int GscModelRegistrationCurrent(const GscModelRegistrationScope*s,int ending){
 GscSessionSnapshot view;
 return GscModelRegistrationIdentity(s)&&GscVehicleMapCurrent(s->epoch)&&GscTestModuleReadCurrent()&&
  GscModelRegistrationIdentity(s)&&gsc_session_snapshot(s->session,&view)&&GscModelRegistrationViewCurrent(s,&view,ending);
}
static int GscModelRegistrationBegin(void){
 GscModelRegistrationScope s;
 if(!gscMapItems.selected)return 1;
 if(gscModelRegistration.active||gscModelRegistrationSerial==UINT64_MAX||
    (gscModelRegistration.session==gscTestSession&&gscModelRegistration.id==gscTestId&&gscModelRegistration.epoch==gscTestMapEpoch)||
    !gscMapItems.ready||!GscMapItemOwner(1))return 0;
 memset(&s,0,sizeof(s));s.session=gscTestSession;s.id=gscTestId;s.epoch=gscTestMapEpoch;
 s.serial=++gscModelRegistrationSerial;s.now=level.time;s.active=1;
 s.revision=gscMapItems.registry.registryRevision;s.descriptor=gscMapItems.registry.descriptorFingerprint;s.metadata=gscMapItems.registry.metadataFingerprint;
 gscModelRegistration=s;
 if(GscModelRegistrationCurrent(&s,0))return 1;
 gscModelRegistration.active=0;return 0;
}
static int GscModelRegistrationEnd(void){
 GscModelRegistrationScope s=gscModelRegistration;int ok;
 if(!gscMapItems.selected&&!s.active)return 1;
 ok=GscModelRegistrationCurrent(&s,1);
 if(gscModelRegistration.serial==s.serial)gscModelRegistration.active=0;
 return ok;
}
static void GscModelRegistrationCancel(void){gscModelRegistration.active=0;}
static int GscModelRegistrationRead(uint64_t*serial,int*initial){
 GscModelRegistrationScope s=gscModelRegistration;
 if(!gscMapItems.selected){
  if(s.active)return 0;*serial=0;*initial=gscTestItemInitialization;return 1;
 }
 if(s.active){if(!GscModelRegistrationCurrent(&s,0))return 0;*serial=s.serial;*initial=1;return 1;}
 if(!gscMapItems.ready||!GscMapItemOwner(0))return 0;
 *serial=0;*initial=0;return 1;
}

