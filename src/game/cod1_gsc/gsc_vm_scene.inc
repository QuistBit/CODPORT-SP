int gsc_program_select_scene_commands(GscProgram *g,unsigned commands){
 if(!g||g->linked||g->invalid||g->scene_commands||!commands||(commands&~GSC_SCENE_SUPPORTED))return 0;
 g->scene_commands=commands;
 return 1;
}
int gsc_runtime_select_scene_commands(GscRuntime *r,const GscSceneHost *h){
 if(!r||!h||r->started||r->advancing||r->error[0]||r->scene.invoke||runtime_private_overlap(r,h,sizeof(*h))||
    !h->invoke||!h->commands||h->commands!=r->program->scene_commands)return 0;
 r->scene=*h;
 return 1;
}
typedef struct {
 GscRuntime *r;
 GscSceneHost host;
 GscSceneRequest request,seal;
 Task *task;
 uint64_t serial;
 GscMapExecutionCertificate map;
} SceneStatement;
static int scene_statement_current(void *p){
 const SceneStatement *b=p;
 GscRuntime *r=b->r;
 return r->scene_busy&&!r->error[0]&&r->executing_task==b->task&&b->task->status==TASK_READY&&
    b->task->serial==b->serial&&r->array_token==b->seal.runtime&&r->now_ms==b->seal.now_ms&&
    b->task->map_certificate.current==b->map.current&&b->task->map_certificate.receipt==b->map.receipt&&
    r->scene.user==b->host.user&&r->scene.invoke==b->host.invoke&&r->scene.commands==b->host.commands&&
    !memcmp(&b->request,&b->seal,sizeof(b->seal))&&console_context(r)==1;
}
static int scene_statement(GscRuntime *r,unsigned kind,const Value *a,int count,int line){
 SceneStatement b={0};
 char error[256]={0};
 Task *t=r->executing_task;
 int ok;
 if(!t||!a||!t->map_certificate.current||!t->map_certificate.receipt||
    !r->scene.invoke||!(r->scene.commands&kind)||r->scene_busy||r->entity_method_busy||
    r->entity_field_busy||r->entity_prepare_busy||r->entity_certificate_busy)
    return rfail(r,line,"scene command requires the executing map task");
 b.r=r;b.host=r->scene;b.task=t;b.serial=t->serial;b.map=t->map_certificate;
 b.request.runtime=r->array_token;b.request.epoch=b.map.receipt;b.request.now_ms=r->now_ms;b.request.kind=kind;
 switch(kind){
 case GSC_SCENE_COMPASS_FRIENDLIES:
  /* GAME 35CF0 uses script API[0], the same boolean conversion as actor methods. */
  if(count<1||!actor_method_bool(a,&b.request.draw_friendlies))
    return rfail(r,line,"drawCompassFriendlies requires a boolean argument");
  break;
 case GSC_SCENE_CULL:
  if(count!=1||a[0].kind!=V_NUMBER)return rfail(r,line,"setCullDist requires one number");
  if(!scalar_float(r,a,line,&b.request.distance))return 0;
  if(!isfinite(b.request.distance))return rfail(r,line,"nonfinite setCullDist distance");
  break;
 case GSC_SCENE_TRACER:
  if(count<2||a[0].kind!=V_VECTOR||a[1].kind!=V_VECTOR)
    return rfail(r,line,"bulletTracer requires start and end vectors");
  for(int k=0;k<3;k++){
   if(!isfinite(a[0].vector[k])||!isfinite(a[1].vector[k]))return rfail(r,line,"nonfinite bulletTracer point");
   b.request.start[k]=a[0].vector[k];b.request.end[k]=a[1].vector[k];
  }
  break;
 default:return rfail(r,line,"unknown scene command");
 }
 b.seal=b.request;
 r->scene_busy=1;
 ok=scene_statement_current(&b)&&
    b.host.invoke(b.host.user,&b.request,error,sizeof(error),scene_statement_current,&b)==1&&
    scene_statement_current(&b);
 r->scene_busy=0;
 if(ok)return 1;
 error[sizeof(error)-1]=0;
 return rfail(r,line,"scene command: %s",error[0]?error:"map task or request retired");
}
