/* Inside G_Cod1NodeGraphPlanActorPath after the successful kernel and
 * its existing current check. No new borrow, trace or callback here. */
 if(plan.result.goalQueries==1 && cod1GraphPrepared->records &&
    cod1GraphPrepared->count==1057 && cod1GraphStaged->count==1057 &&
    cod1RouteGraph.revision==call.pin.revision &&
    cod1RouteGraph.view.count==1057 && cod1RouteGraph.view.records &&
    cod1RouteGraph.view.tree==cod1GraphStaged->tree &&
    cod1RouteGraph.view.tree && cod1RouteGraph.view.tree->count==1057 &&
    cod1RouteGraph.view.tree->order &&
    !memcmp(value.request.goal,cod1GraphPrepared->records+996*116+0x38,12)){
  const C1DPGraphCandidate*g=cod1GraphStaged;
  const C1PNGraph*v=&cod1RouteGraph.view;
  m13Count=3;
  for(unsigned j=0;j<3;j++){
   unsigned id=995+j;
   const unsigned char*b=cod1GraphPrepared->records+id*116;
   unsigned k=g->authoredToPhysical?C1NQU16(g->authoredToPhysical+2*id):65535;
   m13[j].index=k;
   m13[j].reason=g->m13Reason[j];
   m13[j].beforeType=C1NQU32(b+0x24);
   m13[j].beforeFlags=C1NQU16(b+0x2a);
   m13[j].beforeZ=C1NQFloat(b+0x40);
   if(C1NQU16(b+0x28)!=id || k>=g->count || !g->records)continue;
   const unsigned char*r=v->records+k*116;
   const unsigned char*s=g->records+k*116;
   m13[j].back=C1NQU16(r+0x28)==id && C1NQU16(s+0x28)==id;
   if(!m13[j].back)continue;
   m13[j].same=!memcmp(r+0x24,s+0x24,8)&&!memcmp(r+0x38,s+0x38,12);
   for(unsigned u=0;u<v->count;u++)m13[j].inTree+=v->tree->order[u]==k;
   m13[j].kind=C1NQU32(r+0x24);
   m13[j].flags=C1NQU16(r+0x2a);
   m13[j].active=C1NQU16(r+0x20);
   memcpy(m13[j].xyz,r+0x38,12);
  }
 }
