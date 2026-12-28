/* Private CGAME test range hooks. No new traps or protocol fields. */
#ifndef CG_COD1_RENDER_TEST_H
#define CG_COD1_RENDER_TEST_H
extern qboolean cg_renderTestActive;
extern int cg_actorDropTrace, cg_actorDropView;
void CG_RenderTestStart(void);
void CG_RenderTestStop(void);
void CG_RenderTestControls(void);
typedef struct {
    char name[48];
    int slot,handle,noted,accepted,muzzle;
} cgRenderTestView_t;
enum { CG_RENDER_TEST_ADS_FIRE = 3 };
void CG_RenderTestView(void);
void CG_RenderTestFxFrame(void);
const cgRenderTestView_t *CG_RenderTestCurrentView(void);
void CG_RenderTestCamera(void);
qboolean CG_RenderTestClock(int *time,int *shot);
qboolean CG_RenderTestFirstPerson(void);
void CG_RenderTestViewPose(cgRenderTestView_t *sample,int elapsed);
int CG_RenderTestSampleMuzzle(int effect,const refEntity_t *gun,const orientation_t *tag,int elapsed);
void CG_RenderTestScene(void);
void CG_RenderTestLabel(float x,float y,const char *text,float scale);
const char *CG_RenderTestHudSample(int slot,int log);
void CG_RenderTestOverlay(void);
#endif
