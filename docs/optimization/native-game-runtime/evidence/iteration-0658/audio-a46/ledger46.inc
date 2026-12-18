/* Single GAME thread. Only transaction boundaries can nest. */
enum {A46_GROUPS=5*8*2,A46_METRICS=11,A46_DEPTH=8};
typedef struct {uint64_t x[A46_METRICS];unsigned key;} A46Scope;
static struct {
 uint64_t epoch,started,closed,inner;
 unsigned bad,depth,gen[8],order;
 A46Scope stack[A46_DEPTH],row[A46_GROUPS];
} a46;

static void A46Mix(unsigned x){a46.order=(a46.order^x)*16777619u;}
static void A46Arg(const float *f){unsigned x;memcpy(&x,f,4);A46Mix(x);}
static void A46Begin(uint64_t epoch){
 unsigned stale=a46.epoch!=0||a46.bad||a46.depth;
 memset(&a46,0,sizeof(a46));a46.epoch=epoch;a46.bad=stale;a46.order=2166136261u;
}
static void A46Open(unsigned lane,unsigned slot,unsigned gen){
 int s=A27Slot(slot);
 A46Scope*r;
 A46Mix(lane);A46Mix(slot);A46Mix(gen);
 if(++a46.started==0||!a46.epoch)a46.bad=1;
 if(++a46.depth>A46_DEPTH){a46.bad=1;return;}
 if(s<0)s=7;
 else{
  if(!gen||(a46.gen[s]&&a46.gen[s]!=gen))a46.bad=1;
  a46.gen[s]=gen;
 }
 r=a46.stack+a46.depth-1;
 memset(r,0,sizeof(*r));r->key=2*(lane*8+s);r->x[0]=1;
}
static A46Scope*A46Inner(unsigned count,unsigned target,const float*w,const float*t,const float*rate){
 A46Scope*r;
 A46Mix(count);A46Mix(target);A46Arg(w);A46Arg(t);A46Arg(rate);
 if(++a46.inner==0||count!=2078)a46.bad=1;
 if(!a46.depth||a46.depth>A46_DEPTH){a46.bad=1;return &a46.stack[0];}
 r=a46.stack+a46.depth-1;
 if(++r->x[1]>3)a46.bad=1;
 return r;
}
static int A46Close(int result){
 unsigned j;A46Scope*r,*dst;
 if(!a46.depth){a46.bad=1;return result;}
 A46Mix((unsigned)result);
 if(++a46.closed==0)a46.bad=1;
 if(a46.depth-- > A46_DEPTH)return result;
 r=a46.stack+a46.depth;
 if(r->key>=A46_GROUPS){a46.bad=1;return result;}
 if(r->key>=48){if(r->x[1])a46.bad=1;}
 else if(result&&(r->x[1]!=3||r->x[7]!=3))a46.bad=1;
 if(r->x[1]<r->x[7]||r->x[1]-r->x[7]>1)a46.bad=1;
 if(!r->x[1])r->x[9]=1;
 if(r->x[7]==3)r->x[10]=1;
 dst=a46.row+r->key+(result!=0);
 for(j=0;j<A46_METRICS;j++)if((dst->x[j]+=r->x[j])<r->x[j])a46.bad=1;
 return result;
}
#define A46_CALL(l,s,g,expr) (A46Open((l),(s),(g)),A46Close((expr)))
static unsigned A46Hash(unsigned h,uint64_t v){
 h=(h^(unsigned)v)*16777619u;
 return (h^(unsigned)(v>>32))*16777619u;
}
static void A46Flush(void){
 unsigned i,j,n=0,h=2166136261u;
 char line[272];
 if(!a46.epoch)return;
 h=A46Hash(A46Hash(h,a46.epoch),A46_VARIANT);
 G_Printf("[A46] B %u %u %u\n",(unsigned)(a46.epoch>>32),(unsigned)a46.epoch,A46_VARIANT);
 for(i=0;i<A46_GROUPS;i++){
  A46Scope*r=a46.row+i;
  unsigned gen=a46.gen[(i/2)%8];
  int used=0;
  if(!r->x[0])continue;
  h=A46Hash(A46Hash(h,i),gen);
  for(j=0;j<A46_METRICS;j++){
   int k=snprintf(line+used,sizeof(line)-used," %llu",(unsigned long long)r->x[j]);
   if(k<=0||(size_t)k>=sizeof(line)-used){a46.bad=1;break;}
   used+=k;h=A46Hash(h,r->x[j]);
  }
  if(j==A46_METRICS){G_Printf("[A46] R %u %u%s\n",i,gen,line);n++;}
 }
 h=A46Hash(h,a46.order);
 G_Printf("[A46] E %u %u %u %llu %llu %llu %u %u\n",n,a46.bad,a46.depth,
  (unsigned long long)a46.started,(unsigned long long)a46.closed,(unsigned long long)a46.inner,a46.order,h);
 memset(&a46,0,sizeof(a46));
}
