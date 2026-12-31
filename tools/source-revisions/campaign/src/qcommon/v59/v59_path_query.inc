/* Scoped path-query entry: original vertical path hulls, immutable world,
 * private caller-owned context. No movement-trace result substitution. */
#include "../cod1_path_inline_sight.h"
#include "v59_path_mesh.h"
#include "v59_path_curve.h"
#include "v59_point_sight.h"
static int v59_path_surface(void*context,const C1PathSight*t,const surface*s,int box,int*out){
 v59_context*c=context;
 if(box==C1VS_POINT)*out=C1VPSurface(t,s);
 else if(!s->type)*out=C1VCCurve(t,&s->c,box);
 else if(box)*out=C1VMBoxMesh(t,&s->m,c->edgeseen,c->vertexseen);
 else *out=C1VMMesh(t,&s->m,c->edgeseen,c->vertexseen);
 return 1;
}
static int v59_path_value(const float*v){
 unsigned k,u;for(k=0;k<3;k++){memcpy(&u,v+k,4);u&=0x7fffffffu;if(u>0x49742400u||(u&&u<0x00800000u))return 0;}return 1;
}
static int v59_path_alias(const void*a,size_t n,const void*b,size_t m){
 uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;return x<=y?y-x<n:x-y<m;
}
static int v59_path_native(v59_context*c,const float*s,const float*e,const float*mins,const float*maxs,const float*origin,const float *angles,uint32_t mask,int model_id,int box,int previous,int*out){
 C1VSQuery q;int result=0,k;const model*m;
 if(!c||!c->w||!s||!e||!mins||!maxs||!origin||!out||model_id<0||model_id>=c->w->nmodels||model_id==510)return 0;
 if(angles&&(!model_id||model_id>=510||!v59_path_value(angles)||v59_path_alias(out,4,angles,12)))return 0;
 if(!v59_path_value(s)||!v59_path_value(e)||!v59_path_value(origin))return 0;
 if(box==C1VS_POINT){
  if((model_id!=0)!=(angles!=NULL)||(model_id&&previous))return 0;
 }else if(box){
  if(!v59_path_value(mins)||!v59_path_value(maxs))return 0;
  for(k=0;k<3;k++)if(mins[k]>=maxs[k])return 0;
 }else{
  if(mins[0]!=-15||mins[1]!=-15||(mins[2]!=17&&mins[2]!=18)||maxs[0]!=15||maxs[1]!=15||maxs[2]!=72)return 0;
  if(mask!=0x820011u&&mask!=0x02820011u)return 0;
  if(angles&&(angles[0]!=0.0f||angles[2]!=0.0f)&&c->w->models[model_id].ranges[3])return 0;
 }
 if(!model_id&&(origin[0]!=0||origin[1]!=0||origin[2]!=0))return 0;
 if(v59_path_alias(out,4,s,12)||v59_path_alias(out,4,e,12)||v59_path_alias(out,4,mins,12)||v59_path_alias(out,4,maxs,12)||v59_path_alias(out,4,origin,12)||v59_path_alias(out,4,c,sizeof(*c)))return 0;
 memset(&q,0,sizeof(q));q.w=c->w;q.mask=mask;q.brushseen=c->brushseen;q.surfaceseen=c->surfaceseen;q.surfaceQuery=v59_path_surface;q.context=c;q.box=box;
 if(box==C1VS_POINT&&!model_id)return C1VPWorld(&q,s,e,previous,out);
 if(!model_id){if(!C1VSWorld(&q,s,e,mins,maxs,&result))return 0;}
 else{
  q.tilted=!box&&angles&&(angles[0]!=0.0f||angles[2]!=0.0f);
  if(angles&&(box||q.tilted||angles[1]!=0.0f)){
   float rotation[3][3];
   C1PS_PrepareInline(&q.shape,s,e,mins,maxs,origin,angles,rotation);
   if(!box){
    q.shape.radius=q.shape.extents[0];
    q.shape.offset=C1PS_Store((double)q.shape.extents[2]-q.shape.radius);
    if(q.tilted){
     /* Retain the same signed Y convention as the transformed movement
      * capsule. Clip sight against planes without the movement bias. */
     for(k=0;k<3;k++){
      double up=k==1?-(double)rotation[k][2]:rotation[k][2];
      q.halfAxis[k]=C1PS_Store(up*q.shape.offset);
      q.shape.extents[k]=C1PS_Store(fabs((double)q.halfAxis[k])+q.shape.radius);
     }
    }
   }
  }
  else if(box)C1PS_PrepareBox(&q.shape,s,e,mins,maxs,origin);
  else C1PS_Prepare(&q.shape,s,e,mins,maxs,origin);
  m=c->w->models+model_id;
  memset(q.brushseen,0,c->w->nb);memset(q.surfaceseen,0,c->w->ns);
  for(k=0;k<(int)m->ranges[5];k++){uint32_t id=m->ranges[4]+k;result=C1VSVisit(&q,&id,1,NULL,0);if(result||q.failure)break;}
  if(!result&&!q.failure)result=C1VSVisit(&q,NULL,0,c->w->surfacerefs+m->ranges[2],m->ranges[3]);
  if(q.failure)return 0;
 }
 *out=result;return 1;
}
static int v59_sight(v59_context*c,const float*s,const float*e,const float*mins,const float*maxs,const float*origin,const float *angles,uint32_t mask,int model_id,int box,int previous,int*out){
 int status;
#if defined(_MSC_VER) && defined(_M_IX86)
 unsigned char saved[108],discard[108];unsigned mx,nearMx=0x1f80;unsigned short cw=0x027f;
 __asm fnsave saved
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
 status=v59_path_native(c,s,e,mins,maxs,origin,angles,mask,model_id,box,previous,out);
 __asm fnsave discard
 __asm ldmxcsr mx
 __asm frstor saved
#else
 status=v59_path_native(c,s,e,mins,maxs,origin,angles,mask,model_id,box,previous,out);
#endif
 return status;
}
V59_API int v59_point_inline_sight(v59_context *context,const float *start,const float *end,
 const float *origin,const float *angles,uint32_t mask,int model,int *out){
 static const float zero[3]={0,0,0};
 if(!model||!angles)return 0;
 return v59_sight(context,start,end,zero,zero,origin,angles,mask,model,C1VS_POINT,0,out);
}
V59_API int v59_point_sight(v59_context *context,const float *start,const float *end,
 uint32_t mask,int previous,int *out){
 static const float zero[3]={0,0,0};
 return v59_sight(context,start,end,zero,zero,zero,NULL,mask,0,C1VS_POINT,previous,out);
}
V59_API int v59_path_sight(v59_context *context, const float *start, const float *end,
 const float *mins, const float *maxs, const float *origin, uint32_t mask, int model, int *out){
 return v59_sight(context,start,end,mins,maxs,origin,NULL,mask,model,0,0,out);
}
V59_API int v59_path_inline_sight(v59_context *context, const float *start, const float *end,
    const float *mins, const float *maxs, const float *origin, const float *angles,
    uint32_t mask, int model, int *out){
 if(!model||!angles)return 0;
 return v59_sight(context,start,end,mins,maxs,origin,angles,mask,model,0,0,out);
}
V59_API int v59_box_sight(v59_context *context, const float *start, const float *end,
 const float *mins, const float *maxs, const float *origin, uint32_t mask, int model, int *out){
 return v59_sight(context,start,end,mins,maxs,origin,NULL,mask,model,1,0,out);
}
V59_API int v59_box_inline_sight(v59_context *context, const float *start, const float *end,
 const float *mins, const float *maxs, const float *origin, const float *angles,
 uint32_t mask, int model, int *out){
 if(!angles)return 0;
 return v59_sight(context,start,end,mins,maxs,origin,angles,mask,model,1,0,out);
}
