/* R135 actual GAME-to-CL/CG copied query bridge. Cache effects are owned by
 * CGAME; refusal after QUERY never refreshes/rolls back that cache. */
static int gscTestKeyBindingBusy,gscTestKeyBindingReentered;
static int GscTestKeyBindingSame(GscSession *session,uint64_t id,uint64_t epoch,int now,int hostTime) {
    GscSessionSnapshot view;
    return !gscTestKeyBindingReentered&&session&&session==gscTestSession&&id&&id==gscTestId&&epoch&&
        epoch==gscTestMapEpoch&&epoch==G_Cod1EntityMapEpoch()&&(gscTestEntityMode==34 || gscTestEntityMode==35 || gscTestEntityMode==36 || gscTestEntityMode==37 || gscTestEntityMode==38 || gscTestEntityMode==39 || (gscTestEntityMode==40||(gscTestEntityMode==41||(gscTestEntityMode==42||gscTestEntityMode==43))))&&
        !gscTestStopRequested&&!gscTestCompleted&&!level.restarted&&now>=0&&level.time==hostTime&&
        G_Cod1MapEntities()&&g_gametype.integer==GT_SINGLE_PLAYER&&
        gsc_session_snapshot(session,&view)&&view.session_id==id&&!view.error[0]&&
        view.state==GSC_SESSION_RUNNING&&view.logical_ms==now;
}
/* The private startup wire ends at SV. VM and CGAME still exchange v1.
 * Keep the original result private until the completed spawn is rechecked. */
static int GscTestKeyBindingTransfer(GscKeyBindingRequest *query,uint64_t epoch,uint64_t pause) {
    GscKeyBindingRequest wire;
    if(pause!=G_Cod1BindingPauseCompletion(epoch))return 0;
    if(!pause)return trap_Cod1KeyBindingQuery(query);
    wire=*query;
    wire.abi=COD1_KEYBINDING_STARTUP_ABI;
    if(trap_Cod1KeyBindingQuery(&wire)!=1 || wire.abi!=COD1_KEYBINDING_STARTUP_ABI ||
       G_Cod1BindingPauseCompletion(epoch)!=pause)return 0;
    wire.abi=COD1_KEYBINDING_WIRE_ABI;
    *query=wire;
    return 1;
}
static int GscTestKeyBindingQuery(void *user,uint64_t id,int now,GscKeyBindingRequest *query,char *error,size_t capacity) {
    GscKeyBindingRequest before,result;GscSession *session;uint64_t epoch,pause=0;int hostTime,accepted;
    const char *why="invalid request";
    (void)user;
    if(!keybinding_no_alias(query,error,capacity))return 0;
    if(gscTestKeyBindingBusy){gscTestKeyBindingReentered=1;GscTestError(error,capacity,"getkeybinding query reentry refused");return 0;}
    gscTestKeyBindingBusy=1;gscTestKeyBindingReentered=0;
    session=gscTestSession;epoch=G_Cod1EntityMapEpoch();hostTime=level.time;
    if(!keybinding_request_valid(query))goto refuse;
    before=*query;result=before;
    why="GAME session before query";
    if(!GscTestKeyBindingSame(session,id,epoch,now,hostTime))goto refuse;
    why="GAME map before query";
    if(!GscTestModuleReadCurrent()||!GscTestKeyBindingSame(session,id,epoch,now,hostTime)||
       !keybinding_filled_same(&before,query))goto refuse;
    pause=G_Cod1BindingPauseCompletion(epoch);
    accepted=GscTestKeyBindingTransfer(&result,epoch,pause);
    why="GAME session after query";
    if(!GscTestKeyBindingSame(session,id,epoch,now,hostTime))goto refuse;
    why=pause?"client query during fresh pause":"client query";
    if(accepted!=1)goto refuse;
    why="keybinding reply changed";
    if(!keybinding_filled_same(&before,query)||!keybinding_reply_valid(&before,&result))goto refuse;
    /* Cvar/map/session fences can themselves invoke external callbacks. Check
     * them before an immutable phase2 CG lease validation; never re-query. */
    why="GAME map before validation";
    if(!GscTestModuleReadCurrent()||!GscTestKeyBindingSame(session,id,epoch,now,hostTime)||
       !keybinding_filled_same(&before,query))goto refuse;
    {GscKeyBindingRequest lease=result,validated;lease.phase=COD1_KEYBINDING_PHASE_VALIDATE;validated=lease;
     why=pause?"client validation during fresh pause":"client validation";
     if(GscTestKeyBindingTransfer(&validated,epoch,pause)!=1)goto refuse;
     why="keybinding owner changed during validation";
     if(!GscTestKeyBindingSame(session,id,epoch,now,hostTime)||
        !keybinding_filled_same(&lease,&validated)||!keybinding_filled_same(&before,query)||
        G_Cod1BindingPauseCompletion(epoch)!=pause)goto refuse;}
    *query=result;gscTestKeyBindingBusy=0;return 1;
refuse:
    G_Printf("[GSC binding] GAME refused %s time=%d logical=%d pause=%d GAME=E0735 abi=%u\n",
             why,hostTime,now,pause!=0,pause?COD1_KEYBINDING_STARTUP_ABI:COD1_KEYBINDING_WIRE_ABI);
    gscTestKeyBindingBusy=0;GscTestError(error,capacity,why);return 0;
}
