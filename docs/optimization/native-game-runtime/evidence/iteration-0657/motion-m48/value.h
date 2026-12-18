/* GAME-private. Place after identity.h. No ownership token leaves the host. */
typedef struct {
    int status,valid,bodyTick,clockActive,clockTick;
    uint64_t clockLease,clockRuntime,clockCatalog;
    uint32_t f4,f8,oldPitch,oldYaw,copy,goal,body;
    uint32_t nextBody,nextPitch,nextYaw;
} M48Value;
M48Value M48Preview(M47Identity,uint64_t);
