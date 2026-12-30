/* This wrapper observes the private value returned at the exact call
 * site of the GAME preview. It never grants the operation itself. */
int TestFirstVisit(const C1MCPrepared*r){
 C1FirstSightResult out,zero;
 C1MCPrepared copy=*r;
 char e[192]={0};
 memset(&out,0xa5,sizeof(out));memcpy(&zero,&out,sizeof(zero));
 assert(!reviews652++&&cod1MapFirstCall&&cod1MapFirstCall->row==r&&!cod1MapFirstCall->taken);
 assert(!ActorFirstSightRead(&copy,&out,NULL,0)&&!memcmp(&out,&zero,sizeof(zero)));
 assert(!cod1MapFirstCall->taken);refused652++;
 answer652=ActorFirstSightRead(r,&out,e,sizeof(e));
 assert(!cod1Sight&&!cod1FaceTagBusy&&!cod1FaceTagOperation);
 printf("visit=%d owner=%d answer=%d reads=%d fog=%d calls=%u hit=%d changed=%d reason=%s\n",
  example,cod1MapFirstCall->taken,answer652,sightReads,fogReads,pointCalls,pointOutput,effect652,e);
 if(!answer652)assert(!memcmp(&out,&zero,sizeof(out)));
 else preview652=out;
 assert(!ActorFirstSightRead(r,&out,NULL,0));refused652++;
 return answer652;
}
static void checkFirstValue(void){
 const C1FirstSightResult*p=&preview652;
 const C1ActorEyeCache*eye=&p->eye;
 uint32_t t=(uint32_t)level.time;
 unsigned previous=pointBefore.word[4];
 c1per14Row_t row=pointBefore;
 int visible=pointCase&&(!pointOutput||pointCase==9);
 float end[3];
 assert(eye->valid&&eye->direction&&eye->tick==level.time&&!memcmp(&lease,&eye->lease,sizeof(lease)));
 confirmHead(eye,0);
 assert(p->issued==!!pointCase&&pointCalls==!!pointCase);
 assert(p->queries==(pointCase?0:UINT32_MAX)&&p->hit==(pointCase?(uint32_t)pointOutput:0));
 assert(ActorSightPlayer(g_entities->r.currentOrigin,BG_Cod1LeanEyeHeight(&g_clients->ps),
     g_clients->ps.viewangles[YAW],g_clients->ps.leanf,end));
 assert(!memcmp(end,p->end,12)&&p->fog==(pointCase==12?0.f:225000000.f));
 if(pointCase){
  assert(pointOutput==expectedPoint()&&(uint32_t)pointOld==previous);
  assert(!memcmp(pointFrom,eye->origin,12)&&!memcmp(pointTo,p->end,12));
  row.word[4]=(uint32_t)pointOutput;
 }
 row.word[0]=(row.word[0]&0xffffff00u)|visible;
 row.word[1]=bword(pointCase&&!pointOutput?1.0f:0.0f);row.word[2]=t;
 if(visible){
  c1per14Observation_t o={0};o.time=t;o.sentient54=13;o.sentient58=0x71;
  memcpy(o.observerOrigin,g_entities[144].r.currentOrigin,12);memcpy(o.targetOrigin,g_entities[0].r.currentOrigin,12);
  row.word[3]=t;row.word[7]=0;C1PER14_Observe(&row,&o);
 }
 assert(!memcmp(&row,&p->row,sizeof(row)));
 printf("project id=%d t=%u point=%d ray=%d raw=%d previous=%u visible=%d queries=%u stamp=%u chosen=%d score=%d origin=%08x,%08x,%08x heading=%08x,%08x,%08x\n",
  example,t,pointCase,p->issued,pointOutput,previous,visible,p->queries,row.word[2],!!p->best.target.serial,
  p->best.score,bword(eye->origin[0]),bword(eye->origin[1]),bword(eye->origin[2]),
  bword(eye->forward[0]),bword(eye->forward[1]),bword(eye->forward[2]));
 assert(!!p->best.target.serial==visible);
 if(visible)assert(!memcmp(&p->best.target,&playerPair,sizeof(playerPair)));
}
static void runFirstVisit(void){
 C1MCCursor*c=&gscFrameCursor.mapClock;
 cod1ActorRecord_t*a=cod1Actors;
 C1FirstSightResult out;
 char msg[GSC_SESSION_ERROR_CAP]={0};
 gscFrameCursor.stage=GSC_FRAME_ACTORS;
 assert(!c->controller&&c->count==1&&c->q.generation==1&&GscTestResumeFrame(level.time));
 assert(!G_Cod1MapControllerReady(c->owners,level.time,1));
 reviews652=answer652=effect652=refused652=0;
 memset(&preview652,0,sizeof(preview652));
 givePlayer();
 TestCompletePlayer(&playerPair.entity,playerPair.serial);
 memset(a->observations.row+1,0,sizeof(c1per14Row_t));
 if(example==9){
  a->observationTargets[1].owner=playerPair.entity;
  a->observationTargets[1].serial=playerPair.serial;
  a->observations.row[1].word[4]=0x1234;
 }
 if(example==1){
  a->defaults.allocation.maxsightdistsqrd=4194304.f;
  a->defaults.allocation.fovcosine=.99999f;
 }
 pointBefore=a->observations.row[1];
 CW_ResetRegistry();metadata(a,0,500,1300);
 cod1Sentients[0].defaults.scariness=1.0f;
 g_cod1PlayerNearAccuracy.value=.5f;g_cod1PlayerNearRange.value=800;
 g_cod1PlayerFarAccuracy.value=.1f;g_cod1PlayerFarRange.value=2000;
 assert(!G_Cod1MapFirstSightVisit(c->owners)&&!ActorFirstSightRead(c->owners,&out,NULL,0));
 assert(!cod1MapFirstCall&&!cod1Sight&&!cod1FaceTagResources&&!cod1ActorEyes->valid);
 static cod1ActorRecord_t before;
 static cod1SentientRecord_t state[2];
 static gentity_t entity,player;
 static playerState_t ps;
 static C1GARecord graph;
 static c1XAnimTree_t tree;
 static C1FaceFrame frame;
 C1ActorEyeCache cache=cod1ActorEyes[0];
 before=*a;memcpy(state,cod1Sentients,sizeof(state));entity=g_entities[144];player=g_entities[0];
 ps=g_clients->ps;graph=cod1GenericActors[0];tree=cod1ActorXAnim[0].tree;frame=cod1FaceFrames[0];
 printf("initial id=%d now=%d live=%u count=%u a=%d state=%u,%u target=%d entered=%d f=%llu\n",
    example,level.time,tree.live,tree.count,a->alive,a->critical.stack[0],a->turretMount.currentStack[0],
    a->placedTargetApplied,a->scriptedController.entered,frame.frame);
 int rc=GscMapControllerFrames(level.time,pauseFrame,msg,sizeof(msg));
 int cursor=c->controller;
 assert(!cod1MapFirstCall&&!cod1Sight&&!cod1FaceTagOperation&&!cod1FaceTagBusy);
 assert(reviews652==1&&refused652==2&&answer652==(example<10));
 assert(!msg[0]&&(!rc||rc==1)&&(!rc||cursor==1)&&pauses==1);
 assert(!G_Cod1MapFirstSightVisit(c->owners));
 restore652();
 if(answer652){
  assert(rc==1&&cursor==1&&sightReads==2&&fogReads==(pointCase==12?0:2));
  checkFirstValue();
  assert(GscMapControllerFrames(level.time,pauseFrame,msg,sizeof(msg))==1&&reviews652==1);
 }
 assert(!memcmp(a,&before,sizeof(before))&&!memcmp(cod1Sentients,state,sizeof(state))&&
        !memcmp(g_entities+144,&entity,sizeof(entity))&&!memcmp(g_entities,&player,sizeof(player))&&
        !memcmp(&g_clients->ps,&ps,sizeof(ps))&&!memcmp(&graph,cod1GenericActors,sizeof(graph))&&
        !memcmp(&tree,&cod1ActorXAnim->tree,sizeof(tree))&&!memcmp(&frame,cod1FaceFrames,sizeof(frame))&&
        !memcmp(&cache,cod1ActorEyes,sizeof(cache)));
 assert(!a->scriptedController.currentSource&&!a->scriptedController.selectionSerial&&!cod1NormalRecords[0]);
 assert(!cod1SpawnControllerScope.active&&!cod1PlacedControllerScope.active&&!cod1ControllerOperation.busy);
 assert(ActorReserveProjection(cod1GenericActors)&&!remaining&&opened==closed);
 assert(!cod1FaceTagResources||cod1FaceTagResources->full);
 if(example>=10&&example<=49)assert(effect652==1&&sightReads==1&&!cod1FaceTagResources);
 if(example>=50&&example<=57)assert(effect652==1);
 printf("complete id=%d rc=%d cursor=%d reads=%d fog=%d point=%u closed=%d resource=%d answer=%d unchanged=1\n",
   example,rc,cursor,sightReads,fogReads,pointCalls,opened==closed,!!cod1FaceTagResources,answer652);
 G_Cod1PlayerLifetimeMapReset();
}
