/* Synchronous single-thread map dispatch. Neither stack address nor
 * allocation serial by itself authorizes a second call. Never recycle
 * the opaque callback token, even on a later Session at the same address. */
static SessionMapScripted *session_active_start;
static uintptr_t session_start_sequence;
static int session_map_start_current(void *token){
    SessionMapScripted *l=session_active_start;
    if(!l || (uintptr_t)token!=session_start_sequence)return 0;
    if(session_map_scripted_current(l))return 1;
    l->base.cancelled=1;
    return 0;
}
static uint64_t session_map_start_serial(const GscActorScriptedStartHost *provider,
        const GscActorScriptedPrefixRequest *q,int(*current)(void*),void *token,int claim){
    SessionMapScripted *l=session_active_start;
    uint64_t serial;
    if(!l || (uintptr_t)token!=session_start_sequence || current!=session_map_start_current ||
       q!=&l->physical || !provider || l->base.checking || l->base.taken==claim ||
       provider->user!=l->start.user || provider->invoke!=l->start.invoke ||
       !session_map_scripted_scope(l))return 0;
    serial=gsc_runtime_scripted_start_owner(l->base.r,l->input,l->base.current,l->base.context);
    if(serial && claim)l->base.taken=1;
    return serial;
}
uint64_t gsc_session_scripted_start_claim(const GscActorScriptedStartHost *provider,
        const GscActorScriptedPrefixRequest *q,int(*current)(void*),void *token){
    return session_map_start_serial(provider,q,current,token,1);
}
uint64_t gsc_session_scripted_start_owner(const GscActorScriptedStartHost *provider,
        const GscActorScriptedPrefixRequest *q,int(*current)(void*),void *token){
    return session_map_start_serial(provider,q,current,token,0);
}
static int session_map_start_invoke(void *user,const GscActorScriptedPrefixRequest *input,
        char *error,size_t cap,int(*current)(void*),void *ctx){
    SessionMapScripted l;
    int ok;
    if(session_active_start || !session_map_scripted_begin(&l,user,input,error,cap,current,ctx) ||
       session_start_sequence==UINTPTR_MAX)return 0;
    ++session_start_sequence;
    session_active_start=&l;
    ok=l.start.invoke(l.start.user,&l.physical,error,cap,session_map_start_current,(void*)session_start_sequence);
    session_active_start=NULL;
    return ok==1 && session_map_scripted_current(&l);
}
