/* Component only: six caller-supplied poses, the same immutable source and
 * the real Windows job pool. The main test resolves all files from local PK3. */
#include "cod1_jobs_win.inc"
#include "cod1_actor_parts14.h"
int C1L_Detach(FILE *unused){(void)unused;return 1;}

static void LoadAlternates(c1aa14Resource_t *r){
 unsigned p,lod;
 for(p=0;p<r->partCount;p++)for(lod=1;lod<C1AA14_LODS;lod++){
  const char *name=r->part[p].model.lod[lod];void *data;size_t bytes;
  if(!name[0])continue;
  data=Read("xmodelsurfs",name,&bytes);
  REQUIRE(!C1AA14_LoadLod(r,p,lod,data,bytes/2)&&!r->part[p].alternate[lod-1].count);
  REQUIRE(C1AA14_LoadLod(r,p,lod,data,bytes));
  REQUIRE(!C1AA14_LoadLod(r,p,lod,data,bytes));
  free(data);
 }
}

static void CheckLevel(const c1aa14Resource_t *raw,const c1aa14Seal_t *seal,const cv14Transform *bones,
                       unsigned n,const signed char *levels,const float region[2][3],
                       const c1aa14Composition_t *parts,const unsigned *enabled){
 const c1aa14Resource_t *r=seal->resource;
 cnsArena_t a={0},b={0};c1aa14Frame_t *serial,*worker;unsigned i,p,s,j,k,at=0;
 a.capacity=b.capacity=2*1024*1024;a.data=malloc(a.capacity);b.data=malloc(b.capacity);REQUIRE(a.data&&b.data);
 memset(b.data,0,b.capacity);
 C1J_Configure(0,0);
 serial=C1AA14_CaptureRegisteredLods(NULL,raw,bones,n,&a,1,levels);REQUIRE(serial);
 C1J_Configure(1,2);
 worker=C1AA14_CaptureRegisteredLods(seal,r,bones,n,&b,1,levels);REQUIRE(worker);
 REQUIRE(serial->surfaceCount==worker->surfaceCount&&serial->boneCount==worker->boneCount);
 REQUIRE(!memcmp(serial->world,worker->world,n*sizeof(*bones))&&!memcmp(serial->bounds,worker->bounds,sizeof(serial->bounds)));
 for(p=0;p<r->partCount;p++){
  c1aa14MeshView_t mesh;cv14Skeleton posed=r->part[p].mesh.bind;cnSkinPose_t prepared;
  REQUIRE(C1AA14_MeshView(raw->part+p,levels[p],&mesh));
  REQUIRE(serial->firstBone[p]==worker->firstBone[p]&&serial->partBones[p]==worker->partBones[p]);
  REQUIRE(!strcmp(serial->modelName[p],worker->modelName[p]));
  for(i=0;i<(unsigned)posed.n;i++){
   unsigned bone=worker->firstBone[p]+i;
   REQUIRE(!strcmp(worker->boneName[bone],posed.name[i]));posed.world[i]=bones[bone];
  }
  if(!mesh.count)continue;
  REQUIRE(CN_SourcePrepareSkinPose(&posed,&prepared));
  for(s=0;s<mesh.count;s++,at++){
   const cnSourceSurface_t *src=mesh.surfaces+s;
   c1aa14Surface_t *out=worker->surface+at,*ref=serial->surface+at;
   REQUIRE(at<worker->surfaceCount&&out->part==p&&out->lod==(unsigned)levels[p]&&out->localSurface==s);
   REQUIRE(out->vertices==src->numVerts&&out->indexes==src->numIndexes);
   REQUIRE(!strcmp(out->material,r->part[p].model.skin[levels[p]][s]));
   REQUIRE(!memcmp(out->index,src->indexes,src->numIndexes*sizeof(*out->index)));
   REQUIRE(!memcmp(out->vertex,ref->vertex,src->numVerts*sizeof(*out->vertex)));
   for(j=0;j<(unsigned)src->numVerts;j++){
    float pos[3],normal[3];
    REQUIRE(CN_SourceSkinPrepared(src->verts+j,&prepared,pos,normal));
    REQUIRE(!memcmp(pos,out->vertex[j].xyz,sizeof(pos)));
    for(k=0;k<3;k++)REQUIRE(pos[k]>=region[0][k]&&pos[k]<=region[1][k]);
   }
  }
 }
 REQUIRE(at==worker->surfaceCount);
 /* Same arena addresses compare even the frame's pointers. The detached
  * worker result must agree with the serial vertices checked above. */
 {
  size_t bytes=b.used;
  unsigned char *image=malloc(bytes);
  REQUIRE(image);memcpy(image,b.data,bytes);memset(b.data,0,bytes);b.used=0;
  REQUIRE(C1AA14_CaptureParts(parts,bones,n,&b,NULL,1,levels,enabled));
  REQUIRE(b.used==bytes&&!memcmp(image,b.data,bytes));
  free(image);
 }
 free(a.data);free(b.data);
}

/* Pin the actual loaded geometry once. Only the composition's references
 * survive until the archived-pose comparisons. */
