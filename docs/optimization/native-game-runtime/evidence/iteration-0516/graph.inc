#include "cod1_gsc/stance-profile.h"
#include "../qcommon/cod1_actor_path_stance14.h"
/* The path stores PHYSICAL indices. Never translate them via the authored
 * registry or borrow an idle planning pin from a running script. */
static int StanceGraphOwner(const R243StanceRequest*q,uint64_t id,uint64_t receipt,int physical,
 uint64_t revision,GscMapExecutionCertificate map){
 return cod1GraphBusy&&!cod1GraphCancelled&&cod1GraphPublished&&!cod1GraphWorld&&
  receipt&&receipt==cod1GraphReceipt&&revision&&revision==cod1GraphTopologyRevision&&
  cod1GraphStaged&&cod1GraphStaged->records&&cod1GraphPrepared&&cod1GraphPrepared->sessionId==id&&
  cod1GraphPrepared->registryEpoch==cod1NodeEpoch&&cod1GraphPrepared->scripts&&
  cod1GraphPrepared->count==(unsigned)cod1NodeCount&&cod1GraphPrepared->count<=2048&&
  cod1GraphStaged->count==cod1GraphPrepared->count&&
  (physical==-1||(unsigned)physical<cod1GraphStaged->count)&&
  cod1GraphResource.incarnation>cod1NodeRetiredResource&&
  !memcmp(&cod1GraphResource,&cod1NodeResource,sizeof(cod1GraphResource))&&
  Cod1NodePreparedOwner(map.receipt)&&R243StanceGraphBound(q,id,receipt,Cod1GraphSessionRetire,map,0)&&
  G_Cod1StanceNodeCurrent(q,receipt,physical);
}
int G_Cod1NodeGraphStance(const R243StanceRequest*q,uint64_t receipt,int physical){
 uint64_t id,revision=cod1GraphTopologyRevision;
 GscMapExecutionCertificate map={cod1NodeEpoch,Cod1NodeScriptMapCurrent};
 cod1NavigationResource_t resource=cod1GraphResource;
 int mask=-1;
 if(cod1GraphBusy||cod1NodeBusy||!cod1GraphPrepared||!q||!G_Cod1StanceNodeCurrent(q,receipt,physical))return -1;
 id=cod1GraphPrepared->sessionId;cod1GraphBusy=1;
 if(StanceGraphOwner(q,id,receipt,physical,revision,map)&&
    R243StanceGraphBound(q,id,receipt,Cod1GraphSessionRetire,map,1)&&
    StanceGraphOwner(q,id,receipt,physical,revision,map)&&
    R243StanceSessionCurrent(q,level.time)&&StanceGraphOwner(q,id,receipt,physical,revision,map)&&
    Cod1GraphResourceCurrent(&resource)&&StanceGraphOwner(q,id,receipt,physical,revision,map))
  mask=physical==-1?7:(int)C1APS14_NodeMask(C1NAV14_SortU16(cod1GraphStaged->records+116*physical+0x2a));
 if(cod1GraphCancelled){mask=-1;Cod1GraphRelease();}
 cod1GraphBusy=0;return mask;
}
