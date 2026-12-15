 if(kind>=GSC_VEHICLE_ENGINE_ON){
  /* Read the operands in GAME order. Do not lose the prefix committed
   * before a failed vector getter. The receiver checks precede both. */
  if(kind==GSC_VEHICLE_TARGET_ENTITY){
   if(argc<1||args[0].kind!=V_ENTITY)q.bad=1;
   else q.target=args[0].entity;
  }
  if(!q.bad&&(kind==GSC_VEHICLE_TARGET_VECTOR||kind==GSC_VEHICLE_TARGET_ENTITY)){
   int at=kind==GSC_VEHICLE_TARGET_ENTITY;
   if(argc<=at||args[at].kind!=V_VECTOR)q.bad=2;
   else{
    memcpy(q.point,args[at].vector,sizeof(q.point));
    for(k=0;k<3;k++)if(!isfinite(q.point[k]))q.bad=2;
   }
  }
 }else
