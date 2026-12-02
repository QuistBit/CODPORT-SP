static drawVert_t expanded[SHADER_MAX_VERTEXES];
static c1aa14Vertex_t compact[SHADER_MAX_VERTEXES];
static int ix[SHADER_MAX_INDEXES];static unsigned short shortIx[SHADER_MAX_INDEXES];

int main(int argc,char **argv){
 unsigned pose,s,ns,n,ni,j,variant,compared=0,refs=0,refusal=0,flushed=0;
 FILE *geom,*counts;srfTriangles_t raw={0};srfCod1ActorGeometry_t out={0};
 rb_surfaceTable[SF_TRIANGLES]=(void(*)(void*))RB_SurfaceTriangles;
 rb_surfaceTable[SF_COD1_ACTOR_GEOMETRY]=(void(*)(void*))RB_SurfaceCod1ActorGeometry;
 CHECK(argc==3);geom=fopen(argv[1],"rb");counts=fopen(argv[2],"rb");CHECK(geom&&counts);ri.Error=Report;
 raw.surfaceType=SF_TRIANGLES;raw.verts=expanded;raw.indexes=ix;
 out.surfaceType=SF_COD1_ACTOR_GEOMETRY;out.verts=compact;out.indexes=shortIx;
 for(pose=0;pose<6;pose++){
  CHECK(!fseek(geom,3644+24,SEEK_CUR)&&fread(&ns,4,1,counts)==1);
  for(s=0;s<ns;s++){
   CHECK(fread(&n,4,1,counts)==1&&fread(&ni,4,1,counts)==1&&n<4000&&ni<24000);
   CHECK(fread(expanded,sizeof(*expanded),n,geom)==n&&fread(ix,sizeof(*ix),ni,geom)==ni);
   raw.numVerts=out.numVerts=n;raw.numIndexes=out.numIndexes=ni;
   for(j=0;j<n;j++){memcpy(compact[j].xyz,expanded[j].xyz,12);memcpy(compact[j].normal,expanded[j].normal,12);memcpy(compact[j].uv,expanded[j].st,8);}
   for(j=0;j<ni;j++){CHECK(ix[j]>=0&&ix[j]<(int)n);shortIx[j]=(unsigned short)ix[j];}
   for(variant=0;variant<12;variant++){
    unsigned a,b,f,e;memset(&initial,0x83,sizeof(initial));initial.shader=&material;initial.fogNum=7;
    material.needsNormal=(variant&1)?qtrue:qfalse;material.cod1StaticModelSource=variant>=8?1:0;
    initial.numVertexes=(variant%4>=2)?SHADER_MAX_VERTEXES-n:3;initial.numIndexes=6;
    initial.cod1PreparedModelDiffuse=variant==4||variant==5;initial.dlightBits=0x52;
    tess=initial;flushes=errors=portalBegins=0;RB_SurfaceTriangles(&raw);reference=tess;f=flushes;e=errors;a=portalBegins;
    tess=initial;flushes=errors=portalBegins=0;RB_SurfaceCod1ActorGeometry(&out);b=portalBegins;
    CHECK(!memcmp(&tess,&reference,sizeof(tess))&&flushes==f&&errors==e&&a==b);
    flushed+=!!flushes;refusal+=!!errors;compared++;
   }
   {
    cplane_t pa,pb;vec4_t p;int valid=PlaneFromPoints(p,expanded[ix[0]].xyz,expanded[ix[1]].xyz,expanded[ix[2]].xyz);
    if(valid){
     memset(&pa,0x71,sizeof(pa));pb=pa;R_PlaneForSurface(&raw.surfaceType,&pa);R_PlaneForSurface(&out.surfaceType,&pb);
     CHECK(!memcmp(&pa,&pb,sizeof(pa)));planeCalls++;
    }
   }
   if(n<128){
    vec4_t ca[128],cb[128];drawSurf_t a={0},b={0};a.surface=&raw.surfaceType;b.surface=&out.surfaceType;
    material.needsNormal=1;material.cod1StaticModelSource=0;material.portalRange=99999;
    for(variant=0;variant<4;variant++){
     qboolean aResult,bResult;unsigned first;
     glConfig.smpActive=variant==3;mode=variant==1;mirror=variant==2;
     memset(&initial,0,sizeof(initial));memset(ca,0x41,sizeof(ca));memcpy(cb,ca,sizeof(ca));
     tess=initial;portalBegins=0;aResult=SurfIsOffscreen(&a,ca);first=portalBegins;reference=tess;
     tess=initial;portalBegins=0;bResult=SurfIsOffscreen(&b,cb);
     CHECK(aResult==bResult&&!memcmp(&reference,&tess,sizeof(tess))&&!memcmp(ca,cb,sizeof(ca))&&portalBegins==first);
     if(glConfig.smpActive)CHECK(!portalBegins&&!bResult);else CHECK(portalBegins);
     offCases++;
    }
   }
   refs++;
  }
 }
 CHECK(fgetc(geom)==EOF&&fgetc(counts)==EOF&&refs==138&&compared==1656&&flushed&&refusal&&planeCalls&&offCases);
 printf("backend surfaces=%u wholeTess=%u flush=%u staticRefusal=%u portalPlane=%u offscreen=%u descriptorBytes=%u\n",refs,compared,flushed,refusal,planeCalls,offCases,(unsigned)sizeof(out));
 return 0;
}
