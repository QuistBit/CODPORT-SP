#ifndef G_COD1_MAP_CLOCK_H
#define G_COD1_MAP_CLOCK_H
/* The map and Actor translation units own separate parts of the operation.
 * Cross their boundary only through a synchronous, one-use call. Saved
 * cursors contain stable values, never borrowed engine or script pointers. */
#include "../g_cod1_actor_face_frame.h"
typedef struct {
    uint64_t bankGeneration,peer,look,loco,face,scripted;
} C1MCResources;
C1MCResources G_Cod1ActorMapClockResources(void);
typedef struct {
    C1MCResources resources;
    cod1ActorBankOwner_t bank;
    GscEntityClock key;
} C1MCBinding;
typedef struct {
    cod1ActorLease_t lease;
    uint64_t identity;
    /* Body positions are one-based. Only lease.entity identifies a
     * surviving allocation. No former Actor serial is a body lease. */
    unsigned body;
    uint64_t model;
} C1MCPrepared;
enum { C1MC_BODY_CAPACITY=64, C1MC_CAPACITY=COD1_ACTOR_CAPACITY+C1MC_BODY_CAPACITY };
enum { C1MC_PREPARE=1, C1MC_STEP };
enum { C1MC_COMPLETE=3 };
typedef struct {
    C1MCBinding binding;
    uint64_t generation;
    int now,previous,gameFrame,stage,slot;
    C1MCPrepared expected;
} C1MCRequest;
typedef struct {
    C1MCPrepared prepared;
    int found,resume;
} C1MCReply;
typedef struct {
    C1MCRequest q;
    unsigned count,next,controller;
    C1MCPrepared owners[C1MC_CAPACITY];
} C1MCCursor;
int G_Cod1BodyNoteCurrent(const C1MCRequest*,const cod1ActorFaceNote_t*);
int G_Cod1MapBodyPublish(const C1MCRequest*,const C1MCPrepared*);
int G_Cod1MapControllerBegin(const C1MCRequest*,const C1MCPrepared*);
int G_Cod1GscMapPathStepped(const cod1ActorLease_t*,uint64_t,uint64_t);
int G_Cod1GscMapPathPartial(const cod1ActorLease_t*,uint64_t,uint64_t);
int G_Cod1ActorMapClock(const C1MCRequest*,C1MCReply*);
int G_Cod1GscMapClockCurrent(const C1MCRequest*,const C1MCReply*,int);
int G_Cod1GscMapClockDeliver(const C1MCRequest*,const C1MCReply*,const cod1ActorFaceNote_t*);
#endif
