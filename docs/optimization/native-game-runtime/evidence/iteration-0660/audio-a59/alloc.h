/* This include is confined to the actual SetWeight header. */
#if !defined(C1AAW14_PRIVATE_TREE) || C1AAW14_PRIVATE_TREE != 1
#error unexpected GAME branch
#endif
static int fail59,alloc59,release59,copies59;
static size_t bytes59;
static void *live59;
static void *Allocate59(size_t bytes){
 CHECK(!live59&&bytes==C1GA_COUNT*sizeof(c1atl14Node_t));
 if(++alloc59==fail59)return NULL;
 live59=malloc(bytes);CHECK(live59);return live59;
}
static void Release59(void *p){
 CHECK(p&&p==live59);++release59;live59=NULL;free(p);
}
static void *Copy59(void *d,const void*s,size_t n){
 CHECK(live59&&n==sizeof(c1atl14Node_t));
 CHECK((copies59%2==0?d==live59:s==live59));
 ++copies59;bytes59+=n;return memcpy(d,s,n);
}
#define malloc Allocate59
#define free Release59
#define memcpy Copy59
