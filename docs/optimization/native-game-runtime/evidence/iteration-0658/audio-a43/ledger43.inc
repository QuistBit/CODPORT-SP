/* One entry per host generation. Synchronous, owner thread only. */
enum {A43_WIDTH=35,A43_CAP=8192};
typedef struct {unsigned x[A43_WIDTH];} A43Row;
static struct {A43Row row[A43_CAP];unsigned n,bad,early,immediate,woken;} a43;
static void A43Inc(unsigned *x,uint64_t d){
 if(d>UINT32_MAX-*x)a43.bad=1;else *x+=(unsigned)d;
}
static unsigned *A43Find(int now,uint64_t gen){
 unsigned *p=a43.n?a43.row[a43.n-1].x:NULL;
 return p&&p[0]==(unsigned)now&&p[1]==(unsigned)gen&&p[2]==(unsigned)(gen>>32)?p:NULL;
}
static void A43Start(int now,uint64_t gen,unsigned count){
 unsigned *p=A43Find(now,gen);
 if(!p){
  if(a43.n==A43_CAP){a43.bad=1;return;}
  p=a43.row[a43.n++].x;p[0]=(unsigned)now;p[1]=(unsigned)gen;p[2]=(unsigned)(gen>>32);p[3]=count;
 }
 if(a43.early)a43.bad=1;
 a43.early=1;A43Inc(p+4,1);
}
static void A43Stop(int now,uint64_t gen,int ok){
 unsigned *p=A43Find(now,gen);
 if(!p||!a43.early||!ok)a43.bad=1;
 else if(ok==2)A43Inc(p+5,1);
 a43.early=0;
}
static void A43Notify(int now,uint64_t gen,int ok,int woken,uint64_t start){
 uint64_t end=GscProfileClock53();unsigned *p;
 if(!ok||woken<0||!start||end<start){a43.bad=1;return;}
 if(!gen){A43Inc(&a43.immediate,1);A43Inc(&a43.woken,(unsigned)woken);return;}
 p=A43Find(now,gen);
 if(!p||!a43.early){a43.bad=1;return;}
 A43Inc(p+6,1);A43Inc(p+7,(unsigned)woken);A43Inc(p+8,end-start);
}
static void A43Phase(int now,uint64_t gen,int ok,uint64_t delta,const GscR237Profile53 *v){
 unsigned *p=A43Find(now,gen);
 if(!p||!ok||v->clock_failures||v->hz!=c1fp35.hz||v->queue_dirty||v->queue_shadow||
    v->queue_indexed||v->source_detail||v->source_breakdown||
    v->calls[GSC53_SCAN]!=v->scans||v->calls[GSC53_DISPATCH]!=v->dispatches){a43.bad=1;return;}
 p+=a43.early?11:23;
 A43Inc(p,1);A43Inc(p+1,ok==2);A43Inc(p+2,!v->dispatches);A43Inc(p+3,!v->calls[GSC53_SOURCE]);
 A43Inc(p+4,v->scans);A43Inc(p+5,v->examined);A43Inc(p+6,v->dispatches);A43Inc(p+7,v->calls[GSC53_SOURCE]);
 A43Inc(p+8,delta);A43Inc(p+9,v->ticks[GSC53_SCAN]);A43Inc(p+10,v->ticks[GSC53_DISPATCH]);A43Inc(p+11,v->ticks[GSC53_SOURCE]);
}
static void A43Flush(void){
 unsigned i,j,h=2166136261u;
 if(!a43.n&&!a43.bad&&!a43.immediate)return;
 for(i=0;i<a43.n;i++){
  char b[384];size_t n=0;
  for(j=0;j<A43_WIDTH;j++){
   unsigned x=a43.row[i].x[j];int k=snprintf(b+n,sizeof(b)-n," %x",x);
   if(k<=0||(size_t)k>=sizeof(b)-n){a43.bad=1;break;}
   h=(h^x)*16777619u;n+=(size_t)k;
  }
  if(j==A43_WIDTH)G_Printf("[A43] R %u%s\n",i+1,b);
 }
 h=(h^a43.immediate)*16777619u;h=(h^a43.woken)*16777619u;
 G_Printf("[A43] E %llu %llu %u %u %u %u %u\n",(unsigned long long)c1fp35.epoch,
  (unsigned long long)c1fp35.hz,a43.n,a43.bad|a43.early,a43.immediate,a43.woken,h);
 memset(&a43,0,sizeof(a43));
}
