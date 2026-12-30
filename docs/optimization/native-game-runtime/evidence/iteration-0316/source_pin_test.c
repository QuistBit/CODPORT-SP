/* Qualify publication-only SourcePose projection on actual resource inputs. */
#include "source_support.inc"
#include "source_pin.inc"

static void CheckSourcePin(const C1GARecord *row, const C1ActorPoseRead316 *input) {
    C1ActorPoseRead316 pin=*input;
    CHECK(ActorPoseReadSourceCurrent(row,&pin));
    ++pin.nativeRevision;
    CHECK(!ActorPoseReadSourceCurrent(row,&pin));
    pin=*input;
    ++pin.sourceRevision;
    CHECK(!ActorPoseReadSourceCurrent(row,&pin));
    pin=*input;
    ++pin.sourceCatalog;
    CHECK(!ActorPoseReadSourceCurrent(row,&pin));
    pin=*input;
    pin.sourceNative=0;
    CHECK(!ActorPoseReadSourceCurrent(row,&pin));
    cod1LocoResources.busy=77;
    CHECK(!ActorPoseReadSourceCurrent(row,input));
    cod1LocoResources.busy=0;
    CHECK(ActorPoseReadSourceCurrent(row,input));
}

int main(void) {
    C1GARecord *row=cod1GenericActors+1;
    C1ActorXAnim *owner=cod1ActorXAnim+1;
    C1ActorPoseRead316 pin={0};
    C1ActorXAnim savedOwner;
    C1GARecord shallow;
    c1asp14Packet_t expected,actual,sentinel;
    c1asp14Decoded_t expectedDecoded,actualDecoded;
    uint64_t savedGraph,nativeRevision;

    SourceAssets();
    SourceWorld(0,0);
    CHECK(ActorSourcePoseCollect(row,&expected,&expectedDecoded));
    CHECK(ActorSourcePoseCollectRead(row,&actual,&actualDecoded,1));
    CHECK(!memcmp(&actual,&expected,sizeof(actual)));
    CHECK(!memcmp(&actualDecoded,&expectedDecoded,sizeof(actualDecoded)));

    SourceWorld(1,1);
    savedGraph=EFWorldState();
    CHECK(!owner->tree.slots&&!ActorXAnimReadRevision(row));
    memset(&sentinel,0x6d,sizeof(sentinel));
    actual=sentinel;
    CHECK(!ActorSourcePoseCollectRead(row,&actual,NULL,1));
    CHECK(!memcmp(&actual,&sentinel,sizeof(actual))&&!owner->tree.slots);
    CHECK(EFWorldState()==savedGraph);

    CHECK(ActorXAnimAcquire(row)==owner);
    nativeRevision=ActorXAnimReadRevision(row);
    CHECK(nativeRevision);
    savedOwner=*owner;
    CHECK(ActorSourcePoseCollectRead(row,&actual,&actualDecoded,1));
    CHECK(!memcmp(&actual,&expected,sizeof(actual)));
    CHECK(!memcmp(&actualDecoded,&expectedDecoded,sizeof(actualDecoded)));
    CHECK(!memcmp(owner,&savedOwner,sizeof(savedOwner)));
    CHECK(ActorXAnimReadRevision(row)==nativeRevision&&EFWorldState()==savedGraph);

    shallow=*row;
    actual=sentinel;
    CHECK(!ActorSourcePoseCollectRead(&shallow,&actual,NULL,1));
    CHECK(!memcmp(&actual,&sentinel,sizeof(actual)));
    pin.header=*row;
    pin.sourceRevision=ActorSourceTagRevision(row->lease.entity.epoch);
    pin.sourceCatalog=cod1GenericReceipt;
    pin.sourceNative=cod1NativeAnimEnabled;
    pin.nativeRevision=nativeRevision;
    CheckSourcePin(row,&pin);
    ++row->revision;
    CHECK(!ActorPoseReadSourceCurrent(row,&pin));
    CHECK(!ActorSourcePoseCollectRead(row,&actual,NULL,1));
    CHECK(!memcmp(&actual,&sentinel,sizeof(actual))&&!memcmp(owner,&savedOwner,sizeof(savedOwner)));
    --row->revision;
    CHECK(EFWorldState()==savedGraph&&ActorPoseReadSourceCurrent(row,&pin));

    ActorFaceTagReset();
    SACleanup();
    C1AGO14_Retire(&cod1GenericSourceOrder);
    C1AFU14_Free(&efBank);
    C1ASB14_Free(&cod1ScriptedResources.bank);
    C1AR14_Free(sourceRoot);
    C1AB14_Free(sourceBody);
    memset(&cod1GenericUnmountedBank,0,sizeof(cod1GenericUnmountedBank));
    for(unsigned i=0;i<5;i++)C1AR14_Free(saRoots[i]);
    free(saATR);
    CHECK(!efLive);
    puts("SOURCE_PIN_RESULT projections=2 equal_dense_sparse=1 rejected_reads=3 rejected_pins=6 tree_preserved=1 tracked_live=0");
    return 0;
}
