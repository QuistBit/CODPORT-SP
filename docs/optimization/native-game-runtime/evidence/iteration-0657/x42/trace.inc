/* Observer only, no receipt can be consumed here. */
extern int X42Started(int);
static int x42OpenP,x42OpenH,x42OpenFrame,x42Miss,x42Visits,x42Seen;
static struct {
 int active,edge,slot,outer,entered,terminal,motion,record,link,check[2],passed,event[2],phase[2],rc[2],miss[2],taken,prior,entry;
 C141Seal row[2];
} x42;
int X42Identify(int code){x42Miss=code;return 0;}
static void X42Begin(int slot){
 if(slot!=X42_SLOT||!X42Started(level.framenum))return;
 memset(&x42,0,sizeof x42);
 ++x42Visits;
 x42.active=1;x42.slot=slot;x42.outer=g_frameSliceCursor;
 x42.prior=x42Miss;x42.entry=m47.phase;
 x42.record=x42.motion=x42.link=-1;
}
static void X42Sample(gentity_t*e,int n,int check,int passed){
 C141Seal*p=&x42.row[n];
 if(!x42.active||e!=g_entities+x42.slot)return;
 x42.phase[n]=m47.phase;x42.check[n]=check;x42.event[n]=e->scriptStatus.scriptEventIndex;
 x42.miss[n]=x42Miss;
 if(n)x42.passed=passed;
 p->previous=level.previousTime;p->now=level.time;p->gameFrame=level.framenum;
 if(!G_Cod1EntityCapture(e,&p->ref)){x42.rc[n]=-1;return;}
 if(p->ref.slot!=(unsigned)x42.slot||g_frameSliceEntity!=x42.slot){x42.rc[n]=-2;return;}
 if(g_frameSliceStage!=G_FRAME_ENTITIES||g_frameSliceTime!=p->now){x42.rc[n]=-3;return;}
 if(!e->inuse||e->think||e->nextthink){x42.rc[n]=-4;return;}
 if(x42OpenP!=p->previous||x42OpenH!=p->now||x42OpenFrame!=p->gameFrame){x42.rc[n]=-5;return;}
 if(p->previous<0||p->now<50||p->now>0xffffff||p->now-p->previous!=50){x42.rc[n]=-6;return;}
 x42.rc[n]=C141Read(p);
}
static void X42End(void){
 int n;
 if(!x42.active)return;
 x42.active=0;
 for(n=0;n<2;n++){
  const C141Seal*p=x42.row+n;
  G_Printf("[X42] sample slot=%d n=%d rc=%d phase=%d check=%d miss=%d event=%d p=%d h=%d f=%d epoch=%llu alloc=%u session=%llu early=%llu program=%llu runtime=%llu catalog=%llu actor=%llu identity=%llu controller=%llu aux=%llu init=%llu tree=%llu record=%llu\n",
   x42.slot,n,x42.rc[n],x42.phase[n],x42.check[n],x42.miss[n],x42.event[n],
   p->previous,p->now,p->gameFrame,(unsigned long long)p->ref.epoch,(unsigned)p->ref.generation,
   p->session,p->early,p->program,p->runtime,p->catalog,p->actor,p->identity,p->controller,p->aux,p->init,p->tree,p->record);
 }
 G_Printf("[X42] route slot=%d outer=%d edge=%d prior=%d entry=%d entered=%d record=%d motion=%d link=%d terminal=%d passed=%d role=%d ai=%d openP=%d openH=%d openF=%d grant=0\n",
  x42.slot,x42.outer,x42.edge,x42.prior,x42.entry,x42.entered,x42.record,x42.motion,x42.link,x42.terminal,x42.passed,x42.taken,g_cod1AI.integer,x42OpenP,x42OpenH,x42OpenFrame);
}
