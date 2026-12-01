#include "tr_local.h"
#include "tr_cod1_turret_actor.h"
#include "cod1_triangle_copy.h"
#include <stdio.h>

#define CHECK(x) do { if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);exit(2);} } while(0)
typedef struct {
 float xyz[SHADER_MAX_VERTEXES][4],normals[SHADER_MAX_VERTEXES][4],uv[SHADER_MAX_VERTEXES][2][2];
 byte rgba[SHADER_MAX_VERTEXES][4],precalc[SHADER_MAX_VERTEXES][4];
 int dl[SHADER_MAX_VERTEXES];
 glIndex_t ix[SHADER_MAX_INDEXES];
} channels_t;
static channels_t legacy,direct;
static drawVert_t expanded[SHADER_MAX_VERTEXES];
static c1aa14Vertex_t compact[SHADER_MAX_VERTEXES];
static int indices[SHADER_MAX_INDEXES];
static unsigned short shortIndices[SHADER_MAX_INDEXES];

static void CompactWrite(channels_t *out,int n,int ni,int hasNormal,int base,int firstIndex){
 int i;
 for(i=0;i<ni;i++)out->ix[firstIndex+i]=base+(unsigned)shortIndices[i];
 for(i=0;i<n;i++){
  unsigned dst=base+i;
  memcpy(out->xyz[dst],compact[i].xyz,12);
  if(hasNormal)memcpy(out->normals[dst],compact[i].normal,12);
  memcpy(out->uv[dst][0],compact[i].uv,8);
  memset(out->uv[dst][1],0,8);memset(out->rgba[dst],255,4);
  out->dl[dst]=0;
 }
}

int main(int argc,char **argv){
 FILE *geometry,*table;unsigned which,s,n,ni,count,normals,prefix,j;
 const byte ignored[4]={0};unsigned surfaces=0,both=0;
 CHECK(argc==3);geometry=fopen(argv[1],"rb");table=fopen(argv[2],"rb");CHECK(geometry&&table);
 for(which=0;which<6;which++){
  CHECK(!fseek(geometry,3644+24,SEEK_CUR));CHECK(fread(&count,4,1,table)==1);
  for(s=0;s<count;s++){
   CHECK(fread(&n,4,1,table)==1&&fread(&ni,4,1,table)==1&&n<4000&&ni<24000);
   CHECK(fread(expanded,sizeof(*expanded),n,geometry)==n&&fread(indices,sizeof(*indices),ni,geometry)==ni);
   for(j=0;j<n;j++){
    memcpy(compact[j].xyz,expanded[j].xyz,12);memcpy(compact[j].normal,expanded[j].normal,12);memcpy(compact[j].uv,expanded[j].st,8);
    CHECK(!memcmp(expanded[j].lightmap,"\0\0\0\0\0\0\0\0",8));
    CHECK(!memcmp(expanded[j].color,"\xff\xff\xff\xff",4));
   }
   for(j=0;j<ni;j++){CHECK(indices[j]>=0&&indices[j]<(int)n);shortIndices[j]=(unsigned short)indices[j];}
   for(normals=0;normals<=1;normals++)for(prefix=0;prefix<2;prefix++){
    int base=prefix?SHADER_MAX_VERTEXES-1-n:0,ib=prefix?SHADER_MAX_INDEXES-1-ni:0;
    memset(&direct,0xae,sizeof(direct));legacy=direct;
    C1T_CopyIndexes(indices,legacy.ix+ib,ni,base);
    C1T_CopyVertices(expanded,n,legacy.xyz+base,legacy.normals+base,legacy.uv+base,
      legacy.rgba+base,legacy.dl+base,legacy.precalc+base,normals,0,0,ignored,NULL);
    CompactWrite(&direct,n,ni,normals,base,ib);
    CHECK(!memcmp(&direct,&legacy,sizeof(direct)));both++;
   }
   surfaces++;
  }
 }
 CHECK(fgetc(geometry)==EOF&&fgetc(table)==EOF);
 printf("surfaces=%u comparisons=%u x86 frame=%u captureSurface=%u userState=%u submission=%u triangles=%u compactVertex=%u drawVert=%u\n",surfaces,both,
 (unsigned)sizeof(c1aa14Frame_t),(unsigned)sizeof(c1aa14Surface_t),(unsigned)sizeof(cod1TurretActorRenderState_t),
 (unsigned)sizeof(cod1TurretActorSubmission_t),(unsigned)sizeof(srfTriangles_t),(unsigned)sizeof(c1aa14Vertex_t),(unsigned)sizeof(drawVert_t));
 fclose(geometry);fclose(table);return 0;
}
