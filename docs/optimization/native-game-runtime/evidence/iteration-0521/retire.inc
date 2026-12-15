/* GAME 3E940. On slot retirement only the matching reference is lost.
 * A missing target leaves the active flag and last offset intact. */
static GscVehicleRow *GscVehicleRetireReferences(const GscEntityRef *ref){
    GscVehicleRow *owner=NULL;int i,k;
    for(i=0;i<32;++i){
        GscVehicleRow *r=gscVehicles+i;
        if(!r->present)continue;
        if(GscVehicleRef(&r->owner,ref))owner=r;
        for(k=0;k<2;k++)if(r->children[k].epoch&&GscVehicleRef(&r->children[k],ref)){
            r->record.soundEntities[k]=2047;
            memset(&r->children[k],0,sizeof(r->children[k]));
            r->childLinked[k]=0;
        }
        if(r->target.epoch&&GscVehicleRef(&r->target,ref)){
            r->record.targetEntity=2047;
            memset(&r->target,0,sizeof(r->target));
        }
    }
    return owner;
}
