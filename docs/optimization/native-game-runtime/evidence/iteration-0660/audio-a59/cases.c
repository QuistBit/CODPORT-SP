/* Keep each owner alive across the complete sequence. */
static SASnapshot neighbor59;
static C1GARecord other59;
static C1GANotifyState notify59;
static c1XAnimRow_t rows59[C1GA_COUNT];
static unsigned char present59[C1GA_COUNT];
static unsigned transactions59,accepted59,changes59[2],stable59[2];
static void Imported59(C1GARecord *r,int save,int unchanged){
 C1ActorXAnim *o=ActorXAnimAcquire(r);
 CHECK(o&&o->importChecked&&o->importedRevision==r->revision&&o->identity==r->notify->ownerIdentity);
 for(unsigned i=0;i<C1GA_COUNT;i++){
  const c1XAnimRow_t*x=C1XAnimGet(&o->tree,i);
  if(save){present59[i]=x!=NULL;if(x)rows59[i]=*x;}
  if(unchanged)CHECK(present59[i]==(x!=NULL)&&(!x||!memcmp(rows59+i,x,sizeof(*x))));
  if(!x){CHECK(!r->nodes[i].currentWeight&&!r->nodes[i].goalWeight&&!r->notify->flags[i].token);continue;}
  CHECK(!memcmp(&x->server,r->nodes+i,sizeof(x->server)));
  CHECK(!memcmp(&x->flag,r->notify->flags+i,sizeof(x->flag)));
  CHECK(x->registrationGeneration==r->notify->generation[i]);
 }
}
static void World59(int aim){
 World58(50,aim?NATIVE_CURRENT:NATIVE_TRIGGERS);
 if(aim){
  GscActorAnimationRequest q={0};
  cod1GenericActors[0].tick=cod1FaceFrames[0].tick=level.time;
  cod1FaceFrames[0].frame=3;cod1FaceFrames[0].gameFrame=11;
  q.entity=cod1Actors[0].owner;q.runtime_identity=71;q.catalog_identity=73;
  q.precision_bits=53;q.method=GSC_ACTOR_ANIMATION_AIM_NODES;q.now_ms=level.time;
  for(int i=0;i<6;i++)q.animation[i]=SARequest(0,leaves[i],1).animation[0];
  CHECK(ActorImmediateInvoke(NULL,&q,saError,sizeof(saError),Current58,NULL));
  efRequest.receiver=q.entity;
 }else{
  c1apr14State_t state={0};
  CHECK(C1APR14_Nodes(&state,prone58,-45,45));
  state.start=900;state.feetPitch=22.5f;state.angle=11.25f;
  ActorProneWrite(cod1Actors,&state,71,73,950);
 }
 SASave(&neighbor59,1);other59=cod1GenericActors[1];
}
static void Action59(int aim,int step,int fault){
 C1GARecord*r=cod1GenericActors,prior;cod1ActorRecord_t actor=cod1Actors[0];
 C1FaceFrame face=cod1FaceFrames[0];gentity_t entity=g_entities[actor.owner.slot];
 int ok,expected=fault==0,attempts=fault>=1&&fault<=3?fault:3;
 int committed=attempts-(fault>=1&&fault<=3);
 float weights[3];
 entries58=writes=alloc59=release59=copies59=0;bytes59=0;
 fail59=(fault>=1&&fault<=3)?fault:0;deny57=fault==4;
 CHECK(!live59);saError[0]=0;
 Imported59(r,1,0);prior=*r;notify59=*r->notify;
 SASave(&before58,0);expected58=before58;
 if(aim){
  GscActorLookRequest q={0};GscActorLookReply old,reply;
  float eye[3],angles[3],point[3]={220,60,(float)(40+step*17)};
  q.entity=actor.owner;q.runtime_identity=71;q.catalog_identity=73;
  q.now_ms=level.time;q.method=GSC_ACTOR_LOOK_AIM_AT_POS;q.precision_bits=53;
  memcpy(q.vector_bits,point,12);
  CHECK(G_Cod1ActorFaceTagWorld(&q.entity,"TAG_EYE",q.now_ms,eye,angles,Current58,NULL));
  CHECK(C1AAM14_Weights(point,eye,weights));
  for(int i=0;i<3;i++)CHECK(C1AGT14_SetAnim(cod1GenericDefinitions,expected58.nodes,C1GA_COUNT,leaves[i],weights[i],.1f,1,0));
  for(int i=0;i<3;i++)CHECK(Oracle(cod1GenericDefinitions,expected58.nodes,C1GA_COUNT,leaves[i+3],weights[i],.1f,1));
  memset(&reply,0xad,sizeof(reply));old=reply;
  ok=ActorLookInvoke(NULL,&q,&reply,saError,sizeof(saError),Current58,NULL);
  if(ok)CHECK(reply.kind==GSC_ACTOR_LOOK_RESULT_FLOAT&&reply.vector_bits[0]==0x3dcccccdu);
  else CHECK(!memcmp(&reply,&old,sizeof(old)));
 }else{
  GscActorAnimationRequest q=SARequest(0,282,.7f);c1apr14State_t pose;
  float args[3]={.15f+.08f*step,.1f,1};
  q.method=GSC_ACTOR_ANIMATION_UPDATE_PRONE;q.animation[1]=SARequest(0,284,.7f).animation[0];
  memcpy(q.scalar_bits,args,12);ActorProneRead(&actor,&pose);
  CHECK(C1APR14_Weights(&pose,1,weights));
  for(int i=0;i<2;i++)CHECK(C1AGT14_SetAnim(cod1GenericDefinitions,expected58.nodes,C1GA_COUNT,282+i*2,args[0],args[1],args[2],0));
  for(int i=0;i<3;i++)CHECK(Oracle(cod1GenericDefinitions,expected58.nodes,C1GA_COUNT,prone58[i],weights[i],.05f,1));
  ok=ActorProneInvoke(&q,saError,sizeof(saError),Current58,NULL);
  if(ok)ActorProneWrite(&actor,&pose,71,73,level.time);
 }
 printf("aim=%d step=%d fault=%d ok=%d core=%d calls=%d alloc=%d released=%d bytes=%u status=%s\n",
  aim,step,fault,ok,entries58,writes,alloc59,release59,(unsigned)bytes59,saError);fflush(stdout);
 CHECK(ok==expected&&entries58==1&&writes==attempts&&alloc59==attempts);
 CHECK(!live59&&release59==committed&&copies59==2*committed&&bytes59==copies59*sizeof(c1atl14Node_t));
 CHECK(!cod1ActorLookOperation.busy&&!cod1GenericOperation.busy&&!cod1GenericOperation.proposalStage);
 CHECK(r->tick==prior.tick&&r->revision==prior.revision+expected);
 CHECK(!memcmp(&face,cod1FaceFrames,sizeof(face))&&!memcmp(&entity,g_entities+actor.owner.slot,sizeof(entity)));
 CHECK(!memcmp(&actor,cod1Actors,sizeof(actor))&&!memcmp(r->notify,&notify59,sizeof(notify59)));
 if(!ok)CHECK(!memcmp(r,&prior,sizeof(prior)));
 else if(memcmp(before58.nodes,expected58.nodes,sizeof(before58.nodes)))++changes59[aim];
 else ++stable59[aim];
 SAMatch(ok?&expected58:&before58,0);Imported59(r,0,!ok);
 CHECK(!memcmp(&other59,cod1GenericActors+1,sizeof(other59)));SAMatch(&neighbor59,1);
 ++transactions59;accepted59+=ok;
}
int main(void){
 static const int plan[]={0,0,1,0,2,0,3,0,4,0};
 SourceAssets();
 for(int aim=0;aim<2;aim++){
  World59(aim);
  for(unsigned i=0;i<sizeof(plan)/sizeof(plan[0]);i++)Action59(aim,i,plan[i]);
 }
 CHECK(transactions59==20&&accepted59==12);
 printf("changed=%u/%u stable=%u/%u\n",changes59[0],changes59[1],stable59[0],stable59[1]);fflush(stdout);
 CHECK(changes59[0]&&stable59[0]&&changes59[1]>=2);
 puts("A59 PASS");return 0;
}
