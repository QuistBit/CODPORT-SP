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
#include "pair.inc"
static void script_text(char*out,size_t bytes,int k,const char*clip){
    PairSample control=sample(k);
    const char*stmt=k==244?"n=getnode(\"alpha\",\"targetname\");p SetFriendlyChain(n);":
        k==248?"p isSuppressed();":k==266?"p SetFriendlyChain(979);":
        k==267?"p SetFriendlyChain(getnode(\"alpha\",\"targetname\"));":"";
    snprintf(out,bytes,"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}"
      "main(){x=%%%s;p=getent(\"player\",\"targetname\");a=level.a;%s"
      "s=a isSuppressed(7);if(s!=%d)p isSuppressed();"
      "c=a cantAttackFromCover();if(c!=0)p isSuppressed();"
      "n=a canAttackEnemyNode();if(n!=%d)p isSuppressed();level.done=1;wait 0.05;}",
      clip,stmt,control.values[3],control.values[1]);
}
