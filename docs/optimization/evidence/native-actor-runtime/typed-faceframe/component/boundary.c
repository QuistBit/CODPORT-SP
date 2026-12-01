/* Run all the archived public callback cases, then the actual private
 * value-based acquisition and receipt delivery on the same GAME fixture. */
#define main previous_cases
#include "face-fixture.c"
#undef main
typedef enum { C1_FRAME_REFUSED=-1,C1_FRAME_DONE=0,C1_FRAME_RESUME=1 } C1FaceStepResult;
static C1FaceStepResult expected;
static C1FaceStepResult ActorFaceFrameStepRead(C1FaceFrameCall*c,uint64_t generation){
    assert(generation==9);
    if(!c)return C1_FRAME_REFUSED;
    ActorFaceFrameLeave(c);return expected;
}
#include "step-entry.inc"

int main(void) {
    C1FaceFrameCall *c;
    Control q;
    enum Action actions[]={REFUSE,FRAME,ACTOR,ENTITY,LEASE,REVISION,FACE_REV,SCRIPT_REV,
                           EPOCH,TIME,SPAWN,RESTART,FACE_READY,SCRIPT_READY,CANCEL,RESET,
                           REPLACE,IDENTITY,RECYCLE};
    unsigned i;
    assert(previous_cases()==0);
    setup();q=(Control){NONE};
    bufferChecks=0;
    c=ActorFaceFrameRead(&input,100,current,&q);
    assert(c && c->borrowed==&input && bufferChecks);
    ActorFaceFrameLeave(c);destroy();
    setup();q=(Control){NONE};
    bufferChecks=0;
    c=ActorFaceFrameReadValue(input,100,current,&q);
    assert(c && !c->borrowed && c->tree==cod1GenericActors && !bufferChecks);
    ActorFaceFrameLeave(c);destroy();
    setup();q=(Control){NONE};
    forcedPrivate=&input;assert(!ActorFaceFrameRead(&input,100,current,&q) && !callbackCalls);
    forcedPrivate=NULL;destroy();
    {
        int resume;
        setup();q=(Control){NONE};resume=37;forcedPrivate=&resume;
        assert(!G_Cod1ActorFaceFrameStep(&input,100,9,&resume,current,&q));
        assert(resume==37 && !callbackCalls && !providerCalls);
        forcedPrivate=NULL;
        assert(!G_Cod1ActorFaceFrameStep(&input,100,9,(int*)(void*)&input,current,&q));
        assert(!callbackCalls && !providerCalls);destroy();
        for(int code=-1;code<=1;++code){
            setup();q=(Control){NONE};resume=37;bufferChecks=0;expected=(C1FaceStepResult)code;
            assert(G_Cod1ActorFaceFrameStep(&input,100,9,&resume,current,&q)==(code>=0));
            assert(resume==(code<0?37:code) && bufferChecks==1);destroy();
        }
    }

    for(i=0;i<sizeof(actions)/sizeof(actions[0]);++i){
        setup();q=(Control){actions[i],2};
        c=ActorFaceFrameReadValue(input,100,current,&q);assert(c);
        assert(!ActorFaceFrameReadCurrent(c));
        ActorFaceFrameLeave(c);destroy();
    }
    setup();q=(Control){BORROWED,1};
    assert(!ActorFaceFrameRead(&input,100,current,&q));destroy();
    setup();q=(Control){BORROWED,1};
    c=ActorFaceFrameReadValue(input,100,current,&q);
    assert(c && input.generation!=c->owner.generation);
    ActorFaceFrameLeave(c);destroy();

    setup();q=(Control){NONE};providerOK=0;
    assert(!ActorFaceFrameReadValue(input,100,current,&q) && !callbackCalls);destroy();
    setup();q=(Control){NONE};failAt=allocations+1;
    assert(!ActorFaceFrameReadValue(input,100,current,&q) && !callbackCalls);destroy();
    setup();q=(Control){NONE};
    c=ActorFaceFrameReadValue(input,100,current,&q);
    assert(c && ActorFaceFrameDrainRead(c,9,deliver));
    assert(deliveryCalls==2 && !cod1FaceFrames[0].count);destroy();
    setup();q=(Control){NONE,0,0,0,REPLACE};
    c=ActorFaceFrameReadValue(input,100,current,&q);assert(c);
    assert(!ActorFaceFrameDrainRead(c,9,deliver));
    assert(cod1FaceFrames[0].identity==2 && !cod1FaceFrames[0].poisoned);destroy();
    puts("Typed actor read: public/value provenance, 19 lifecycle fences, allocation, replacement, exactly-once receipts passed");
    return 0;
}
