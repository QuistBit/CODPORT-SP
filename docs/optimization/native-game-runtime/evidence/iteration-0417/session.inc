/* Called outside VM execution in the open interval between current and
 * exclusive. The frame owner checks external resources at every entry or
 * continuation. This check is callback-free, including for the last row. */
int gsc_session_entity_clock(const GscSession *s,uint64_t id,int now,uint64_t frame,
        uint64_t epoch,GscEntityClock key) {
    GscR237FrameView v;
    if(!s || s->busy || s->r237_suspended_phase || !s->entity_tree.scripted ||
        !s->event_payloads_enabled || s->entity_tree_call || s->view.last_host_ms!=now ||
        s->view.origin_host_ms<0 || now-s->view.origin_host_ms!=s->view.logical_ms ||
        !s->animation_namespace_enabled || !s->root_map_enabled ||
        s->root_map.receipt!=epoch || s->animation_namespace_map.receipt!=epoch ||
        s->animation_namespace_map.current!=s->root_map.current ||
        !key.index || key.index>GSC_MAP_ANIMATION_CATALOGS || key.index>s->map_animation_names.count ||
        !gsc_session_r237_frame_view(s,id,&v) || !v.frame_open || v.frame_generation!=frame ||
        v.host_now_ms!=s->view.logical_ms)return 0;
    return gsc_runtime_entity_clock(s->runtime,key,s->animation_namespace_catalogs[key.index-1]);
}
