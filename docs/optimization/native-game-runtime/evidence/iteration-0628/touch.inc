/* Observe the real syscall issued by GAME. The selected CM kernel was
 * compared through SV_EntityContact in E0629. Here the controlled
 * spatial owner supplies exactly one axial brush at zero translation. */
extern int TriggerQuery(const vec3_t,const vec3_t,const vec3_t,const vec3_t,const vec3_t);
extern int brushValid(const GscEntityRef*);
extern int MapSessionControllerTouch(const GscActorControllerRequest*,int(*)(void*),void*,uint64_t,
                                      const GscEntityRef*,int(*)(void*),void*);
static int touchAuth,touchNoise,touchDone,touchCallback,insideTouch,tip,displaced;
static gentity_t displacedBrush;
static int forgedTouch(void*ctx){(void)ctx;abort();return 1;}
int GuardTouch(const GscActorControllerRequest*q,int(*current)(void*),void*token,
 uint64_t selection,const GscEntityRef*brush,int(*world)(void*),void*contact){
 GscActorControllerRequest copy=*q;
 GscEntityRef other=*brush;
 int fake=9;
 assert(!insideTouch&&touchTrial&&touchTrial!=2&&brush->slot==141&&q->entity.slot==144);
 ++touchAuth;
#define BAD_TOUCH(Q,C,T,N,B,W,P) do{assert(!MapSessionControllerTouch(Q,C,T,N,B,W,P));++touchNoise;}while(0)
 BAD_TOUCH(&copy,current,token,selection,brush,world,contact);
 BAD_TOUCH(q,current,NULL,selection,brush,world,contact);
 BAD_TOUCH(q,forgedTouch,token,selection,brush,world,contact);
 BAD_TOUCH(q,current,token,selection+1,brush,world,contact);
 BAD_TOUCH(q,current,token,selection,&other,world,contact);
 BAD_TOUCH(q,current,token,selection,brush,forgedTouch,contact);
 BAD_TOUCH(q,current,token,selection,brush,world,&fake);
 BAD_TOUCH(q,current,token,selection,&q->entity,forgedTouch,&fake);
 BAD_TOUCH(q,current,token,selection,NULL,world,contact);
 BAD_TOUCH(q,current,token,selection,brush,NULL,contact);
 BAD_TOUCH(q,current,token,selection,brush,world,NULL);
 insideTouch=1;
 int ok=MapSessionControllerTouch(q,current,token,selection,brush,world,contact);
 insideTouch=0;
 touchDone+=ok;
 BAD_TOUCH(q,current,token,selection,brush,world,contact);
#undef BAD_TOUCH
 return ok;
}
static void touchReplace(void){
 gentity_t*t=g_entities+141;
 GscEntityRef old={77,141,13};
 assert(t->inuse&&t->r.linked&&!displaced&&brushValid(&old));
 WorldBrush(141,0);t->inuse=qfalse;
 ++cod1EntityGeneration[141];
 memset(t,0,sizeof(*t));t->inuse=qtrue;t->s.number=141;t->classname="replacement";
 t->s.eType=ET_INVISIBLE;t->health=907;
 VectorSet(t->r.mins,-4,-4,-4);VectorSet(t->r.maxs,4,4,4);
 WorldBrush(141,1);
 GscEntityRef fresh;
 assert(!brushValid(&old)&&G_Cod1EntityCapture(t,&fresh)&&fresh.generation==14);
 displaced=1;displacedBrush=*t;
}
static void touchGuardVisit(void){
 if(!insideTouch||!cod1ControllerOperation.checking)return;
 ++touchCallback;
 if(touchFault==17&&touchCallback==1){++tip;touchReplace();}
 if(touchFault==18&&touchCallback==2){++tip;++cod1Actors->defaults.cell0774;}
}
static int capsuleCount,solidCount,delivered;
static int contactCapsule(const float*lo,const float*hi,const gentity_t*t){
 GscEntityRef ref={77,141,13};
 const gentity_t*e=g_entities+144;
 assert(touchTrial&&t==g_entities+141&&triggerBinds==1&&triggerLinks==1&&brushValid(&ref));
 assert(cod1ControllerOperation.busy&&cod1ControllerOperation.kind==C1CTRL_UPDATE&&
        cod1ControllerOperation.map.bank.program&&cod1ControllerOperation.stage&&areas==1&&boxes==1);
 for(int i=0;i<3;i++){
    assert(lo[i]==e->r.mins[i]+e->r.currentOrigin[i]&&hi[i]==e->r.maxs[i]+e->r.currentOrigin[i]);
    assert(t->r.currentOrigin[i]==0&&t->r.currentAngles[i]==0);
 }
 int solid=TriggerQuery(lo,hi,t->r.mins,t->r.maxs,t->r.currentOrigin);
 ++capsuleCount;solidCount+=solid;
 printf("capsule test=%d call=%d tick=%d y=%.9g center=%.9g shape=%.9g solid=%d\n",
    touchTrial,capsuleCount,level.time,e->r.currentOrigin[1],t->r.mins[1],hi[0]-lo[0],solid);
 assert(solid==(touchTrial!=2));
 if(touchFault>0&&touchFault<=12){
    gentity_t*b=g_entities+141;
    ++tip;
    switch(touchFault){
    case 1:return -1;
    case 2:return 2;
    case 3:((float*)lo)[1]-=1;break;
    case 4:((float*)hi)[2]+=1;break;
    case 5:++cod1EntityGeneration[141];break;
    case 6:++cod1EntityGeneration[144];break;
    case 7:b->r.contents=0;break;
    case 8:b->s.modelindex=2;break;
    case 9:b->spawnflags=1;break;
    case 10:++gscFrameCursor.mapClock.q.binding.resources.scripted;break;
    case 11:++cod1Actors->defaults.cell0774;break;
    case 12:touchReplace();break;
    }
 }
 return solid;
}
void touch_observed(const char*key){
 assert(touchTrial&&touchTrial!=2&&touchTrial!=3&&!touchFault);
 assert(capsuleCount==1&&!cod1ControllerOperation.busy&&delivered<2);
 assert(!strcmp(key,delivered?"brush_ok":"actor_ok"));++delivered;
 printf("touch script=%s tick=%d index=%d\n",key,level.time,delivered);
}
static void checkTouch(int step){
 if(!touchTrial)return;
 assert(boxes==1&&areas==2&&capsuleCount==step&&solidCount==(touchTrial==2?0:step));
 assert(delivered==((step==2&&touchTrial!=2&&touchTrial!=3)?2:0));
 assert(touchAuth==solidCount&&touchNoise==12*solidCount&&touchDone==solidCount);
 assert(!tip&&(!solidCount||touchCallback>0));
 assert(!cod1Actors->towerTouch.frame&&triggerLinks==1&&triggerBinds==1);
 const GscEntityRef ref={77,141,13};
 assert(brushValid(&ref));
 assert(observedRun.frontier==(solidCount?C1_STATE9_MAP_TOUCH_RETURNED:C1_STATE9_EMPTY_CONTACT_RETURNED));
 printf("brush contact=%d step=%d shape=%d received=%d result=%d offers=%d denied=%d visits=%d\n",touchTrial,step,solidCount,delivered,observedRun.frontier,touchAuth,touchNoise,touchCallback);
}
