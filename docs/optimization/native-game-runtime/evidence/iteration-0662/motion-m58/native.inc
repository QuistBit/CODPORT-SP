/* Internal GAME read, no permission to dispatch or write through the image. */
M58Native M58ReadNative(M47Identity id,uint64_t stamp){
    M58Native n={0};
    M47Identity live;
    const cod1ActorRecord_t *a;
    if(!stamp||id.outer.slot!=id.subject.slot||
       G_Cod1LinkReadStamp(&id.subject)!=stamp||
       !M47Identify((int)id.outer.slot,(int)id.subject.slot,&live)||
       memcmp(&live,&id,sizeof(live)))return n;
    a=cod1Actors+live.actor;
    memcpy(&n.due,&a->nativeData.entity.cell01a4,4);
    n.handler=a->nativeData.entity.cell01a8;
    n.present=1;
    return n;
}
