/* Fixture-only construction. Scheduler, clock conversion, receiver routing
 * and queued task execution stay in the actual Session. */
static GscEntityRef sampleOwner;
static int sampleVisits;
static int SampleMap(uint64_t epoch){return epoch==sampleOwner.epoch;}
static int SampleProgram(void *user,uint64_t epoch,uint64_t receipt){
    return SampleMap(epoch) && receipt==37;
}
static int SampleCurrent(void *user,const GscEntityRef *q){
    return !memcmp(q,&sampleOwner,sizeof(*q));
}
static int SampleLookup(void *user,const char *name,const char *key,GscEntityRef *out,
    int *found,char *err,size_t size){
    *found=!strcmp(name,"sample") && !strcmp(key,"targetname");
    if(*found)*out=sampleOwner;
    return 1;
}
static int SamplePosition(void *user,const GscEntityRef *q,const float xyz[3],char *err,size_t size){
    return SampleCurrent(user,q) && xyz[0]==17 && ++sampleVisits==1;
}
static int SampleFog(void *user,const GscFogEvent *e){return 0;}
extern int SampleGameBind(GscSession *,uint64_t,GscActorMethodHost *);
int SampleSession(const GscEntityRef *ref,int mode,int backend){
    GscSession *s=calloc(1,sizeof(*s));
    GscProgram *g=gsc_program_create_with_names();
    GscEntityHost entities={NULL,SampleLookup,SamplePosition,SampleCurrent};
    GscEntityControlHost controls={0};
    GscEntityAccessHost access={0};
    GscActorMethodHost game,forward={s,session_actor_method_invoke};
    GscMapExecutionCertificate map={ref->epoch,SampleMap};
    char error[512]={0},script[512];
    const char *args[]={
        "(14.25,-3.5,72.125),(0,0,483.125)",
        "(14.25,-3.5,72.125),(0,0,483.125),3",
        "(14.25,-3.5,72.125),(0,0,483.125),0.7",
        "(14.25,-3.5,72.125),(0,0,483.125),0",
        "(14.25,-3.5,72.125),(0,0,483.125),-0.0625",
        "(1,2,3)","(1,2,3),(4,5,6),1,2","(1,2,3),4","(1,2,3),(4,5,6),\"invalid\""
    };
    int ok,result=-1,assigned=0;
    sampleOwner=*ref;sampleVisits=0;
    snprintf(script,sizeof(script),"main(){ t=getent(\"sample\",\"targetname\"); wait 0.05; t MagicGrenadeManual(%s); t setorigin((17,0,0)); wait 1; }",args[mode<9?mode:1]);
    if(!s || !g || !SampleGameBind(s,ref->epoch,&game))goto done;
    s->view.state=GSC_SESSION_EMPTY;s->host.enabled=1;
    s->actor_program_enabled=1;s->actor_program.epoch=ref->epoch;
    s->actor_program.receipt=37;s->actor_program.current=SampleProgram;
    if(!gsc_session_select_actor_method(s,&game,&map,error,sizeof(error)) ||
       !gsc_program_select_actor_method(g) ||
       !gsc_module_compile(g,"sample",script,error,sizeof(error)) ||
       !gsc_program_link_with_names(g,"sample",error,sizeof(error)))goto done;
    controls.setorigin=SamplePosition;
    s->program=g;assigned=1;
    s->runtime=gsc_runtime_new_with_names(g,SampleFog,NULL,&entities,&access,&controls,
        NULL,NULL,NULL,error,sizeof(error));
    if(!s->runtime || !gsc_runtime_select_actor_method(s->runtime,&forward) ||
       (backend && !gsc_runtime_select_stack_vm(s->runtime,error,sizeof(error))))goto done;
    s->view.session_id=29;s->view.state=GSC_SESSION_PREPARED;
    if(!gsc_session_start(s,29,500,error,sizeof(error)) || sampleVisits)goto done;
    s->actor_bootstrap_enabled=1;
    s->actor_bootstrap.map_certificate.receipt=37;
    ok=gsc_session_advance(s,29,550,error,sizeof(error));
    if(s->actor_method_active || sampleVisits!=ok)goto done;
    if(!ok && !strstr(error,mode<9?"expects two vectors":"Actor grenade state or resources unavailable"))goto done;
    result=ok;
done:
    if(result<0)fprintf(stderr,"session %d/%d: %s\n",backend,mode,error);
    SampleGameBind(NULL,0,NULL);
    if(s && s->runtime)gsc_runtime_free(s->runtime);
    if(assigned)gsc_program_free(s->program);
    else if(g)gsc_program_free(g);
    free(s);
    return result;
}
