/* The angle and distance operands are in Actor+374. They need a live
 * route, not a fresh node search, authoring index or stance selection. */
static int Cod1RouteReadOwner(const R243ActorFloatRequest*q,uint64_t id,uint64_t receipt,
 uint64_t revision,GscMapExecutionCertificate map){
 return Cod1PublishedRouteOwner(id,receipt,revision,map)&&
        Cod1ActorFloatGraphBound(q,id,receipt,Cod1GraphSessionRetire,map,0)&&
        G_Cod1ActorFloatPathCurrent(q,receipt,0);
}
int G_Cod1NodeGraphPathRead(const R243ActorFloatRequest*q,uint64_t receipt){
 uint64_t id,revision=cod1GraphTopologyRevision;
 GscMapExecutionCertificate map={cod1NodeEpoch,Cod1NodeScriptMapCurrent};
 cod1NavigationResource_t resource=cod1GraphResource;
 int ok;
 if(cod1GraphBusy||cod1NodeBusy||!cod1GraphPrepared||!q||!G_Cod1ActorFloatPathCurrent(q,receipt,0))return 0;
 id=cod1GraphPrepared->sessionId;cod1GraphBusy=1;
 ok=Cod1RouteReadOwner(q,id,receipt,revision,map)&&
    Cod1ActorFloatGraphBound(q,id,receipt,Cod1GraphSessionRetire,map,1)&&
    Cod1RouteReadOwner(q,id,receipt,revision,map)&&
    Cod1GraphResourceCurrent(&resource)&&Cod1RouteReadOwner(q,id,receipt,revision,map)&&
    G_Cod1ActorFloatPathCurrent(q,receipt,1)&&Cod1RouteReadOwner(q,id,receipt,revision,map);
 if(cod1GraphCancelled){ok=0;Cod1GraphRelease();}
 cod1GraphBusy=0;return ok;
}
