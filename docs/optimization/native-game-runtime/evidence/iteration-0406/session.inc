/* The provider receives only a synchronous borrow. Check the exact call
 * before dereferencing context, including on the way back from ENGINE. */
int gsc_session_entity_tree_physical(const GscSession *s,const GscEntityTreeRequest *q,
    GscEntityTreeCurrent current,void *context,int now,int claim){
    SessionEntityTreeCall *l=context;
    if(!s||!q||!l||s->entity_tree_call!=l||current!=session_entity_tree_current||
       l->s!=s||l->checking||!session_entity_tree_scope(l,q)||now<0||
       s->view.origin_host_ms!=(int64_t)now-q->now_ms||s->view.last_host_ms!=now)return 0;
    if(claim){
        if(l->claimed)return 0;
        l->claimed=1;
    }
    return 1;
}
