/* Copied declarations from the winning VFS. Playback and clip sampling remain
 * separate capabilities; no actor or fake animdata is constructed here. */
#include "../cod1_gsc/move-delta-profile.h"
#include "../cod1_gsc/gsc_declaration_namespace.h"
/* Only a certified map with an explicit execution host can mutate a tree.
 * Neither reading declarations nor registering method names grants execution. */
static int GscMapTreeInvoke(void *user,const GscEntityTreeRequest *q,char *error,size_t cap,
    GscEntityTreeCurrent current,void *context){
    GscSession *session=user;
    uint64_t id=gscTestId;
    if(!session||session!=gscTestSession||!id||!q||gscTestStopRequested||
       q->entity.epoch!=gscTestMapEpoch||!gsc_session_running_at(session,id,q->now_ms,level.time)||
       !(q->method==GSC_ENTITY_FLAGGED_KNOB_ALL ?
          GscVehicleKnobInvoke(session,q,current,context) :
          GscEntityTreeApply(session,q,current,context))||
       gscTestStopRequested||session!=gscTestSession||id!=gscTestId||q->entity.epoch!=gscTestMapEpoch){
        GscTestError(error,cap,"entity tree map owner or model refused");
        return 0;
    }
    return 1;
}
static int GscMapSelectTreeNamespace(const GscSessionMapAnimationSelection *copied,
    const GscDeclarationNamespaceProvider *required,char *error,size_t cap){
    GscSession *session=gscTestSession;
    GscEntityTreeHost host={session,GscMapTreeInvoke,GscPlaybackInvoke};
    if(!session||gscTestStopRequested||!!copied==!!required)return 0;
    if(copied){
        if(!gsc_session_select_map_animation_namespace(session,copied,error,cap))return 0;
    }else if(!gsc_session_select_required_map_declarations(session,required,error,cap))return 0;
    return session==gscTestSession && !gscTestStopRequested &&
        gsc_session_select_entity_tree(session,&host,error,cap) &&
        session==gscTestSession && !gscTestStopRequested;
}
static int GscMapAnimationNamespace(char*error,size_t size){
 static const char*names[]={"generic_human","animation_rig_chessgame","pathfinder_treeguy","animation_rig_parachute","c47","germantruck"};
 GscSessionMapAnimationSelection selection;void*bytes[6]={0};size_t length;char path[128];int i,ok=0;
 memset(&selection,0,sizeof(selection));selection.names.count=6;
 selection.map_certificate.receipt=G_Cod1EntityMapEpoch();selection.map_certificate.current=GscCampaignProgramCurrent;
 for(i=0;i<6;i++){
  strcpy(selection.names.names[i],names[i]);Com_sprintf(path,sizeof(path),"animtrees/%s.atr",names[i]);
  if(!GscMapResourceRead(path,131072,&bytes[i],&length,error,size))goto done;
  selection.catalogs[i].atr_bytes=bytes[i];selection.catalogs[i].atr_size=length;
 }
 if(!GscMapPoseResources(&selection,error,size)||!GscTestModuleReadCurrent()||!GscMapSelectTreeNamespace(&selection,NULL,error,size)||!gsc_session_select_map_start_pose(gscTestSession,&gscMapPoseHost,error,size)||!gsc_session_select_map_animation_length(gscTestSession,&gscMapLengthHost,error,size)||!GscTestModuleReadCurrent())goto done;
 if(!GscMapDeveloperSelect(error,size)||!gsc_session_select_map_quoted_strings(gscTestSession,error,size)||!(gscTestPreparingEarly?R243GameMoveDeltaPrepare():R243GameMoveDeltaPrepareMap(&selection.map_certificate))||!GscTestModuleReadCurrent()||!gsc_session_select_r243_move_delta(gscTestSession,R243GameMoveDeltaHost(),error,size)||!GscTestModuleReadCurrent())goto done;
 G_Printf("[Campaign] map animation declarations selected: six original ATR catalogs; GetMoveDelta21 resources\n");ok=1;
done:
 for(i=0;i<6;i++)if(bytes[i])COD1_GSC_VFS_FREE(bytes[i]);return ok;
}
