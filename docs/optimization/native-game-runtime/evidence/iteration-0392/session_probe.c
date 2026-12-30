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
GscSession *StartProbe(int backend,uint64_t *identity) {
    char error[512]={0};
    GscSession *s=calloc(1,sizeof(*s));
    GscEntityHost entities={NULL,lookup,position,valid};
    GscEntityAccessHost access={0};
    GscEntityControlHost controls={0};
    GscProgram *g=gsc_program_create_with_names();
    const char *code="main(){ t=getent(\"sample\",\"targetname\"); thread one(t,1); thread one(t,2); wait 0.2; }"
                     "one(t,x){ wait 0.05; t setorigin((x,0,0)); }";
    CHECK(s && g);
    s->host.enabled=1;
    s->view.state=GSC_SESSION_EMPTY;
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
    CHECK(gsc_program_select_r237_frame_buckets(g));
    CHECK(gsc_module_compile(g,"frameprobe",code,error,sizeof(error)));
    CHECK(gsc_program_link_with_names(g,"frameprobe",error,sizeof(error)));
    controls.setorigin=position;
    s->program=g;
    s->runtime=gsc_runtime_new_with_names(g,fog,NULL,&entities,&access,&controls,NULL,NULL,NULL,error,sizeof(error));
    CHECK(s->runtime);
    CHECK(gsc_runtime_select_r237_frame_buckets(s->runtime));
    if(backend)CHECK(gsc_runtime_select_stack_vm(s->runtime,error,sizeof(error)));
    s->view.session_id=29;
    s->view.state=GSC_SESSION_PREPARED;
    *identity=gsc_runtime_instance_identity(s->runtime);
    CHECK(*identity && gsc_session_start(s,29,17000,error,sizeof(error)));
    return s;
}
void StopProbe(GscSession *s){
    gsc_runtime_free(s->runtime);
    gsc_program_free(s->program);
    free(s);
}
