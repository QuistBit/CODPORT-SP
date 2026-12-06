#define main unused_factory_regression_main
#include "factory_frame_test.c"
#undef main
static void model_setup(void){pose_setup(0);gscFactoryTurretBusy=0;fixture_entity_phase(1000,1);gscFactoryTurrets[0].handler=12;firstThinkMode=0;poseCalls=traceCalls=0;}
static void quiet_update(void){GscTurretFactoryRow expected=gscFactoryTurrets[0];C1TU14Projection p;
 check(C1TU14_Update(&expected.record,expected.controls,1000,&expected.record,&p)&&!p.loopSound&&!p.stopEventSound&&!p.notifyStateChange,"unchanged qualified kernel is clock-free comparison oracle");
 memcpy(expected.controls,p.controls,12);expected.due=p.nextThink;expected.frameStamped=1;expected.frameNumber=1;expected.frameTime=1000;expected.frameResult=1;
 G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);
 check(!fixtureFatal&&!memcmp(&expected,gscFactoryTurrets,sizeof(expected))&&!poseCalls&&!traceCalls,"actual quiet model entity frame matches existing kernel and leaves topology/row/controls coherent without invented pose work");cases++;
}
int main(void){int i,refused;uint32_t nan=0x7fc00000;GscTurretFactoryRow before;
 for(i=0;i<8;i++){model_setup();gscFactoryTurrets[0].controls[0]=45;gscFactoryTurrets[0].controls[1]=20;gscFactoryTurrets[0].controls[2]=5;
  switch(i){case 0:break;case 1:gscFactoryTurrets[0].controls[0]=-80;gscFactoryTurrets[0].controls[1]=-40;gscFactoryTurrets[0].controls[2]=-8;break;
  case 2:gscFactoryTurrets[0].controls[0]=179;gscFactoryTurrets[0].controls[1]=-179;gscFactoryTurrets[0].controls[2]=2;gscFactoryTurrets[0].record.restPitch=-170;break;
  case 3:gscFactoryTurrets[0].record.flags=0x1303;break;case 4:gscFactoryTurrets[0].record.flags=0x1203;gscFactoryTurrets[0].record.pitchLimit=-5;break;
  case 5:gscFactoryTurrets[0].record.flags=0x1603;gscFactoryTurrets[0].record.pitchLimit=-20;break;
  case 6:gscFactoryTurrets[0].record.flags=0x48;gscFactoryTurrets[0].record.state=0;gscFactoryTurrets[0].record.previousTarget=71;break;
  case 7:gscFactoryTurrets[0].record.soundMsec=100;gscFactoryTurrets[0].record.loopSound=gscFactoryTurrets[0].record.stopSound=0;break;}
  quiet_update();
 }
 model_setup();gscFactoryTurrets[0].due=1100;before=gscFactoryTurrets[0];G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);check(!fixtureFatal&&gscFactoryTurrets[0].due==1100&&!memcmp(&before.record,&gscFactoryTurrets[0].record,sizeof(before.record))&&!poseCalls&&!traceCalls,"future modeled row does no native work");cases++;
 model_setup();quiet_update();before=gscFactoryTurrets[0];G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);check(!fixtureFatal&&!memcmp(&before,gscFactoryTurrets,sizeof(before))&&!poseCalls&&!traceCalls,"quiet modeled step executes only once per frame");cases++;
 for(i=0;i<16;i++){model_setup();switch(i){
  case 0:gscFactoryTurrets[0].record.soundMsec=100;gscFactoryTurrets[0].record.loopSound=13;break;
  case 1:gscFactoryTurrets[0].record.soundMsec=50;gscFactoryTurrets[0].record.loopSound=13;gscFactoryTurrets[0].record.stopSound=14;break;
  case 2:gscFactoryTurrets[0].record.soundMsec=50;gscFactoryTurrets[0].record.loopSound=0;gscFactoryTurrets[0].record.stopSound=14;break;
  case 3:gscFactoryTurrets[0].record.flags=0;gscFactoryTurrets[0].record.state=1;break;
  case 4:gscFactoryTurrets[0].record.flags=2;break;case 5:gscFactoryTurrets[0].record.targetEntity=128;break;
  case 6:memcpy(&gscFactoryTurrets[0].controls[0],&nan,4);break;case 7:memcpy(&gscFactoryTurrets[0].record.restPitch,&nan,4);break;
  case 8:gscFactoryTurrets[0].dobj=0;break;case 9:gscFactoryTurrets[0].topology.topologySerial=0;break;
  case 10:g_entities[MAX_CLIENTS].s.loopSound=1;break;case 11:GscItemMapBindingCancel();break;
  case 12:view.last_host_ms++;break;case 13:view.busy=1;break;case 14:g_entities[MAX_CLIENTS].tagParent=g_entities+MAX_CLIENTS+1;break;case 15:g_entities[MAX_CLIENTS].physicsObject=qtrue;break;
  }
  before=gscFactoryTurrets[0];if(i<14){G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);refused=fixtureFatal==1;}else refused=G_Cod1TurretFactoryEntityFrame(g_entities+MAX_CLIENTS)==0;
  check(refused&&!poseCalls&&!traceCalls&&!fixtureDonor,"audio/notify/unsupported owner domain remains an explicit owned refusal");
  if(i==3)check(gscFactoryTurrets[0].due==1050&&gscFactoryTurrets[0].record.state==1,"real notify unavailable retains native scheduling/idle prefix and old state");else check(gscFactoryTurrets[0].due==before.due&&!memcmp(&gscFactoryTurrets[0].record,&before.record,sizeof(before.record))&&!memcmp(gscFactoryTurrets[0].controls,before.controls,12),"unsupported effect is not discarded or silently advanced");cases++;
 }
 printf("MODEL_STEADY_RESULT cases=%d passed control=0 actual_constructor=1 genuine_GAME=0\n",cases);return 0;
}
