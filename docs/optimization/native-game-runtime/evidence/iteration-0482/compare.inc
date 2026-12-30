/* Detached arithmetic only. Do not select or publish the stage. */
static unsigned word32(float x){unsigned y;memcpy(&y,&x,4);return y;}
static void compare(cod1ActorRecord_t*a){
    C1GARecord stage={0};
    const c1agt14Definition_t*d=cod1GenericDefinitions;
    const unsigned targets[]={273,273,282,284,273};
    unsigned i,j,k,seen[C1GA_COUNT]={0};
    assert(!cod1GenericActors[0].used&&!cod1ActorXAnim[0].tree.slots);
    a->nativeData.lookat.parameter=120;
    a->nativeData.lookat.yawLimits[0]=a->nativeData.lookat.yawLimits[1]=90;
    assert(ActorGenericFresh(&stage,&lease,ready.instance,ready.space,level.time));
    assert(stage.used&&stage.revision==1&&stage.tick==17050&&stage.notify->ownerIdentity);
    for(i=0;i<C1GA_COUNT;i++)assert(stage.nodes[i].rate==1&&!stage.nodes[i].currentWeight&&stage.notify->flags[i].cursor==-1);
    printf("storage %u %u %u %u %u\n",C1GA_COUNT,(unsigned)sizeof(ActorCloneBlock45),
        (unsigned)(C1GA_COUNT*sizeof(*stage.nodes)),(unsigned)sizeof(*stage.notify),(unsigned)(C1GA_COUNT*sizeof(*stage.names)));
    unsigned map[2][25];
    assert(ActorGenericMGMap(map));
    assert(!ActorLocomotionReady(bank.epoch)&&!ActorLocomotionRoot(273));
    assert(G_Cod1ActorPlacedMapDataCurrent(&bank,ready.declared)&&cod1LocoResources.leaf[273].root);
    assert(ActorGenericActiveAssets(&stage,0,0,map,NULL,bank.epoch,NULL));
    for(i=0;i<5;i++){
        k=targets[i];assert(!d[k].children);
        for(j=k;!seen[j];j=d[j].parent){
            seen[j]=1;
            printf("path %u %u %u %u\n",j,d[j].parent,d[j].children,d[j].flags);
        }
        if(i==1){
            c1atl14Node_t*n=stage.nodes+273;
            n->phase=.25f;n->oldPhase=.125f;n->cycle=4;n->oldCycle=3;
            n->remaining=0;n->currentWeight=1;
        }
        assert(C1AGT14_SetAnim(d,stage.nodes,C1GA_COUNT,k,1,.2f,1,i==4));
        if(i==0){
            C1GARecord other={0};
            assert(!stage.notify->nameCount&&ActorGenericClone(&other,&stage));
            assert(other.nodes!=stage.nodes&&other.notify!=stage.notify&&other.names!=stage.names);
            assert(!memcmp(&stage.lease,&other.lease,sizeof(stage.lease)));
            assert(!memcmp(other.nodes,stage.nodes,C1GA_COUNT*sizeof(*stage.nodes))&&!memcmp(other.notify,stage.notify,sizeof(*stage.notify)));
            assert(!ActorGenericActiveAssets(&stage,0,0,map,NULL,bank.epoch,NULL));
            assert(!ActorGenericActiveAssets(&other,0,0,map,NULL,bank.epoch,NULL));
            assert(other.notify->ownerIdentity==stage.notify->ownerIdentity&&other.runtime==stage.runtime&&other.catalog==stage.catalog);
            printf("detached fresh=1 clone=1 copy=%u bank=1 loco=0 empty=1 weighted=0 cloned=0\n",
                (unsigned)(C1GA_COUNT*sizeof(*stage.nodes)+sizeof(*stage.notify)));
            ActorGenericFreeOwned(&other);
            assert(!other.nodes&&!other.notify&&!other.names);
        }
        for(j=0;j<C1GA_COUNT;j++)if(seen[j]){
            c1atl14Node_t*n=stage.nodes+j;
            printf("sample %u %u %u %u %u %u %u %u %u %u\n",i,j,word32(n->phase),word32(n->oldPhase),
              n->cycle,n->oldCycle,word32(n->remaining),word32(n->goalWeight),word32(n->currentWeight),word32(n->rate));
        }
    }
    assert(!cod1GenericActors[0].used&&!cod1ActorXAnim[0].tree.slots&&!cod1GenericEpoch&&!cod1GenericReceipt);
    ActorGenericFreeOwned(&stage);
    assert(!stage.nodes&&!stage.names&&!stage.notify);
}
