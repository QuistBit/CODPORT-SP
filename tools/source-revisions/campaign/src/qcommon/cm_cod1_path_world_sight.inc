/* Uses the immutable current CM world and its exclusive main-thread query
 * context. Server queries execute synchronously, with no callback to GAME. */
#include "cm_cod1_point_sight.h"
qboolean CM_Cod1PointSight(const vec3_t start, const vec3_t end,
    const vec3_t origin, const vec3_t angles, int model, unsigned mask, int previous, int *out) {
    if (!codWorld || !codContext || !origin || model < 0 || model >= CAPSULE_MODEL_HANDLE)
        return qfalse;
    if (model) {
        if (!angles || previous) return qfalse;
        return v59_point_inline_sight(codContext, start, end, origin, angles, mask, model, out)
            ? qtrue : qfalse;
    }
    if (angles || origin[0] != 0 || origin[1] != 0 || origin[2] != 0) return qfalse;
    return v59_point_sight(codContext, start, end, mask, previous, out) ? qtrue : qfalse;
}

qboolean CM_Cod1PathNativeSight(const vec3_t start,const vec3_t end,
 const vec3_t mins,const vec3_t maxs,const vec3_t origin,int model,
 unsigned mask,int*out){
 if(!codWorld||!codContext||model<0||model>=BOX_MODEL_HANDLE-1)return qfalse;
 return v59_path_sight(codContext,start,end,mins,maxs,origin,mask,model,out)?qtrue:qfalse;
}

qboolean CM_Cod1PathInlineSight(const vec3_t start, const vec3_t end,
    const vec3_t mins, const vec3_t maxs, const vec3_t origin, const vec3_t angles,
    int model, unsigned mask, int *out) {
    if (!codWorld || !codContext || model <= 0 || model >= CAPSULE_MODEL_HANDLE)
        return qfalse;
    return v59_path_inline_sight(codContext,start,end,mins,maxs,origin,angles,mask,model,out) ? qtrue : qfalse;
}

qboolean CM_Cod1BoxSight(const vec3_t start, const vec3_t end,
 const vec3_t mins, const vec3_t maxs, const vec3_t origin, const vec3_t angles,
 int model, unsigned mask, int *out) {
 if (!codWorld || !codContext || model < 0 || model >= CAPSULE_MODEL_HANDLE)
  return qfalse;
 if (model)
  return v59_box_inline_sight(codContext,start,end,mins,maxs,origin,angles,mask,model,out) ? qtrue : qfalse;
 if (angles)
  return qfalse;
 return v59_box_sight(codContext,start,end,mins,maxs,origin,mask,model,out) ? qtrue : qfalse;
}
