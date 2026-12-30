extern int C141Actor(const C1MCBinding*,C141Seal*);
int C141Read(C141Seal*p){
 const C1MCBinding*k=&gscMapClockBinding;
 const cod1ActorBankOwner_t*b=&k->bank;
 GscMapExecutionCertificate map;
 GscSessionSnapshot s;
 GscR237FrameView v;
 if(!p||!c141Start.session||c141Start.session!=gscTestId||c141Start.epoch!=b->epoch||
    c141Start.frame!=level.framenum||c141Start.previous!=level.previousTime||
    c141Start.now!=level.time)return 0;
 map=(GscMapExecutionCertificate){G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 if(!gscTestSession||gscTestBusy||gscTestCompleted||gscTestStopRequested||
    level.spawning||level.restarted||p->now!=level.time||p->previous!=level.previousTime||
    p->gameFrame!=level.framenum||p->ref.epoch!=b->epoch||b->epoch!=gscVehicleBankEpoch||
    !GscMapReceiverScope(b,map)||!GscCampaignProgramCurrent(b->epoch)||
    !gsc_session_snapshot(gscTestSession,&s)||s.busy||s.error[0]||
    s.session_id!=b->id||s.state!=GSC_SESSION_RUNNING||s.logical_ms||
    s.origin_host_ms!=p->now||s.last_host_ms!=p->now||
    !gsc_session_r237_frame_view(gscTestSession,b->id,&v)||v.frame_generation||
    v.frame_open||v.host_now_ms||v.vm_bucket_ms)return 0;
 p->session=b->id;p->early=b->early;p->program=b->program;
 p->runtime=k->key.runtime;p->catalog=k->key.catalog;
 return C141Actor(k,p);
}
void C141Dispatch(const C141Seal*p){
 if(!C141Held(p,0))return;
 /* No authenticated motion decision or private early VM grant in this candidate. */
}
