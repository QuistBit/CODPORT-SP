/* 20033290 / 33300 and 33750 / 337C0 mutate the very word that
 * 224DC and 23190 read. The query at 32200 uses the separate state.
 * No update, target acquisition, event or notification is generated here. */
int G_Cod1TurretScriptWord(const GscTurretRequest*q,uint32_t flags,int state,
 uint32_t*next,GscTurretReply*out){
 unsigned bits;
 GscTurretReply reply={0};
 reply.kind=GSC_TURRET_RESULT_VOID;
 switch(q->kind){
 case GSC_TURRET_SET_MODE:
  if(!memchr(q->mode,0,sizeof(q->mode))||!C1TR_ModeBits(q->mode,&bits))return 0;
  flags=(flags&~3u)|bits;break;
 case GSC_TURRET_START_FIRING:flags|=4u;break;
 case GSC_TURRET_STOP_FIRING:flags&=~4u;break;
 case GSC_TURRET_MAKE_UNUSABLE:flags&=~0x1000u;break;
 case GSC_TURRET_MAKE_USABLE:flags|=0x1000u;break;
 case GSC_TURRET_IS_FIRING:
  reply.kind=GSC_TURRET_RESULT_BOOL;reply.boolean=state!=0;break;
 default:return 0;
 }
 *next=flags;*out=reply;return 1;
}
int G_Cod1TurretPlacedOwner(const GscEntityRef*ref){return TurretFind(ref)!=NULL;}
typedef struct {
 const C1TRecord*record;
 GscEntityRef actor,target;
 uint64_t epoch;
 uint32_t flags;
 int state,model;
} C1TScriptView;
static int TurretScriptView(const GscTurretRequest*q,C1TScriptView*v){
 C1TRecord*r;
 if(!cod1EntityReady||level.spawning||level.restarted||q->now_ms!=level.time||
    !(r=TurretFind(&q->entity))||G_Cod1TurretFactoryOwns(&q->entity)||
    (q->kind==GSC_TURRET_SET_TARGET_ENTITY&&!G_Cod1EntitySameAllocation(&q->argument)))return 0;
 memset(v,0,sizeof(*v));v->record=r;v->actor=r->actor;v->target=r->target;
 v->state=r->tracking.trackingState;v->flags=r->tracking.flags;
 v->epoch=cod1TurretResourceEpoch;v->model=r->modelIndex;
 return v->epoch==q->entity.epoch;
}
static int TurretScriptSet(const GscTurretRequest*input,GscTurretReply*out,char*error,size_t size,
 int(*current)(void*),void*context){
 GscTurretRequest q=*input;C1TScriptView before,after;C1TRecord*r;
 GscTurretReply reply={0};GscEntityRef cleared={0};uint32_t flags=0;
 const int target=q.kind==GSC_TURRET_SET_TARGET_ENTITY||q.kind==GSC_TURRET_CLEAR_TARGET;
 if(!TurretScriptView(&q,&before))return 0;
 if(target)reply.kind=GSC_TURRET_RESULT_VOID;
 else if(!G_Cod1TurretScriptWord(&q,before.flags,before.state,&flags,&reply))return 0;
 if(current(context)!=1||memcmp(input,&q,sizeof(q))||
    !ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,size)||
    !TurretScriptView(&q,&after)||memcmp(&before,&after,sizeof(before))||!(r=TurretFind(&q.entity)))return 0;
 if(target)r->target=q.kind==GSC_TURRET_SET_TARGET_ENTITY?q.argument:cleared;
 else if(q.kind!=GSC_TURRET_IS_FIRING)r->tracking.flags=flags;
 *out=reply;return 1;
}
static int TurretControlInvoke(void *unused,const GscTurretRequest *input,GscTurretReply *out,
 char *error,size_t size,int (*current)(void *),void *context) {
 GscTurretRequest q;C1TRecord*r;(void)unused;
 if(!input||!out||!current||!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,size))return 0;
 q=*input;
 /* The initial idle certificate is consumed even if a mutating call fails. */
 if(q.kind!=GSC_TURRET_GET&&q.kind!=GSC_TURRET_IS_FIRING&&(r=TurretFind(&q.entity)))
  cod1TurretMasks[r-cod1Turrets].valid=0;
 if(q.kind==GSC_TURRET_SHOOT)return TurretShotInvoke(input,out,error,size,current,context);
 if(q.kind==GSC_TURRET_USE||q.kind==GSC_TURRET_GET||q.kind==GSC_TURRET_STOP_USE)return TurretActorControl(input,out,error,size,current,context);
 return TurretScriptSet(input,out,error,size,current,context);
}
