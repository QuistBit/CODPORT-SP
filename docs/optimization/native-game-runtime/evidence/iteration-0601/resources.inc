int G_Cod1GscTestPreparePlacedResources(void){
 int selected=G_Cod1GscFeature47(C1CP47_F_PLACED_STATE);
 /* The map service already selected the VM bucket and inline threads.
  * It owns its own catalog. Never borrow the Training frame or reload a
  * second bank after the early checks have returned. */
 if(gscVehicleFramesSelected&&gsc_session_r243_scripted_init_dependency_selected(gscTestSession)){
  if(selected&&(selected!=1||G_Cod1GscFeature47(C1CP47_F_PLACED_INIT)!=1||
     G_Cod1GscFeature47(C1CP47_F_PLACED_COHORT)!=1||
     !gsc_session_r237_frame_buckets_selected(gscTestSession)||
     !gsc_session_r243_thread_start_selected(gscTestSession)))return 0;
  if(!GscTestEarlyPending()||!GscTestEarlyCurrent()||!GscLoadPlacedBanks()||
     !GscMapActorBankReport(0)||!GscTestEarlyCurrent()||!level.spawning||level.restarted){
   G_Printf("[Actor catalog] early map resources refused\n");return 0;
  }
  return 1;
 }
 if(!selected)return 1;
 return selected==1&&!gscVehicleFramesSelected&&level.spawning&&!level.restarted&&GscTestEarlyPending()&&GscTestEarlyCurrent()&&
  G_Cod1GscFeature47(C1CP47_F_NATIVE_THREADS)==1&&G_Cod1GscFeature47(C1CP47_F_PLACED_INIT)==1&&
  GscLoadPlacedBanks()&&GscTestEarlyCurrent()&&level.spawning&&!level.restarted;
}
