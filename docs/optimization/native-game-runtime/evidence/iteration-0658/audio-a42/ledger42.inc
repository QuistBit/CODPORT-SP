/* Private GAME diagnostics. A40 calls Main before Host, with no intervening work. */
#ifdef A40_MAIN_UNIT
extern void A42Report(void);
#else
enum {A42_LIMIT=1536};
typedef struct {uint64_t sum[7];unsigned calls[7],paused[7],failed[7],first,last;} A42Row;
static struct {A42Row row[A42_LIMIT];unsigned n,bad,open;} a42;
static void A42Add(unsigned source,uint64_t elapsed,int status){
 unsigned i;A42Row *r;
 if(a42.n>=A42_LIMIT||!source||source==6||source>8){a42.bad=1;return;}
 i=source<6?source-1:source-2;
 r=&a42.row[a42.n];a42.open=1;
 if(!++r->calls[i]||r->sum[i]>UINT64_MAX-elapsed)a42.bad=1;
 r->sum[i]+=elapsed;
 if(status==2)r->paused[i]++;else if(!status)r->failed[i]++;
}
static void A42Store(void){
 if(a42.open){
  A42Row *r=&a42.row[a42.n++];
  r->first=(unsigned)c1fp35.first;r->last=(unsigned)c1fp35.last;a42.open=0;
 }
}
void A42Report(void){
 unsigned j,h=2166136261u;
 A42Store();
 if(!a42.n&&!a42.bad)return;
 for(j=0;j<a42.n;j++){
  const A42Row *r=a42.row+j;unsigned i;
  h=(h^r->first)*16777619u;h=(h^r->last)*16777619u;
  for(i=0;i<7;i++){
   h=(h^r->calls[i])*16777619u;h=(h^r->paused[i])*16777619u;
   h=(h^r->failed[i])*16777619u;h=(h^(unsigned)r->sum[i])*16777619u;
   h=(h^(unsigned)(r->sum[i]>>32))*16777619u;
  }
#define A42_ARGS(k) r->calls[k],r->paused[k],r->failed[k],(unsigned long long)r->sum[k]
#define A42_FMT " %u %u %u %llu"
  G_Printf("[A42] R %u %u %u" A42_FMT A42_FMT A42_FMT A42_FMT A42_FMT A42_FMT A42_FMT "\n",
    j+1,r->first,r->last,A42_ARGS(0),A42_ARGS(1),A42_ARGS(2),A42_ARGS(3),A42_ARGS(4),A42_ARGS(5),A42_ARGS(6));
#undef A42_FMT
#undef A42_ARGS
 }
 G_Printf("[A42] E %llu %llu %u %u %u\n",(unsigned long long)c1fp35.epoch,
    (unsigned long long)c1fp35.hz,a42.n,a42.bad,h);
 memset(&a42,0,sizeof(a42));
}
#endif
