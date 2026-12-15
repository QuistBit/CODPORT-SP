/* Map selection has its own declaration. The older player host can remain
 * selected for other methods and receives exactly its existing requests. */
int gsc_session_select_map_player_methods(GscSession*s,char*err,size_t cap){
 if(!s||s->busy||s->program||s->runtime||s->view.state!=GSC_SESSION_EMPTY||s->abort_requested||
    s->view.error[0]||!s->root_map_enabled||!s->root_map.receipt||!s->root_map.current||
    !s->shellshock_enabled||!s->shellshock.publish||!s->execution_extensions||
    !s->player_natives.invoke||s->map_player_methods_enabled||s->player_normal_health_enabled)
    return session_reject(err,cap,"map player methods require idle map, execution and effect table");
 s->player_normal_health_enabled=1;s->map_player_methods_enabled=1;return 1;
}
extern uint64_t GscVMMapPlayerOwner(const GscRuntime*,const void*,const GscPlayerNativeRequest*,int(*)(void*),void*);
typedef struct {
 GscSession*s;GscRuntime*r;GscPlayerNativeHost provider;
 const GscPlayerNativeRequest*up;
 GscPlayerNativeRequest original,copy;
 GscPlayerNativeResult result;
 GscMapExecutionCertificate root;
 uint64_t id,serial;
 uintptr_t nonce;
 int host,taken,cancelled,checking;
 int(*cur)(void*);void*ctx;
} SessionMapPlayerCall;
static SessionMapPlayerCall*sessionMapPlayer;
static uintptr_t sessionMapPlayerNonce;
static int session_map_player_scope(const SessionMapPlayerCall*c){
 GscSession*s=c->s;
 return c==sessionMapPlayer&&!c->cancelled&&s->busy&&!s->abort_requested&&s->runtime==c->r&&
     c->serial&&s->map_player_methods_enabled&&s->root_map_enabled&&s->execution_extensions&&
     s->view.last_host_ms==c->host&&gsc_session_running_at(s,c->id,c->original.now_ms,c->host)&&
     c->root.receipt==c->original.player.epoch&&c->root.current==s->root_map.current&&
     c->root.receipt==s->root_map.receipt&&s->player_natives.user==c->provider.user&&
     s->player_natives.invoke==c->provider.invoke&&
     !memcmp(c->up,&c->original,sizeof(c->original))&&!memcmp(&c->copy,&c->original,sizeof(c->copy))&&
     GscVMMapPlayerOwner(c->r,s,c->up,c->cur,c->ctx)==c->serial;
}
static int session_map_player_current(void*token){
 SessionMapPlayerCall*c=sessionMapPlayer;
 int ok;
 if(!c||c->nonce!=(uintptr_t)token)return 0;
 if(c->checking||!session_map_player_scope(c)){c->cancelled=1;return 0;}
 c->checking=1;
 ok=c->cur(c->ctx)==1&&session_map_player_scope(c)&&c->root.current(c->root.receipt)==1&&session_map_player_scope(c);
 c->checking=0;
 if(!ok)c->cancelled=1;
 return ok;
}
/* A value of zero identifies an ordinary player callback outside this map
 * path. A rejected map call must never be retried on that older path. */
int GscMapPlayerSessionTake(const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,
 int(*current)(void*),void*token,uint64_t epoch,int now){
 SessionMapPlayerCall*c=sessionMapPlayer;
 if(!c&&current!=session_map_player_current)return 0;
 if(!c||c->taken||current!=session_map_player_current||(uintptr_t)token!=c->nonce||
    q!=&c->copy||out!=&c->result||epoch!=c->root.receipt||now!=c->host||!session_map_player_scope(c))return -1;
 c->taken=1;return 1;
}
static int session_map_player_invoke(GscSession*s,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,
 char*err,size_t cap,int(*cur)(void*),void*ctx){
 SessionMapPlayerCall c;int ok;
 if(sessionMapPlayer||sessionMapPlayerNonce==UINTPTR_MAX||!s->runtime||
    s->view.last_host_ms<0||s->view.last_host_ms>INT32_MAX)return 0;
 memset(&c,0,sizeof(c));
 c.s=s;c.r=s->runtime;c.provider=s->player_natives;c.up=q;c.root=s->root_map;
 c.id=s->view.session_id;c.host=(int)s->view.last_host_ms;c.cur=cur;c.ctx=ctx;
 c.serial=GscVMMapPlayerOwner(c.r,s,q,cur,ctx);
 if(!c.serial)return 0;
 memcpy(&c.original,q,sizeof(c.original));memcpy(&c.copy,q,sizeof(c.copy));
 c.nonce=++sessionMapPlayerNonce;sessionMapPlayer=&c;
 ok=session_map_player_current((void*)c.nonce)&&
    c.provider.invoke(c.provider.user,&c.copy,&c.result,err,cap,session_map_player_current,(void*)c.nonce)==1&&
    c.taken&&session_map_player_current((void*)c.nonce);
 sessionMapPlayer=NULL;
 if(ok)*out=c.result;
 return ok;
}
