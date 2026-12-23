#ifndef G_COD1_TRIGGER_QUEUE_H
#define G_COD1_TRIGGER_QUEUE_H
#include "cod1_gsc/gsc_fixture.h"
#include <string.h>

/* Native GAME43810 / stage1F1C0. Ref stamps retain the port's map epoch;
 * no native entity bytes, VM pointers or borrowed caller payloads are held.
 * The host supplies authority and the existing VM current-bucket operation. */
enum { C1TQ_CAPACITY=256, C1TQ_SLOTS=2048 };
/* Either an allocated source or the map-owned worldspawn. Never give
 * the reserved WORLD slot a generation or expose it as an EntityRef. */
typedef struct { GscEntityRef receiver, source; uint64_t worldEpoch; } C1TQRecord;
typedef struct {
    C1TQRecord records[C1TQ_CAPACITY];
    uint64_t incarnation, epoch, session, frame;
    unsigned count, cursor;
    unsigned char seen[C1TQ_SLOTS], wave;
    int phase, repeat, draining;
} C1TQ;
typedef struct {
    void *user;
    int (*current)(void *);
    int (*live)(void *,const GscEntityRef *);
    int (*notify)(void *,const C1TQRecord *);
    int (*run_current)(void *); /* 0 refusal, 1 complete, 2 suspended */
    int (*expired)(void *);
} C1TQHost;

static void C1TQ_Clear(C1TQ *q) {
    uint64_t next=q->incarnation==UINT64_MAX?UINT64_MAX:q->incarnation+1;
    memset(q,0,sizeof(*q));q->incarnation=next;
}
static int C1TQ_Bind(C1TQ *q,uint64_t epoch,uint64_t session) {
    if(!epoch||!session||q->incarnation==UINT64_MAX)return 0;
    if(q->epoch||q->session)return q->epoch==epoch&&q->session==session;
    C1TQ_Clear(q);q->epoch=epoch;q->session=session;return 1;
}
static int C1TQ_Current(C1TQ *q,const C1TQHost *h,uint64_t stamp) {
    int ok;
    if(!h||!h->current||!h->live||!h->notify||!q->epoch||!q->session||q->incarnation!=stamp)return 0;
    ok=h->current(h->user);
    return ok&&q->incarnation==stamp&&q->epoch&&q->session;
}
static int C1TQ_Ref(const C1TQ *q,const GscEntityRef *r) {
    return r&&r->epoch==q->epoch&&r->generation&&r->slot<C1TQ_SLOTS;
}
static int C1TQ_Offer(C1TQ *q,const GscEntityRef *receiver,const GscEntityRef *source,const C1TQHost *h) {
    C1TQRecord copy={0};
    C1TQHost host;
    uint64_t stamp=q->incarnation;
    int ok;
    if(!h||!C1TQ_Ref(q,receiver)||!C1TQ_Ref(q,source)||q->count>C1TQ_CAPACITY)return 0;
    host=*h;h=&host;
    copy.receiver=*receiver;copy.source=*source;
    if(!C1TQ_Current(q,h,stamp))return 0;
    ok=h->live(h->user,&copy.receiver);
    if(!C1TQ_Current(q,h,stamp)||!ok)return 0;
    ok=h->live(h->user,&copy.source);
    if(!C1TQ_Current(q,h,stamp)||!ok)return 0;
    if(q->count<C1TQ_CAPACITY){q->records[q->count++]=copy;return 1;}
    /* Native capacity overflow notifies immediately; it never evicts an
     * existing activation or starts a nested VM drain. */
    ok=h->notify(h->user,&copy);
    return C1TQ_Current(q,h,stamp)&&ok;
}
/* Only the active script adapter can deliver an overflow inline. There
 * is no recursive Session entry here and a full queue is left intact. */
static int C1TQ_OfferWorld(C1TQ *q,const GscEntityRef *receiver,uint64_t epoch,const C1TQHost *h) {
    C1TQRecord copy={0};
    C1TQHost host;
    uint64_t stamp=q->incarnation;
    if(!h||!epoch||epoch!=q->epoch||!C1TQ_Ref(q,receiver)||q->count>=C1TQ_CAPACITY)return 0;
    host=*h;h=&host;
    copy.receiver=*receiver;copy.worldEpoch=epoch;
    if(!C1TQ_Current(q,h,stamp)||!h->live(h->user,&copy.receiver)||
       !C1TQ_Current(q,h,stamp)||q->epoch!=epoch||q->count>=C1TQ_CAPACITY)return 0;
    q->records[q->count++]=copy;
    return 1;
}
static int C1TQ_Drain(C1TQ *q,uint64_t frame,const C1TQHost *h) {
    C1TQHost host;
    uint64_t stamp=q->incarnation;
    int result=0;
    if(!frame||q->draining||!h||!h->run_current)return 0;
    host=*h;h=&host;
    if(!C1TQ_Current(q,h,stamp))return 0;
    if(q->frame!=frame){
        if(q->phase&&q->phase!=3)return 0;
        q->frame=frame;q->phase=1;q->wave=1;q->cursor=0;q->repeat=0;
        memset(q->seen,0,sizeof(q->seen));
    }
    q->draining=1;
    for(;;){
        if(!C1TQ_Current(q,h,stamp)||q->count>C1TQ_CAPACITY||q->phase<1||q->phase>3)break;
        if(q->phase==3){result=1;break;}
        if(q->phase==1){
            while(q->cursor<q->count){
                C1TQRecord copy=q->records[q->cursor];
                int live,ok;
                if(!C1TQ_Ref(q,&copy.receiver))goto done;
                if(copy.worldEpoch){
                    if(copy.worldEpoch!=q->epoch||copy.source.epoch||copy.source.generation||copy.source.slot)goto done;
                }else if(!C1TQ_Ref(q,&copy.source))goto done;
                live=h->live(h->user,&copy.receiver);
                if(!C1TQ_Current(q,h,stamp))goto done;
                if(live&&!copy.worldEpoch){
                    live=h->live(h->user,&copy.source);
                    if(!C1TQ_Current(q,h,stamp))goto done;
                }
                if(live&&q->seen[copy.receiver.slot]==q->wave){
                    q->repeat=1;++q->cursor;continue;
                }
                if(live){
                    q->seen[copy.receiver.slot]=q->wave;
                    ok=h->notify(h->user,&copy);
                    if(!C1TQ_Current(q,h,stamp)||!ok)goto done;
                }
                /* notify may append. Remove from the actual current end,
                 * retaining native swap-removal rather than FIFO order. */
                if(q->cursor>=q->count||q->count>C1TQ_CAPACITY)goto done;
                q->records[q->cursor]=q->records[--q->count];
            }
            q->phase=2;
        }
        if(q->phase==2){
            int ok=h->run_current(h->user);
            if(!C1TQ_Current(q,h,stamp))break;
            if(ok==2){result=2;break;}
            if(ok!=1)break;
            if(!q->repeat){
                /* Native stage1 clears the queue after its final VM pass.
                 * Repetition is determined by the sweep's duplicate flag,
                 * not by a new count observed after script execution. */
                q->count=0;q->phase=3;result=1;break;
            }
            q->phase=1;q->cursor=0;q->repeat=0;++q->wave;
            if(h->expired){
                int expired=h->expired(h->user);
                if(!C1TQ_Current(q,h,stamp))break;
                if(expired){result=2;break;}
            }
        }
    }
done:
    /* A callback may retire/rebind the queue. Never clear a newer owner's
     * drain guard or cursor while unwinding the previous incarnation. */
    if(q->incarnation==stamp)q->draining=0;
    return result;
}
#endif
