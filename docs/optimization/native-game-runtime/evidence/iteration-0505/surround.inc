extern void observe_spawn(gentity_t*,uint64_t);
extern void observe_unlink(gentity_t*);
extern void observe_error(const char*);
#define G_Error(x) observe_error(x)
#define ClientSpawn(x) do { uint64_t tx=Cod1PlayerLifeSpawnEntered(x); observe_spawn((x),tx); Cod1PlayerLifeSpawnReturned((x),tx); } while(0)
#define trap_GetUserinfo(n,b,l) ((b)[0]=0)
#define trap_UnlinkEntity(e) observe_unlink(e)
#define ClientUserinfoChanged(n) ((void)0)
#define G_InitSessionData(x,y) ((void)0)
#define G_ReadSessionData(x) ((void)0)
#define G_LogPrintf(...) ((void)0)
#define trap_SendServerCommand(...) ((void)0)
#define CalculateRanks() ((void)0)
#define AICast_ScriptEvent(...) ((void)0)
#define G_TempEntity(...) (g_entities+120)
#define G_Cod1GscTestClientSpawned(e) ((void)0)
#define TossClientItems(e) ((void)0)
#define trap_SetConfigstring(...) ((void)0)
