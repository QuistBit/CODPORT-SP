/* The producer must already own the running Session. Entering it again
 * would let a damage listener run on top of the original radius command. */
int gsc_session_blast_world_selected(const GscSession*s){
    return s&&s->blast_world_enabled;
}
int gsc_session_select_blast_world_events(GscSession*s){
    if(!s||s->busy||s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||
       s->view.error[0]||s->abort_requested||s->blast_world_enabled||
       !s->blast_enabled||!s->blast.radius||!s->event_payloads_enabled||!s->structs_enabled||
       !s->root_map_enabled||!s->r237_frame_buckets_enabled||!s->execution_extensions)return 0;
    s->blast_world_enabled=1;return 1;
}
int gsc_session_blast_player_filter(const GscSession*s,uint64_t id,uint64_t epoch){
    if(!s||s->busy||s->abort_requested||s->view.error[0]||!id||id!=s->view.session_id||
       s->view.state!=GSC_SESSION_RUNNING||!epoch||s->blast_world_active||
       !s->blast_enabled||!s->blast.radius)return -1;
    /* Training owns its map through the admitted turret program. It can
     * throw physical grenades but has no setPlayerIgnoreRadiusDamage. */
    if(s->training_opening_enabled){
        if(!s->turret_program_enabled||!s->turret_program_admitted||
           !s->turret_program.current||!s->turret_program.receipt||s->turret_program.epoch!=epoch||
           !s->native_turret_events_enabled||s->root_map_enabled||
           s->blast_world_enabled||s->blast_filter_enabled)return -1;
    }else if(!s->root_map_enabled||!s->root_map.current||epoch!=s->root_map.receipt||
             !s->blast_world_enabled||!s->blast_filter_enabled)return -1;
    return gsc_runtime_blast_player_filter(s->runtime,s->program,epoch);
}
uint64_t gsc_session_blast_world_identity(const GscSession*s,uint64_t id,uint64_t epoch,int logical){
    if(!s||!s->busy||s->abort_requested||s->view.error[0]||s->view.state!=GSC_SESSION_RUNNING||
       !s->blast_world_enabled||!s->blast_world_active||!s->runtime||!s->root_map_enabled||
       !s->root_map.current||s->root_map.receipt!=epoch||!id||id!=s->view.session_id||
       logical!=s->view.logical_ms)return 0;
    return gsc_runtime_blast_world_identity(s->runtime,epoch,logical);
}
static int session_blast_deliver(GscSession*s,uint64_t id,GscWorldEvent e,GscWorldCurrent current,const void *p,int trigger){
    SessionWorldBorrow b;
    int matched;
    if(!s||!s->blast_world_enabled||!s->blast_world_active||!s->busy||!s->runtime)return -1;
    b.session=s;b.runtime=s->runtime;b.id=id;b.map=s->root_map;
    b.request=e;b.current=current;b.borrow=p;
    if(!p||!current||!session_world_scope(&b)||!b.map.current||!e.epoch||e.epoch!=b.map.receipt){
        s->abort_requested=1;return -1;
    }
    matched=trigger?gsc_runtime_blast_world_trigger(b.runtime,e,session_world_current,&b):
                    gsc_runtime_blast_world_event(b.runtime,e,session_world_current,&b);
    if(matched<0||!session_world_scope(&b)||!s->blast_world_active||gsc_runtime_error(b.runtime)[0]){
        s->abort_requested=1;return -1;
    }
    return matched;
}
int gsc_session_blast_world_event(GscSession*s,uint64_t id,GscWorldEvent e,GscWorldCurrent current,const void *p){
    return session_blast_deliver(s,id,e,current,p,0);
}
int gsc_session_blast_world_trigger(GscSession*s,uint64_t id,GscWorldEvent e,GscWorldCurrent current,const void *p){
    return session_blast_deliver(s,id,e,current,p,1);
}
