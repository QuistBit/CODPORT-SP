#ifndef TR_COD1_TURRET_ACTOR_H
#define TR_COD1_TURRET_ACTOR_H
#include "cod1_turret_actor_state.h"
#include "cod1_actor_sealed14.h"
#include "cod1_actor_bounds575.h"
#include "../game/bg_cod1_turret_pose.h"
#include "../qcommon/cod1_native_start_origin.h"
#define COD1_TURRET_ACTOR_SURFACES (C1AA14_PARTS*XM14_SURFS)
extern cnsArena_t cod1ActorSkinScratch;
struct cod1TurretActorModel_s {
 cod1TurretActorResourceState_t definition;
 c1aa14Resource_t *resource;
 c1aa14Seal_t sealed;
 shader_t *shader[C1AA14_PARTS][XM14_SURFS];
 shader_t *alternateShader[C1AA14_LODS-1][C1AA14_PARTS][XM14_SURFS];
 float bounds[2][3]; /* registration bind pose only; scene uses capture bounds */
 struct cod1TurretActorModel_s *next;
 int handle;
 unsigned pendingFrames;int retired;
 c1aaBounds575_t poseBounds,lodBounds;
};
static int R_Cod1ActorLodAvailable(const cod1TurretActorModel_t *model,unsigned part,int lod){
 if(!model||!model->resource||part>=model->resource->partCount||lod<0||lod>=C1AA14_LODS)return 0;
 return lod?model->resource->part[part].alternate[lod-1].count>0:1;
}
static shader_t *R_Cod1ActorLodShader(const cod1TurretActorModel_t *model,unsigned part,unsigned lod,unsigned surface){
 if(surface>=XM14_SURFS||!R_Cod1ActorLodAvailable(model,part,(int)lod))return NULL;
 return lod?model->alternateShader[lod-1][part][surface]:model->shader[part][surface];
}
struct cod1TurretActorSubmission_s {
 cod1TurretActorRenderState_t state;
 cod1TurretActorModel_t *pendingModel;
 struct cod1TurretActorSubmission_s *nextPending;
 struct cod1TurretActorSubmission_s *variants, *nextVariant;
 signed char levels[C1AA14_PARTS];
 qboolean selectLod, hasBounds;
 float bounds[2][3];
 unsigned surfaces;
 srfTriangles_t *geometry;
 srfCod1ActorGeometry_t *compact;
 shader_t **shader;
};
int R_CaptureCod1TurretActor(const cod1TurretActorRenderState_t*,trRefEntity_t*);
int R_CaptureCod1TurretActorLods(const cod1TurretActorRenderState_t*,trRefEntity_t*,const signed char levels[C1AA14_PARTS]);
qboolean R_Cod1ActorLodEnabled(void);
void R_InitCod1ActorLod(void);
void R_ClearActorCapturePins(void);
void R_ReleaseActorCapture(cod1TurretActorModel_t*);
#endif
