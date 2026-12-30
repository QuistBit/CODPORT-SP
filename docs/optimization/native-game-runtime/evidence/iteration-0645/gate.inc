typedef struct {
 C1MCPrepared row;unsigned cursor;
 uint64_t generation,session;int now,game;
} E0647Owner;
static int E0647Current(void*ctx){
 const E0647Owner*p=ctx;
 const C1MCCursor*c=&gscFrameCursor.mapClock;
 return p&&gscFrameCursor.stage==GSC_FRAME_ACTORS&&gscTestId==p->session&&
  c->controller==p->cursor&&p->cursor<c->count&&c->count<=COD1_ACTOR_CAPACITY&&
  c->q.generation==p->generation&&c->q.now==p->now&&p->game==c->q.gameFrame&&
  !memcmp(&p->row,c->owners+p->cursor,sizeof(p->row))&&GscMapControllerFrameCurrent(c);
}
extern void E0647Preview(GscSession*,uint64_t,const C1MCPrepared*,uint64_t,
 const GscActorControllerPrefixRun*,int(*)(void*),void*);
extern void E0647SessionView(const GscSession*,uint64_t,const GscEntityRef*,uint64_t,int);
