/* Capture once at map program construction, matching the original compiler
 * policy. The bounded host also rejects later configuration changes. */
static struct {uint64_t token,epoch;GscSession*session;int enabled;} gscMapDeveloper;
static uint64_t gscMapDeveloperSerial;
static void GscMapDeveloperReset(void){memset(&gscMapDeveloper,0,sizeof(gscMapDeveloper));}
/* The result lives only for this direct invocation. Session map
 * certificates and the public program callback never lend integers. */
static int GscMapDeveloperControls(uint64_t epoch,int *native){
#if defined(COD1_PROGRAM_VALUES_API)
 cod1ProgramValues_t live={0};
 if(!GscCampaignProgramRead(epoch,&live))return 0;
 if(live.bytes==sizeof(live)){
  int ok=GscTestModuleReadSave(&live.save)&&live.developer==gscMapDeveloper.enabled;
  /* Only GscNativeProgramCurrent can publish this exact reply. The
   * native map reader, ordered live values and post-import lane all
   * passed. A successful legacy fallback must not attest to that. */
  if(ok&&native)*native=1;
  return ok;
 }
#else
 if(!GscCampaignProgramCurrent(epoch))return 0;
#endif
 return GscTestModuleReadCurrent()&&trap_Cvar_VariableIntegerValue("developer_script")==gscMapDeveloper.enabled;
}
static int GscMapDeveloperRead(uint64_t token,int *native){
 return token&&token==gscMapDeveloper.token&&gscMapDeveloper.session==gscTestSession&&
  gscMapDeveloper.epoch==G_Cod1EntityMapEpoch()&&GscMapDeveloperControls(gscMapDeveloper.epoch,native);
}
static int GscMapDeveloperCurrent(uint64_t token){
 return GscMapDeveloperRead(token,NULL);
}
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP && defined(COD1_GSC_EVAL_SCOPE) && COD1_GSC_EVAL_SCOPE
/* Private to a selected Session call. The caller supplies a private
 * stack scalar and retains its own receiver, frame and post-call guards.
 * Never infer the import path from success, identity or a prior call. */
int G_Cod1ProgramActivation(const GscMapExecutionCertificate *developer,int *native){
 int ok,confirmed=0;
 if(!developer||!developer->current)ok=0;
 else if(developer->current!=GscMapDeveloperCurrent)ok=developer->current(developer->receipt);
 else ok=GscMapDeveloperRead(developer->receipt,&confirmed);
 if(native)*native=confirmed;
 return ok;
}
#endif
static int GscMapDeveloperSelect(char*error,size_t size){
 GscDeveloperScriptSelection selection;int enabled=trap_Cvar_VariableIntegerValue("developer_script");
 if(gscMapDeveloper.token||gscMapDeveloperSerial==UINT64_MAX||(enabled!=0&&enabled!=1)||!gscTestSession||!GscCampaignProgramCurrent(G_Cod1EntityMapEpoch())||!GscTestModuleReadCurrent())return 0;
 memset(&selection,0,sizeof(selection));selection.enabled=enabled;
 gscMapDeveloper.token=++gscMapDeveloperSerial;gscMapDeveloper.epoch=G_Cod1EntityMapEpoch();gscMapDeveloper.session=gscTestSession;gscMapDeveloper.enabled=enabled;
 selection.certificate.receipt=gscMapDeveloper.token;selection.certificate.current=GscMapDeveloperCurrent;
 if(!gsc_session_select_map_developer_script(gscTestSession,&selection,error,size)){GscMapDeveloperReset();return 0;}
 return GscMapDeveloperCurrent(selection.certificate.receipt);
}
