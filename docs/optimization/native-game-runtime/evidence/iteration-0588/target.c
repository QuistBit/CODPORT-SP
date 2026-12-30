/* Invoke both SERVER entries against the same immutable V59 provider.
 * Controlled entity placement, no running server and no GAME substitutions. */
#include <assert.h>
#include <stdio.h>
#include <float.h>
#include "v59/v59_internal.h"
#include "server.h"
#include "server_sections.inc"
#include "target_sections.inc"
server_t sv;
vec3_t vec3_origin;
static v59_world *codWorld;
static v59_context *codContext;
static sharedEntity_t entities[540];
sharedEntity_t *SV_GentityNum(int slot){return entities+slot;}
sharedEntity_t *SV_GEntityForSvEntity(svEntity_t*e){abort();}
qboolean CM_HasV59(void){return codWorld!=NULL;}
int CM_NumInlineModels(void){return codWorld->nmodels;}
#include <cm_cod1_path_sight.inc>
#include <cm_cod1_path_world_sight.inc>
#define SV_Cod1PathSight OldTarget
#include "../iteration-0586/candidate-src/src/server/sv_cod1_path_sight.inc"
#undef SV_Cod1PathSight
#include <sv_cod1_path_sight.inc>
static const float mins[3]={-15,-15,18},maxs[3]={15,15,72};
static FILE*cases,*geo;
static cod1PathSightQuery_t q;
static sharedEntity_t*target;
static unsigned total,hits,dropped,controls;
static int exact;
static void emit(FILE*f,const void*p,size_t n){assert(fwrite(p,1,n,f)==n);}
static void word(FILE*f,int x){emit(f,&x,4);}
static void geometry(int index){
 const model*m=codWorld->models+index;int i,id;
 const float origins[3][3]={{-2532,8200,48},{-1332,8240,48},{0,0,0}};
 const float*o=origins[index==26?0:index==62?1:2];
 memset(&q,0,sizeof(q));q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
 q.slot=420;q.expectedContents=1;target=entities+q.slot;memset(target,0,sizeof(*target));
 target->s.number=q.slot;target->s.modelindex=index;target->r.contents=1;
 target->r.linked=target->r.bmodel=qtrue;VectorCopy(o,target->r.currentOrigin);
 for(i=0;i<3;i++){
  target->r.absmin[i]=o[i]+m->bounds[i]-1;
  target->r.absmax[i]=o[i]+m->bounds[3+i]+1;
 }
 word(geo,index);emit(geo,o,12);emit(geo,target->r.absmin,12);emit(geo,target->r.absmax,12);
 if(index==65){
  const surface*s;
  assert(m->ranges[3]==1&&!m->ranges[5]);id=codWorld->surfacerefs[m->ranges[2]];s=codWorld->surfaces+id;
  assert(id==2891&&s->type==0&&s->c.np&&s->c.nf&&sizeof(facet)==320&&sizeof(curve_plane)==20);
  word(geo,id);word(geo,s->contents);emit(geo,s->bounds,24);
  word(geo,s->c.np);word(geo,s->c.nf);
  emit(geo,s->c.planes,20*s->c.np);emit(geo,s->c.facets,320*s->c.nf);
 }else{
  const brush*b;
  assert(!m->ranges[3]&&m->ranges[5]==1);id=m->ranges[4];b=codWorld->brushes+id;
  assert(b->n>=6);word(geo,id);word(geo,b->contents);
  emit(geo,b->mins,12);emit(geo,b->maxs,12);word(geo,b->n-6);
  for(i=6;i<b->n;i++){emit(geo,b->planes[i].n,12);emit(geo,&b->planes[i].d,4);}
 }
}
static void check(int first){
 int raw=0,now=113,prior=115,old;
 int m=target->s.modelindex;
 int rc=SV_Cod1PathSight(&q,&now);
 old=OldTarget(&q,&prior);
 assert(rc==COD1_SPATIAL_OK&&(now==0||now==-1));
 assert(CM_Cod1PathNativeSight(q.start,q.end,mins,maxs,target->r.currentOrigin,m,COD1_SPATIAL_FLOOR_MASK,&raw));
 assert(now==(raw?-1:0));
 if(old==COD1_SPATIAL_OK)assert(prior==now);
 else {assert(old==COD1_SPATIAL_UNAVAILABLE&&m==65&&prior==115);dropped++;}
 if(first){assert(m==65&&old==COD1_SPATIAL_UNAVAILABLE);exact=now;}
 word(cases,m);emit(cases,q.start,12);emit(cases,q.end,12);word(cases,raw);word(cases,now);word(cases,old);
 total++;hits+=(now!=0);
}
static void denied(int want){
 int reject=97;
 assert(SV_Cod1PathSight(&q,&reject)==want&&reject==97);controls++;
}
static void invalid(void){
 v59_context*saved=codContext;int index=target->s.modelindex;
 q.version++;denied(COD1_SPATIAL_INVALID);q.version--;
 q.bytes--;denied(COD1_SPATIAL_INVALID);q.bytes++;
 target->s.number++;denied(COD1_SPATIAL_STALE);target->s.number--;
 target->r.linked=qfalse;denied(COD1_SPATIAL_STALE);target->r.linked=qtrue;
 q.expectedContents++;denied(COD1_SPATIAL_STALE);q.expectedContents--;
 q.actor.generation=1;denied(COD1_SPATIAL_STALE);q.actor.generation=0;
 target->r.currentAngles[2]=1;denied(COD1_SPATIAL_UNAVAILABLE);target->r.currentAngles[2]=0;
 target->s.modelindex=0;denied(COD1_SPATIAL_INVALID);target->s.modelindex=index;
 target->s.modelindex=CM_NumInlineModels();denied(COD1_SPATIAL_INVALID);target->s.modelindex=index;
 codContext=NULL;denied(COD1_SPATIAL_UNAVAILABLE);codContext=saved;
 sv.num_entities=420;denied(COD1_SPATIAL_UNAVAILABLE);sv.num_entities=540;
}
static void series(int index){
 const model*m=codWorld->models+index;const float*o;
 int axis,i,j,k,rev;
 static const float d[]={-96,-62,-36,-15,-0.125f,0,0.125f,15,36,62,96};
 static const float z[]={-64,-27,-0.01f,0,24,64};
 unsigned h=hits,before=total,old=dropped;
 geometry(index);o=target->r.currentOrigin;
 if(index==65){
  FILE*f=fopen("failed.bin","rb");assert(f&&fread(q.start,1,12,f)==12&&fread(q.end,1,12,f)==12&&fgetc(f)==EOF);fclose(f);
  check(1);invalid();
 }
 for(axis=0;axis<2;axis++)for(i=0;i<11;i++)for(j=0;j<6;j++)for(rev=0;rev<2;rev++){
  for(k=0;k<3;k++)q.end[k]=q.start[k]=o[k]+(m->bounds[k]+m->bounds[k+3])*0.5f;
  q.start[axis]+=rev?-140:140;q.end[axis]+=rev?140:-140;
  q.start[axis^1]+=d[i];q.end[axis^1]+=d[i]+(j&1?3.5f:-3.5f);
  q.start[2]+=z[j]-45;q.end[2]+=z[j]-45;
  if(!axis&&i==5&&j==3&&!rev)invalid();
  check(0);
 }
 printf("model=%d queries=%u hits=%u old_unavailable=%u\n",index,total-before,hits-h, dropped-old);
 assert(hits-h>0&&hits-h<total-before);
}
int main(int argc,char**argv){
 char error[512]={0};FILE*f;long length;unsigned char*data;
 _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
 assert(argc==3&&sizeof(int)==4&&sizeof(float)==4);
 f=fopen("map.bin","rb");assert(f&&fseek(f,0,SEEK_END)==0&&(length=ftell(f))>0);rewind(f);
 data=malloc(length);assert(data&&fread(data,1,length,f)==(size_t)length);fclose(f);
 codWorld=v59_load(data,length,error,sizeof(error));free(data);
 if(!codWorld){printf("load=%s\n",error);return 1;}
 codContext=v59_context_create(codWorld);assert(codContext);
 sv.gentities=entities;sv.gentitySize=sizeof(*entities);sv.num_entities=540;
 cases=fopen(argv[1],"wb");geo=fopen(argv[2],"wb");assert(geo&&cases);
 word(geo,codWorld->nb);word(geo,codWorld->ns);word(geo,codWorld->nmodels);
 series(26);series(62);series(65);
 assert(!fclose(cases)&&!fclose(geo));
 v59_context_free(codContext);v59_free(codWorld);
 assert(total==793&&controls==44&&dropped);
 printf("PASS calls=%u hits=%u old_unavailable=%u controls=%u first=%d\n",total,hits,dropped,controls,exact);
 return 0;
}
