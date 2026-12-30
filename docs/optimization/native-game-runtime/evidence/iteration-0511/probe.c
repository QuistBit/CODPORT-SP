#include "entity.inc"
#include "pair.inc"
extern int mode;
void open_world(void);
static cod1ActorLease_t player,actor;
static GscEntityRef slot,spawned[36];
static cod1ActorRecord_t*a;
static const Sample*item;
static cwDef_t resource;
static int pick,itemNumber,creates,links,frees,models,reads,draws,operations,foreign,reused;
int sample_named(const char*k){return !strcmp(item->name,k);}
static int external(void*u){return u==&foreign;}
int current_player(GscEntityRef*out){
    if(!G_Cod1PlayerSentientCurrent(&player.entity,player.serial))return 0;
    *out=player.entity;return 1;
}
static void compare_rows(void){
    static const struct {float speed;unsigned out[3];} rows[]={
#include "cases.inc"
    };
    float own[3]={4,6,8},point[3]={25.25f,-8.5f,26};
    c1dtPlan plan;
    for(int i=0;i<sizeof(rows)/sizeof(rows[0]);i++){
        assert(C1DT_Plan(own,0,72,point,rows[i].speed,17050,&plan));
        assert(plan.time==17050&&!memcmp(plan.velocity,rows[i].out,12));
    }
    printf("plans %u\n",(unsigned)(sizeof(rows)/sizeof(rows[0])));
}
void begin_test(void){
    compare_rows();
    open_world();setup();level.gentities=g_entities;level.num_entities=205;
    G_InitGentity(g_entities+144);G_InitGentity(g_entities+144);G_InitGentity(g_entities+144);
    assert(G_Cod1EntityCapture(g_entities+144,&slot));
    assert(slot.slot==144&&slot.generation==3&&slot.epoch==77);
    for(int i=1;i<bg_numItems&&!pick;i++){
        int id=bg_itemlist[i].giTag,found=0;
        if(bg_itemlist[i].giType!=IT_WEAPON||id<1||id>=WP_NUM_WEAPONS)continue;
        for(int j=1;j<bg_numItems;j++)found+=bg_itemlist[j].giType==IT_WEAPON&&bg_itemlist[j].giTag==id;
        if(found==1){pick=id;itemNumber=i;}
    }
    assert(pick&&itemNumber);
}
static void acquire(void){
    assert(G_Cod1ActorReserve(&slot,&actor,NULL,0));
    a=cod1Actors+actor.actorIndex;
    assert(G_Cod1ActorInitializeLocalDefaults(&actor,NULL,0));
    assert(G_Cod1ActorInitializeNativeData(&actor,0,0,NULL,0));
}
static void replace_actor(void){
    uint64_t old=actor.serial;
    ActorRetireEntity(&slot);assert(!ActorLeaseValid(&actor));
    acquire();assert(old!=actor.serial);reused++;
}
void bind_owner(void){
    gentity_t*e=g_entities+144;
    item=sample+mode;resource.hash=707;
    level.previousTime=17000;level.time=17050;level.framenum=42;
    creates=links=frees=models=reads=draws=operations=foreign=reused=0;
    memset(spawned,0,sizeof(spawned));
    player=connect_player(0);ClientBegin(0);
    assert(G_Cod1CompletedLocalPlayer()==g_entities);
    e->r.currentOrigin[0]=4;e->r.currentOrigin[1]=6;e->r.currentOrigin[2]=8;
    e->r.mins[2]=0;e->r.maxs[2]=72;
    acquire();assert(LiveItemMap()&&!cod1Drops.key);
    if(sample_named("foreign")){
        assert(G_Cod1DroppedItemsSelect(999,external,&foreign));foreign=1;
    }
    if(sample_named("reuse"))replace_actor();
    if(sample_named("incomplete-queue")){
        gentity_t*o=g_entities+146;G_InitGentity(o);
        o->s.eType=ET_ITEM;o->item=bg_itemlist+itemNumber;o->flags=FL_DROPPED_ITEM;
    }
    if(sample_named("unready"))a->modelBusy=1;
}
static int test_registry(cod1AmmoRegistryReceipt_t*r){
    r->weaponCount=1;return 1;
}
static int test_current(const cod1AmmoRegistryReceipt_t*r){return r->weaponCount==1;}
static int test_registration(const cod1AmmoRegistryReceipt_t*registry,int limit,
    cod1WeaponRegistrationReceipt_t*t,char*e,size_t cap,int(*check)(void*),void*u){
    cod1WeaponRegistrationRow_t*r=t->rows;
    assert(check(u)&&limit==1&&registry->weaponCount==1);reads++;
    if(sample_named("registration"))return 0;
    t->count=1;r->cwIndex=0;r->itemIndex=itemNumber;r->capIndex=1;
    r->descriptor.model_present[0]=1;
    strcpy(r->descriptor.models[0],"xmodel/probe");
    strcpy(r->descriptor.classname,"probe_item");
    strcpy(r->models[0].resource.name,"xmodel/probe");r->models[0].configstringSlot=6;
    return check(u);
}
static int test_find(const char*key){
    operations++;
    return Q_stricmp(key,"sample")?-1:0;
}
static const cwDef_t*test_get(int n){return n==0?&resource:NULL;}
static int test_number(const cwDef_t*d,const char*field){
    assert(d==&resource);
    if(!strcmp(field,"clipSize"))return 10;
    if(!strcmp(field,"maxAmmo"))return 60;
    if(!strcmp(field,"dropAmmoMin")||!strcmp(field,"dropAmmoMax"))return 0;
    abort();
}
static int test_wp(int id){return id==pick?0:-1;}
static int test_family(int n){return n==0?0:-2;}
static int test_draw(void){draws++;return 6711;}
static int test_model(const cod1ModelResourceReference_t*in,cod1ModelResourceReference_t*out){
    models++;
    if(sample_named("model")||(links&&sample_named("model-after-link")))return 0;
    if(sample_named("retired")&&!reused)replace_actor();
    if(sample_named("time"))++level.time;
    if(sample_named("mutate"))((GscEntityRef*)cod1ActorDrop.borrowed)->generation++;
    *out=*in;return 1;
}
static void test_config(int k,char*name,int cap){
    assert(k==CS_MODELS+6&&cap>16);strcpy(name,"xmodel/probe");
}
static void test_link(gentity_t*e){
    assert(e->s.eType==ET_ITEM&&e->item==bg_itemlist+itemNumber&&e->s.pos.trTime==17050);
    assert(e->s.pos.trBase[2]==44&&e->s.pos.trDelta[0]!=0);
    assert(!e->r.linked&&creates==links+1);
    links++;
    e->r.linked=sample_named("link")?qfalse:qtrue;e->r.linkcount++;
}
static gentity_t*test_spawn(void){
    gentity_t*e=g_entities+150+creates;
    assert(creates<36&&!e->inuse);
    G_InitGentity(e);assert(G_Cod1EntityCapture(e,&spawned[creates]));
    ++creates;
    return e;
}
static void test_free(gentity_t*e){
    GscEntityRef ref;
    assert(e->s.number>=150&&e->s.number<186&&G_Cod1EntityCapture(e,&ref));
    assert(G_Cod1EntityFree(&ref)&&G_Cod1BodyBeforeClear(&ref));
    memset(e,0,sizeof(*e));assert(!G_Cod1EntitySameAllocation(&ref));
    frees++;
}
void check_owner(int k){
    int i,queued=0,live=0;
    level.time=17050;
    assert(k==mode&&ActorLeaseValid(&actor)&&!cod1ActorDrop.active&&!cod1DropCall.busy);
    for(i=0;i<32;i++)if(cod1Drops.queue[i].epoch&&G_Cod1EntitySameAllocation(cod1Drops.queue+i))queued++;
    for(i=0;i<creates;i++)if(G_Cod1EntitySameAllocation(spawned+i)){
        c1dfState state;
        assert(G_Cod1DroppedItemRead(spawned+i,&state,NULL,0));
        assert(state.time==17050&&state.origin[0]==4&&state.origin[1]==6&&state.origin[2]==44);
        assert(!state.delta[0]&&!state.delta[1]);
        if(sample_named("twice"))assert(state.delta[2]==(i?47.25f:0.f));
        if(sample_named("upper"))assert(state.delta[2]==-17.f);
        if(sample_named("none-before")||sample_named("empty-hand")||sample_named("reuse"))assert(state.delta[2]==12.f);
        live++;
    }
    printf("observed %d %s %d %d %d %d %d %d %d %d %d %d\n",k,item->name,
           operations,reads,creates,links,models,draws,frees,queued,live,reused);
    assert(live==item->count&&queued==(live>32?32:live));
    if(live)assert(creates==live&&links==live&&draws==3*live);
    if(live==33){
        assert(cod1Drops.queue[0].slot==182);
        assert(g_entities[150].think==test_free&&g_entities[150].nextthink==17051);
    }
    if(foreign)assert(cod1Drops.key==999&&G_Cod1DroppedItemsStop(999));
}
void checked_release(void){
    assert(!cod1Drops.key&&creates==frees);
    for(int i=0;i<creates;i++)assert(!G_Cod1EntitySameAllocation(spawned+i));
}
void retired(void){
    a->modelBusy=0;
    if(sample_named("incomplete-queue"))memset(g_entities+146,0,sizeof(gentity_t));
    ActorRetireEntity(&slot);assert(!ActorLeaseValid(&actor));
    ClientDisconnect(0);
    assert(!active());ActorPoolReset();
}
