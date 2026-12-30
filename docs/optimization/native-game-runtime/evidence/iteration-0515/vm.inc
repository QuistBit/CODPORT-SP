int gsc_program_select_map_player_methods(GscProgram*g){
 if(!g||!g->player_normal_health_selected||!g->player_natives_selected||
    g->invalid||g->linked||g->map_player_methods_selected)return 0;
 g->map_player_methods_selected=1;return 1;
}
/* Check the actual borrowed VM request without entering another callback. */
uint64_t GscVMMapPlayerOwner(const GscRuntime*r,const void*session,const GscPlayerNativeRequest*q,
 int(*cur)(void*),void*ctx){
 const Task*t;
 if(!r||!q||cur!=player_native_current||ctx!=r||!r->program||
    !r->program->map_player_methods_selected||!r->entity_method_busy||r->error[0]||
    !r->player_natives_enabled||r->player_natives.user!=session||r->player_borrowed!=q||
    r->now_ms!=q->now_ms||!(t=r->executing_task)||t->depth<=0||t->depth>MAX_FRAMES)return 0;
 return t->serial;
}
