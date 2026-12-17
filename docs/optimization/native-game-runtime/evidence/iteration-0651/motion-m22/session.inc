/* Diagnostic-only, same GAME DLL. No exports, VM slots or header changes. */
typedef struct {
 const C1MCPrepared*row;
 GscSession*session;
 C1MCCursor cursor;
 int cancelled;
} M22Call;
static M22Call*m22Call;
int M22SessionHeld(const C1MCPrepared*r,const cod1ActorBankOwner_t*b){
 const M22Call*p=m22Call;
 const C1MCCursor*c=&gscFrameCursor.mapClock;
 GscSessionSnapshot s;
 GscR237FrameView v;
 if(!p||p->cancelled||!r||r!=p->row||p->session!=gscTestSession||
    gscFrameCursor.stage!=GSC_FRAME_ACTORS||!GscMapControllerFrameCurrent(c)||
    c->controller>=c->count||c->q.generation!=1||memcmp(c,&p->cursor,sizeof(*c))||
    memcmp(r,c->owners+c->controller,sizeof(*r))||
    !b||memcmp(b,&c->q.binding.bank,sizeof(*b))||b->program!=c->q.binding.key.program||
    !gsc_session_snapshot(gscTestSession,&s)||s.busy||s.error[0]||
    s.session_id!=gscTestId||s.state!=GSC_SESSION_RUNNING||
    s.origin_host_ms<0||s.last_host_ms!=level.time||s.last_host_ms<s.origin_host_ms||
    s.last_host_ms-s.origin_host_ms!=s.logical_ms||
    !gsc_session_r237_frame_view(gscTestSession,gscTestId,&v)||v.frame_open||
    v.frame_generation!=c->q.generation||v.host_now_ms!=s.logical_ms)return 0;
 return 1;
}
static int M22Ready(const C1MCPrepared*r,int now,uint64_t g){
 M22Call p;
 int ready;
 if(m22Call){m22Call->cancelled=1;return G_Cod1MapControllerReady(r,now,g);}
 if(g!=1)return G_Cod1MapControllerReady(r,now,g);
 p.row=r;p.session=gscTestSession;p.cancelled=0;
 memcpy(&p.cursor,&gscFrameCursor.mapClock,sizeof(p.cursor));m22Call=&p;
 ready=G_Cod1MapControllerReady(r,now,g);
 m22Call=NULL;
 return ready;
}
