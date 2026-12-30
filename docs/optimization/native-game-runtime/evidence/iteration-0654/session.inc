/* This read takes place after the script slice. A view is not a grant. */
void E0656Session(unsigned slot,int point){
 GscSessionSnapshot s={0},t={0};
 GscR237FrameView v={0},u={0};
 int snap=gscTestSession&&gsc_session_snapshot(gscTestSession,&s);
 int view=snap&&X32dObserve(gscTestSession,gscTestId,&s,level.time,&v);
 int twice=view&&gsc_session_snapshot(gscTestSession,&t)&&
    X32dObserve(gscTestSession,gscTestId,&t,level.time,&u)&&
    !memcmp(&s,&t,sizeof(s))&&v.host_now_ms==u.host_now_ms&&
    v.vm_bucket_ms==u.vm_bucket_ms&&v.frame_generation==u.frame_generation&&
    v.frame_open==u.frame_open;
 G_Printf("[E0656 session] t=%d prev=%d game=%d slot=%u at=%d id=%llu snapshot=%d same=%d state=%d busy=%d error=%d resources=%d,%d threads=%d origin=%lld last=%lld logical=%d view=%d host=%d bucket=%d open=%d generation=%llu twice=%d\n",
  level.time,level.previousTime,level.framenum,slot,point,(unsigned long long)gscTestId,snap,
  snap&&s.session_id==gscTestId,s.state,s.busy,!!s.error[0],s.has_program,s.has_runtime,s.active_threads,
  (long long)s.origin_host_ms,(long long)s.last_host_ms,s.logical_ms,view,v.host_now_ms,v.vm_bucket_ms,
  v.frame_open,(unsigned long long)v.frame_generation,twice);
}
