/* GAME-private WIP interface, after g_cod1_entity_host.h. */
typedef struct {
    GscEntityRef outer,subject;
    uint64_t serial,identity,task,runtime,catalog,revision,row,tree,program,bank;
    unsigned actor,sentient;
    int now,previous,frame;
} M47Identity;
/* -1 checks before the queue callback, >=0 checks its actual occupied slot. */
int M47Identify(int cursor,int slot,M47Identity *result);
