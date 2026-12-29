/* Shared campaign profile, Session owner, declaration and integer checks. */
#include "owner-base.inc"
#include "cod1_program_input.h"
#include <stdarg.h>
#define ID_INLINE __inline
#define QDECL __cdecl
static int (QDECL *syscall)(int arg,...);
enum {G_MILLISECONDS=2};
static int verifiedFaults;
static unsigned textCopies,textChecks;
static int exposedArgument;
static unsigned exposedByte;
static void trap_Error(const char *text){
    assert(!strcmp(text, "campaign program input disagrees with fresh ENGINE controls"));
    ++verifiedFaults;
}
#include "control-gateway.inc"
#include "handoff.inc"
#include "owner-tail.inc"

extern void CacheBegin(int),CacheSave(void),CacheCheck(void),InstallControls(int),EngineWriter(int);
extern int ColdShape(int),CheckOrder(void);
static int requests,old,accounts,consumed,writer,fault,seen,span;
static int server_dispatch(intptr_t *args){
#define VMA(n) ((void *)args[n])
    switch(args[0]){
#include "program_cases.inc"
    default:assert(0);return -1;
    }
#undef VMA
}
static int QDECL dispatch(int arg,...){
    intptr_t args[8]={0};
    va_list ap;
    args[0]=arg;
    if(arg==G_MILLISECONDS){
        assert(!cod1ProgramInput.ready);
        ++seen;
        if(writer==21){
            assert(cod1ProgramInput.nested);
            int before=old;
            assert(GscCampaignProgramCurrent(epoch));
            assert(old==before+1 && !cod1ProgramInput.ready);
        }else if(writer==22){
            G_Cod1ProgramInputEnd();G_Cod1ProgramInputBegin();
            assert(!cod1ProgramInput.open);
            assert(GscCampaignProgramCurrent(epoch));
            G_Cod1ProgramInputEnd();
        }else EngineWriter(writer);
        return 731;
    }
    va_start(ap,arg);
    if(arg==G_COD1_PROGRAM_ACCOUNT){
        ++accounts;
        args[1]=(int)va_arg(ap,unsigned);
        args[2]=(int)va_arg(ap,unsigned);
        consumed+=args[2];
    }else{
        assert(arg==G_COD1_PROGRAM_CONTROLS||arg==G_COD1_PROGRAM_VALUES||arg==G_COD1_PROGRAM_INPUT);
        if(arg==G_COD1_PROGRAM_INPUT)++requests;else ++old;
        for(int i=1;i<=5;i++)args[i]=(intptr_t)va_arg(ap,const char*);
        if(arg!=G_COD1_PROGRAM_CONTROLS){
            if(arg==G_COD1_PROGRAM_INPUT)args[6]=(intptr_t)va_arg(ap,cod1ProgramInput_t*);
            else args[6]=(intptr_t)va_arg(ap,cod1ProgramValues_t*);
            args[7]=va_arg(ap,int);
        }
    }
    va_end(ap);
    int reply=server_dispatch(args);
    if(exposedArgument&&(arg==G_COD1_PROGRAM_INPUT||arg==G_COD1_PROGRAM_VALUES||
                         arg==G_COD1_PROGRAM_CONTROLS)){
        ((unsigned char*)args[exposedArgument])[exposedByte]^=1;
        exposedArgument=0;
    }
    if(arg==G_COD1_PROGRAM_INPUT&&fault){
        switch(fault){
        case 1:dllEntry(dispatch);break;
        case 2:level.num_entities++;break;
        case 3:assert(!GscCampaignProgramCurrent(epoch));break;
        case 4:((cod1ProgramInput_t*)args[6])->live.bytes--;break;
        case 5:valid=0;break;
        case 6:gscTestSession=pool+1;break;
        case 7:G_Cod1AcceptProgramControls(1);break;
        case 8:level.restarted=1;break;
        case 9:gscTestStopRequested=1;break;
        case 10:gscCampaignOwner47.profile=(c1cp47Profile)0;break;
        case 11:return -1;
        case 12:
            /* Synthetic direct callback during the INPUT return, with
             * no new vmMain entry. Today's resolver never does this. */
            assert(reply==C1PI_READ&&!cod1ProgramInput.ready);
            fault=0;writer=3;
            assert(trap_Milliseconds()==731); /* save->integer=66 */
            writer=0;
            break;
        }
    }
    return reply;
}
static void negotiate(int version){
    dllEntry(dispatch);
    assert(!G_Cod1ProgramValuesActive()&&!cod1ProgramInput.accepted);
    assert(G_Cod1AcceptProgramInput(256,514,sizeof(cod1ProgramInput_t))==-1);
    if(!version)return;
    G_Cod1AcceptProgramControls(1);
    assert(G_Cod1AcceptProgramInput(256,514,sizeof(cod1ProgramInput_t))==-1);
    if(version==1)return;
    assert(G_Cod1AcceptProgramValues(256,514,sizeof(cod1ProgramValues_t))==COD1_PROGRAM_VALUES_API);
    if(version==2)return;
    assert(G_Cod1AcceptProgramInput(255,514,sizeof(cod1ProgramInput_t))==-1);
    assert(G_Cod1AcceptProgramInput(256,513,sizeof(cod1ProgramInput_t))==-1);
    assert(G_Cod1AcceptProgramInput(256,514,sizeof(cod1ProgramInput_t)+1)==-1);
    assert(G_Cod1AcceptProgramInput(256,514,sizeof(cod1ProgramInput_t))==COD1_PROGRAM_INPUT_API);
}
static void context(int present,int version){
    negotiate(version);
    useDev=present!=0;
    reset(0);
    gscMapDeveloper.token=19;gscMapDeveloper.session=gscTestSession;
    gscMapDeveloper.enabled=useDev;gscMapDeveloper.epoch=epoch;
    imageChecks=ownerChecks=laneReads=textCopies=textChecks=localReplies=0;
    requests=old=accounts=consumed=writer=fault=seen=0;
    G_Cod1ProgramInputBegin();
}
static void access(int mode){
    writer=mode;int before=seen;
    assert(trap_Milliseconds()==731 && seen==before+1 && !cod1ProgramInput.ready);
    writer=0;
}
static void run(int n,int interleave){
    for(int i=0;i<n;++i){
        if(interleave && i && i%interleave==0)access(0);
        if(i&1)assert(GscMapDeveloperCurrent(19));
        else assert(GscCampaignProgramCurrent(epoch));
    }
    G_Cod1ProgramInputEnd();
    assert(ownerChecks+localReplies==2u*n&&imageChecks==(unsigned)n&&!gscTestEarlyProgram.busy&&!gscTestEarlyProgram.cancelled);
    /* A direct comparison hit must not export or recheck the large
     * declaration. Real imports still validate every exported byte. */
    assert(textCopies==(unsigned)(requests+old)&&textChecks==textCopies);
}
static void sequences(void){
    static const int lengths[]={1,2,3,4,5,6,9,97,1027};
    static const int interleave[]={0,1,2,3,8,47};
    int checked=0;
    for(int d=0;d<3;d++){
        InstallControls(d);
        int linked=ColdShape(d);
        for(unsigned n=0;n<sizeof(lengths)/sizeof(lengths[0]);n++){
            for(unsigned k=0;k<sizeof(interleave)/sizeof(interleave[0]);k++){
                int length=lengths[n];
                CacheBegin(k&1);
                context(d,2);run(length,interleave[k]);
                assert(old==length&&!requests&&!accounts);
                unsigned calls=laneReads;
                CacheSave();
                context(d,3);run(length,interleave[k]);
                assert(!old&&calls==laneReads+localReplies);
                CacheCheck();
                if(!k&&length==1027){
#if defined(COD1_VERIFY_PROGRAM_INPUT) && COD1_VERIFY_PROGRAM_INPUT
                    assert(requests==length && !consumed);
#else
                    if(!d&&!linked)assert(requests==2 && consumed==length-2);
                    if(d==1)assert(requests==1&&!accounts);
                    if(d==2)assert(requests==length&&!accounts);
#endif
                    printf("shape=%d bucket overlap=%d requests=%d closure=%d reused=%d\n",
                           d,linked,requests,accounts,length-requests);
                }
                ++checked;
            }
        }
    }
    printf("PASS %d V2/V3 pairs, all cache bytes, ownership calls and external boundaries\n",checked);
}
static void changes(void){
    InstallControls(1);context(1,3);
    fault=12;
    assert(!GscMapDeveloperCurrent(19));
    assert(seen==1&&!fault&&requests==1&&!cod1ProgramInput.ready);
    G_Cod1ProgramInputEnd();
    EngineWriter(4);
    for(int i=0;i<=3;i++){
        InstallControls(1);context(1,i);
        assert(GscCampaignProgramCurrent(epoch));
        assert(requests==(i==3)&&old==(i==1||i==2));G_Cod1ProgramInputEnd();
    }
    InstallControls(1);context(1,3);
    assert(GscMapDeveloperCurrent(19)&&cod1ProgramInput.ready==2);
    access(7);assert(!GscMapDeveloperCurrent(19)&&!gscTestEarlyProgram.cancelled);
    access(8);assert(GscMapDeveloperCurrent(19));
    access(3);assert(!GscMapDeveloperCurrent(19)&&!gscTestEarlyProgram.cancelled);
    access(4);assert(GscMapDeveloperCurrent(19));
    access(1);assert(!GscMapDeveloperCurrent(19)&&gscTestEarlyProgram.cancelled);
    access(2);G_Cod1ProgramInputEnd();
    for(int negative=0;negative<=3;++negative){
        InstallControls(0);context(0,3);
        assert(GscMapDeveloperCurrent(19)&&GscCampaignProgramCurrent(epoch));
        access((int[]){5,9,11,12}[negative]);
        assert(!GscCampaignProgramCurrent(epoch)&&gscTestEarlyProgram.cancelled);
        if(negative==0)access(6);
        G_Cod1ProgramInputEnd();
    }
    InstallControls(1);context(1,3);
    assert(GscCampaignProgramCurrent(epoch));
    access(13);assert(GscCampaignProgramCurrent(epoch));
    access(14);assert(!GscCampaignProgramCurrent(epoch)&&gscTestEarlyProgram.cancelled);
    G_Cod1ProgramInputEnd();
    InstallControls(1);context(1,3);
    assert(GscCampaignProgramCurrent(epoch));
    access(21);assert(GscCampaignProgramCurrent(epoch)&&requests==2);
    access(22);assert(GscCampaignProgramCurrent(epoch)&&requests==2&&!cod1ProgramInput.open);
    for(flipAt=0;flipAt<sizeof(gscNativeProgram.image);++flipAt){
        context(1,3);assert(GscCampaignProgramCurrent(epoch));
        mutate_seal();assert(!GscCampaignProgramCurrent(epoch)&&!cod1ProgramInput.ready);mutate_seal();
        G_Cod1ProgramInputEnd();
    }
    for(int i=1;i<=11;i++){
        context(1,3);fault=i;
        assert(GscCampaignProgramCurrent(epoch)==(i==11));
        assert(!cod1ProgramInput.ready&&!gscTestEarlyProgram.busy);
        G_Cod1ProgramInputEnd();
    }
    context(1,3);assert(GscCampaignProgramCurrent(epoch)&&cod1ProgramInput.ready==2);
    ++gscTestId;assert(!GscCampaignProgramCurrent(epoch)&&!cod1ProgramInput.ready);--gscTestId;
    assert(GscCampaignProgramCurrent(epoch));
    GscNativeProgramBind();assert(!cod1ProgramInput.ready&&GscCampaignProgramCurrent(epoch));
    G_Cod1ProgramInputEnd();
    EngineWriter(1);G_Cod1ProgramInputBegin();assert(!GscCampaignProgramCurrent(epoch));G_Cod1ProgramInputEnd();
    EngineWriter(2);
    context(1,3);assert(GscCampaignProgramCurrent(epoch));
    cod1ProgramValues_t out={99,66,33},before=out;
    char map[]="pathfinder";
    map[0]='P';
    assert(!G_Cod1ProgramInput("1","0",map,"1","1",&out)&&!memcmp(&out,&before,sizeof(out)));
    assert(requests==2&&!cod1ProgramInput.ready);
    G_Cod1ProgramInputEnd();
    puts("PASS raw pointers, late creation, restart, latch, Session, binding, revocation and callback faults");
}
static void exposed_writes(void){
    int checked=0;
    InstallControls(1);
    for(int version=1;version<=3;++version){
        for(int arg=1;arg<=5;++arg){
            unsigned capacity=arg==5?COD1_PROGRAM_CONTROLS_TREES:MAX_CVAR_VALUE_STRING;
            for(exposedByte=0;exposedByte<capacity;++exposedByte){
                GscProgramText before,after;
                context(1,version);
                assert(GscEarlyTextCopy(&before));
                exposedArgument=arg;
                assert(!GscMapDeveloperCurrent(19)&&!exposedArgument&&!cod1ProgramInput.ready);
                assert(!gscTestEarlyProgram.busy&&GscEarlyTextCopy(&after));
                assert(!memcmp(&before,&after,sizeof(before)));
                G_Cod1ProgramInputEnd();
                ++checked;
            }
        }
    }
    printf("PASS program transfer writes=%d lease=%u text=%u\n",checked,
           (unsigned)sizeof(gscTestEarlyProgram),(unsigned)sizeof(GscProgramText));
}
static void local_boundary(void){
    enum {FAULTS=16};
    unsigned hits=0;
    for(int i=0;i<FAULTS;++i){
        InstallControls(1);context(1,3);
        assert(GscCampaignProgramCurrent(epoch)&&cod1ProgramInput.ready==2);
        unsigned current=ownerChecks,lanes=laneReads;
        cod1ProgramValues_t v={0};
        assert(GscCampaignProgramRead(epoch,&v)&&v.bytes==sizeof(v)&&v.developer==1&&!v.save);
#if defined(COD1_VERIFY_PROGRAM_INPUT) && COD1_VERIFY_PROGRAM_INPUT
        assert(ownerChecks==current+2&&laneReads==lanes+2&&requests==2&&!localReplies);
#else
        assert(ownerChecks==current+1&&laneReads==lanes+1&&requests==1&&localReplies==1);
        assert(cod1ProgramInput.uses==1&&cod1ProgramInput.ready==2);
        ++hits;
#endif
        unsigned readsBefore=localReplies;
        int queryCount=requests;
        switch(i){
        case 0: valid=0;break;
        case 1: ready=0;break;
        case 2: bsp=0;break;
        case 3: gscTestSession=pool+1;break;
        case 4: ++gscTestId;break;
        case 5: ++gscTestEarlyProgram.receipt;break;
        case 6: ++gscTestEarlyProgram.declaration;break;
        case 7: gscTestEarlyProgram.current=custom;break;
        case 8: gscTestEarlyProgram.user=pool;break;
        case 9: ++gscTestEarlyProgram.epoch;break;
        case 10: ++gscCampaignOwner47.epoch;break;
        case 11: gscCampaignOwner47.profile=0;break;
        case 12: gscTestEarlyProgram.cancelled=1;break;
        case 13: gscTestEarlyProgram.busy=1;break;
        case 14: gscTestEarlyProgram.attempted=0;break;
        case 15: gscTestEarlyProgram.consumed=0;break;
        }
        v.bytes=0;
        assert(!GscCampaignProgramRead(epoch,&v)&&!v.bytes&&!cod1ProgramInput.ready);
        assert(requests==queryCount&&readsBefore==localReplies);
        if(i==13)assert(gscTestEarlyProgram.cancelled);
        G_Cod1ProgramInputEnd();
    }
    InstallControls(1);context(1,3);
    assert(GscCampaignProgramCurrent(epoch)&&cod1ProgramInput.ready==2);
    /* Observe must leave a saturated counter and its output alone. */
    cod1ProgramValues_t v={0};
    cod1ProgramInput.uses=~0u;
    assert(!G_Cod1ProgramInputObserve(G_Cod1ProgramInputIdentity(),&v)&&!v.bytes);
    assert(cod1ProgramInput.uses==~0u);
    cod1ProgramInput.uses=0;
    ++cod1ProgramInput.nested;
    assert(!G_Cod1ProgramInputObserve(cod1ProgramInput.identity,&v)&&!v.bytes);
    --cod1ProgramInput.nested;
    G_Cod1ProgramInputEnd();
    printf("PASS program local reads=%u revoked=%d saturation and nested reads\n",hits,FAULTS);
}
static void receipt_lifetime(void){
    cod1ProgramValues_t reply={0};
    uint64_t before,current;
    InstallControls(1);context(1,3);
    assert(!G_Cod1ProgramInputIdentity()&&!G_Cod1ProgramInputObserve(0,&reply));
    assert(GscCampaignProgramCurrent(epoch));
    before=G_Cod1ProgramInputIdentity();assert(before);
    assert(!G_Cod1ProgramInputObserve(before+1,&reply)&&!reply.bytes);
    access(0);assert(!G_Cod1ProgramInputObserve(before,&reply)&&!G_Cod1ProgramInputIdentity());
    /* A direct public read cannot publish the pair on behalf of GAME. */
    assert(G_Cod1ProgramInput("1","0","pathfinder","1","1",&reply)==1);
    current=G_Cod1ProgramInputIdentity();assert(current&&current!=before);
    assert(!G_Cod1ProgramInputObserve(current,&reply));
    G_Cod1ProgramInputCommit();
    assert(!G_Cod1ProgramInputObserve(before,&reply));
    textCopies=textChecks=0;
    assert(GscCampaignProgramCurrent(epoch)&&textCopies==1&&textChecks==1);
    assert(GscCampaignProgramCurrent(epoch));
#if defined(COD1_VERIFY_PROGRAM_INPUT) && COD1_VERIFY_PROGRAM_INPUT
    assert(textCopies==2&&textChecks==2);
#else
    assert(textCopies==1&&textChecks==1);
#endif
    G_Cod1ProgramInputEnd();
    assert(!G_Cod1ProgramInputIdentity()&&!G_Cod1ProgramInputObserve(current,&reply));
    /* No wrap. Once exhausted, content validation and all original guards
     * keep running with the same public V3 packet semantics. Run last. */
    context(1,3);cod1ProgramInputSequence=UINT64_MAX-1;
    assert(GscCampaignProgramCurrent(epoch)&&G_Cod1ProgramInputIdentity()==UINT64_MAX);
    access(0);assert(GscCampaignProgramCurrent(epoch)&&!G_Cod1ProgramInputIdentity());
    assert(!G_Cod1ProgramInputObserve(UINT64_MAX,&reply));
    textCopies=textChecks=0;
    assert(GscCampaignProgramCurrent(epoch)&&textCopies==1&&textChecks==1);
    G_Cod1ProgramInputEnd();
    puts("PASS packet identity, public inputs, commit, import fences and saturation");
}
int main(void){
    printf("PASS controlled order checks=%d\n",CheckOrder());
    sequences();changes();exposed_writes();
    assert(!verifiedFaults);
#if defined(COD1_VERIFY_PROGRAM_INPUT) && COD1_VERIFY_PROGRAM_INPUT
    InstallControls(1);context(1,3);
    assert(GscCampaignProgramCurrent(epoch));
    EngineWriter(7); /* Inject a violation of the synchronous owner contract. */
    assert(!GscCampaignProgramCurrent(epoch) && verifiedFaults==1);
    G_Cod1ProgramInputEnd();EngineWriter(8);
    puts("PASS mismatching fresh ENGINE controls rejected by verifier");
#endif
    local_boundary();
    receipt_lifetime();
    return 0;
}
