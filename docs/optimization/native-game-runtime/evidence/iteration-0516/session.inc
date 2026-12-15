static int StanceSessionAt(R243StanceSessionFrame*f,const R243StanceRequest*q,int host){
 return f&&f->delivering&&q==&f->id.q&&r243_stance_session_scope(f)&&
  f->seal.s->view.last_host_ms==host&&gsc_session_running_at(f->seal.s,f->seal.id,q->now,host);
}
/* Consume the actual Session forwarding tuple once, before invoking any
 * validators. Copying an intent, a function pointer or a reply is insufficient. */
int R243StanceSessionTake(const R243StanceRequest*q,const R243StanceReply*out,const char*error,size_t cap,
 int(*current)(void*),void*context,int host){
 R243StanceSessionFrame*f=r243StanceSessionActive;
 if(!StanceSessionAt(f,q,host)||f->taken||f->checking||out!=&f->reply||error!=f->error||
    cap!=sizeof(f->error)||current!=f->seal.current||context!=f->seal.context)return 0;
 f->taken=1;return 1;
}
int R243StanceSessionCurrent(const R243StanceRequest*q,int host){
 R243StanceSessionFrame*f=r243StanceSessionActive;int ok;
 if(!StanceSessionAt(f,q,host)||!f->taken||f->checking)return 0;
 f->checking=1;
 ok=session_animation_resources_current(f->seal.s)&&StanceSessionAt(f,q,host)&&
    R243StanceExactCallCurrent(q,f->seal.current,f->seal.context)&&StanceSessionAt(f,q,host);
 f->checking=0;return ok;
}
int R243StanceGraphBound(const R243StanceRequest*q,uint64_t id,uint64_t receipt,
 void(*retire)(uint64_t),GscMapExecutionCertificate map,int validate){
 R243StanceSessionFrame*f=r243StanceSessionActive;GscSession*s;int ok;
 if(!f||!f->delivering||!f->taken||f->checking||q!=&f->id.q||!r243_stance_session_scope(f)||
    q->writeCount||!id||id!=f->seal.id||!receipt||!retire||!map.receipt||!map.current)return 0;
 s=f->seal.s;
 if(s->node_graph_id!=id||s->node_graph_receipt!=receipt||s->node_graph_retire!=retire||
    s->node_graph_pin||s->node_graph_pin_id||s->actor_graph_query||!s->node_scripts_enabled||
    s->node_script_phase!=3||s->node_script_map_busy||s->node_program_busy||
    (s->node_program_enabled&&!s->node_program_admitted)||
    s->node_script_selection.map_certificate.receipt!=map.receipt||
    s->node_script_selection.map_certificate.current!=map.current)return 0;
 if(!validate)return 1;
 f->checking=1;ok=session_node_scripts_current(s);f->checking=0;
 return ok&&R243StanceGraphBound(q,id,receipt,retire,map,0);
}
