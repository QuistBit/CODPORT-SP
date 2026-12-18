static struct { c1XAnimRow_t face,body; } history[2];
static void install102(unsigned k,C1GARecord*r,unsigned n,const char*name){
 GscActorAnimationRequest q={0};
 int face=n==1660,idx=ActorScriptedIndex(n);
 CHECK(idx>=0&&!!C1ASB14_Body(idx)==!face&&!C1ASB14_Standing(n));
 q.entity=provider.entity;q.runtime_identity=18;q.catalog_identity=22;q.now_ms=level.time;
 bind99(q.animation,n);strcpy(q.notify,name);
 q.scalar_bits[0]=q.scalar_bits[2]=0x3f800000u;q.scalar_bits[1]=0x3e4ccccdu;
 q.method=face?GSC_ACTOR_ANIMATION_FLAGGED_RESTART:GSC_ACTOR_ANIMATION_SET;
 CHECK(!r->notify->flags[n].token&&r->notify->flags[n].cursor==-1);
 if(face){
  r->nodes[n].phase=r->nodes[n].oldPhase=1;
  q.method=GSC_ACTOR_ANIMATION_SET;
  CHECK(!(k?ActorScriptedMutate(r,&q):OldActorScriptedMutate(r,&q)));
  CHECK(!r->notify->serial&&!r->notify->flags[n].token);
  q.method=GSC_ACTOR_ANIMATION_FLAGGED_RESTART;
 }
 CHECK(k?ActorScriptedMutate(r,&q):OldActorScriptedMutate(r,&q));
 CHECK(r->notify->generation[n]==(face?1:2)&&r->notify->flags[n].token==n+1);
 CHECK(!r->notify->flags[n].cursor&&!r->nodes[n].phase&&!r->nodes[n].oldPhase);
 CHECK(!strcmp(ActorGenericName(r,n),name));
}
static void first102(unsigned k,C1GARecord*r,unsigned n,C1ActorXAnim*owner){
 C1FaceFrame*f=cod1FaceFrames+1,next;
 float dt;unsigned j,ord[2]={1660,n};
 CHECK(C1ANM14_Valid(cod1LocoResources.metadata[1660])&&cod1LocoResources.metadata[1660]->count==2);
 for(j=0;j<2;j++){
  const c1XAnimRow_t *row=C1XAnimGet(&owner->tree,ord[j]);
  CHECK(row&&row->flag.token==ord[j]+1&&row->registrationGeneration==(j?3:1));
  CHECK(!row->flag.cursor&&!row->server.phase&&row->server.goalWeight==1);
 }
 cod1FaceFrameOperation=NULL;
 level.framenum=1;level.previousTime=level.time;level.time+=50;
 CHECK(ActorFrameCadence(f,level.time,48)&&ActorGenericDt(50,&dt));
 ActorFaceFrameRead(&provider.entity,level.time,valid,&frame);
 next=*f;next.frame=48;next.gameFrame=1;next.open=1;next.done=0;next.tick=level.time;
 CHECK(ActorXAnimRunFrame(&frame,&next,dt,0));
 ActorFaceFrameLeave(&frame);
 ActorFaceFrameRead(&provider.entity,level.time,valid,&frame);
 next=*f;CHECK(ActorXAnimRunFrame(&frame,&next,dt,1));
 ActorFaceFrameLeave(&frame);
 CHECK(f->done&&!f->open&&!f->count);
 for(j=0;j<2;j++){
  const c1XAnimRow_t *row=C1XAnimGet(&owner->tree,ord[j]);
  CHECK(row&&row->flag.token==ord[j]+1&&row->registrationGeneration==(j?3:1));
  CHECK(row->server.phase>0&&row->server.currentWeight>0&&!row->flag.cursor);
  if(j)history[k].body=*row;else history[k].face=*row;
 }
 level.time=17050;level.framenum=level.previousTime=0;
}
