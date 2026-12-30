A52Ledger A52Data;
static int A52Bind(GscR237Profile53 *p,int now,uint64_t gen){
 A52Ledger *s=&A52Data;
 unsigned *x=A43Find(now,gen);
 if(s->profile||s->open||s->depth||!x||!a43.early){s->bad|=1;return 0;}
 s->index=a43.n;s->phase=x[11]+1;s->ordinal=x[18];s->profile=p;
 return 1;
}
static void A52Unbind(const GscR237Profile53 *p,int ok){
 A52Ledger *s=&A52Data;
 if(s->profile!=p||s->depth||s->open||!ok||p->clock_failures)s->bad|=2;
 s->profile=NULL;
}
static void A52Flush(void){
 A52Ledger *s=&A52Data;
 unsigned i,j,h=2166136261u;
 if(s->profile||s->depth||s->open){s->bad|=4;return;}
 if(!a43.n&&!s->n&&!s->bad)return;
 for(i=0;i<s->n;i+=4){
  char b[512];size_t n=0;
  unsigned count=s->n-i<4?s->n-i:4;
  for(j=0;j<count*A52WIDTH;j++){
   unsigned x=s->rows[i+j/A52WIDTH][j%A52WIDTH];
   int k=snprintf(b+n,sizeof(b)-n," %x",x);
   if(k<=0||(size_t)k>=sizeof(b)-n){s->bad|=8;break;}
   h=(h^x)*16777619u;n+=(size_t)k;
  }
  if(j==count*A52WIDTH)G_Printf("[A52] R %u%s\n",i+1,b);
 }
 G_Printf("[A52] E %llu %llu %u %u %u %u\n",(unsigned long long)c1fp35.epoch,
  (unsigned long long)c1fp35.hz,a43.n,s->n,s->bad,h);
 memset(s,0,sizeof(*s));
}
