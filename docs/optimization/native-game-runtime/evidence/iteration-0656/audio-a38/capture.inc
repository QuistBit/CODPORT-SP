/* Observed v29 projections only. Keep the 190 words private to this module. */
enum {A38_CAP=1024,A38_WORDS=197};
typedef struct {unsigned x[A38_WORDS];} A38Row;
static struct {unsigned n,bad,hash[2048];A38Row rows[A38_CAP];} a38;
static void A38Visit(const unsigned*x,const unsigned*w){
 unsigned i,h=A28Mix(A28Mix(x[0],x[1]),x[2])&2047u;
 for(i=0;i<2048;i++,h=(h+1)&2047u){
  unsigned *p;
  if(!a38.hash[h]){
   if(a38.n>=A38_CAP){a38.bad=1;return;}
   p=a38.rows[a38.n++].x;a38.hash[h]=a38.n;
   memcpy(p,x,6*sizeof(unsigned));p[6]=1;
   memcpy(p+7,w,190*sizeof(unsigned));return;
  }
  p=a38.rows[a38.hash[h]-1].x;
  if(p[0]!=x[0]||p[1]!=x[1]||p[2]!=x[2])continue;
  if(memcmp(p+3,x+3,3*sizeof(unsigned))||memcmp(p+7,w,190*sizeof(unsigned))||p[6]==~0u)a38.bad=1;
  else p[6]++;
  return;
 }
 a38.bad=1;
}
static void A38Flush(void){
 unsigned i,j,part,h=2166136261u;char b[512];
 A28PRINT("[A38" A28SIDE "] B %u %u\n",a28.hi,a28.lo);
 for(i=0;i<a38.n;i++){
  const unsigned*p=a38.rows[i].x;
  for(j=0;j<A38_WORDS;j++)h=A28Mix(h,p[j]);
  for(part=0;part<4;part++){
   int n=0;b[0]=0;
   for(j=0;j<7+(part==3?46u:48u);j++){
    unsigned word=p[j<7?j:48*part+j];
    int k=snprintf(b+n,sizeof(b)-n," %x",word);
    if(k<=0||(size_t)k>=sizeof(b)-n){a38.bad=1;break;}
    n+=k;
   }
   A28PRINT("[A38" A28SIDE "] R %u %u%s\n",i+1,part,b);
  }
 }
 A28PRINT("[A38" A28SIDE "] E %u %u %u %u %u\n",a28.hi,a28.lo,a38.n,a38.bad,h);
 memset(&a38,0,sizeof(a38));
}
