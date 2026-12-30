#ifndef CL_COD1_MODE_H
#define CL_COD1_MODE_H
/* Private client input entry points. No VM or usercmd layout changes. */
qboolean CL_Cod1ModeMap(void);
qboolean CL_Cod1ModePulse(void);
qboolean CL_Cod1ModeButton(int key,qboolean down,unsigned time,const char *binding);
void CL_Cod1ModeStop(void);
#endif
