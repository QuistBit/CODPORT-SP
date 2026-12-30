/* Actual production Session and GSC runtimes, with controlled provider owners. */
#include "gsc_session.c"
#define main unused_namespace_probe
#include "gsc_declaration_namespace_test.c"
#undef main

enum {
    LIVE, EMPTY, STALE, FOREIGN, OMITTED, OWNER_MUTATED, NAME_MUTATED,
    REFUSED, WRITE, SCALAR_DYNAMIC, SESSION_RETIRED, MISSING_PROVIDER,
    TARGET_VALIDATOR_MUTATED, MAP_LEASE_CHANGED, SCALAR_ITEM, CASE_COUNT
};
static const GscEntityRef target={1,0,9};
static GscEntityRef targetCurrent;
static int scenario, composition, targetChecks, refReads, scalarReads, scalarWrites;

static int ReferenceValidate(void *user,const GscEntityRef *ref) {
    if(validate(user,ref))return 1;
    if(!ref || ref->slot!=target.slot)return 0;
    ++targetChecks;
    if(scenario==TARGET_VALIDATOR_MUTATED){
        ++((GscEntityRef *)ref)->generation;
        return 1;
    }
    return session_actor_ref_same(ref,&targetCurrent);
}
static int ReferenceLookup(void *user,const char *name,const char *key,
    GscEntityRef *ref,int *found,char *error,size_t cap) {
    if(!strcmp(name,"missile")&&!strcmp(key,"targetname")){
        *ref=targetCurrent;
        *found=1;
        return 1;
    }
    return lookup(user,name,key,ref,found,error,cap);
}
static int ReferenceClassify(void *user,const GscEntityRef *ref,
    const char *name,char *error,size_t cap) {
    (void)user;(void)error;(void)cap;
    if(!strcmp(name,"grenade"))return GSC_ENTITY_FIELD_REFERENCE;
    if(!strcmp(name,"customscalar"))return validate(user,ref)?GSC_ENTITY_FIELD_VALUE:-1;
    return GSC_ENTITY_FIELD_DYNAMIC;
}
static int ScalarRead(void *user,const GscEntityRef *ref,const char *name,
    GscStringCastValue *out,char *error,size_t cap) {
    (void)error;(void)cap;
    check(validate(user,ref) &&
          (!strcmp(name,"customscalar") || !strcmp(name,"count")),"scalar field");
    ++scalarReads;
    memset(out,0,sizeof(*out));
    out->type=5;out->integer=3;
    return 1;
}
static int ScalarWrite(void *user,const GscEntityRef *ref,const char *name,
    const GscStringCastValue *value,char *error,size_t cap) {
    (void)error;(void)cap;
    check(validate(user,ref) && !strcmp(name,"customscalar") && value->type==5 &&
          value->integer==3,"ordinary scalar write with exact typed value");
    ++scalarWrites;
    return 1;
}
static int ItemClassify(void *user,const GscEntityRef *ref,const char *name,char *error,size_t cap) {
    (void)error;(void)cap;
    return validate(user,ref)&&!strcmp(name,"count") ? GSC_ENTITY_FIELD_VALUE : -1;
}
static int ReferenceRead(void *user,const GscEntityRef *ref,const char *name,
    GscEntityRef *out,char *error,size_t cap) {
    Trial *trial=user;
    (void)error;(void)cap;
    check(validate(user,ref)&&!strcmp(name,"grenade"),"exact Actor field input");
    ++refReads;
    if(scenario==OMITTED)return 1;
    if(scenario==REFUSED)return 0;
    if(scenario==EMPTY)memset(out,0,sizeof(*out));else *out=target;
    if(scenario==FOREIGN)++out->epoch;
    if(scenario==OWNER_MUTATED)++((GscEntityRef *)ref)->generation;
    if(scenario==NAME_MUTATED)((char *)name)[7]='x';
    if(scenario==SESSION_RETIRED)trial->session->abort_requested=1;
    if(scenario==MAP_LEASE_CHANGED){
        if(composition==1)++trial->session->root_map.receipt;
        else if(composition==2)trial->session->animation_namespace_map.receipt=0;
        else ++trial->session->view.logical_ms;
    }
    return 1;
}

static void SelectProductionFieldCallbacks(GscSession *s) {
#include "select_actor_fields.inc"
    check(gsc_runtime_select_entity_fields(s->runtime,&fields),"VM adopted selected field family");
}

