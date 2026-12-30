/* A40 opt-in only. One ledger per producer, same GAME thread. */
static struct {unsigned begun,done,rows,hash,bad;} a40;
static void A40Row(unsigned stage,int first,int last,unsigned calls,uint64_t sum){
 unsigned h=a40.hash;
 if(!++a40.rows)a40.bad=1;
 h=(h^stage)*16777619u;
 h=(h^(unsigned)first)*16777619u;
 h=(h^(unsigned)last)*16777619u;
 h=(h^calls)*16777619u;
 h=(h^(unsigned)sum)*16777619u;
 a40.hash=(h^(unsigned)(sum>>32))*16777619u;
}
static void A40Receipt(unsigned lane,uint64_t epoch,unsigned before){
 if(a40.begun||a40.bad||a40.rows)
  G_Printf("[A40] E %u %llu %u %u %u %u %u %u\n",lane,(unsigned long long)epoch,
    before,a40.rows,a40.begun,a40.done,a40.bad,a40.hash);
 memset(&a40,0,sizeof(a40));
}
