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
/* The Actor runtime owns tree zero. Session discovers the remaining
 * names from compiled #using_animtree directives in the entire graph. */
static int GscMapTreeRead(void*user,const char*tree,GscSessionSource*out,char*error,size_t cap){
 char path[96];size_t n,length;void*bytes=NULL;int absent;
 if(!out)return 0;
 memset(out,0,sizeof(*out));
 if(!user||user!=gscTestSession||!tree||!GscTestModuleReadCurrent())return 0;
 for(n=0;n<64&&tree[n];n++){
  unsigned char c=(unsigned char)tree[n];
  if(!((c>='a'&&c<='z')||(c>='0'&&c<='9')||c=='_'))return 0;
 }
 if(!n||n==64)return 0;
 Com_sprintf(path,sizeof(path),"animtrees/%s.atr",tree);
 if(!GscMapResourceRead(path,131072,&bytes,&length,&absent,error,cap)){
  if(absent&&user==gscTestSession&&strcmp(tree,"generic_human")){
   G_Printf("[Campaign] ATR %s absent in VFS, checking all compiled uses before link\n",tree);
   return GSC_MAP_ATR_ABSENT;
  }
  GscTestError(error,cap,"linked map ATR missing or unreadable");return 0;
 }
 if(user!=gscTestSession){COD1_GSC_VFS_FREE(bytes);return 0;}
 out->data=bytes;out->size=length;out->token=bytes;
 return 1;
}
static void GscMapTreeRelease(void*user,const GscSessionSource*source){
 (void)user;if(source)COD1_GSC_VFS_FREE(source->token);
}
static int GscMapAnimationNamespace(char*error,size_t size){
 GscSessionMapAnimationSelection selection={0};
 GscSessionSource actor={0};
 GscDeclarationNamespaceProvider trees={0};
 int ok=0;
 selection.names.count=1;
 strcpy(selection.names.names[0],"generic_human");
 selection.map_certificate.receipt=G_Cod1EntityMapEpoch();selection.map_certificate.current=GscCampaignProgramCurrent;
 trees.user=gscTestSession;trees.read=GscMapTreeRead;trees.release=GscMapTreeRelease;
 trees.certificate=selection.map_certificate;
 if(!trees.read(trees.user,selection.names.names[0],&actor,error,size))return 0;
 selection.catalogs[0].atr_bytes=actor.data;selection.catalogs[0].atr_size=actor.size;
 if(!GscTestModuleReadCurrent()||!GscMapSelectTreeNamespace(&selection,NULL,error,size)||
    !gsc_session_select_linked_map_declarations(gscTestSession,&trees,error,size)||
    !gsc_session_select_map_start_pose(gscTestSession,&gscMapPoseHost,error,size)||
    !gsc_session_select_map_animation_length(gscTestSession,&gscMapLengthHost,error,size)||
    !GscTestModuleReadCurrent())goto done;
 if(!GscMapDeveloperSelect(error,size)||!gsc_session_select_map_quoted_strings(gscTestSession,error,size)||
    !(gscTestPreparingEarly?R243GameMoveDeltaPrepare():R243GameMoveDeltaPrepareMap(&selection.map_certificate))||
    !GscTestModuleReadCurrent()||!gsc_session_select_r243_move_delta(gscTestSession,R243GameMoveDeltaHost(),error,size))goto done;
 G_Printf("[Campaign] map animation declarations selected from compiled modules\\n");ok=1;
done:
 trees.release(trees.user,&actor);return ok;
}
