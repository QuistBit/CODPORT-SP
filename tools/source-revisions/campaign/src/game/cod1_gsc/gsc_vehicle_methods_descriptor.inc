/* A control-only host does not register queries. Keep freeVehicle behind
 * the independent delete transaction capability. */
static int vehicle_method_kind(int d){
 return d>=2201&&d<=2200+GSC_VEHICLE_FIRE?d-2200:0;
}
static int vehicle_method_read(int d){
 int k=vehicle_method_kind(d);
 return k==GSC_VEHICLE_SPEED_MPH||k==GSC_VEHICLE_WHEEL_SURFACE||k==GSC_VEHICLE_GET_OWNER;
}
static int vehicle_method_descriptor(const GscProgram*g,const char*name){
 static const char*names[]={"attachPath","startPath","setWaitNode","setWaitSpeed","setSpeed","resumeSpeed",
 "startEngineSound","stopEngineSound","setTurretTargetVec","setTurretTargetEnt","clearTurretTarget","freeVehicle",
 "getSpeedMPH","getWheelSurface","setSwitchNode","joltBody",
 "makeVehicleUsable","makeVehicleUnusable","getVehicleOwner","fireTurret"};
 if(!g->vehicle_methods_selected)return -1;
 for(int k=1;k<=GSC_VEHICLE_FIRE;k++){
  if(k==GSC_VEHICLE_FIRE&&!g->magicbullet_selected)continue;
  if(vehicle_method_read(2200+k)&&!g->vehicle_reads_selected)continue;
  if(k==GSC_VEHICLE_CONVERT&&!g->delete_transactions_selected)continue;
  if(callable_name_equal(g,name,names[k-1]))return 2200+k;
 }
 return -1;
}
