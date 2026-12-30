int gsc_session_select_badplace(GscSession *s,const GscBadplaceHost *input,char *error,size_t cap){
 GscBadplaceHost h;
 if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 h=*input;
 if(!session_enter(s,error,cap))return 0;
 if(s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->badplace.invoke||
    !s->execution_extensions||!h.invoke)
    return session_leave_rejected(s,"badplace requires an idle execution Session",error,cap);
 s->badplace=h;
 s->busy=0;
 return 1;
}
typedef struct {
 SessionPlayerLease lease;
 GscBadplaceHost host;
 const GscBadplaceRequest *input;
 GscBadplaceRequest request,intent;
} SessionBadplace;
static int session_badplace_current(void *ctx){
 SessionBadplace *b=ctx;
 GscSession *s=b->lease.session;
 return session_player_current(&b->lease)&&b->intent.now_ms==s->view.logical_ms&&
   b->intent.program==gsc_runtime_program_identity(s->runtime)&&
   !memcmp(&b->host,&s->badplace,sizeof(b->host))&&
   !memcmp(&b->request,&b->intent,sizeof(b->intent))&&!memcmp(b->input,&b->intent,sizeof(b->intent));
}
static int session_badplace(void *user,const GscBadplaceRequest *input,char *error,size_t cap,
                            int(*current)(void*),void *ctx){
 GscSession *s=user;
 SessionBadplace b;
 if(!s||!input||!current||!s->badplace.invoke||(cap&&!error)||
    session_animation_namespace_private(s,input,sizeof(*input))||session_animation_namespace_private(s,error,cap)||
    session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 b.lease=(SessionPlayerLease){s,s->view.session_id,current,ctx};
 b.host=s->badplace;
 b.input=input;b.request=*input;b.intent=*input;
 return session_badplace_current(&b)&&
   b.host.invoke(b.host.user,&b.request,error,cap,session_badplace_current,&b)==1&&session_badplace_current(&b);
}
