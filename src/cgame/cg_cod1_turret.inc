/* Current snapshot owns all inputs. Never use client interpolation or renderer
 * pose as server fire authority. Bad typed packets have no generic fallback. */
#include "../game/bg_cod1_turret_wire.h"
static void CG_PTRSBody(const entityState_t*);
static int CG_Cod1TurretEntity(centity_t *cent) {
 const entityState_t *s=&cent->currentState;cod1TurretRenderState_t state;
 if(!s->cod1TurretVersion)return 0;
 if(!cgs.cod1MapEntities||!cg.snap||!C1TW_Valid(s,cg.snap->serverTime)||
    (s->eFlags&EF_NODRAW)||!cgs.gameModels[s->modelindex])return 1;
 if(!strcmp(CG_ConfigString(CS_MODELS+s->modelindex),COD1_TURRET_PTRS_MODEL)){
  CG_PTRSBody(s);return 1;
 }
 if(!s->cod1TurretAnimated&&!strcmp(CG_ConfigString(CS_MODELS+s->modelindex),COD1_TURRET_TANK_MODEL)){
  refEntity_t gun={0};
  vec3_t base[3],aim[3],angles;
  orientation_t pivot;
  gun.reType=RT_MODEL;gun.hModel=cgs.gameModels[s->modelindex];gun.entityNum=s->number;
  VectorCopy(s->pos.trBase,gun.origin);
  AnglesToAxis(s->apos.trBase,base);
  VectorSet(angles,s->cod1TurretAngles[0],s->cod1TurretAngles[1],0);
  AnglesToAxis(angles,aim);
  MatrixMultiply(aim,base,gun.axis);
  /* The tank mount stays fixed as the barrel turns about tag_aim. */
  if(trap_R_LerpTag(&pivot,&gun,"tag_aim",0)>=0){
   for(int i=0;i<3;i++){
    VectorMA(gun.origin,pivot.origin[i],base[i],gun.origin);
    VectorMA(gun.origin,-pivot.origin[i],gun.axis[i],gun.origin);
   }
  }
  VectorCopy(gun.origin,gun.oldorigin);
  trap_R_AddRefEntityToScene(&gun);
  return 1;
 }
 if(strcmp(CG_ConfigString(CS_MODELS+s->modelindex),COD1_TURRET_MODEL_ALIAS))return 1;
 memset(&state,0,sizeof(state));state.version=COD1_TURRET_RENDER_VERSION;state.size=sizeof(state);
 state.hModel=cgs.gameModels[s->modelindex];state.ownerNum=s->number;
 state.epochLo=s->cod1TurretEpochLo;state.epochHi=s->cod1TurretEpochHi;
 state.generation=s->cod1TurretGeneration;state.sampleTick=s->cod1TurretTick;
 VectorCopy(s->pos.trBase,state.origin);VectorCopy(s->apos.trBase,state.baseAngles);
 VectorCopy(s->cod1TurretAngles,state.controlAngles);
 state.animated=s->cod1TurretAnimated;memcpy(state.phases,s->cod1TurretPhases,8);memcpy(state.weights,s->cod1TurretWeights,8);
#ifdef COD1_TURRET_RECOVERY
 state.phases[2]=s->cod1TurretRecovery.phase;state.weights[2]=s->cod1TurretRecovery.weight;
#endif
 trap_R_AddCod1TurretToScene(&state);return 1;
}
