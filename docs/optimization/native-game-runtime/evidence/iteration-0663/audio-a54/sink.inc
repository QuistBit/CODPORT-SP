/* Per-map GAME-only storage. Record in entry order, close in LIFO order. */
enum {A54_CAP=16384,A54_WIDTH=9};
static struct {unsigned row[A54_CAP][A54_WIDTH],n,depth,bad;} a54;

unsigned A54Begin(unsigned kind,int fn,uint64_t serial,unsigned line,uint64_t *start){
 A52Ledger *s=&A52Data;
 unsigned *v;
 if(!s->open)return 0;
 if(!s->profile||!s->profile->clock||s->depth!=a54.depth+1||!serial||fn<0||a54.n>=A54_CAP){
  a54.bad|=1;return 0;
 }
 v=a54.row[a54.n++];v[0]=s->n+1;v[1]=++a54.depth;v[2]=kind;v[3]=(unsigned)fn;
 v[4]=(unsigned)serial;v[5]=(unsigned)(serial>>32);v[6]=line;
 *start=s->profile->clock();
 return a54.n;
}
void A54End(unsigned id,const uint64_t *start,int ok){
 A52Ledger *s=&A52Data;
 unsigned *v;uint64_t end;
 if(!id)return;
 if(!s->profile||!s->profile->clock){a54.bad|=2;return;}
 end=s->profile->clock();
 if(!*start||end<*start||end-*start>UINT32_MAX||!s->open||id>a54.n||!a54.depth){
  a54.bad|=4;return;
 }
 v=a54.row[id-1];
 if(v[0]!=s->n+1||v[1]!=a54.depth||v[1]!=s->depth||v[8]){a54.bad|=8;return;}
 v[7]=(unsigned)(end-*start);v[8]=ok?1:2;--a54.depth;
}
static void A54Flush(void){
 unsigned i,j,h=2166136261u;
 if(A52Data.profile||A52Data.open||A52Data.depth||a54.depth){a54.bad|=16;return;}
 if(!a43.n&&!a54.n&&!a54.bad)return;
 for(i=0;i<a54.n;i+=6){
  char b[512];size_t n=0;
  unsigned count=a54.n-i<6?a54.n-i:6;
  for(j=0;j<count*A54_WIDTH;j++){
   unsigned x=a54.row[i+j/A54_WIDTH][j%A54_WIDTH];
   int k=snprintf(b+n,sizeof(b)-n," %x",x);
   if(k<=0||(size_t)k>=sizeof(b)-n){a54.bad|=32;break;}
   h=(h^x)*16777619u;n+=(size_t)k;
  }
  if(j==count*A54_WIDTH)G_Printf("[A54] R %u%s\n",i+1,b);
 }
 G_Printf("[A54] E %llu %llu %u %u %u %u\n",(unsigned long long)c1fp35.epoch,
  (unsigned long long)c1fp35.hz,A52Data.n,a54.n,a54.bad,h);
 memset(&a54,0,sizeof(a54));
}
