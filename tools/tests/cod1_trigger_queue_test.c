#include "../../src/game/g_cod1_trigger_queue.h"
#include <stdio.h>
#include <stdlib.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
typedef struct {
 C1TQ q;
 uint32_t generations[C1TQ_SLOTS];
 unsigned notified[1024],notes,waves;
 int action,pause,deadline,current;
 C1TQHost host;
} Test;
static GscEntityRef ref(unsigned slot){GscEntityRef r={1,slot,1};return r;}
static int current(void *u){return ((Test*)u)->current;}
static int live(void *u,const GscEntityRef *r){Test*t=u;return r->epoch==1&&r->slot<C1TQ_SLOTS&&r->generation==t->generations[r->slot];}
static int notify(void *u,const C1TQRecord *r){
 Test*t=u;CHECK(t->notes<1024);t->notified[t->notes++]=r->receiver.slot;
 if(t->action==1){GscEntityRef a=ref(4),b=ref(9);t->action=0;CHECK(C1TQ_Offer(&t->q,&a,&b,&t->host));}
 if(t->action==2){t->action=0;C1TQ_Clear(&t->q);CHECK(C1TQ_Bind(&t->q,2,2));}
 if(t->action==3){t->action=0;CHECK(C1TQ_Drain(&t->q,1,&t->host)==0);}
 return 1;
}
static int run(void *u){
 Test*t=u;++t->waves;
 if(t->pause){t->pause=0;return 2;}
 if(t->action==4){GscEntityRef a=ref(4),b=ref(9);t->action=0;CHECK(C1TQ_Offer(&t->q,&a,&b,&t->host));}
 return 1;
}
static int expired(void *u){Test*t=u;int result=t->deadline;t->deadline=0;return result;}
static void start(Test*t){unsigned i;memset(t,0,sizeof(*t));for(i=0;i<C1TQ_SLOTS;i++)t->generations[i]=1;t->current=1;t->host=(C1TQHost){t,current,live,notify,run,expired};CHECK(C1TQ_Bind(&t->q,1,1));}
static void offer(Test*t,unsigned slot){GscEntityRef a=ref(slot),b=ref(9);CHECK(C1TQ_Offer(&t->q,&a,&b,&t->host));}
int main(void){
 Test t;unsigned i;
 /* Native swap-remove order, not a FIFO. */
 start(&t);offer(&t,1);offer(&t,2);offer(&t,3);CHECK(C1TQ_Drain(&t.q,1,&t.host)==1);CHECK(t.notes==3&&t.notified[0]==1&&t.notified[1]==3&&t.notified[2]==2&&t.waves==1);
 /* Duplicate receiver waits for a new VM wave. Byte-tag rollover at the
  * maximum duplicate count retains every activation. */
 start(&t);for(i=0;i<256;i++)offer(&t,1);CHECK(C1TQ_Drain(&t.q,1,&t.host)==1);CHECK(t.notes==256&&t.waves==256&&!t.q.count);
 /* Full capacity delivers directly without modifying queued records. */
 start(&t);for(i=0;i<256;i++)offer(&t,1);offer(&t,2);CHECK(t.q.count==256&&t.notes==1&&t.notified[0]==2);CHECK(C1TQ_Drain(&t.q,1,&t.host)==1&&t.notes==257);
 /* Both participants' generations are checked at actual delivery. */
 start(&t);offer(&t,1);t.generations[1]++;CHECK(C1TQ_Drain(&t.q,1,&t.host)==1&&t.notes==0);
 start(&t);offer(&t,1);t.generations[9]++;CHECK(C1TQ_Drain(&t.q,1,&t.host)==1&&t.notes==0);
 /* Yield in current VM does not resubmit committed notifications. */
 start(&t);offer(&t,1);offer(&t,1);t.pause=1;CHECK(C1TQ_Drain(&t.q,1,&t.host)==2&&t.notes==1);CHECK(!t.q.draining&&t.q.phase==2);CHECK(C1TQ_Drain(&t.q,1,&t.host)==1&&t.notes==2&&t.waves==3);
 /* Deadline after a completed wave retains the duplicate for resume. */
 start(&t);offer(&t,1);offer(&t,1);t.deadline=1;CHECK(C1TQ_Drain(&t.q,1,&t.host)==2&&t.notes==1);CHECK(C1TQ_Drain(&t.q,1,&t.host)==1&&t.notes==2&&t.waves==2);
 /* A notifying callback can append; removal uses the current end. */
 start(&t);offer(&t,1);t.action=1;CHECK(C1TQ_Drain(&t.q,1,&t.host)==1&&t.notes==2&&t.notified[1]==4);
 /* Retirement/rebind cannot be overwritten by the old stack's cleanup. */
 start(&t);offer(&t,1);t.action=2;CHECK(C1TQ_Drain(&t.q,1,&t.host)==0);CHECK(t.q.epoch==2&&t.q.session==2&&!t.q.count&&!t.q.draining);
 /* Refuse nested drain, keeping the outer transaction valid. */
 start(&t);offer(&t,1);t.action=3;CHECK(C1TQ_Drain(&t.q,1,&t.host)==1&&t.notes==1);
 /* Original final-wave clear is controlled by its duplicate flag. New
  * records from the final current-VM call do not create an extra wave. */
 start(&t);offer(&t,1);t.action=4;CHECK(C1TQ_Drain(&t.q,1,&t.host)==1&&t.notes==1&&t.waves==1&&!t.q.count);
 /* A later physical frame receives newly captured activations once. */
 offer(&t,2);CHECK(C1TQ_Drain(&t.q,2,&t.host)==1&&t.notes==2&&t.waves==2);CHECK(C1TQ_Drain(&t.q,2,&t.host)==1&&t.waves==2);
 /* Epoch, malformed references, lost owner and unfinished-frame guards. */
 start(&t);{GscEntityRef a=ref(1),b=ref(9);a.epoch=2;CHECK(!C1TQ_Offer(&t.q,&a,&b,&t.host));a=ref(C1TQ_SLOTS);CHECK(!C1TQ_Offer(&t.q,&a,&b,&t.host));}t.current=0;CHECK(!C1TQ_Drain(&t.q,1,&t.host));
 start(&t);offer(&t,1);t.pause=1;CHECK(C1TQ_Drain(&t.q,1,&t.host)==2);CHECK(!C1TQ_Drain(&t.q,2,&t.host));CHECK(C1TQ_Drain(&t.q,1,&t.host)==1);
 puts("PASS native trigger queue ordering/lifetime/resume/overflow");return 0;
}
