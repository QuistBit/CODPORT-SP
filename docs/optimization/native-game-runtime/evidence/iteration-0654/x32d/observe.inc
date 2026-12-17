/* Call in a quiet GAME scope only. The caller supplies its fresh Session
 * snapshot. The value carries no permission and must never gate gameplay. */
static int X32dObserve(const GscSession *s,uint64_t id,const GscSessionSnapshot *snap,
                      int now,GscR237FrameView *result){
 GscR237FrameView v;
 if(!s||!id||!snap||!result||snap->busy||snap->error[0]||
    snap->session_id!=id||!snap->has_runtime||!snap->has_program||
    (snap->state!=GSC_SESSION_RUNNING&&snap->state!=GSC_SESSION_COMPLETED)||
    snap->origin_host_ms<0||snap->last_host_ms!=now||snap->origin_host_ms>now||
    snap->logical_ms!=now-snap->origin_host_ms||
    !gsc_session_r237_frame_view(s,id,&v)||v.host_now_ms!=snap->logical_ms)return 0;
 *result=v;
 return 1;
}
