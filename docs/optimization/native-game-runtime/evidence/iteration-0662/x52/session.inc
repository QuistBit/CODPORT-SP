/* Synchronous private observation. No authority escapes the call. */
typedef struct {
 C141Seal expected;
 const C141Seal*source;
 int (*actor)(C141Seal*);
 int (*held)(void*);
 void*ctx;
 int cancelled;
} X52Visit;
static X52Visit*x52Active;
static int x52Current(const X52Visit*v){
 return v==x52Active&&!v->cancelled&&!memcmp(&v->expected,v->source,sizeof(v->expected));
}
static int x52Held(void*ctx){
 X52Visit*v=ctx;
 return x52Current(v)&&v->held(v->ctx)==1&&x52Current(v);
}
static int x52Sample(X52Visit*v,int(*read)(C141Seal*),C141Seal*out){
 const C141Seal*p=&v->expected;
 if(!x52Current(v))return 0;
 memset(out,0,sizeof(*out));
 out->ref=p->ref;out->previous=p->previous;out->now=p->now;out->gameFrame=p->gameFrame;
 return read(out)==1&&x52Current(v)&&!memcmp(p,out,sizeof(*p));
}
static int x52Local(void*ctx){
 X52Visit*v=ctx;
 C141Seal local;
 return x52Sample(v,v->actor,&local);
}
int X52BoundRead(GscSession*s,const C141Seal*p,int(*root)(uint64_t),
 int(*quiet)(C141Seal*),int(*actor)(C141Seal*),int(*held)(void*),void*ctx){
 X52Visit v={0};
 C141Seal before,after;
 X51Input q={0};
 int ok=0;
 if(x52Active){x52Active->cancelled=1;return 0;}
 if(x51Active){x51Active->cancelled=1;return 0;}
 if(!s||s->busy||!p||!root||!quiet||!actor||!held||!ctx||
    p->session!=s->view.session_id||p->now!=s->view.origin_host_ms||
    !p->identity||!p->init||!p->ref.slot||p->ref.slot>=1024||
    (s->x51Spent[p->ref.slot/32]&(UINT32_C(1)<<(p->ref.slot%32))))return 0;
 v.source=p;memcpy(&v.expected,p,sizeof(*p));
 v.actor=actor;v.held=held;v.ctx=ctx;x52Active=&v;
 if(x52Sample(&v,quiet,&before)){
  q.ref=before.ref;q.actor=before.actor;q.session=before.session;q.early=before.early;
  q.program=before.program;q.runtime=before.runtime;q.catalog=before.catalog;q.rootCurrent=root;
  ok=X51ReadOnce(s,q,x52Held,x52Local,&v);
  if(!x52Sample(&v,quiet,&after))ok=0;
 }
 x52Active=NULL;
 return ok;
}
