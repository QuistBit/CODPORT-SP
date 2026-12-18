/* Private main observer. Store the GAME elapsed value already read by C1FP35_End. */
#include <stdio.h>
enum {A76_CAP=8192};
static struct {unsigned data[A76_CAP][2],n,bad;} a76;
static void A76Put(int tick,uint64_t elapsed){
 unsigned i=a76.n;
 if(i>=A76_CAP||tick<0||elapsed>0xffffffffu){a76.bad=1;return;}
 a76.data[i][0]=(unsigned)tick;
 a76.data[i][1]=(unsigned)elapsed;
 a76.n=i+1;
}
static void A76Flush(void){
 unsigned i,j,h=2166136261u;
 if(!a76.n&&!a76.bad)return;
 for(i=0;i<a76.n;i+=24){
  unsigned count=a76.n-i<24?a76.n-i:24;
  char b[448];size_t pos=0;
  for(j=0;j<count*2;j++){
   unsigned x=a76.data[i+j/2][j%2];
   int k=snprintf(b+pos,sizeof(b)-pos," %x",x);
   if(k<=0||(size_t)k>=sizeof(b)-pos){a76.bad=1;break;}
   pos+=(size_t)k;h=(h^x)*16777619u;
  }
  if(j==count*2)G_Printf("[A76] R %u%s\n",i+1,b);
 }
 G_Printf("[A76] E %llu %llu %u %u %u\n",(unsigned long long)c1fp35.epoch,
  (unsigned long long)c1fp35.hz,a76.n,a76.bad,h);
 memset(&a76,0,sizeof(a76));
}
