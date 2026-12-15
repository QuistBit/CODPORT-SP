int G_Cod1PathNodeWorldBegin(uint64_t*out){
 return Cod1NodeWorldCapture(out,0);
}
static int Cod1PlacementFence(uint64_t receipt,int enter){
 int i;
 if(!receipt||receipt!=cod1NodeWorldReceipt||!cod1NodeStaging||cod1SpawnTraceBusy)return 0;
 if(enter){
  if(cod1PathWorldPhase||cod1PlacementReceipt||!Cod1PathNodeWorldCurrentImpl(receipt))return 0;
  cod1PathWorldPhase=C1_NODE_PLACING;cod1PlacementReceipt=receipt;
  for(i=0;i<cod1NodeWorldCount;i++){
   const C1SpawnTraceRow*r=cod1NodeWorldRows+i;
   if(r->active&&(r->flags&0x1000u))g_entities[i].r.contents=0;
  }
 }else{
  if(cod1PlacementReceipt!=receipt||cod1PathWorldPhase!=C1_NODE_PLACING)return 0;
  if(!Cod1PathNodeWorldCurrentImpl(receipt))return 0;
  if(!Cod1PlacementRestore()){Cod1PathNodeWorldReset();return 0;}
 }
 return Cod1PathNodeWorldCurrentImpl(receipt);
}
static int Cod1PlacementIdentity(uint64_t receipt){
 return receipt&&receipt==cod1PlacementReceipt&&receipt==cod1NodeWorldReceipt&&
    cod1NodeStaging&&cod1PathWorldPhase==C1_NODE_PLACING&&!level.spawning&&!level.restarted&&
    cod1NodeWorldTime==level.time&&cod1NodeWorldCount==level.num_entities&&
    cod1NodeWorldEpoch==G_Cod1EntityMapEpoch();
}
static int Cod1PlacementTrace(uint64_t receipt,const cod1SpatialTraceQuery_t*input,trace_t*out){
 trace_t result;
 if(!receipt||receipt!=cod1PlacementReceipt||receipt!=cod1NodeWorldReceipt||
    cod1SpawnTraceBusy||!out||Cod1NodeOutputPrivate(out,sizeof(*out))||!Cod1NodeHull(input))return 0;
 if(!Cod1PlacementIdentity(receipt)||!Cod1PathQueryTrace(input,&result,0x00820011u,C1_NODE_MASKED)||
    !Cod1PlacementIdentity(receipt)){
  if(receipt==cod1NodeWorldReceipt)Cod1PathNodeWorldReset();
  return 0;
 }
 *out=result;return 1;
}
