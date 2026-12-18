typedef struct {
    C1MCPrepared row;
    C1FirstSightOwner owner;
    C1ActorSight *source;
    C1FirstSightResult result;
    M59Image before;
    C141Seal seal;
    M59Exchange observed;
    int consumed;
} M61Frame;
/* Owned, synchronous projection only. Never copy to a game record. */
typedef struct {
    C141Seal seal;
    M47Identity id;
    uint64_t stamp,completion;
    cod1ActorLease_t observer,target;
    C1FirstSightResult projected;
    C1ActorEyeCache oldEye;
    c1per14Row_t prior;
    Cod1ObservationTarget oldBinding;
    uint32_t queries;
    unsigned effects;
    int sessionRead;
} M61Fresh;