static const c1aa14Composition_t *FreezeLevels(const c1aa14Resource_t *raw,unsigned *enabled){
 c1aa14PartRef_t *pins[C1AA14_PARTS]={0};
 c1aa14PartInput_t inputs[C1AA14_PARTS]={0};
 cv14Skeleton bind=raw->part[0].mesh.bind;
 cv14Pose empty={0};cv14Transform identity;
 c1aa14Frame_t *frame;cnsArena_t arena={0};c1aa14Initial_t initial;
 const c1aa14Composition_t *parts;
 MEMORY_BASIC_INFORMATION page;
 unsigned p,l;
 arena.capacity=2*1024*1024;arena.data=malloc(arena.capacity);REQUIRE(arena.data);
 CV14_Identity(&identity);CV14_ApplyPose(&bind,&empty,&identity);
 frame=C1AA14_Capture(raw,bind.world,bind.n,&arena);REQUIRE(frame);
 C1AA14_Initial(frame,&initial);free(arena.data);
 for(p=0;p<raw->partCount;p++){
  inputs[p].modelName=raw->part[p].source.modelName;
  inputs[p].partsName=raw->part[p].source.partsName;
  inputs[p].tag=raw->part[p].tag;
  pins[p]=C1AA14_FreezePart(raw,p,&initial);REQUIRE(pins[p]);
  REQUIRE(VirtualQuery(pins[p]->data,&page,sizeof(page))&&page.Protect==PAGE_READONLY);
  for(l=1;l<C1AA14_LODS;l++)if(raw->part[p].alternate[l-1].count)enabled[p]|=1u<<l;
 }
 parts=C1AA14_Compose(pins,inputs,raw->partCount);
 REQUIRE(parts&&VirtualQuery(parts,&page,sizeof(page))&&page.Protect==PAGE_READONLY);
 for(p=0;p<raw->partCount;p++)C1AA14_DropPart(pins[p]);
 return parts;
}

static void ExerciseLevels(c1aa14Resource_t *raw,const c1aa14Seal_t *seal,const cv14Transform *bones,unsigned n){
 static const signed char selections[][C1AA14_PARTS]={
  {0,0,0},{1,2,0},{2,1,-1},{-1,0,-1},{1,-1,0},{2,2,0}
 };
 signed char invalid[C1AA14_PARTS]={-1,-1,-1};
 c1aaBounds575_t all;cnsArena_t arena={0};float bounds[2][3];unsigned i,p,lod;
 unsigned enabled[C1AA14_PARTS]={0};
 const c1aa14Composition_t *parts=FreezeLevels(raw,enabled);
 c1aaBounds575_t local;float compared[2][3];
 REQUIRE(C1AA575_BuildLevels(seal->resource,&all,C1AA14_LODS));
 REQUIRE(C1AA575_PoseBounds(&all,seal->resource,bones,n,1,bounds));
 REQUIRE(C1AA14_ComposeBounds(parts,enabled,C1AA14_LODS,&local));
 REQUIRE(C1AA575_ViewBounds(&local,&parts->view,bones,n,1,compared)&&!memcmp(compared,bounds,sizeof(bounds)));
 local.resource=all.resource;REQUIRE(!memcmp(&local,&all,sizeof(all)));
 for(p=0;p<raw->partCount;p++)for(lod=1;lod<C1AA14_LODS;lod++){
  const c1aa14LodMesh_t *from=&raw->part[p].alternate[lod-1],*to=&seal->resource->part[p].alternate[lod-1];
  REQUIRE(from->count==to->count);
  for(i=0;i<(unsigned)from->count;i++){
   MEMORY_BASIC_INFORMATION protectedPage;
   REQUIRE(from->surfaces[i].verts!=to->surfaces[i].verts&&from->surfaces[i].indexes!=to->surfaces[i].indexes);
   REQUIRE(VirtualQuery(to->surfaces[i].verts,&protectedPage,sizeof(protectedPage))&&protectedPage.Protect==PAGE_READONLY);
  }
 }
 for(i=0;i<sizeof(selections)/sizeof(*selections);i++)CheckLevel(raw,seal,bones,n,selections[i],bounds,parts,enabled);
 arena.data=malloc(2*1024*1024);arena.capacity=2*1024*1024;arena.used=13;
 REQUIRE(!C1AA14_CaptureRegisteredLods(seal,seal->resource,bones,n,&arena,1,invalid)&&arena.used==13);
 REQUIRE(!C1AA14_CaptureParts(parts,bones,n,&arena,NULL,1,invalid,enabled)&&arena.used==13);
 invalid[0]=0;invalid[2]=2; /* helmet has no alternate mesh */
 REQUIRE(!C1AA14_CaptureRegisteredLods(seal,seal->resource,bones,n,&arena,1,invalid)&&arena.used==13);
 REQUIRE(!C1AA14_CaptureParts(parts,bones,n,&arena,NULL,1,invalid,enabled)&&arena.used==13);
 free(arena.data);
 /* An unselected raw level is still a live allocation belonging to the caller. */
 arena.data=(unsigned char*)raw->part[0].alternate[1].surfaces[0].verts;
 arena.capacity=raw->part[0].alternate[1].surfaces[0].numVerts*sizeof(cnSourceVertex_t);
 REQUIRE(!C1AA14_CaptureRegisteredLods(NULL,raw,bones,n,&arena,1,selections[0])&&arena.used==13);
 arena.data=(unsigned char*)parts->view.part[0]->alternate[1].surfaces[0].verts;
 REQUIRE(!C1AA14_CaptureParts(parts,bones,n,&arena,NULL,1,selections[0],enabled)&&arena.used==13);
 C1AA14_ReleaseView(parts);
}
