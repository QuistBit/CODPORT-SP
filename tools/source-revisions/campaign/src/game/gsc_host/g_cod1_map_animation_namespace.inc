/* Copied declarations from the winning VFS. Playback and clip sampling remain
 * separate capabilities; no actor or fake animdata is constructed here. */
#include "../cod1_gsc/move-delta-profile.h"
#include "../cod1_gsc/gsc_declaration_namespace.h"
#include "../g_cod1_turret.h"

/* A placed gun has a mounted GAME clock. A linked #animtree argument
 * identifies its declarations, not a script_model or a vehicle DObj.
 * The Session owns the original call until the synchronous return. */
typedef struct {
    GscSession *session;
    const GscEntityTreeRequest *input;
    GscEntityTreeCurrent current;
    void *context;
    uint64_t id;
    int now,frame;
} GscMapGunCall;
static int GscMapGunScope(const GscMapGunCall *c){
    const GscEntityTreeRequest *q=c->input;
    return !gscTestStopRequested&&c->session==gscTestSession&&c->id==gscTestId&&
        level.time==c->now&&level.framenum==c->frame&&q->entity.epoch==gscTestMapEpoch&&
        gsc_session_running_at(c->session,c->id,q->now_ms,c->now)&&
        gsc_session_entity_tree_physical(c->session,q,c->current,c->context,c->now,0)&&
        G_Cod1TurretPlacedOwner(&q->entity);
}
static int GscMapGunCurrent(void *context){
    GscMapGunCall *c=context;
    return GscMapGunScope(c)&&c->current(c->context,c->input)==1&&GscMapGunScope(c);
}
static int GscMapGunInvoke(GscSession *s,const GscEntityTreeRequest *q,
    GscEntityTreeCurrent current,void *context,char *error,size_t cap){
    const GscTurretAnimationHost *h=G_Cod1TurretAnimationHost();
    GscMapGunCall call={s,q,current,context,gscTestId,level.time,level.framenum};
    GscTurretAnimationRequest out={0};
    GscEntityRef borrowed=q->entity;
    if(!h||!h->validate||!h->invoke||!GscMapGunScope(&call))return 0;
    out.entity=q->entity;out.now_ms=call.now;
    out.catalog_identity=q->catalog_identity;out.animation.runtime_identity=q->runtime_identity;
    out.precision_bits=53;out.rounding=GSC_FLOAT_ROUND_NEAREST;
    if(q->method==GSC_ANIMATION_STOP_USE_TREE){
        if(q->tree_index||q->tree[0]||q->definition_identity||q->compiled_count||q->declared_count)return 0;
        out.method=q->method;
    }else{
        if(q->tree_index<=1||!q->definition_identity||!q->declared_count||
           !q->compiled_count||q->compiled_count>32||strcmp(q->tree,"mg42"))return 0;
        strcpy(out.tree,q->tree);
        if(q->method==GSC_ANIMATION_USE_TREE)out.method=q->method;
        else{
            GscEntityTreeNode node;
            unsigned index=q->clip&65535u;
            if(Cod1EntityGoalOperation(q->method)!=COD1_PLAY_SET_KNOB_RESTART||
               !q->argc||q->argc>4||(q->clip>>16)!=q->tree_index||!index||index>=q->compiled_count)return 0;
            /* The packed clip is a pruned tree index. Resolve the original
             * ATR declaration before claiming the request exactly once. */
            node=gsc_session_entity_tree_node(s,q,current,context,call.now,index);
            if(!node.present||!node.declaration||node.declaration>q->declared_count||
               node.children||node.implicit_leaf||strcmp(node.name,q->animation))return 0;
            out.method=GSC_ANIMATION_SET_KNOB_RESTART;
            strcpy(out.animation.tree,q->tree);strcpy(out.animation.name,node.name);
            out.animation.ordinal=node.declaration;out.animation.flags=node.flags;
            out.weight_bits=q->origin_bits[0];out.blend_bits=q->origin_bits[1];out.rate_bits=q->origin_bits[2];
        }
    }
    if(!GscMapGunCurrent(&call)||
       h->validate(h->user,&borrowed,q->runtime_identity,call.now,error,cap,GscMapGunCurrent,&call)!=1||
       memcmp(&borrowed,&q->entity,sizeof(borrowed))||!GscMapGunCurrent(&call)||
       !gsc_session_entity_tree_physical(s,q,current,context,call.now,1))return 0;
    return h->invoke(h->user,&out,error,cap,GscMapGunCurrent,&call)==1&&GscMapGunScope(&call);
}

/* Only a certified map with an explicit execution host can mutate a tree.
 * Neither reading declarations nor registering method names grants execution. */
static int GscMapTreeInvoke(void *user,const GscEntityTreeRequest *q,char *error,size_t cap,
    GscEntityTreeCurrent current,void *context){
    GscSession *session=user;
    uint64_t id=gscTestId;
    if(!session||session!=gscTestSession||!id||!q||gscTestStopRequested||
       q->entity.epoch!=gscTestMapEpoch||!gsc_session_running_at(session,id,q->now_ms,level.time)||
       !(G_Cod1TurretPlacedOwner(&q->entity) ?
          GscMapGunInvoke(session,q,current,context,error,cap) :
          Cod1EntityGoalOperation(q->method) ?
          GscEntityGoalInvoke(session,q,current,context) :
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
