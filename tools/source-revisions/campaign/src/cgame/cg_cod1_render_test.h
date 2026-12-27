/* Private CGAME test range hooks. No new traps or protocol fields. */
#ifndef CG_COD1_RENDER_TEST_H
#define CG_COD1_RENDER_TEST_H
extern qboolean cg_renderTestActive;
void CG_RenderTestStart(void);
void CG_RenderTestStop(void);
void CG_RenderTestControls(void);
void CG_RenderTestView(void);
void CG_RenderTestScene(void);
void CG_RenderTestLabel(float x,float y,const char *text,float scale);
const char *CG_RenderTestHudSample(int slot,int log);
void CG_RenderTestOverlay(void);
#endif
