static int runtime_after_bootstrap(GscRuntime *r,const GscMapExecutionCertificate *input,
    int (*current)(void *),void *context) {
    GscMapExecutionCertificate certificate;const GscProgram *program;int ok;
    uint64_t stamp=0;
    if(!r||!input||!gsc_runtime_storage_separate(r,input,sizeof(*input)))return 0;
    if(r->advancing||r->executing_task||r->entity_sequence_busy||r->hud_elements_busy||
       r->entity_prepare_busy||r->entity_certificate_busy||r->entity_field_busy||r->entity_method_busy)
        return rfail(r,0,"configured main bootstrap continuation reentered");
    if(!r->started||!r->bootstrap_started||!r->bootstrap_returned||r->configured_main_attempted||
       r->now_ms!=0||gsc_active_threads(r)||r->error[0])return 0;
    certificate=*input;program=r->program;
    if(!certificate.receipt||!certificate.current)return rfail(r,0,"configured main requires a map certificate");
    if(!runtime_start_capabilities(r))return 0;
    if(current){
        stamp=r237_owner_stamp(r);
        if(!r->r237_frame_buckets_enabled||!r->r243_thread_start_enabled||r->placed_cohort||
           r->r237_frame_open||r->r237_start_draining||r->map_model_start_stamp||r->map_model_start_root||
           !r237_owner_current(r,stamp)||r237_bucket(r)!=0)
            return rfail(r,0,"composed map requires a quiet current bootstrap clock");
    }
    r->configured_main_attempted=1;r->entity_certificate_busy=1;
    ok=!current||current(context)==1;
    if(ok&&!r->error[0])ok=certificate.current(certificate.receipt)==1;
    if(ok&&current&&!r->error[0])ok=current(context)==1;
    r->entity_certificate_busy=0;
    if(!ok||r->error[0]||program!=r->program||memcmp(input,&certificate,sizeof(certificate))||
       (current&&(!r237_owner_current(r,stamp)||gsc_active_threads(r)||r->placed_cohort||r->now_ms)))
        return r->error[0]?0:rfail(r,0,"configured main bootstrap map retired");
    return runtime_start_configured_main(r,&certificate,current!=NULL);
}
int gsc_start_configured_main_after_bootstrap(GscRuntime *r,const GscMapExecutionCertificate *input) {
    return runtime_after_bootstrap(r,input,NULL,NULL);
}
int gsc_start_composed_map_after_bootstrap(GscRuntime *r,const GscMapExecutionCertificate *input,
    int (*current)(void *),void *context) {
    return current&&context&&runtime_after_bootstrap(r,input,current,context);
}
