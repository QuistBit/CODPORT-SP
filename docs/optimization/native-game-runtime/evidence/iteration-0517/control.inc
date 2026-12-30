#include "../cod1_gsc/gsc_session.h"
/* Script setters update just their native component. A mode or requested
 * reference does not own the active controller, pose or animation clocks. */
typedef struct {
 GscEntityRef actor,target;
 uint64_t epoch;
 unsigned mode;
 int model;
} C1TScriptView;
static int TurretScriptView(const GscTurretRequest*q,C1TScriptView*v){
 C1TRecord*r;
 if(!cod1EntityReady||level.spawning||level.restarted||q->now_ms!=level.time||
    !(r=TurretFind(&q->entity))||
    (q->kind==GSC_TURRET_SET_TARGET_ENTITY&&!G_Cod1EntitySameAllocation(&q->argument)))return 0;
 memset(v,0,sizeof(*v));v->actor=r->actor;v->target=r->target;v->mode=r->mode;
 v->epoch=cod1TurretResourceEpoch;v->model=r->modelIndex;
 return v->epoch==q->entity.epoch;
}
static int TurretScriptSet(const GscTurretRequest*input,GscTurretReply*out,char*error,size_t size,
 int(*current)(void*),void*context){
 GscTurretRequest q=*input;C1TScriptView before,after;C1TRecord*r;
 GscTurretReply reply={0};unsigned bits=0;GscEntityRef cleared={0};
 if(!TurretScriptView(&q,&before))return 0;
 if(q.kind==GSC_TURRET_SET_MODE){
  if(!memchr(q.mode,0,sizeof(q.mode))||!C1TR_ModeBits(q.mode,&bits))return 0;
 }else if(q.kind!=GSC_TURRET_SET_TARGET_ENTITY&&q.kind!=GSC_TURRET_CLEAR_TARGET)return 0;
 if(current(context)!=1||memcmp(input,&q,sizeof(q))||
    !ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,size)||
    !TurretScriptView(&q,&after)||memcmp(&before,&after,sizeof(before))||!(r=TurretFind(&q.entity)))return 0;
 if(q.kind==GSC_TURRET_SET_MODE)r->mode=bits;
 else r->target=q.kind==GSC_TURRET_SET_TARGET_ENTITY?q.argument:cleared;
 reply.kind=GSC_TURRET_RESULT_VOID;*out=reply;return 1;
}
static int TurretControlInvoke(void *unused,const GscTurretRequest *input,GscTurretReply *out,
 char *error,size_t size,int (*current)(void *),void *context) {
 GscTurretRequest q;GscTurretReply reply;C1TRecord before,*r;(void)unused;
 if(!input||!out||!current||!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,size))return 0;
 q=*input;
 /* The initial idle certificate is consumed even if a mutating call fails. */
 if(q.kind!=GSC_TURRET_GET&&q.kind!=GSC_TURRET_IS_FIRING&&(r=TurretFind(&q.entity)))
  cod1TurretMasks[r-cod1Turrets].valid=0;
 if(q.kind==GSC_TURRET_SHOOT)return TurretShotInvoke(input,out,error,size,current,context);
 if(q.kind==GSC_TURRET_USE||q.kind==GSC_TURRET_GET||q.kind==GSC_TURRET_STOP_USE)return TurretActorControl(input,out,error,size,current,context);
 if(q.kind==GSC_TURRET_SET_MODE||q.kind==GSC_TURRET_SET_TARGET_ENTITY||q.kind==GSC_TURRET_CLEAR_TARGET)
  return TurretScriptSet(input,out,error,size,current,context);
 if(!cod1EntityReady||level.spawning||level.restarted||q.now_ms!=level.time||current(context)!=1||
    !(r=TurretFind(&q.entity)))goto refused;
 before=*r;memset(&reply,0,sizeof(reply));reply.kind=GSC_TURRET_RESULT_VOID;
 if(q.kind==GSC_TURRET_IS_FIRING){
  reply.kind=GSC_TURRET_RESULT_BOOL;reply.boolean=C1TT_IsFiring(&before.tracking);
 }else if(q.kind!=GSC_TURRET_START_FIRING&&q.kind!=GSC_TURRET_STOP_FIRING)goto refused;
 if(current(context)!=1||level.time!=q.now_ms||!cod1EntityReady||level.spawning||level.restarted||
    !ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,size)||
    !(r=TurretFind(&q.entity))||memcmp(r,&before,sizeof(before))||memcmp(input,&q,sizeof(q)))goto refused;
 if(q.kind!=GSC_TURRET_IS_FIRING)r->firingRequested=q.kind==GSC_TURRET_START_FIRING;
 *out=reply;return 1;
refused:EntityError(error,size,"native turret control requires a current owned allocation and a supported real operation");return 0;
}
typedef struct {
 const GscTurretRequest*q;
 uint64_t epoch;
 int frame,previous,now;int(*current)(void*);void*ctx;
} C1TMapCall;
static int TurretMapCallScope(const C1TMapCall*l){
 return l->epoch==cod1EntityEpoch&&l->epoch==l->q->entity.epoch&&l->now==level.time&&l->q->now_ms==l->now&&
  l->previous==level.previousTime&&l->frame==level.framenum&&cod1EntityReady&&!level.spawning&&!level.restarted&&
  G_Cod1EntitySameAllocation(&l->q->entity);
}
static int TurretMapCallCurrent(void*p){
 C1TMapCall*l=p;
 return TurretMapCallScope(l)&&l->current(l->ctx)==1&&TurretMapCallScope(l);
}
int G_Cod1MapTurretCommand(void*u,const GscTurretRequest*q,GscTurretReply*out,char*error,size_t size,
 int(*current)(void*),void*ctx){
 C1TMapCall l={q,cod1EntityEpoch,level.framenum,level.previousTime,level.time,current,ctx};
 if(!gsc_session_map_turret_take(u,q,out,error,size,current,ctx)||!TurretMapCallScope(&l))return 0;
 switch(q->kind){
 case GSC_TURRET_USE:case GSC_TURRET_GET:case GSC_TURRET_STOP_USE:
 case GSC_TURRET_SET_MODE:case GSC_TURRET_SET_TARGET_ENTITY:case GSC_TURRET_CLEAR_TARGET:
  return TurretControlInvoke(NULL,q,out,error,size,TurretMapCallCurrent,&l);
 default:return 0;
 }
}
