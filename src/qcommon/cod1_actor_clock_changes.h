#ifndef COD1_ACTOR_CLOCK_CHANGES_H
#define COD1_ACTOR_CLOCK_CHANGES_H
#include "cod1_actor_flagged_leaf14.h"

/* A frame clock can change numeric node fields and notify cursors. Collect
 * only changed slots until the final owner callback has returned. Names,
 * generations, command ownership and the tree allocation stay with the actor. */
#define C1_CLOCK_MAX_NODES 4096u
typedef struct {
 unsigned short ordinal;
 unsigned char nodeChanged, flagChanged;
 c1atl14Node_t node;
 c1afl14State_t flag;
} c1ClockEdit_t;

typedef struct {
 unsigned short index[C1_CLOCK_MAX_NODES]; /* entry index + 1 */
 unsigned count, capacity;
 c1ClockEdit_t *entries;
 c1ClockEdit_t local[16];
} c1ClockChanges_t;

/* Zero-initialize before use. Each ordinal obtains at most one entry. */
static c1ClockEdit_t *C1ClockEdit(c1ClockChanges_t *changes,unsigned ordinal){
 c1ClockEdit_t *entry;
 if(ordinal>=C1_CLOCK_MAX_NODES)return NULL;
 if(changes->index[ordinal])return changes->entries+changes->index[ordinal]-1;
 if(!changes->entries){changes->entries=changes->local;changes->capacity=sizeof(changes->local)/sizeof(*entry);}
 if(changes->count==changes->capacity){
  unsigned capacity=changes->capacity*2;
  c1ClockEdit_t *grown;
  if(capacity>C1_CLOCK_MAX_NODES)return NULL;
  if(changes->entries==changes->local){
   grown=malloc(capacity*sizeof(*grown));
   if(grown)memcpy(grown,changes->entries,changes->count*sizeof(*grown));
  }else grown=realloc(changes->entries,capacity*sizeof(*grown));
  if(!grown)return NULL;
  changes->entries=grown;changes->capacity=capacity;
 }
 entry=changes->entries+changes->count++;
 changes->index[ordinal]=(unsigned short)changes->count;
 entry->ordinal=(unsigned short)ordinal;entry->nodeChanged=entry->flagChanged=0;
 return entry;
}
static const c1atl14Node_t *C1ClockNode(const c1ClockChanges_t *changes,const c1atl14Node_t *nodes,unsigned i){
 unsigned slot=changes?changes->index[i]:0;
 return slot&&changes->entries[slot-1].nodeChanged?&changes->entries[slot-1].node:nodes+i;
}
static const c1afl14State_t *C1ClockFlag(const c1ClockChanges_t *changes,const c1afl14State_t *flags,unsigned i){
 unsigned slot=changes?changes->index[i]:0;
 return slot&&changes->entries[slot-1].flagChanged?&changes->entries[slot-1].flag:flags+i;
}
static int C1ClockWriteNode(c1ClockChanges_t *changes,c1atl14Node_t *nodes,unsigned i,const c1atl14Node_t *value){
 c1ClockEdit_t *entry;
 if(!changes){nodes[i]=*value;return 1;}
 if(!memcmp(C1ClockNode(changes,nodes,i),value,sizeof(*value)))return 1;
 entry=C1ClockEdit(changes,i);if(!entry)return 0;
 entry->node=*value;entry->nodeChanged=1;return 1;
}
static int C1ClockWriteFlag(c1ClockChanges_t *changes,c1afl14State_t *flags,unsigned i,const c1afl14State_t *value){
 c1ClockEdit_t *entry;
 if(!changes){flags[i]=*value;return 1;}
 if(!memcmp(C1ClockFlag(changes,flags,i),value,sizeof(*value)))return 1;
 entry=C1ClockEdit(changes,i);if(!entry)return 0;
 entry->flag=*value;entry->flagChanged=1;return 1;
}
/* Inside the non-reentrant commit section, the same operation installs or
 * rolls back the proposal. It never allocates or dereferences old owners. */
static void C1ClockExchange(c1ClockChanges_t *changes,c1atl14Node_t *nodes,c1afl14State_t *flags){
 unsigned k;
 for(k=0;k<changes->count;k++){
  c1ClockEdit_t *entry=changes->entries+k;unsigned i=entry->ordinal;
  if(entry->nodeChanged){c1atl14Node_t old=nodes[i];nodes[i]=entry->node;entry->node=old;}
  if(entry->flagChanged){c1afl14State_t old=flags[i];flags[i]=entry->flag;entry->flag=old;}
 }
}
static void C1ClockDispose(c1ClockChanges_t *changes){
 if(changes->entries!=changes->local)free(changes->entries);
}
#endif
