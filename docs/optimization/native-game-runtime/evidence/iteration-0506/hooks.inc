int validations,accepted,invokes,injected,mode;
void begin_test(void);
void setup_methods(GscSession*,char*,size_t);
void publish(GscSession *,uint64_t,GscActorCatalogView);
void prepared(GscSession *,uint64_t,GscActorCatalogView);
void complete(int);
void retired(void);
void map_observe(void){}
int invoke(void*u,const GscActorAnimationRequest*q,char*e,size_t c,int(*f)(void*),void*p){abort();}
int validate(void*u,const GscEntityRef*r,uint64_t l,int n,char*e,size_t c,int(*f)(void*),void*p){abort();}
int liveActor(const GscEntityRef*r,uint64_t n){return n==45&&r->slot==144&&r->generation==3&&r->epoch==77;}
static void script_text(char*out,size_t bytes,int k,const char*clip){
    const char*stmt=k==2?"p SetFriendlyChain();":k==3?"p SetFriendlyChain(979);":
      k==0?"p SetFriendlyChain(a);p SetFriendlyChain(a);":
      k==1?"p SetFriendlyChain(a);p SetFriendlyChain(b);":"p SetFriendlyChain(a);";
    snprintf(out,bytes,"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}"
      "main(){x=%%%s;p=getent(\"player\",\"targetname\");"
      "a=getnode(\"alpha\",\"targetname\");b=getnode(\"beta\",\"targetname\");"
      "%slevel.done=1;wait 0.05;}",clip,stmt);
}
