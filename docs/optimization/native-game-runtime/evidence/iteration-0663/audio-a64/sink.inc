A64Ledger A64Data;
static void A64Flush(void){
 unsigned i,j,h=2166136261u;
 if(!a43.n&&!A64Data.n&&!A64Data.bad)return;
 if(A64Data.open||A52Data.open||A52Data.profile||A52Data.depth)A64Data.bad=1;
 for(i=0;i<A64Data.n;i+=3){
  char b[512];size_t pos=0;
  unsigned count=A64Data.n-i<3?A64Data.n-i:3;
  for(j=0;j<count*18;j++){
   unsigned x=A64Data.row[i+j/18][j%18];
   int n=snprintf(b+pos,sizeof(b)-pos," %x",x);
   if(n<=0||(size_t)n>=sizeof(b)-pos){A64Data.bad=1;break;}
   h=(h^x)*16777619u;pos+=(size_t)n;
  }
  if(j==count*18)G_Printf("[A64] R %u%s\n",i+1,b);
 }
 G_Printf("[A64] E %llu %llu %u %u %u %u\n",(unsigned long long)c1fp35.epoch,
  (unsigned long long)c1fp35.hz,A52Data.n,A64Data.n,A64Data.bad,h);
 memset(&A64Data,0,sizeof(A64Data));
}
