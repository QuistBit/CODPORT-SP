#ifndef G_COD1_CONTACT_WORLD_H
#define G_COD1_CONTACT_WORLD_H
/* GAME-only. Only a genuine controller can deliver touch. The older
 * entry still proves an empty pair and never sends notifications. */
typedef int(*C1CWNotify)(void*,const GscEntityRef*,int(*)(void*),void*);
int G_Cod1MapActorContacts(const cod1ActorLease_t*,unsigned,int(*)(void*),void*,C1CWNotify);
int G_Cod1MapEmptyContacts(const cod1ActorLease_t*,unsigned,int(*)(void*),void*);
/* GAME-only snapshot for a live item or a queued weapon drop.
 * The effect of this row is restricted to that contact query. */
typedef struct {
 uint64_t selection,serial,registry,model,revision;
 GscEntityRef parent;
 uint32_t first,next;
 int index,weapon,named,tag;
 float local[12];
 char name[128];
 struct { unsigned queue,definition;int clip,reserve,owner,until,serverId,evictionDue; } drop;
} C1CWItem;
int G_Cod1ContactDropRead(const GscEntityRef*,C1CWItem*);
int G_Cod1ContactItemRead(const GscEntityRef*,C1CWItem*);
/* Navigation only. A refusal clears the entire value. Every successful
 * live item has both a nonzero selection and a nonzero item serial. */
C1CWItem G_Cod1ContactItemValue(GscEntityRef);
#endif
