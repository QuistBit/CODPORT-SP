/* Controlled host creation. Session, program, VM and scheduler are real. */
#include "gsc_session.c"
#define CHECK(c) do { if(!(c)) { fprintf(stderr,"session:%d %s %s\n",__LINE__,#c,error); exit(2); } }while(0)
extern int OnPosition(const GscEntityRef *,float);
static const GscEntityRef entity={77,144,3};
static int valid(void *p,const GscEntityRef *q){
    return !memcmp(q,&entity,sizeof(entity));
}
static int lookup(void *p,const char *name,const char *key,GscEntityRef *q,int *found,char *err,size_t cap){
    *found=!strcmp(name,"sample") && !strcmp(key,"targetname");
    if(*found)*q=entity;
    return 1;
}
static int position(void *p,const GscEntityRef *q,const float xyz[3],char *err,size_t cap){
    return valid(p,q) && OnPosition(q,xyz[0]);
}
static int fog(void *p,const GscFogEvent *event){return 0;}
extern void ObserveFence(void);
extern GscActorMethodHost ProbeHost(GscSession *);
static int Map(uint64_t epoch){return epoch==77;}
static int Bootstrap(uint64_t receipt){return receipt==101;}
static int Program(void *p,uint64_t epoch,uint64_t receipt) {
    ObserveFence();
    return epoch==77 && receipt==101;
}
GscSession *StartProbe(int backend,int mode,uint64_t *identity) {
    char error[512]={0};
    GscSession *s=calloc(1,sizeof(*s));
    GscEntityHost entities={NULL,lookup,position,valid};
    GscEntityAccessHost access={0};
    GscEntityControlHost controls={0};
    GscProgram *g=gsc_program_create_with_names();
    char code[768];
    GscActorMethodHost host=ProbeHost(s),forward={s,session_actor_method_invoke};
    GscMapExecutionCertificate map={77,Map};
    const char *begin=mode==3?"t BeginPrediction(); t BeginPrediction();":
                      mode==4?"t EndPrediction();":"t BeginPrediction();";
    const char *end=(mode==1 || mode==2)?"":"t EndPrediction(); t BeginPrediction(); t EndPrediction();";
    snprintf(code,sizeof(code),
        "main(){ t=getent(\"sample\",\"targetname\"); thread first(t); thread second(t); wait 0.2; }"
        "first(t){ wait 0.05; %s t setorigin((1,0,0)); }"
        "second(t){ wait 0.05; t setorigin((2,0,0)); %s }",begin,end);
    CHECK(s && g);
    s->host.enabled=1;
    s->view.state=GSC_SESSION_EMPTY;
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
    /* Controlled certificates, no map loading in this component. */
    s->actor_program_enabled=1;
    s->actor_program.epoch=77;s->actor_program.receipt=101;s->actor_program.current=Program;
    CHECK(gsc_session_select_actor_method(s,&host,&map,error,sizeof(error)));
    CHECK(gsc_program_select_actor_method(g));
    CHECK(gsc_program_select_r237_frame_buckets(g));
    CHECK(gsc_module_compile(g,"frameprobe",code,error,sizeof(error)));
    CHECK(gsc_program_link_with_names(g,"frameprobe",error,sizeof(error)));
    controls.setorigin=position;
    s->program=g;
    s->runtime=gsc_runtime_new_with_names(g,fog,NULL,&entities,&access,&controls,NULL,NULL,NULL,error,sizeof(error));
    CHECK(s->runtime);
    CHECK(gsc_runtime_select_actor_method(s->runtime,&forward));
    CHECK(gsc_runtime_select_r237_frame_buckets(s->runtime));
    if(backend)CHECK(gsc_runtime_select_stack_vm(s->runtime,error,sizeof(error)));
    s->view.session_id=29;
    s->view.state=GSC_SESSION_PREPARED;
    *identity=gsc_runtime_instance_identity(s->runtime);
    CHECK(*identity && gsc_session_start(s,29,17000,error,sizeof(error)));
    /* The map prelude and construction are not in the test. */
    s->actor_bootstrap_enabled=1;
    s->actor_bootstrap.map_certificate=(GscMapExecutionCertificate){101,Bootstrap};
    return s;
}
void StopProbe(GscSession *s){
    if(s->actor_method_active)exit(4);
    gsc_runtime_free(s->runtime);
    gsc_program_free(s->program);
    free(s);
}
