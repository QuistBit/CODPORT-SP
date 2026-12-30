#ifndef SV_COD1_SHARED_API_H
#define SV_COD1_SHARED_API_H
/* Include after the server.h belonging to this object's historical cohort. */
extern cvar_t *sv_c1SharedDObj;
qboolean SV_SendClientMessagesForPublish(qboolean capture);
void SV_C1SP_Begin(int message, int time, const clientSnapshot_t *frame);
int SV_C1SP_Open(void);
int SV_C1SP_End(void);
void SV_C1SP_Reset(void);
void SV_C1SP_ResetDraw(void);
void SV_Cod1GameClientThink(int clientNum);
void SV_SetSharedDObjSupport(qboolean supported);
#endif
