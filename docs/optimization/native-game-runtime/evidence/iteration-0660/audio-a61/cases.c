static C1GARecord prior61;
static cod1ActorRecord_t actor61;
static C1FaceFrame face61;
static gentity_t entity61;
static int stop61,calls61;
static GscEntityRef ref61;
static int Gate61(void*x){
 ++calls61;
 return calls61!=stop61&&Current58(x);
}
static void Save61(void){
 C1GARecord*r=cod1GenericActors;
 Imported59(r,1,0);prior61=*r;notify59=*r->notify;
 face61=cod1FaceFrames[0];actor61=cod1Actors[0];entity61=g_entities[ref61.slot];SASave(&before58,0);
}
static void Check61(int unchanged){
 C1GARecord*r=cod1GenericActors;
 CHECK(!cod1ActorLookOperation.busy&&!cod1GenericOperation.busy&&!cod1FaceFrameOperation&&!actorFaceActive45);
 CHECK(!memcmp(&r->lease,&prior61.lease,sizeof(r->lease))&&r->notify->ownerIdentity==notify59.ownerIdentity);
 CHECK(!memcmp(&other59,cod1GenericActors+1,sizeof(other59)));SAMatch(&neighbor59,1);
 CHECK(!memcmp(&entity61,g_entities+ref61.slot,sizeof(entity61)));
 CHECK(!memcmp(r->notify,&notify59,sizeof(notify59)));
 if(unchanged){
  CHECK(!memcmp(r,&prior61,sizeof(prior61))&&!memcmp(&actor61,cod1Actors,sizeof(actor61)));
  CHECK(!memcmp(&face61,cod1FaceFrames,sizeof(face61)));SAMatch(&before58,0);
 }
 Imported59(r,0,unchanged);
}
static void Stats61(void){
 for(unsigned j=0;j<2;j++)
  printf("leaf=%u frequency=%.9g intervals=%u sync=%u set=%u,%u resets=%u,%u,%u,%u\n",282+2*j,
   meta58[1+j].frequency,(unsigned)roots58[1+j]->intervals,sync61[j],hits61[0][j],hits61[1][j],
   reset61[0][j][0],reset61[0][j][1],reset61[1][j][0],reset61[1][j][1]);
 fflush(stdout);
}
static void Show61(const char*where){
 C1GARecord*r=cod1GenericActors;
 printf("%s time=%d tree=%d pose=%d rev=%llu frame=%llu traces=%u writes=%d",
  where,level.time,r->tick,cod1Actors[0].nativeData.actor.proneTick,r->revision,cod1FaceFrames[0].frame,traces58,writes);
 for(unsigned i=282;i<=284;i+=2){
  c1atl14Node_t*n=r->nodes+i;
  printf(" %u=%.9g/%.9g/%.9g/%.9g/%u",i,n->oldPhase,n->phase,n->currentWeight,n->goalWeight,n->cycle);
 }
 printf(" 166=%.9g\n",r->nodes[166].phase);fflush(stdout);
}
static void Command61(void){
 C1GARecord*r=cod1GenericActors;
 GscActorAnimationRequest q=SARequest(0,282,.7f);float args[3]={.7f,.1f,1};
 q.method=GSC_ACTOR_ANIMATION_UPDATE_PRONE;q.animation[1]=SARequest(0,284,.7f).animation[0];
 memcpy(q.scalar_bits,args,12);Save61();entries58=writes=0;
 CHECK(r->tick==level.previousTime&&r->tick+50==level.time);
 CHECK(ActorProneInvoke(&q,saError,sizeof(saError),Current58,NULL));Show61("early");Stats61();
 CHECK(entries58==1&&writes==3&&r->revision==prior61.revision+1&&r->tick==prior61.tick);
 Check61(0);
}
static void Clock61(uint64_t gen){
 C1GARecord*r=cod1GenericActors;
 int resume=-1;
 gscFrameCursor.nativeStage=NATIVE_COURSE;Save61();
 CHECK(!G_Cod1ActorFaceFrameBegin(&ref61,level.time,gen+1,Current58,NULL));Check61(1);
 CHECK(G_Cod1ActorFaceFrameBegin(&ref61,level.time,gen,Current58,NULL));Show61("begin");
 CHECK(r->revision==prior61.revision+1&&r->tick==level.time&&cod1FaceFrames[0].open);
 Check61(0);Save61();
 calls61=0;stop61=2;
 CHECK(!G_Cod1ActorFaceFrameStep(&ref61,level.time,gen,&resume,Gate61,NULL)&&calls61==2&&resume==-1);
 Check61(1);
 CHECK(G_Cod1ActorFaceFrameStep(&ref61,level.time,gen,&resume,Current58,NULL));Show61("step");
 CHECK(!resume&&!cod1FaceFrames[0].open&&cod1FaceFrames[0].done&&!cod1FaceFrames[0].count);
 CHECK(r->revision==prior61.revision+1&&r->tick==level.time);Check61(0);
 Save61();resume=-1;
 CHECK(!G_Cod1ActorFaceFrameStep(&ref61,level.time,gen,&resume,Current58,NULL)&&resume==-1);Check61(1);
}
int main(void){
 SourceAssets();World59(0);ref61=cod1Actors[0].owner;
 for(unsigned i=0;i<C1GA_COUNT;i++)if(cod1LocoResources.metadata[i])
  cod1LocoResources.frequency[i]=cod1LocoResources.metadata[i]->frequency;
 memset(hits61,0,sizeof(hits61));memset(reset61,0,sizeof(reset61));Show61("initial");
 Command61();Clock61(3);
 Save61();writes=0;
 CHECK(ActorProneFrame(&ref61,level.time,Current58,NULL));Show61("frame1");
 Check61(1);CHECK(!traces58&&!writes);
 level.previousTime=level.time;level.time+=50;level.framenum++;
 querySession.last_host_ms=level.time;querySession.logical_ms+=50;
 queryFrame.host_now_ms=querySession.logical_ms;queryFrame.frame_generation++;
 gscFrameCursor.generation++;gscFrameCursor.nativeStage=NATIVE_TRIGGERS;
 Command61();Clock61(4);
 Save61();entries58=writes=0;deny57=1;
 CHECK(!ActorProneFrame(&ref61,level.time,Current58,NULL));Show61("refused");Stats61();CHECK(entries58==1&&writes==3&&traces58);Check61(1);
 entries58=writes=0;deny57=0;
 CHECK(ActorProneFrame(&ref61,level.time,Current58,NULL));Show61("frame2");Stats61();Check61(0);
 CHECK(entries58==1&&writes==3&&cod1GenericActors[0].revision==prior61.revision+1);
 CHECK(cod1Actors[0].nativeData.actor.proneTick==level.time);
 CHECK(cod1GenericActors[0].nodes[282].goalWeight==1&&cod1GenericActors[0].nodes[284].goalWeight==0);
 Save61();entries58=writes=0;unsigned traces=traces58;
 CHECK(ActorProneFrame(&ref61,level.time,Current58,NULL));Check61(1);
 CHECK(!entries58&&!writes&&traces58==traces);
 puts("A61 PASS");return 0;
}
