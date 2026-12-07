#include "prior_entity.inc"
static void loop_world(int modeled){if(modeled){pose_setup(0);gscFactoryTurretBusy=0;fixture_entity_phase(1000,1);poseCalls=traceCalls=0;}else entity_setup();
 gscFactoryTurrets[0].handler=12;gscFactoryTurrets[0].record.flags=1;gscFactoryTurrets[0].record.soundMsec=150;gscFactoryTurrets[0].record.loopSound=13;gscFactoryTurrets[0].record.stopSound=0;strcpy(gscSoundIndices[13],"native_loop");nativeEntityFault=nativeEntityPublishes=nativeEntityRetires=0;
}
int main(void){int modeled,checks=0,before;c1neRequest_t q;GscTurretFactoryRow saved;
 check(!PriorEntityMain(),"retained actual entity/query regressions");
 for(modeled=0;modeled<2;modeled++){
  loop_world(modeled);routed();check(!fixtureFatal&&gscFactoryTurrets[0].record.soundMsec==100&&gscFactoryTurrets[0].loopAlias==13&&g_entities[MAX_CLIENTS].s.loopSound==13&&nativeEntityLast.state.loopSound==13&&nativeEntityPublishes==1&&GscTurretFactoryBody(gscFactoryTurrets),"native loop prefix publishes exact byte under real allocation");checks++;
  if(modeled)check(!poseCalls&&!traceCalls,"steady loop adds no pose/trace work");
  fixture_entity_phase(1050,2);routed();check(!fixtureFatal&&gscFactoryTurrets[0].record.soundMsec==50&&gscFactoryTurrets[0].loopAlias==13&&nativeEntityLast.state.loopSound==13,"loop refresh preserves alias next tick");checks++;
  saved=gscFactoryTurrets[0];before=nativeEntityPublishes;routed();check(!memcmp(&saved,gscFactoryTurrets,sizeof(saved))&&nativeEntityPublishes==before,"same-frame repeat cannot advance sound timer or republish");checks++;
  fixture_entity_phase(1100,3);routed();check(gscFactoryTurrets[0].record.soundMsec==0&&nativeEntityLast.state.loopSound==13,"native expiry without cooldown keeps alias for this step");checks++;
  fixture_entity_phase(1150,4);routed();check(!fixtureFatal&&!gscFactoryTurrets[0].loopAlias&&!g_entities[MAX_CLIENTS].s.loopSound&&!nativeEntityLast.state.loopSound,"following step projects actual loop clear");checks++;
 }
 loop_world(0);routed();q=nativeEntityLast;q.operation=C1NE_CURRENT;g_frameSliceStage=G_FRAME_CLOSED;check(G_Cod1TurretFactorySoundCurrent(&q,sizeof(q)),"closed-frame live owner query accepts actual projected alias");g_entities[MAX_CLIENTS].s.loopSound=14;q.state.loopSound=14;check(!G_Cod1TurretFactorySoundCurrent(&q,sizeof(q)),"copied entity state cannot forge owner loop alias");checks++;
 loop_world(0);gscSoundIndices[13][0]=0;routed();check(fixtureFatal==1&&gscFactoryTurrets[0].record.soundMsec==150&&!gscFactoryTurrets[0].loopAlias&&!nativeEntityPublishes,"unregistered alias refuses before timer/loop stores");checks++;
 loop_world(0);memset(gscSoundIndices[13],'x',128);routed();check(fixtureFatal==1&&!nativeEntityPublishes&&gscFactoryTurrets[0].record.soundMsec==150,"unterminated alias refuses safely");checks++;
 loop_world(0);nativeEntityFault=1;routed();check(fixtureFatal==1&&gscFactoryTurrets[0].record.soundMsec==100&&gscFactoryTurrets[0].loopAlias==13&&g_entities[MAX_CLIENTS].s.loopSound==13&&gscFactoryTurrets[0].frameResult==-1,"later publication refusal retains native loop/timer prefix and failed owner stamp");before=nativeEntityPublishes;check(!G_Cod1TurretFactoryEntityFrame(g_entities+MAX_CLIENTS)&&nativeEntityPublishes==before&&gscFactoryTurrets[0].record.soundMsec==100,"failed same-frame attempt never retries prefix");checks++;
 loop_world(0);nativeEntityFault=2;routed();check(fixtureFatal==1&&nativeEntityRetires==1&&g_entities[MAX_CLIENTS].s.loopSound==13,"callback retirement compensates exact allocation without rolling back loop prefix");checks++;
 loop_world(0);gscFactoryTurrets[0].record.soundMsec=50;gscFactoryTurrets[0].record.stopSound=14;strcpy(gscSoundIndices[14],"native_cooldown");routed();check(fixtureFatal==1&&!nativeEntityPublishes&&gscFactoryTurrets[0].record.soundMsec==50&&!gscFactoryTurrets[0].loopAlias,"cooldown event remains refused, never dropped or treated as mixer stop");checks++;
 printf("LOOP_PROJECTION_RESULT groups=%d passed original_entity_cases=%d\n",checks,cases);check(checks==16,"complete bounded loop cases");return 0;
}
