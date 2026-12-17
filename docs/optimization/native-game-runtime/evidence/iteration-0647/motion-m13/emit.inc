 /* Only after successful end and original final checks. Local values only. */
 for(unsigned j=0;j<m13Count;j++){
  G_Printf("[M13] tick=%d receipt=%llu topology=%llu id=%u physical=%u back=%u same=%u tree=%u why1=%u oldType=%u oldFlags=%u oldZ=%.9g type=%u flags=%u active=%u xyz=%.9g,%.9g,%.9g\n",
   value.request.now,(unsigned long long)plan.graphReceipt,
   (unsigned long long)plan.topologyRevision,995+j,m13[j].index,m13[j].back,
   m13[j].same,m13[j].inTree,m13[j].reason,m13[j].beforeType,
   m13[j].beforeFlags,m13[j].beforeZ,m13[j].kind,m13[j].flags,m13[j].active,
   m13[j].xyz[0],m13[j].xyz[1],m13[j].xyz[2]);
 }
