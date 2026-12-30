#include "../cod1_gsc/animtime-profile.h"
static int GscMapReceiverScope(const cod1ActorBankOwner_t*b,GscMapExecutionCertificate map){
 return b&&b->program&&b->id&&b->epoch==map.receipt&&gscTestSession&&gscTestId==b->id&&
  gscVehicleFramesSelected&&!gscTestStopRequested&&!gscTestPreparingEarly&&
  gscTestEarlyProgram.prepared&&gscTestEarlyProgram.consumed&&!gscTestEarlyProgram.cancelled&&
  gscTestEarlyProgram.epoch==b->epoch&&gscTestEarlyProgram.id==b->id&&gscTestEarlyProgram.receipt==b->early;
}
Cod1TimeView G_Cod1MapTimeView(const cod1ActorBankOwner_t*b,const Cod1TimeRead*r,int finish,uint32_t bits){
 const GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 Cod1TimeView none={0};
 if(!GscMapReceiverScope(b,map)||!r||!r->request||r->request->program!=b->program)return none;
 return Cod1SessionTimeView(gscTestSession,b->id,b->early,map,G_Cod1ActorPresenceHost(),r,finish,bits);
}
