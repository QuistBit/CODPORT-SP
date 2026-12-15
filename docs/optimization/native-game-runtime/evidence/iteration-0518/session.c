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
    strcpy(code,
        "main(){ t=getent(\"sample\",\"targetname\"); thread watch(t); thread match(t); thread step(t); wait 0.2; }"
        "watch(t){ t waittill(\"phase\",mark); if(mark==\"\") t setorigin((4,0,0)); else t setorigin((6,0,0)); }"
        "match(t){ t waittillmatch(\"phase\",\"\"); t setorigin((5,0,0)); }"
        "step(t){ wait 0.05; x=t PredictAnim(1); t setorigin((x,0,0)); }");
    CHECK(s && g);
    s->host.enabled=1;
    s->view.state=GSC_SESSION_EMPTY;
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
    /* Controlled certificates, no map loading in this component. */
    s->actor_program_enabled=1;
    s->actor_program.epoch=77;s->actor_program.receipt=101;s->actor_program.current=Program;
    CHECK(gsc_session_select_actor_method(s,&host,&map,error,sizeof(error)));
    CHECK(gsc_program_select_actor_method(g));
    CHECK(gsc_program_select_waittillmatch(g));
    CHECK(gsc_program_select_r237_frame_buckets(g));
    CHECK(gsc_module_compile(g,"frameprobe",code,error,sizeof(error)));
    CHECK(gsc_program_link_with_names(g,"frameprobe",error,sizeof(error)));
    controls.setorigin=position;
    s->program=g;
    s->runtime=gsc_runtime_new_with_names(g,fog,NULL,&entities,&access,&controls,NULL,NULL,NULL,error,sizeof(error));
    CHECK(s->runtime);
    CHECK(gsc_runtime_select_actor_method(s->runtime,&forward));
    CHECK(gsc_runtime_select_waittillmatch(s->runtime));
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
static unsigned selection,calls,observed,rejected;
static char error[512];
void ObserveFence(void){}
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
int OnPosition(const GscEntityRef *q,float value){
    unsigned bit;
    CHECK(q->slot==144&&calls==1);
    CHECK(value==1||value==4||value==5||value==6);
    bit=1u<<(unsigned)value;
    CHECK(!(observed&bit));
    if(value!=1)CHECK(observed&2u);
    observed|=bit;
    return 1;
}
static int ProbeDispatch(void *user,const GscActorMethodRequest *request,GscActorMethodReply *out,
                         char *err,size_t cap,int (*current)(void *),void *context) {
    GscActorMethodRequest copy=*request;
    char missing[128],empty[128]={0};
    unsigned n=selection<2?1:2;
    memset(missing,'z',sizeof(missing));
    CHECK(!calls++&&request->method==GSC_ACTOR_PREDICT_ANIM&&request->operand.notify);
    CHECK(current(context)==1&&gsc_session_actor_method_bound(user,request,current,context));
#define STAGE(q,c,total,event,s) gsc_session_actor_method_note(user,q,current,c,total,event,s)
    CHECK(!STAGE(&copy,context,n,"phase",empty));
    CHECK(!STAGE(request,&copy,n,"phase",empty));
    CHECK(!STAGE(request,context,n,"",empty));
    CHECK(!STAGE(request,context,n,"phase",NULL));
    CHECK(!STAGE(request,context,n,"phase",missing));
    CHECK(!STAGE(request,context,0,"phase",empty));
    CHECK(STAGE(request,context,n,"phase",(selection&1)?"first":empty));
    if(n==2)CHECK(STAGE(request,context,n,"phase",(selection&1)?empty:"next"));
    CHECK(!STAGE(request,context,n,"phase",empty));
    rejected+=7;
    strcpy(empty,"overwritten");
    CHECK(current(context)==1&&!observed);
    out->kind=GSC_ACTOR_METHOD_RESULT_INTEGER;out->integer=1;
    return 1;
#undef STAGE
}
GscActorMethodHost ProbeHost(GscSession*s){GscActorMethodHost h={s,ProbeDispatch};return h;}
int main(void){
 int backend,now;
 for(backend=0;backend<2;backend++)for(selection=0;selection<4;selection++){
    GscSession*s;uint64_t identity=0,gen=0;
    calls=observed=0;
    s=StartProbe(backend,0,&identity);
    for(now=17050;now<=17100;now+=50){
        CHECK(gsc_session_r237_frame_begin(s,29,now,&gen,error,sizeof(error)));
        CHECK(gsc_session_r237_frame_phase_slice(s,29,gen,0,NULL,error,sizeof(error))==1);
        CHECK(gsc_session_r237_frame_phase_slice(s,29,gen,1,NULL,error,sizeof(error))==1);
    }
    printf("backend=%d case=%u mask=%u calls=%u\n",backend,selection,observed,calls);
    CHECK(calls==1&&observed==(2u|((selection&1)?64u:16u)|(selection!=1?32u:0)));
    StopProbe(s);
 }
 printf("PASS prediction payload sessions=8 negatives=%u\n",rejected);
 return 0;
}
