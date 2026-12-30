/* X43 private observation test. This is not a VM authorization API.
 * All views are zero-initialized, field-normalized copies from the recorder.
 * Use stable identities, NEVER addresses or log output as credentials. */
#ifndef X43_PHASE_H
#define X43_PHASE_H
#include <stdint.h>
#include <string.h>
typedef uint64_t X43U;
typedef struct {
 X43U epoch,slot,allocation,actor,actorIndex,sentient,session,early,program,bank;
 X43U runtime,catalog,treeOwner,init,resources,callback,vm,root,stamp;
 X43U previous,now,gameFrame,source,aux,firstInsertion,otherRows,drainMetadata;
} X43Key;
typedef struct {X43U ordinal,birth,registration,token,name,cursor;} X43Row;
typedef struct {X43U task,serial,stamp,insertion,physical,stored;} X43Queue;
typedef struct {
 X43Key key;
 X43U state,queuedCommand,normal,controller,selection,source,tree,record,projectedTree,projectedRecord;
 X43U task,serial,receipt,nextReceipt,refs,pins,status,waiting,nextInsertion;
 X43Row row;
 X43Queue queue,older;
} X43View;
enum X43Status { X43_NONE, X43_PENDING, X43_EVENT, X43_READY, X43_SLEEP };
enum X43Phase {
 X43_EMPTY,X43_SELECT,X43_ENTRY,X43_SET,X43_RETAIN,X43_PACKET,X43_NOTIFY,
 X43_ACK,X43_CURRENT,X43_TAIL,X43_DRAIN,X43_CLOSED,X43_FAILED
};
typedef struct {
 X43Key key;
 X43U task,serial,controller,selection,tree,record;
 X43Row row;
 X43U changes,noteCount,resume,payload,wakes,deadline,waitName,priorCursor,accepted,metadataPublished;
 X43U currentBefore,currentAfter,step,scope,advancing,hasBudget,executing,failed;
 X43U frameGeneration,logicalMs,frameOpen,physicalBucket;
} X43Proof;
typedef struct X43Guard {
 struct X43Guard *self;
 X43View view;
 X43Proof note;
 unsigned phase,busy;
} X43Guard;
static int x43_reject(X43Guard*g){
 if(g&&g->self==g)g->phase=X43_FAILED;
 return 0;
}
static int x43_initial(X43Guard*g,const X43View*v){
 X43View e={0};
 if(!g||g->self||g->phase||!v)return x43_reject(g);
 g->self=g;
 const X43Key*k=&v->key;
 if(k->drainMetadata>1||!k->epoch||!k->allocation||!k->actor||!k->session||!k->early||!k->program||
    !k->bank||!k->runtime||!k->catalog||!k->treeOwner||!k->init||!k->resources||
    !k->callback||!k->vm||!k->root||!k->stamp||!k->gameFrame||
    k->now>0xffffff||k->now<50||k->previous!=k->now-50||
    (k->source!=1&&k->source!=2)||!k->firstInsertion||k->firstInsertion==UINT64_MAX||
    !v->controller||v->controller>=UINT64_MAX-2||!v->record||!v->tree||
    !v->nextReceipt||v->nextReceipt==UINT64_MAX)return x43_reject(g);
 /* One older row for this bounded fixture. Preserve even logical zero. */
 if(k->otherRows){
  const X43Queue*z=&v->older;
  if(k->otherRows!=1||!z->task||!z->serial||z->stamp!=k->stamp||!z->insertion||
     z->insertion>=k->firstInsertion||z->stored>0xffffff-k->now||
     z->physical!=k->now+z->stored)return x43_reject(g);
  e.older=*z;
 }
 e.key=*k;e.state=4;e.controller=v->controller;e.tree=e.projectedTree=v->tree;
 e.record=e.projectedRecord=v->record;e.nextReceipt=v->nextReceipt;e.nextInsertion=k->firstInsertion;
 if(memcmp(&e,v,sizeof e))return x43_reject(g);
 g->view=e;g->phase=X43_SELECT;
 return 1;
}
/* Split for a synchronous call. Nested entry irrevocably invalidates this trace. */
static int x43_before(X43Guard*g,unsigned phase,const X43View*v){
 if(!g||g->self!=g||g->busy||phase!=g->phase||phase<X43_SELECT||phase>X43_DRAIN||
    !v||memcmp(&g->view,v,sizeof *v))return x43_reject(g);
 g->busy=phase;
 return 1;
}
static int x43_commit_pair(X43View*e,X43U changes){
 if(e->record==UINT64_MAX||(changes&&e->tree==UINT64_MAX))return 0;
 e->projectedRecord=++e->record;
 if(changes)e->projectedTree=++e->tree;
 return 1;
}
static int x43_enqueue(X43View*e,X43U deadline){
 if(e->nextInsertion==UINT64_MAX||deadline<e->key.previous||deadline>0xffffff)return 0;
 e->queue=(X43Queue){e->task,e->serial,e->key.stamp,e->nextInsertion++,deadline,
                     deadline<e->key.now?deadline:deadline-e->key.now};
 return 1;
}
static int x43_after(X43Guard*g,unsigned phase,int ok,const X43Proof*p,const X43View*live){
 if(!g||g->self!=g||!p||!live||phase!=g->phase||phase!=g->busy||ok!=1)return x43_reject(g);
 X43View e=g->view;
 X43Proof expected={0};
 unsigned next=phase+1;
 expected.key=e.key;expected.task=e.task;expected.serial=e.serial;
 expected.currentBefore=expected.currentAfter=1;
 if(phase>=X43_PACKET&&phase<=X43_TAIL){
  if(!p->step||p->step==e.key.callback)return x43_reject(g);
  expected.step=phase==X43_PACKET?p->step:g->note.step;
  expected.scope=expected.advancing=expected.hasBudget=1;
  expected.physicalBucket=e.key.previous;
 }
 expected.controller=e.controller;expected.selection=e.selection;
 expected.tree=e.tree;expected.record=e.record;
 switch(phase){
 case X43_SELECT:
  e.controller+=2;e.selection=1;e.source=e.key.source;
  break;
 case X43_ENTRY:
  if(!p->task||!p->serial||p->task==e.older.task||p->serial==e.older.serial)return x43_reject(g);
  expected.task=e.task=p->task;expected.serial=e.serial=p->serial;
  e.status=X43_PENDING;
  break;
 case X43_SET:
  if(!p->row.ordinal||!p->row.birth||!p->row.registration||!p->row.name||
     !p->row.token||!p->changes||!x43_commit_pair(&e,p->changes))return x43_reject(g);
  expected.changes=p->changes;expected.row=e.row=p->row;
  break;
 case X43_RETAIN:
  if(!p->waitName)return x43_reject(g);
  e.receipt=e.nextReceipt++;e.refs=1;e.status=X43_EVENT;e.waiting=expected.waitName=p->waitName;
  break;
 case X43_PACKET:
  if(!p->payload||!p->changes||!x43_commit_pair(&e,p->changes))return x43_reject(g);
  expected.changes=p->changes;expected.noteCount=1;expected.resume=1;
  expected.priorCursor=e.row.cursor;e.row.cursor=p->row.cursor;expected.row=e.row;expected.payload=p->payload;
  break;
 case X43_NOTIFY:
  expected.row=e.row;expected.payload=g->note.payload;
  expected.wakes=e.waiting==e.row.name;
  if(expected.wakes){
   if(!x43_enqueue(&e,e.key.previous))return x43_reject(g);
   e.status=X43_READY;e.waiting=0;
  }
  break;
 case X43_ACK:
  expected.accepted=1;
  expected.metadataPublished=e.key.drainMetadata;
  if(e.key.drainMetadata&&!x43_commit_pair(&e,0))return x43_reject(g);
  break;
 case X43_CURRENT:
  if(e.status==X43_READY){
   if(p->deadline<=e.key.previous||!x43_enqueue(&e,p->deadline))return x43_reject(g);
   expected.deadline=p->deadline;e.status=X43_SLEEP;
  }else if(e.status!=X43_EVENT)return x43_reject(g);
  break;
 case X43_TAIL:
  if(!x43_commit_pair(&e,p->changes))return x43_reject(g);
  expected.changes=p->changes;
  expected.priorCursor=e.row.cursor;
  if(p->changes)e.row.cursor=p->row.cursor;
  expected.row=e.row;
  break;
 case X43_DRAIN:
  if(e.status==X43_SLEEP&&e.queue.physical<e.key.now){
   if(!p->waitName)return x43_reject(g);
   expected.deadline=e.queue.physical;e.status=X43_EVENT;e.waiting=expected.waitName=p->waitName;
   memset(&e.queue,0,sizeof e.queue);
  }
  break;
 default:return x43_reject(g);
 }
 if(memcmp(&expected,p,sizeof expected)||memcmp(&e,live,sizeof e))return x43_reject(g);
 if(phase==X43_PACKET)g->note=expected;
 g->view=e;g->phase=next;g->busy=0;
 return 1;
}
#endif
