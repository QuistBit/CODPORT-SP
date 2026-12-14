#include "../g_cod1_gsc_test.h"
/* Retail GAME 33B50 / 33A80. Keep the 0..31 ordinal in the owner's
 * record. The existing port reserves wire 0 and 255. H: disambiguates
 * composed messages from the older, uncomposed L: key namespace. */
enum { C1_HINT_TRIGGER=1, C1_HINT_ACTOR=2, C1_HINT_COUNT=32 };
typedef struct {
    GscEntityRef owner;
    uint64_t serial;
    int kind;
} C1HintIdentity;
static int HintIdentify(const GscEntityRef *q,C1HintIdentity *out){
    cod1ActorLease_t lease;
    if(!q||!q->epoch||q->slot>=MAX_GENTITIES||!EntityValidate(NULL,q)||
       q->epoch!=G_Cod1EntityMapEpoch()||level.spawning||level.restarted||!ActorMapAvailable())return 0;
    out->owner=*q;
    if(G_Cod1TriggerUseEligible(g_entities+q->slot)){
        out->kind=C1_HINT_TRIGGER;out->serial=0;
        return G_Cod1EntitySameAllocation(q);
    }
    if(!ActorPoseLease(q,&lease)||!lease.serial||!ActorLeaseValid(&lease))return 0;
    out->kind=C1_HINT_ACTOR;out->serial=lease.serial;
    return 1;
}
static int HintReadWire(const GscEntityRef *q,const cod1HintOwner_t *row){
    C1HintIdentity live;
    if(!row->kind||row->index<0||row->index>=C1_HINT_COUNT||
       !G_Cod1GscTestUseSelectionActive()||!HintIdentify(q,&live)||
       live.kind!=row->kind||live.serial!=row->serial)return 0;
    return row->index+1;
}
typedef struct {
    C1HintIdentity owner;
    const GscHintRequest *input;
    GscHintRequest saved;
    int frame;
    int (*current)(void *);
    void *context;
} C1HintCall;
static int HintStable(const C1HintCall *l){
    C1HintIdentity live;
    return !cod1HintCancelled&&cod1HintBusy&&level.time==l->saved.now_ms&&
        level.framenum==l->frame&&!memcmp(l->input,&l->saved,sizeof(l->saved))&&
        HintIdentify(&l->saved.owner,&live)&&live.kind==l->owner.kind&&live.serial==l->owner.serial;
}
static int HintCurrent(const C1HintCall *l){
    return HintStable(l)&&l->current(l->context)==1&&HintStable(l);
}
static int HintStore(void *unused,const GscHintRequest *input,char *error,size_t cap,
                     int (*current)(void *),void *context){
    C1HintCall l={0};
    cod1HintOwner_t row={0};
    char actual[MAX_STRING_CHARS+1],wire[MAX_STRING_CHARS];
    const char *end;
    int ok=0,index;
    size_t i;
    (void)unused;
    if(cod1HintBusy){cod1HintCancelled=1;return 0;}
    if(!input||!current||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap))return 0;
    cod1HintBusy=1;cod1HintCancelled=0;
    l.input=input;l.saved=*input;l.frame=level.framenum;l.current=current;l.context=context;
    if(!HintIdentify(&l.saved.owner,&l.owner)||!HintCurrent(&l))goto done;
    end=memchr(l.saved.message,0,sizeof(l.saved.message));
    if(!end||l.saved.clear!=!l.saved.message[0])goto done;
    if(!l.saved.clear){
        size_t length=(size_t)(end-l.saved.message);
        if(length+3>sizeof(wire))goto done;
        for(i=0;i<length;i++){
            unsigned char c=(unsigned char)l.saved.message[i];
            if(c=='"'||c>126||(c<32&&c!=20&&c!=21))goto done;
        }
        wire[0]='H';wire[1]=':';
        memcpy(wire+2,l.saved.message,length+1);
        for(index=0;index<C1_HINT_COUNT;index++){
            int slot=CS_COD1_SCRIPT_HINTS+1+index;
            trap_GetConfigstring(slot,actual,sizeof(actual));
            if(!HintCurrent(&l)||!memchr(actual,0,sizeof(actual)))goto done;
            if(!actual[0]){
                trap_SetConfigstring(slot,wire);
                if(!HintCurrent(&l))goto done;
                trap_GetConfigstring(slot,actual,sizeof(actual));
                if(!HintCurrent(&l)||!memchr(actual,0,sizeof(actual))||strcmp(actual,wire))goto done;
                break;
            }
            if(actual[0]!='H'||actual[1]!=':')goto done;
            if(!strcmp(actual,wire))break;
        }
        if(index==C1_HINT_COUNT)goto done;
        row.owner=l.owner.owner;row.kind=l.owner.kind;row.serial=l.owner.serial;row.index=index;
    }
    if(!HintCurrent(&l))goto done;
    if(cod1HintMap!=l.saved.owner.epoch){
        memset(cod1HintOwners,0,sizeof(cod1HintOwners));
        cod1HintMap=l.saved.owner.epoch;cod1HintNext=1;
    }
    cod1HintOwners[l.saved.owner.slot]=row;
    ok=1;
done:
    cod1HintBusy=0;
    if(!ok)EntityError(error,cap,"invalid hint receiver, context, message or configstring pool");
    return ok;
}
const GscHintHost *G_Cod1HintHost(void){
    static const GscHintHost host={NULL,HintStore};
    return &host;
}
