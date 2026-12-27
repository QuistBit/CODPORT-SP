/* Optional front-end diagnostics. A submitted surface is not a pixel verdict. */
#ifndef TR_COD1_RANGE_TRACE_H
#define TR_COD1_RANGE_TRACE_H
extern cvar_t *r_renderTestTrace;
void R_RenderTestModel(const trRefEntity_t *ent,int lod,int material,const char *reason);
void R_RenderTestSurface(int owner,int handle,int lod,int material,const char *reason);
void R_RenderTestStaticWorld(int firstDrawSurf);
void R_RenderTestInit(void);
#endif
