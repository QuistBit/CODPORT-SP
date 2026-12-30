/* SPDX-License-Identifier: GPL-3.0-or-later */
#include "v59/v59_internal.h"

#define CHECK(x) do { if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);return 1;} } while(0)

static int synthetic(void){
 curve_plane planes[6]={{{0,0,1,0}},{{1,0,0,2}},{{-1,0,0,2}},
                         {{0,1,0,2}},{{0,-1,0,2}},{{0,0,-1,4}}};
 facet polygon={0,5,{1,2,3,4,5}};
 triangle tri={{0,0,1,0},{{.125f,0,0,-.25f},{0,.125f,0,-.25f}},
               {-1,-1,-1},{-1,-1,-1}};
 material material0={0x345,1};
 model models[2]={0};
 uint32_t ref=0;
 surface face={0,0,1,{-16,-16,-16,16,16,16},{1,0,0,0,&tri},{6,1,planes,&polygon}};
 v59_world w={0};
 v59_context *ctx;
 float s[3],e[3],mi[3],ma[3];
 int type,box,variant,inward,i;
 w.ns=w.nm=w.nsr=1;w.nmodels=2;w.surfaces=&face;w.materials=&material0;
 w.models=models;w.surfacerefs=&ref;models[1].ranges[3]=1;
 ctx=v59_context_create(&w);
 CHECK(ctx);
 while(scanf_s("%d%d%d%d",&type,&box,&variant,&inward)==4){
  float *v[]={s,e,mi,ma};
  trace_work*t=&ctx->t;
  for(i=0;i<4;i++)CHECK(scanf_s("%f%f%f",v[i],v[i]+1,v[i]+2)==3);
  face.type=type;
  planes[0].p[1]=variant?.6f:0;
  planes[0].p[2]=variant?.8f:1;
  planes[5].p[1]=-planes[0].p[1];
  planes[5].p[2]=-planes[0].p[2];
  planes[1].p[0]=inward?-1.0f:1.0f;
  planes[1].p[3]=inward?-2.0f:2.0f;
  polygon.inward[0]=inward;
  face.m.down=variant;
  CHECK(!(box?v59_query_box:v59_query)(ctx,s,e,mi,ma,1,1,1));
  CHECK(t->fraction>=0&&t->fraction<=1);
  CHECK(t->radius==ctx->prep.radius&&t->halfheight==ctx->prep.halfheight&&t->capsule==ctx->prep.capsule);
  if(t->fraction<1){
   CHECK(t->material==72&&t->flags==0x345&&t->contents==1);
   CHECK(fabsf(dot(t->normal,t->normal)-1)<1e-5f);
   for(i=0;i<3;i++)CHECK(t->endpos[i]==fa(s[i],fm(t->delta[i],t->fraction)));
  }
  printf("%d %.9g %.9g\n",t->fraction<1,t->fraction,t->normal[2]);
  if(box){
   float f=t->fraction;
   CHECK(v59_query_box(ctx,s,s,mi,ma,1,1,1)==-2);
   CHECK(!v59_query_box(ctx,s,e,mi,ma,2,1,1)&&t->fraction==1);
   CHECK(!v59_query_box(ctx,s,e,mi,ma,1,1,f*.5f)&&t->fraction==f*.5f&&!t->material);
  }
 }
 v59_context_free(ctx);
 return 0;
}

static int authored(const char *file){
 FILE*fp;
 unsigned char*data;
 long size;
 char error[512]={0};
 v59_world*w;
 v59_context*c;
 unsigned count[2]={0},hits=0,clear=0,mismatches=0;
 int i,j,h;
 float zero[3]={0},mi[2][3]={{-1,-1,-1},{-15,-15,0}},ma[2][3]={{1,1,5},{15,15,24}};
 CHECK(!fopen_s(&fp,file,"rb")&&!fseek(fp,0,SEEK_END));
 size=ftell(fp);rewind(fp);
 CHECK(size>0&&size<200000000);
 data=malloc(size);
 CHECK(data&&fread(data,1,size,fp)==size);
 fclose(fp);
 w=v59_load(data,size,error,sizeof(error));free(data);
 if(!w)fprintf(stderr,"%s\n",error);
 CHECK(w);
 c=v59_context_create(w);CHECK(c);
 for(i=0;i<w->ns;i++){
  surface*f=w->surfaces+i;
  int kind=f->type!=0;
  float s[3],e[3];
  if(!(f->contents&0x280e091)||count[kind]>=512)continue;
  count[kind]++;
  for(j=0;j<2;j++)s[j]=e[j]=.5f*(f->bounds[j]+f->bounds[j+3]);
  for(j=0;j<2;j++)for(h=0;h<2;h++){
   int block=-1;
   unsigned mask=h?0x820011u:0x280e091u;
   s[2]=j?f->bounds[2]-16:f->bounds[5]+16;
   e[2]=j?f->bounds[5]+16:f->bounds[2]-16;
   CHECK(v59_box_sight(c,s,e,mi[h],ma[h],zero,mask,0,&block));
   CHECK(!v59_query_box(c,s,e,mi[h],ma[h],mask,0,1));
   CHECK(c->t.fraction>=0&&c->t.fraction<=1);
   if(c->t.fraction<1)hits++;else clear++;
   if(!!block!=(c->t.startsolid||c->t.fraction<1)){
    if(mismatches<4)fprintf(stderr,"sight/trace differ i=%d j=%d h=%d block=%d fraction=%g solid=%d\n",
        i,j,h,block,c->t.fraction,c->t.startsolid);
    ++mismatches;
   }
  }
 }
 printf("faces=%u/%u hit=%u clear=%u sight_differences=%u\n",count[0],count[1],hits,clear,mismatches);
 CHECK(hits&&clear);
 v59_context_free(c);v59_free(w);
 return 0;
}
int main(int argc,char**argv){return argc==2?authored(argv[1]):synthetic();}
