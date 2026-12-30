/* One pair per VM UPDATE_PRONE. No changes to A27/A29 records. */
enum {A34_WORDS=70,A34_CAP=256};
static struct {
 unsigned rows[A34_CAP][A34_WORDS],n,bad,open,which;
} a34;
void A34VM(unsigned tag,unsigned other,const void*bits){
 unsigned i,*q;
 if(!tag)return;
 if(tag!=a29.open||tag>a29.n||a34.open||a34.n>A34_CAP-2){a34.bad=1;return;}
 q=a29.rows[tag-1].x;if(q[5]!=9){a34.bad=1;return;}
 a34.open=a34.n+1;
 for(i=0;i<2;i++){
  unsigned*x=a34.rows[a34.n++];
  x[0]=tag;x[1]=i;x[2]=i?other:q[6];memcpy(x+3,q+1,16);memcpy(x+66,bits,12);
 }
}
static void A34Phase(unsigned target,unsigned route,unsigned force){
 unsigned*x;
 if(!a34.which)return;
 x=a34.rows[a34.which-1];
 if(x[2]!=target||x[12]++){a34.bad=1;return;}
 x[13]=route;x[14]=force;
}
static void A34Close(unsigned*q){
 unsigned i;
 if(q[5]!=9)return;
 if(!a34.open||a34.which||!q[25]){a34.bad=1;return;}
 for(i=0;i<2;i++){
  unsigned*x=a34.rows[a34.open-1+i];
  if(x[0]!=a29.open||memcmp(x+3,q+1,16))a34.bad=1;
  x[7]=q[23];x[8]=q[26];x[9]=q[27];
 }
 a34.open=0;
}
static void A34Flush(void){
 unsigned i,j,h=2166136261u;char b[672];
 if(!a27.epoch)return;
 if(a34.open||a34.which)a34.bad=1;
 G_Printf("[A34] B %u %u\n",(unsigned)(a27.epoch>>32),(unsigned)a27.epoch);
 for(i=0;i<a34.n;i++){
  int n=0;b[0]=0;
  for(j=0;j<A34_WORDS;j++){
   unsigned x=a34.rows[i][j];
   int k=snprintf(b+n,sizeof(b)-n," %x",x);
   if(k<=0||(size_t)k>=sizeof(b)-n){a34.bad=1;break;}
   n+=k;h=(h^x)*16777619u;
  }
  G_Printf("[A34] R %u%s\n",i+1,b);
 }
 G_Printf("[A34] E %u %u %u\n",a34.n,a34.bad,h);
 memset(&a34,0,sizeof(a34));
}
