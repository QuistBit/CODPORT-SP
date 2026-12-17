extern void __cdecl G_Printf(const char*,...);
void E0647SessionView(const GscSession*s,uint64_t id,const GscEntityRef*e,uint64_t frame,int after){
 if(!s||!e)return;
 G_Printf("[E0647 SESSION] frame=%llu slot=%u after=%d id=%llu same=%d busy=%d state=%d graph=%llu graphID=%llu phase=%d pin=%llu valid=%d\n",
  (unsigned long long)frame,(unsigned)e->slot,after,(unsigned long long)id,session_id_matches(s,id),
  (int)s->busy,(int)s->view.state,(unsigned long long)s->node_graph_receipt,
  (unsigned long long)s->node_graph_id,(int)s->node_script_phase,(unsigned long long)s->node_graph_pin,
  gsc_session_node_graph_current(s,id,s->node_graph_receipt));
}
