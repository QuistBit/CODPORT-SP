/* Native common event contract from E0151; real GAME owner/worker/publication.
 * Actual gentity/playerState layouts and extracted unchanged function body.
 * Session/ENGINE/metadata/VFS/model leaves remain authored. No audio ACK. */
#include "loop_projection_adapted.inc"
static unsigned producer_contract(void){
 static gentity_t entity,expected;static gclient_t client,cb;
 const uint32_t seqs[]={0,1,3,4,5,255,256,257,0x7fffffffu,0x80000000u,0xfffffffeu,0xffffffffu};
 unsigned mode,k,j,count=0;
 for(mode=0;mode<2;mode++)for(k=0;k<12;k++)for(j=0;j<4;j++){
  uint32_t sequence=seqs[k],code=j?0xacu+j*256u:0,parm=j==3?0xffffffffu:13+j*256u,slot=sequence&3u,next=sequence+1u,clock=seqs[(k+j)%12];
  memset(&entity,0xa5,sizeof(entity));memset(&client,0x5a,sizeof(client));entity.client=mode?&client:NULL;
  memcpy(&entity.s.eventSequence,&sequence,4);memcpy(&client.ps.eventSequence,&sequence,4);memcpy(&level.time,&clock,4);expected=entity;cb=client;
  G_Cod1AddEvent(&entity,(int)code,(int)parm);expected.eventTime=level.time;expected.r.eventTime=level.time;
  if(mode){cb.ps.events[slot]=(int)(code&255u);cb.ps.eventParms[slot]=(int)(parm&255u);memcpy(&cb.ps.eventSequence,&next,4);}
  else{expected.s.events[slot]=(int)(code&255u);expected.s.eventParms[slot]=(int)(parm&255u);memcpy(&expected.s.eventSequence,&next,4);}
  check(!memcmp(&entity,&expected,sizeof(entity))&&!memcmp(&client,&cb,sizeof(client)),"common native producer matches original typed ring/byte/wrap/time contract and every other field");++count;
 }
 return count;
}
static void cooldown_world(int modeled){loop_world(modeled);gscFactoryTurrets[0].record.soundMsec=50;gscFactoryTurrets[0].record.stopSound=14;strcpy(gscSoundIndices[14],"native_cooldown");}
int main(int argc,char**argv){unsigned count,k;int modeled,groups=0,n;uint32_t seqs[]={255,256,0x7fffffffu,0x80000000u,0xfffffffeu,0xffffffffu};c1neRequest_t q;gentity_t body;GscTurretFactoryRow row;
 if(argc==2&&!strcmp(argv[1],"factory"))return unused_factory_regression_main();
 check(!RetainedLoopMain(),"retained loop/entity matrix with only now-supported cooldown expectation changed");check(cases==85,"retained entity matrix count");count=producer_contract();
 for(modeled=0;modeled<2;modeled++)for(k=0;k<6;k++){
  uint32_t next=seqs[k]+1;unsigned slot=seqs[k]&3u;cooldown_world(modeled);memcpy(&g_entities[MAX_CLIENTS].s.eventSequence,seqs+k,4);routed();
  check(!fixtureFatal&&nativeEntityPublishes==1&&gscFactoryTurrets[0].record.soundMsec==0&&!gscFactoryTurrets[0].loopAlias&&!g_entities[MAX_CLIENTS].s.loopSound,"native cooldown expiry commits timer/loop/event prefix and actual publication");
  check(!memcmp(&g_entities[MAX_CLIENTS].s.eventSequence,&next,4)&&g_entities[MAX_CLIENTS].s.events[slot]==0xac&&g_entities[MAX_CLIENTS].s.eventParms[slot]==14&&g_entities[MAX_CLIENTS].eventTime==1000&&g_entities[MAX_CLIENTS].r.eventTime==1000&&!memcmp(&nativeEntityLast.state,&g_entities[MAX_CLIENTS].s,sizeof(entityState_t)),"actual common alias event/full32 source reaches existing allocation publisher exactly");
  if(modeled)check(!poseCalls&&!traceCalls,"cooldown steady adds no pose/trace work");
  row=gscFactoryTurrets[0];body=g_entities[MAX_CLIENTS];n=nativeEntityPublishes;routed();check(!memcmp(&row,gscFactoryTurrets,sizeof(row))&&!memcmp(&body,g_entities+MAX_CLIENTS,sizeof(body))&&nativeEntityPublishes==n,"same-frame duplicate never emits or publishes twice");
  q=nativeEntityLast;q.operation=C1NE_CURRENT;g_frameSliceStage=G_FRAME_CLOSED;check(G_Cod1TurretFactorySoundCurrent(&q,sizeof(q)),"closed-frame query accepts exact cooldown source");
  fixture_entity_phase(1050,2);routed();check(!fixtureFatal&&!memcmp(&g_entities[MAX_CLIENTS].s.eventSequence,&next,4)&&g_entities[MAX_CLIENTS].eventTime==1000&&nativeEntityPublishes==n+1,"next idle tick republishes source without replaying cooldown");++groups;
 }
 cooldown_world(0);gscSoundIndices[14][0]=0;routed();check(fixtureFatal==1&&!nativeEntityPublishes&&gscFactoryTurrets[0].record.soundMsec==50&&!g_entities[MAX_CLIENTS].s.eventSequence,"missing native cooldown alias refuses before timer/event prefix");++groups;
 cooldown_world(0);memset(gscSoundIndices[14],'x',128);routed();check(fixtureFatal==1&&!nativeEntityPublishes&&!g_entities[MAX_CLIENTS].s.eventSequence,"unterminated cooldown alias safely refuses");++groups;
 cooldown_world(0);nativeEntityFault=1;routed();check(fixtureFatal==1&&gscFactoryTurrets[0].frameResult==-1&&gscFactoryTurrets[0].record.soundMsec==0&&g_entities[MAX_CLIENTS].s.eventSequence==1&&g_entities[MAX_CLIENTS].s.events[0]==0xac,"late publication failure retains already-emitted native common prefix");n=nativeEntityPublishes;check(!G_Cod1TurretFactoryEntityFrame(g_entities+MAX_CLIENTS)&&nativeEntityPublishes==n&&g_entities[MAX_CLIENTS].s.eventSequence==1,"failed same-frame attempt never retries event");++groups;
 cooldown_world(0);nativeEntityFault=3;routed();check(fixtureFatal==1&&nativeEntityRetires==1&&g_entities[MAX_CLIENTS].s.eventSequence==1,"post-publication slot generation revocation compensates exact old owner without event rollback");++groups;
 cooldown_world(1);gscFactoryTurrets[0].record.flags=0;gscFactoryTurrets[0].record.state=1;routed();check(fixtureFatal==1&&gscFactoryTurrets[0].record.state==1&&gscFactoryTurrets[0].record.soundMsec==0&&gscFactoryTurrets[0].due==1050&&g_entities[MAX_CLIENTS].s.eventSequence==1&&!nativeEntityPublishes,"unavailable actual notify retains cooldown/scheduling/idle prefix before refusal and no final state overwrite");++groups;
 cooldown_world(0);ownerFault=104;routed();check(fixtureFatal==1&&!g_entities[MAX_CLIENTS].s.eventSequence&&g_entities[MAX_CLIENTS].health==777&&!nativeEntityPublishes,"revoked owner before worker leaves replacement event state untouched");++groups;
 cooldown_world(0);gscFactoryTurrets[0].record.soundMsec=100;routed();check(!fixtureFatal&&g_entities[MAX_CLIENTS].s.loopSound==13&&!g_entities[MAX_CLIENTS].s.eventSequence,"positive sound timer refresh does not prematurely emit cooldown");++groups;
 check(count==96&&groups==19,"bounded producer/cooldown matrix complete");printf("COOLDOWN_RESULT producer_cases=%u groups=%d factory=162 entity=85 loop=16 passed\n",count,groups);return 0;
}
