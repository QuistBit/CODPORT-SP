/* Uses the E0361 production sector, bounded callback and fixture topology. */
static vm_t authoredLocationVM, unrelatedLocationVM;
vm_t *currentVM;
static int QDECL LocationMockEntry(int command,...) { (void)command; return 0; }
static int LocationGameDispatch(intptr_t *args) {
    switch (args[0]) {
#define VMA(index) ((void *)(uintptr_t)args[index])
#include "location_dispatch.inc"
#undef VMA
    default:
        return COD1_SPATIAL_INVALID;
    }
}

static void locationGameCases(void) {
    cod1LocationTraceRequest_t query={COD1_LOCATION_TRACE_VERSION,sizeof(query),
        {2.99f,.2f,.2f},{10,.2f,.2f},-1,0x0280e091,{1,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,0,0}};
    cod1LocationTraceResult_t result,untouched;
    intptr_t args[]={G_COD1_LOCATION_TRACE,(intptr_t)&query,(intptr_t)&result};
    unsigned i;
    for (i=0;i<8;++i) {
        init(0x10);
        gvm=currentVM=&authoredLocationVM;
        memset(&authoredLocationVM,0,sizeof(authoredLocationVM));
        authoredLocationVM.dllHandle=(void *)1;
        authoredLocationVM.entryPoint=LocationMockEntry;
        memset(&result,0x5a,sizeof(result));
        memcpy(&untouched,&result,sizeof(untouched));
        args[2]=(intptr_t)&result;
        query.version=COD1_LOCATION_TRACE_VERSION;
        query.bytes=sizeof(query);
        query.owner=-1;
        if (i==1) currentVM=&unrelatedLocationVM;
        if (i==2) authoredLocationVM.dllHandle=NULL;
        if (i==3) query.version=0;
        if (i==4) --query.bytes;
        if (i==5) args[2]=(intptr_t)&query;
        if (i==6) query.owner=MAX_GENTITIES;
        if (i==7) visitMode=VISIT_RESOURCE;
        if (!i) {
            assert(LocationGameDispatch(args)==COD1_SPATIAL_OK && callbacks==1);
            assert(result.version==COD1_LOCATION_TRACE_VERSION && result.bytes==112);
            assert(result.trace.fraction<0 && near(result.trace.endpos[0],2.875f));
            assert(result.part.kind==COD1_LOCATION_SURFACE && result.part.bone==0);
            assert(result.part.actor.slot==ACTOR && result.part.topology==11);
        } else {
            const int expected=(i==1||i==2||i==7)?COD1_SPATIAL_UNAVAILABLE:COD1_SPATIAL_INVALID;
            assert(LocationGameDispatch(args)==expected && callbacks==(i==7?1u:0u));
            assert(!memcmp(&result,&untouched,sizeof(result)));
        }
    }
    puts("PASS native ENGINE location dispatch cases=8 signed_fraction_and_part=1 late_refusal=1");
}
