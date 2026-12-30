
static unsigned prone58[3]={280,282,284},traces58;
static c1ar14Root_t *roots58[3];
static c1ab14Clip_t *bodies58[3];
static c1anm14Metadata_t meta58[3];
static SASnapshot before58,expected58;
static int revoked58,reason58;
static void Attach58(void){
 for(unsigned i=0;i<3;i++){
  unsigned n=prone58[i];char path[40];size_t bytes;void*b;
  if(!roots58[i]){
   sprintf(path,"prone-%u.clip",n);b=SAReadFile(path,&bytes);
   CHECK(C1AB14_DecodePair(b,bytes,roots58+i,bodies58+i));free(b);
   CHECK(C1AGM14_Build(roots58[i],meta58+i));
  }
  cod1LocoResources.leaf[n].root=roots58[i];cod1LocoResources.leaf[n].body=bodies58[i];
  cod1LocoResources.leaf[n].metadata=meta58+i;cod1LocoResources.metadata[n]=meta58+i;
 }
}
/* Analytic infinite horizontal plane with top at actor origin z. Both vertical
 * capsules and axis-aligned boxes have support at center.z + mins.z. */
static int Plane58(const cod1SpatialTraceQuery_t*q,trace_t*t){
 float z=g_entities[cod1Actors[0].owner.slot].r.currentOrigin[2];
 float a=q->start[2]+q->mins[2]-z,b=q->end[2]+q->mins[2]-z;
 memset(t,0,sizeof(*t));++traces58;
 t->fraction=1;
 if(a<0){t->startsolid=1;t->allsolid=b<0;if(t->allsolid)t->fraction=0;}
 else if(b<0)t->fraction=a/(a-b);
 if(t->fraction<1){t->plane.normal[2]=1;t->contents=1;}
 for(int j=0;j<3;j++)t->endpos[j]=q->start[j]+(q->end[j]-q->start[j])*t->fraction;
 return COD1_SPATIAL_OK;
}
#define trap_Cod1SpatialCapsuleTrace Plane58
#define trap_Cod1SpatialBoxTrace Plane58
static int Current58(void*ctx){
 if(writes==3&&reason58==8&&!revoked58){++cod1LocoResources.revision;revoked58=1;}
 if(writes==3&&reason58==9&&!revoked58){queryFrame.frame_open=0;revoked58=1;}
 return Current57(ctx);
}
static void World58(int delta,int stage){
 SourceWorld(1,1);Attach57();Attach58();
 level.time=950+delta;level.previousTime=950;level.framenum=11;
 memset(&querySession,0,sizeof(querySession));querySession.session_id=9;querySession.busy=1;
 querySession.state=GSC_SESSION_RUNNING;querySession.origin_host_ms=900;
 querySession.last_host_ms=level.time;querySession.logical_ms=level.time-900;
 memset(&queryFrame,0,sizeof(queryFrame));queryFrame.frame_open=1;queryFrame.frame_generation=3;
 queryFrame.host_now_ms=querySession.logical_ms;
 gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.nativeStage=stage;
 gscFrameCursor.sessionId=9;gscFrameCursor.generation=3;
 entries58=writes=traces58=revoked58=reason58=deny57=0;saError[0]=0;
}
static void Prone58(int delta,int stage,int reason){
 C1GARecord *row=cod1GenericActors,prior;C1FaceFrame *face=cod1FaceFrames,saved;
 GscActorAnimationRequest q;cod1ActorRecord_t actor;c1apr14State_t state={0};
 float f[3]={.7f,.1f,1},weights[3];int ok;
 int current=reason==1,frame=reason==2||reason==3;
 int success=current||reason==3||(PATCHED&&!reason);
 World58(delta,stage);reason58=reason;
 if(current||reason==3){row->tick=face->tick=level.time;face->frame=3;face->gameFrame=11;}
 if(reason==4)face->open=1;
 if(reason==5)querySession.busy=0;
 if(reason==6)face->frame=1;
 if(reason==7)face->count=1;
 if(reason==10)level.previousTime=900;
 if(reason==11)queryFrame.host_now_ms++;
 if(reason==12)face->gameFrame--;
 if(reason==13)face->poisoned=1;
 if(reason==14)deny57=1;
 q=SARequest(0,282,.7f);q.method=GSC_ACTOR_ANIMATION_UPDATE_PRONE;
 q.animation[1]=SARequest(0,284,.7f).animation[0];memcpy(q.scalar_bits,f,12);
 CHECK(C1APR14_Nodes(&state,prone58,-45,45));
 state.start=900;state.duration=0;state.feetPitch=22.5f;state.angle=11.25f;
 ActorProneWrite(cod1Actors,&state,71,73,950);
 actor=cod1Actors[0];prior=*row;saved=*face;
 SASave(&before58,0);expected58=before58;
 if(frame)ok=ActorProneFrame(&q.entity,level.time,Current58,NULL);
 else ok=ActorProneInvoke(&q,saError,sizeof(saError),Current58,NULL);
 printf("prone dt=%d stage=%d case=%d ok=%d core=%d writes=%d traces=%u revoked=%d error=%s\n",
  delta,stage,reason,ok,entries58,writes,traces58,revoked58,saError);fflush(stdout);
 CHECK(ok==success&&entries58==1);
 CHECK((traces58!=0)==frame);
 CHECK(writes==((success||reason==8||reason==9||reason==14)?3:0));
 CHECK(revoked58==(reason==8||reason==9));
 CHECK(!memcmp(&saved,face,sizeof(saved))&&row->tick==prior.tick&&row->revision==prior.revision+success);
 if(success){
  if(frame){ActorProneRead(cod1Actors,&state);CHECK(state.angle!=11.25f);}
  else for(int i=0;i<2;++i)CHECK(C1AGT14_SetAnim(cod1GenericDefinitions,expected58.nodes,C1GA_COUNT,282+i*2,f[0],f[1],f[2],0));
  CHECK(C1APR14_Weights(&state,1,weights));
  for(int i=0;i<3;i++)CHECK(Oracle(cod1GenericDefinitions,expected58.nodes,C1GA_COUNT,prone58[i],weights[i],.05f,1));
  CHECK(memcmp(before58.nodes,expected58.nodes,sizeof(before58.nodes)));
  ActorProneWrite(&actor,&state,71,73,level.time);
 }else CHECK(!memcmp(row,&prior,sizeof(prior)));
 CHECK(!memcmp(&actor,cod1Actors,sizeof(actor)));
 SAMatch(success?&expected58:&before58,0);
 CHECK(!cod1ActorLookOperation.busy&&!cod1GenericOperation.busy&&!cod1GenericOperation.proposalStage);
}
static void Aim58(int previous){
 C1GARecord *row=cod1GenericActors,prior;GscActorAnimationRequest set={0};
 GscActorLookRequest q={0};GscActorLookReply reply,old;C1FaceFrame saved;
 cod1ActorRecord_t actor;float point[3]={220,60,130};int ok;
 World58(50,NATIVE_CURRENT);
 if(!previous){
  row->tick=cod1FaceFrames[0].tick=level.time;
  cod1FaceFrames[0].frame=3;cod1FaceFrames[0].gameFrame=11;
 }
 set.entity=cod1Actors[0].owner;set.runtime_identity=71;set.catalog_identity=73;
 set.precision_bits=53;set.method=GSC_ACTOR_ANIMATION_AIM_NODES;set.now_ms=level.time;
 for(int i=0;i<6;i++)set.animation[i]=SARequest(0,leaves[i],1).animation[0];
 CHECK(ActorImmediateInvoke(NULL,&set,saError,sizeof(saError),Current58,NULL));
 q.entity=set.entity;q.runtime_identity=71;q.catalog_identity=73;q.precision_bits=53;
 q.now_ms=level.time;q.method=GSC_ACTOR_LOOK_AIM_AT_POS;memcpy(q.vector_bits,point,12);
 efRequest.receiver=q.entity;actor=cod1Actors[0];prior=*row;saved=cod1FaceFrames[0];
 SASave(&before58,0);memset(&reply,0xad,sizeof(reply));old=reply;efMatrixValid=0;
 ok=ActorLookInvoke(NULL,&q,&reply,saError,sizeof(saError),Current58,NULL);
 printf("aim previous=%d ok=%d core=%d writes=%d error=%s\n",previous,ok,entries58,writes,saError);fflush(stdout);
 CHECK(ok==!previous&&entries58==ok&&writes==ok*3);
 if(previous){
  CHECK(!memcmp(&reply,&old,sizeof(old))&&!memcmp(row,&prior,sizeof(prior)));
  SAMatch(&before58,0);
 }else CHECK(reply.kind==GSC_ACTOR_LOOK_RESULT_FLOAT&&reply.vector_bits[0]==0x3dcccccdu);
 CHECK(!memcmp(&actor,cod1Actors,sizeof(actor))&&!memcmp(&saved,cod1FaceFrames,sizeof(saved)));
 CHECK(row->tick==prior.tick&&row->revision==prior.revision+ok);
}
int main(void){
 SourceAssets();
 Prone58(50,NATIVE_TRIGGERS,0);
 if(PATCHED){
  Prone58(100,NATIVE_COURSE,0);
  Prone58(150,NATIVE_EXCLUSIVE,0);
  Prone58(50,NATIVE_CURRENT,0);
  for(int reason=1;reason<=14;reason++)Prone58(50,NATIVE_TRIGGERS,reason);
  Aim58(1);Aim58(0);
 }
 puts("A58 PASS");return 0;
}