static void RunCase(int stack,int mode,int test) {
    GscEntityFieldHost actor={0}, item={0};
    Trial trial;
    GscSession *s;
    const char *body="main(){e=getent(\"probe\",\"targetname\"); g=e.grenade;"
                     "report(isdefined(g)); report(g==getent(\"missile\",\"targetname\"));}";
    int ok,expected=test==LIVE||test==EMPTY||test==SCALAR_DYNAMIC||test==SCALAR_ITEM;

    init(&trial,"field reference",stack?"stack":"control","field");
    s=trial.session;
    composition=mode;scenario=test;
    targetChecks=refReads=scalarReads=scalarWrites=0;
    targetCurrent=target;
    if(test==STALE)++targetCurrent.generation;
    if(test==EMPTY)body="main(){e=getent(\"probe\",\"targetname\"); report(isdefined(e.grenade));}";
    if(!expected)body="main(){e=getent(\"probe\",\"targetname\"); report(isdefined(e.grenade));}";
    if(test==WRITE)body="main(){e=getent(\"probe\",\"targetname\"); e.grenade=3; report(7);}";
    if(test==SCALAR_DYNAMIC)body="main(){e=getent(\"probe\",\"targetname\"); e.customscalar=3;"
                               "e.customdynamic=3; report(e.customscalar); report(e.customdynamic);}";
    if(test==SCALAR_ITEM)body="main(){e=getent(\"probe\",\"targetname\"); report(e.count);}";
    source(&trial,body);
    check(execution(&trial),"public runtime execution profile");
    if(mode==2)check(select_new(&trial,&trial.input,trial.error,sizeof(trial.error)),
                     "real declaration namespace selection");
    check(prepare(&trial,stack),"public program and runtime preparation, no controlled Actor state yet");

    /* Establish the controlled empty game side only after compilation. The
     * selected field and lease callbacks are production bodies. */
    actor.user=&trial;actor.classify=ReferenceClassify;actor.read=ScalarRead;actor.write=ScalarWrite;
    if(test!=MISSING_PROVIDER)actor.read_reference=ReferenceRead;
    s->actor_bootstrap_enabled=1;s->actor_bootstrap.fields=actor;
    s->actor_bootstrap.map_certificate=trial.input.map_certificate;
    if(mode){
        item.user=&trial;item.classify=ItemClassify;item.read=ScalarRead;item.write=ScalarWrite;
        s->grenade_item_fields=item;
    }
    if(mode==1){
        s->composed_map_items_enabled=s->grenade_items_enabled=1;
        s->map_actor_program_enabled=s->actor_program_enabled=s->root_map_enabled=1;
        s->root_map=trial.input.map_certificate;
    }else if(mode==2)s->declaration_items_enabled=1;
    SelectProductionFieldCallbacks(s);

    trial.phase=3;
    s->busy=1;s->view.state=GSC_SESSION_RUNNING;
    ok=gsc_start(s->runtime);
    s->busy=0;
    if(gsc_runtime_error(s->runtime)[0])
        snprintf(trial.error,sizeof(trial.error),"%s",gsc_runtime_error(s->runtime));
    check(ok==expected,"script completion/refusal");
    check(trial.outputs==(expected?(test==EMPTY||test==SCALAR_ITEM?1:2):0),"publication count");
    if(test==LIVE)check(trial.values[0]==0x3f800000&&trial.values[1]==0x3f800000,
                        "defined VM entity equals separately looked up live slot zero");
    if(test==EMPTY)check(trial.values[0]==0&&!targetChecks,"undefined without target validation");
    if(test==SCALAR_DYNAMIC)check(trial.values[0]==0x40400000&&trial.values[1]==0x40400000&&
                                 scalarReads==1&&scalarWrites==1&&!refReads&&!targetChecks,
                                 "scalar and dynamic operations use existing lanes");
    if(test==SCALAR_ITEM)check(trial.values[0]==0x40400000&&scalarReads==1&&!refReads&&!targetChecks,
                              "selected map item count keeps scalar lane");
    if(!expected)check(!scalarReads&&!scalarWrites,"no native reference shadows scalar state");
    if(test==WRITE||test==MISSING_PROVIDER)check(!refReads,"refusal before any reference read");
    if(test==STALE||test==TARGET_VALIDATOR_MUTATED||test==LIVE)check(targetChecks>0,"exact target validator called");
    if(test==FOREIGN||test==OMITTED||test==OWNER_MUTATED||test==NAME_MUTATED||
       test==REFUSED||test==SESSION_RETIRED||test==MAP_LEASE_CHANGED)
        check(!targetChecks,"refused before target validation");
    printf("REF_CASE backend=%d composition=%d case=%d outputs=%d\n",stack,mode,test,trial.outputs);
    s->actor_bootstrap_enabled=0;
    s->composed_map_items_enabled=s->grenade_items_enabled=s->map_actor_program_enabled=0;
    s->actor_program_enabled=s->root_map_enabled=s->declaration_items_enabled=0;
    s->abort_requested=0;
    check(gsc_session_destroy(s,trial.error,sizeof(trial.error)),"destroy controlled Session");
    active=NULL;
}

int main(void) {
    int stack,mode,test,count=0;
    for(stack=0;stack<2;++stack)
        for(mode=0;mode<3;++mode)
            for(test=0;test<CASE_COUNT;++test){
                if(!mode&&test==SCALAR_ITEM)continue;
                RunCase(stack,mode,test);++count;
            }
    printf("PASS VM and Session reference cases=%d\n",count);
    return 0;
}
