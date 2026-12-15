static GscSession*watched;
static int installCalls;
void LifeStart(int);
void LifeBound(int);
void LifeCheck(GscSession*,GscActorLeafSelection);
int LifeInstalling(GscSession*);
void LifeLive(GscSession*,uint64_t);
void LifeEmpty(GscSession*,int);
void LifeRetired(void);
static int watch_now(void){
    if(watched&&LifeInstalling(watched)){installCalls++;if(fault==5)return 0;}
    return 1;
}
static int has(GscActorLeafSelection value,unsigned n){
    return !!(value.leaves[(n-1)>>5]&(UINT32_C(1)<<((n-1)&31)));
}
static void life_source(GscAnimationCatalog*catalog){
    GscAnimationCatalogEntry missing0,missing1,node,parent,child;
    CHECK(gsc_animation_catalog_entry(catalog,47,&missing0)&&gsc_animation_catalog_entry(catalog,48,&missing1));
    CHECK(gsc_animation_catalog_entry(catalog,272,&node)&&gsc_animation_catalog_entry(catalog,group-1,&parent));
    CHECK(gsc_animation_catalog_entry(catalog,desc[0]-1,&child)&&parent.flags&GSC_ANIMATION_NODE_COMPLETE);
    snprintf(ai,sizeof(ai),"#using_animtree(\"generic_human\");\nmain(){level.a=self;} precache(){} spawner(){}");
    snprintf(initScript,sizeof(initScript),"#using_animtree(\"generic_human\");\nmain(){}");
    const char*first=fault==1?parent.name:fault==2?child.name:fault==3?"root":
        fault==8?missing0.name:fault==9?missing1.name:node.name;
    snprintf(source,sizeof(source),"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}main(){a=%%%s;a=%%%s;\n/# a=%%%s; #/\nlevel.end=1;wait 0.05;}",first,first,fault==8?missing1.name:missing0.name);
}
static void validate_mask(GscActorLeafSelection m){
    unsigned expected=fault==1?15:fault==3?0:1;
    CHECK(m.count==expected&&m.nodes&&m.source&&m.program&&m.definition&&m.declared==2077);
    for(unsigned n=1;n<=4096;n++){
        int included=fault==2?n==desc[0]:fault==3?0:fault==8?n==48:fault==9?n==49:n==273;
        if(fault==1){included=0;for(unsigned i=0;i<15;i++)if(n==desc[i])included=1;}
        CHECK(has(m,n)==included);
    }
}
