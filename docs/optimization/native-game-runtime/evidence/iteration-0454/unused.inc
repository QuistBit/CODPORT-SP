/* Deliberately unreachable dependencies of other movement profiles. */
vmCvar_t g_soldierChargeTime,g_engineerChargeTime;
int Q_strcasecmp(char *a,char *b){abort();}
int cod_check_jump(cod_jump_land *s){abort();}
int cod_crash_land(cod_jump_land *s,float *h){abort();}
void QDECL Com_Printf(const char *fmt,...){abort();}
float BG_AnimGetFootstepGap(playerState_t *ps,float speed){abort();}
int BG_AnimScriptAnimation(playerState_t *ps,aistateEnum_t s,scriptAnimMoveTypes_t mt,qboolean c){abort();}
int BG_AnimScriptEvent(playerState_t *ps,scriptAnimEventTypes_t et,qboolean c,qboolean f){abort();}
void BG_UpdateConditionValue(int player,int cond,int value,qboolean convert){abort();}
void BG_AnimUpdatePlayerStateConditions(pmove_t *m){abort();}
qboolean PM_SlideMove(qboolean g){abort();}
void PM_StepSlideMove(qboolean g){abort();}
