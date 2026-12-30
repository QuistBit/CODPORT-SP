/* Only a certified map with an explicit execution host can mutate a tree.
 * Neither reading declarations nor registering method names grants execution. */
static int GscMapTreeInvoke(void *user,const GscEntityTreeRequest *q,char *error,size_t cap,
    GscEntityTreeCurrent current,void *context){
    GscSession *session=user;
    uint64_t id=gscTestId;
    if(!session||session!=gscTestSession||!id||!q||gscTestStopRequested||
       q->entity.epoch!=gscTestMapEpoch||!gsc_session_running_at(session,id,q->now_ms,level.time)||
       !GscEntityTreeApply(session,q,current,context)||
       gscTestStopRequested||session!=gscTestSession||id!=gscTestId||q->entity.epoch!=gscTestMapEpoch){
        GscTestError(error,cap,"entity tree map owner or model refused");
        return 0;
    }
    return 1;
}
static int GscMapSelectTreeNamespace(const GscSessionMapAnimationSelection *copied,
    const GscDeclarationNamespaceProvider *required,char *error,size_t cap){
    GscSession *session=gscTestSession;
    GscEntityTreeHost host={session,GscMapTreeInvoke};
    if(!session||gscTestStopRequested||!!copied==!!required)return 0;
    if(copied){
        if(!gsc_session_select_map_animation_namespace(session,copied,error,cap))return 0;
    }else if(!gsc_session_select_required_map_declarations(session,required,error,cap))return 0;
    return session==gscTestSession && !gscTestStopRequested &&
        gsc_session_select_entity_tree(session,&host,error,cap) &&
        session==gscTestSession && !gscTestStopRequested;
}
