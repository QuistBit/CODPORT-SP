/* GAME 36880..36B26. Only statements without receivers have these targets.
 * The current statement borrows the task until GAME publishes or refuses. */
static int name_equal(const char*,const char*,int);
int gsc_program_select_badplace(GscProgram *g){
 if(!g||g->linked||g->invalid||g->badplace_selected)return 0;
 g->badplace_selected=1;
 return 1;
}
int gsc_runtime_select_badplace(GscRuntime *r,const GscBadplaceHost *h){
 if(!r||!h||r->started||r->advancing||r->error[0]||r->badplace.invoke||
    !r->program->badplace_selected||runtime_private_overlap(r,h,sizeof(*h))||!h->invoke)return 0;
 r->badplace=*h;
 return 1;
}
typedef struct {
 GscRuntime *r;
 GscBadplaceHost host;
 GscBadplaceRequest *q,intent;
 Task *task;
 uint64_t serial;
} BadplaceLease;
static int badplace_current(void *ctx){
 const BadplaceLease *l=ctx;
 GscRuntime *r=l->r;
 return r->badplace_busy&&!r->error[0]&&r->executing_task==l->task&&
    l->task->serial==l->serial&&l->task->status==TASK_READY&&
    r->now_ms==l->intent.now_ms&&gsc_runtime_program_identity(r)==l->intent.program&&
    !memcmp(&r->badplace,&l->host,sizeof(l->host))&&!memcmp(l->q,&l->intent,sizeof(l->intent))&&
    console_context(r)==1;
}
static int badplace_vector(const Value *value,float *out){
 if(value->kind!=V_VECTOR)return 0;
 for(unsigned i=0;i<3;i++)if(!isfinite(value->vector[i]))return 0;
 memcpy(out,value->vector,12);
 return 1;
}
static int badplace_statement(GscRuntime *r,int kind,const Value *a,int count,int line){
 BadplaceLease l;
 GscBadplaceRequest q;
 char why[256]={0};
 int ok,team=kind==GSC_BP_ARC?8:5;
 if(!r->badplace.invoke||!r->executing_task||r->badplace_busy||r->entity_method_busy||
    r->entity_field_busy||r->entity_prepare_busy||r->entity_certificate_busy||
    !a||count>MAX_PARAMS||(kind==GSC_BP_DELETE?count!=1:count<=team))
    return rfail(r,line,"invalid or reentered badplace statement");
 memset(&q,0,sizeof(q));
 q.program=gsc_runtime_program_identity(r);q.now_ms=r->now_ms;q.kind=kind;
 if(a[0].kind!=V_STRING||!memchr(a[0].str,0,sizeof(q.name))||
    (kind==GSC_BP_DELETE&&!a[0].str[0]))return rfail(r,line,"badplace requires a string name, nonempty for delete");
 memcpy(q.name,a[0].str,strlen(a[0].str));
 if(kind!=GSC_BP_DELETE){
  if(!scalar_float(r,a+1,line,&q.duration))return 0;
  if(!badplace_vector(a+2,q.origin))return rfail(r,line,"badplace requires a finite origin");
  if(!scalar_float(r,a+3,line,&q.radius)||!scalar_float(r,a+4,line,&q.height))return 0;
  if(kind==GSC_BP_ARC){
   if(!badplace_vector(a+5,q.direction))return rfail(r,line,"badplace_arc requires a direction");
   if(!scalar_float(r,a+6,line,&q.right)||!scalar_float(r,a+7,line,&q.left))return 0;
   if(q.right<0||q.left<0)return rfail(r,line,"negative badplace_arc angle");
  }
  for(int i=team;i<count;i++){
   const char *s=a[i].str;
   if(a[i].kind!=V_STRING||!memchr(s,0,sizeof(a[i].str)))return rfail(r,line,"badplace requires team names");
   if(name_equal(s,"axis",1))q.teams|=2;
   else if(name_equal(s,"allies",1))q.teams|=4;
   else if(name_equal(s,"neutral",1))q.teams|=8;
   else return rfail(r,line,"unknown badplace team '%s'",s);
  }
 }
 l.r=r;l.host=r->badplace;l.q=&q;l.intent=q;l.task=r->executing_task;l.serial=l.task->serial;
 r->badplace_busy=1;
 ok=badplace_current(&l)&&l.host.invoke(l.host.user,&q,why,sizeof(why),badplace_current,&l)==1&&badplace_current(&l);
 r->badplace_busy=0;
 why[sizeof(why)-1]=0;
 if(!ok)return rfail(r,line,"badplace: %s",why[0]?why:"statement or graph owner changed");
 return 1;
}
