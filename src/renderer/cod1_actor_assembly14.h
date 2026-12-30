/* Ordered native v14 character assembly: owned source + detached frame.
 * Current base BODY bone transforms are supplied by the caller; this does not
 * sample animation, invent a root, certify currentness, or enqueue rendering.
 * Empty-tag parts meld via the existing exact R104 C1DT named-bone map.
 * Explicit tags must exist; unmelded secondary roots fail. All weighted source
 * influences are retained. Captures deep-own pose, geometry, indices/materials
 * until the caller's frame arena resets, even after resources are freed. */
#ifndef COD1_ACTOR_ASSEMBLY14_H
#define COD1_ACTOR_ASSEMBLY14_H
#include "cod1_native_source14.h"
#include "cod1_skin_pose.h"
#include "cod1_native_snapshot_arena.h"
#include "../qcommon/cod1_dobj_topology.h"
#include <stdint.h>
#define C1AA14_PARTS C1DT_MAX_MODELS
#define C1AA14_LODS 3
#define C1AA14_LIMIT (64u*1024u*1024u)
typedef struct {
 const char *modelName,*partsName,*tag;
 const void *model,*parts,*mesh;size_t modelBytes,partsBytes,meshBytes;
} c1aa14PartInput_t;
typedef struct {
 int count;
 size_t bytes;
 cnSourceSurface_t surfaces[XM14_SURFS];
} c1aa14LodMesh_t;
typedef struct {
 c1mrResource_t source;xm14Model model;cnSourcePart_t mesh;
 c1aa14LodMesh_t alternate[C1AA14_LODS-1];
 char tag[C1MR_NAME_MAX];
} c1aa14Part_t;
typedef struct {unsigned partCount;size_t sourceBytes;c1dtTopology_t topology;c1aa14Part_t part[C1AA14_PARTS];} c1aa14Resource_t;
typedef struct {const cnSourceSurface_t *surfaces;unsigned count;int lod;} c1aa14MeshView_t;
typedef unsigned char c1aa14Proofs_t[C1AA14_LODS][C1AA14_PARTS][XM14_SURFS];
#include "cod1_actor_geometry.h"
typedef struct {unsigned part,localSurface,lod;char material[XM14_NAME];int vertices,indexes;c1aa14Vertex_t *vertex;unsigned short *index;} c1aa14Surface_t;
typedef struct {
 unsigned partCount,boneCount,surfaceCount,firstBone[C1AA14_PARTS],partBones[C1AA14_PARTS];
 char modelName[C1AA14_PARTS][C1MR_NAME_MAX],boneName[C1DT_MAX_BONES][C1MR_NAME_MAX];
 cv14Transform world[C1DT_MAX_BONES];c1aa14Surface_t *surface;float bounds[2][3];
} c1aa14Frame_t;
static int C1AA14_Overlap(const void *a,size_t an,const void *b,size_t bn){uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;if(!a||!b||!an||!bn)return 0;return x<=y?y-x<an:x-y<bn;}
static size_t C1AA14_Align(size_t x){return (x+15u)&~(size_t)15u;}
static int C1AA14_Add(size_t *total,size_t bytes){if(bytes>C1AA14_LIMIT||*total>C1AA14_LIMIT-bytes)return 0;*total+=bytes;return 1;}
static int C1AA14_TransformValid(const cv14Transform *t){double n=0;int k;
 for(k=0;k<3;k++)if(!(t->p[k]>=-1000000.f&&t->p[k]<=1000000.f))return 0;
 for(k=0;k<4;k++){if(!(t->q[k]>=-1.001f&&t->q[k]<=1.001f))return 0;n+=(double)t->q[k]*t->q[k];}
 return n>=.999&&n<=1.001;
}
/* A DObj part owns one skeleton. Its LODs supply independent surfaces, skin
 * names and bone indices in that common skeleton. A hidden part retains all
 * its bones for attached parts and tag queries. */
static int C1AA14_MeshView(const c1aa14Part_t *part,int lod,c1aa14MeshView_t *view){
 int count;
 view->lod=lod;view->count=0;view->surfaces=NULL;
 if(lod==-1)return 1;
 if(lod<0||lod>=C1AA14_LODS)return 0;
 count=lod?part->alternate[lod-1].count:part->mesh.numSurfaces;
 if(count<1||count>XM14_SURFS||count!=part->model.ns[lod])return 0;
 view->count=(unsigned)count;
 view->surfaces=lod?part->alternate[lod-1].surfaces:part->mesh.surfaces;
 return 1;
}
static void C1AA14_DiscardLods(c1aa14Resource_t *r){
 unsigned p,lod,s;
 for(p=0;p<C1AA14_PARTS;p++){
  for(lod=0;lod<C1AA14_LODS-1;lod++){
   c1aa14LodMesh_t *mesh=&r->part[p].alternate[lod];
   for(s=0;s<XM14_SURFS;s++){
    free(mesh->surfaces[s].verts);free(mesh->surfaces[s].indexes);
   }
   r->sourceBytes-=mesh->bytes;memset(mesh,0,sizeof(*mesh));
  }
 }
}
static void C1AA14_Free(c1aa14Resource_t *r){
 unsigned p;
 if(!r)return;
 C1AA14_DiscardLods(r);
 for(p=0;p<C1AA14_PARTS;p++)CN_SourceFree(&r->part[p].mesh);
 free(r);
}
/* A decoded surface belongs to its composition. Even if the source is
 * already immutable, copy its variable storage before publishing the new
 * part. Destruction, an optional failed seal and delayed draw commands can
 * then retain the two resources for different lifetimes. */
static int C1AA14_CopySurfaces(cnSourceSurface_t *dst,const cnSourceSurface_t *src,
                              unsigned count,size_t limit,size_t *added){
 cnSourceSurface_t owned[XM14_SURFS]={0};
 unsigned i;size_t bytes=0;
 if(!count||count>XM14_SURFS)return 0;
 for(i=0;i<count;i++){
  const cnSourceSurface_t *a=src+i;
  cnSourceSurface_t *b=owned+i;
  size_t nv,ni;
  if(!a->verts||a->numVerts<1||a->numVerts>CV14_VERTS||
     !a->indexes||a->numIndexes<3||a->numIndexes>CV14_TRIS*3||a->numIndexes%3)goto failed;
  nv=(size_t)a->numVerts*sizeof(*a->verts);ni=(size_t)a->numIndexes*sizeof(*a->indexes);
  if(!C1AA14_Add(&bytes,nv)||!C1AA14_Add(&bytes,ni)||bytes>limit)goto failed;
  b->numVerts=a->numVerts;b->numIndexes=a->numIndexes;
  b->verts=malloc(nv);b->indexes=malloc(ni);
  if(!b->verts||!b->indexes)goto failed;
  memcpy(b->verts,a->verts,nv);memcpy(b->indexes,a->indexes,ni);
 }
 memcpy(dst,owned,count*sizeof(*dst));*added=bytes;return 1;
failed:
 for(i=0;i<count;i++){free(owned[i].verts);free(owned[i].indexes);}
 return 0;
}
/* Only a complete, validated registered mesh can enter here. Its raw
 * skeleton is local to the XModel. Tags, indices in the combined DObj,
 * material selection, skin pose, per-level bounds and current transforms
 * belong to the new assembly. */
static int C1AA14_CopyRegisteredLod(c1aa14Resource_t *r,unsigned p,unsigned lod,
                                    const c1aa14Part_t *src){
 c1aa14Part_t *part;c1aa14LodMesh_t *mesh;c1aa14MeshView_t view;size_t bytes;
 if(!src||!r||r->sourceBytes>C1AA14_LIMIT||r->partCount>C1AA14_PARTS||
    p>=r->partCount||!lod||lod>=C1AA14_LODS)return 0;
 part=r->part+p;mesh=part->alternate+lod-1;
 if(mesh->count||!C1AA14_MeshView(src,(int)lod,&view)||
    memcmp(&part->source,&src->source,sizeof(part->source))||
    memcmp(&part->model,&src->model,sizeof(part->model))||
    memcmp(&part->mesh.bind,&src->mesh.bind,sizeof(part->mesh.bind))||
    !C1AA14_CopySurfaces(mesh->surfaces,view.surfaces,view.count,C1AA14_LIMIT-r->sourceBytes,&bytes))return 0;
 mesh->count=(int)view.count;mesh->bytes=bytes;r->sourceBytes+=bytes;return 1;
}
/* Inputs and registered parts are exclusive alternatives at each index.
 * A registered part is borrowed only during this synchronous construction.
 * It has already been decoded and validated in the same model registry. */
static int C1AA14_Assemble(const c1aa14PartInput_t *inputs,unsigned count,
                           const c1aa14Part_t *const *registered,c1aa14Resource_t **out){
 c1aa14Resource_t *r;c1dtModelInput_t in[C1AA14_PARTS];unsigned i,j;size_t total;int v;
 if(!inputs||!count||count>C1AA14_PARTS||!out||*out||C1AA14_Overlap(out,sizeof(*out),inputs,count*sizeof(*inputs))||
    C1AA14_Overlap(out,sizeof(*out),registered,count*sizeof(*registered)))return 0;
 for(i=0;i<count;i++){
  const c1aa14PartInput_t *src=inputs+i;
  const c1aa14Part_t *prior=registered?registered[i]:NULL;
  if(prior){
   if(src->model||src->parts||src->mesh||src->modelBytes||src->partsBytes||src->meshBytes||
      C1AA14_Overlap(out,sizeof(*out),prior,sizeof(*prior))||
      !src->modelName||!src->partsName||strcmp(src->modelName,prior->source.modelName)||
      strcmp(src->partsName,prior->source.partsName)||!prior->source.skeleton.boneCount||
      prior->source.skeleton.boneCount>C1MR_BONES_MAX)return 0;
  }else if(!src->model||!src->parts||!src->mesh||!src->modelBytes||!src->partsBytes||!src->meshBytes||
      src->modelBytes>16u*1024u*1024u||src->partsBytes>16u*1024u*1024u||src->meshBytes>16u*1024u*1024u||
      C1AA14_Overlap(out,sizeof(*out),src->model,src->modelBytes)||
      C1AA14_Overlap(out,sizeof(*out),src->parts,src->partsBytes)||
      C1AA14_Overlap(out,sizeof(*out),src->mesh,src->meshBytes))return 0;
 }
 r=(c1aa14Resource_t*)calloc(1,sizeof(*r));if(!r)return 0;total=sizeof(*r);r->partCount=count;
 for(i=0;i<count;i++){
  c1aa14Part_t *p=&r->part[i];const c1aa14PartInput_t *src=inputs+i;
  const c1aa14Part_t *prior=registered?registered[i]:NULL;
  if(prior){
   p->source=prior->source;p->model=prior->model;p->mesh.bind=prior->mesh.bind;
  }else if(!C1MR_DecodeResource(src->modelName,src->model,src->modelBytes,src->partsName,src->parts,src->partsBytes,&p->source)||
           !XM14_Model(src->model,src->modelBytes,&p->model)||!CV14_Parts(src->parts,src->partsBytes,&p->mesh.bind))goto bad;
  if(strcmp(p->model.lod[0],p->source.partsName)||p->mesh.bind.n!=(int)p->source.skeleton.boneCount||
     (src->tag&&!C1DT_String(src->tag)))goto bad;
  if(src->tag)memcpy(p->tag,src->tag,strlen(src->tag)+1);
  for(j=0;j<p->source.skeleton.boneCount;j++)if(strcmp(p->mesh.bind.name[j],p->source.skeleton.boneName[j])||p->mesh.bind.parent[j]!=p->source.skeleton.parent[j]||
     !C1AA14_TransformValid(&p->mesh.bind.local[j]))goto bad;
  if(prior){
   c1aa14MeshView_t view;size_t bytes;
   if(!C1AA14_MeshView(prior,0,&view)||
      !C1AA14_CopySurfaces(p->mesh.surfaces,view.surfaces,view.count,C1AA14_LIMIT-total,&bytes))goto bad;
   p->mesh.numSurfaces=(int)view.count;
  }else if(!CN_SourceParseMesh(src->mesh,src->meshBytes,&p->mesh.bind,&p->mesh))goto bad;
  if(p->mesh.numSurfaces!=p->model.ns[0])goto bad;
  for(j=0;j<(unsigned)p->mesh.numSurfaces;j++){
   const cnSourceSurface_t *s=&p->mesh.surfaces[j];
   if(!p->model.skin[0][j][0]||!C1AA14_Add(&total,(size_t)s->numVerts*sizeof(*s->verts))||!C1AA14_Add(&total,(size_t)s->numIndexes*sizeof(*s->indexes)))goto bad;
   for(v=0;v<s->numVerts;v++)if(!s->verts[v].numWeights||s->verts[v].numWeights>CN_SOURCE_MAX_WEIGHTS)goto bad;
  }
  in[i].resource=&p->source;in[i].tagName=p->tag;
 }
 if(C1DT_Build(in,count,&r->topology)!=C1DT_OK||r->topology.modelCount!=count||r->topology.missingTagInputMask||r->topology.unmeldedRootInputMask)goto bad;
 r->sourceBytes=total;*out=r;return 1;
bad:C1AA14_Free(r);return 0;
}
static int C1AA14_Create(const c1aa14PartInput_t *inputs,unsigned count,c1aa14Resource_t **out){
 return C1AA14_Assemble(inputs,count,NULL,out);
}
/* Construction only, before sealing or registering the resource. Publish the
 * owned arrays only after every surface satisfies this level's material map. */
static int C1AA14_LoadLod(c1aa14Resource_t *r,unsigned p,unsigned lod,const void *data,size_t size){
 cnSourcePart_t decoded={0};c1aa14Part_t *part;c1aa14LodMesh_t *mesh;size_t total;int s;
 if(!r||r->partCount>C1AA14_PARTS||p>=r->partCount||!lod||lod>=C1AA14_LODS||!data||!size||size>16u*1024u*1024u)return 0;
 part=&r->part[p];mesh=&part->alternate[lod-1];total=r->sourceBytes;
 if(mesh->count||!part->model.lod[lod][0]||!CN_SourceParseMesh(data,size,&part->mesh.bind,&decoded))return 0;
 if(decoded.numSurfaces!=part->model.ns[lod])goto bad;
 for(s=0;s<decoded.numSurfaces;s++){
  const cnSourceSurface_t *surface=decoded.surfaces+s;
  if(!part->model.skin[lod][s][0]||!C1AA14_Add(&total,(size_t)surface->numVerts*sizeof(*surface->verts))||
     !C1AA14_Add(&total,(size_t)surface->numIndexes*sizeof(*surface->indexes)))goto bad;
 }
 memcpy(mesh->surfaces,decoded.surfaces,(size_t)decoded.numSurfaces*sizeof(*mesh->surfaces));
 mesh->count=decoded.numSurfaces;mesh->bytes=total-r->sourceBytes;r->sourceBytes=total;return 1;
bad:CN_SourceFree(&decoded);return 0;
}
/* Registration can own the parts separately. Both forms use the same
 * topology, pose validation, skinning and detached geometry code below. */
typedef struct {
 const void *storage;size_t bytes;
 const c1dtTopology_t *topology;
 unsigned partCount;
 const c1aa14Part_t *part[C1AA14_PARTS];
} c1aa14View_t;
static int C1AA14_RawView(const c1aa14Resource_t *r,c1aa14View_t *view){
 unsigned i;
 if(!r||!r->partCount||r->partCount>C1AA14_PARTS)return 0;
 view->storage=r;view->bytes=sizeof(*r);
 view->topology=&r->topology;view->partCount=r->partCount;
 for(i=0;i<r->partCount;i++)view->part[i]=r->part+i;
 return 1;
}
static int C1AA14_Bone(const c1aa14View_t *r,unsigned index,cv14Transform *world,unsigned char *state){
 const c1dtBone_t *b;const c1aa14Part_t *p;cv14Transform value;
 if(index>=r->topology->boneCount||state[index]==1)return 0;if(state[index]==2)return 1;state[index]=1;b=&r->topology->bones[index];
 if(b->modelIndex>=r->partCount)return 0;p=r->part[b->modelIndex];if(b->localBone>=(unsigned)p->mesh.bind.n)return 0;
 if(b->duplicateBone>=0){if(!C1AA14_Bone(r,(unsigned)b->duplicateBone,world,state))return 0;value=world[b->duplicateBone];}
 else {if(b->parentBone<0||!C1AA14_Bone(r,(unsigned)b->parentBone,world,state))return 0;CV14_Compose(&world[b->parentBone],&p->mesh.bind.local[b->localBone],&value);}
 if(!C1AA14_TransformValid(&value))return 0;world[index]=value;state[index]=2;return 1;
}

#ifdef C1AA14_PARALLEL
#include "../qcommon/cod1_jobs.h"
typedef struct {const c1aa14MeshView_t *mesh;const cnSkinPose_t *pose;c1aa14Surface_t *dest;unsigned surfaces;} c1aa14SkinJob;
static int C1AA14_SkinJob(void *context,unsigned first,unsigned end){
 c1aa14SkinJob *job=(c1aa14SkinJob*)context;unsigned j,s,base=0;int k;float norm;
 for(s=0;s<job->surfaces && base<end;s++){
 const c1aa14Surface_t *surface=job->dest+s;
 const cnSourceSurface_t *source=job->mesh[surface->part].surfaces+surface->localSurface;
 unsigned n=(unsigned)job->dest[s].vertices,lo=first>base?first-base:0,hi=end-base<n?end-base:n;
 for(j=lo;j<hi;j++){
  c1aa14Vertex_t *v=job->dest[s].vertex+j;
  if(!CN_SourceSkinPrepared(source->verts+j,job->pose+surface->part,v->xyz,v->normal))return 0;
  norm=0;for(k=0;k<3;k++)norm+=v->normal[k]*v->normal[k];if(!(norm>1e-15f&&norm<1e15f))return 0;norm=sqrtf(norm);
  for(k=0;k<3;k++)v->normal[k]/=norm;
  memcpy(v->uv,source->verts[j].uv,8);
 }base+=n;
 }return 1;
}
/* Each part reads its own contiguous range of the private world array
 * built by CaptureInto. It stays immutable through the synchronous join.
 * No pointer to that array is stored in the queued geometry. */
static int C1AA14_TrySkin(const c1aa14View_t *r,const c1dtTopology_t *topology,
                        const cv14Transform *world,c1aa14Frame_t *frame,
                        unsigned char *cursor,unsigned vertices,const c1aa14MeshView_t *mesh){
 cnSkinPose_t pose[C1AA14_PARTS];
 c1aa14SkinJob job;c1jFp before;unsigned p,s,i,at=0;
 C1J_FpGet(&before);
 if((before.control&63)!=63||(before.mxcsr&0x1f80)!=0x1f80)return 0;
 for(p=0;p<r->partCount;p++){
  const c1aa14Part_t *part=r->part[p];unsigned first=topology->models[p].firstBone;
  frame->firstBone[p]=first;frame->partBones[p]=topology->models[p].boneCount;
  strcpy(frame->modelName[p],part->source.modelName);
  for(i=0;i<(unsigned)part->mesh.bind.n;i++)strcpy(frame->boneName[first+i],part->mesh.bind.name[i]);
  if(!mesh[p].count)continue;
  if(!CN_SourcePrepareSkinWorld(world+first,part->mesh.bind.n,pose+p))goto fallback;
  for(s=0;s<mesh[p].count;s++,at++){
   const cnSourceSurface_t *source=mesh[p].surfaces+s;c1aa14Surface_t *dest=frame->surface+at;
   dest->part=p;dest->lod=(unsigned)mesh[p].lod;dest->localSurface=s;strcpy(dest->material,part->model.skin[mesh[p].lod][s]);dest->vertices=source->numVerts;dest->indexes=source->numIndexes;
   dest->vertex=(c1aa14Vertex_t*)cursor;cursor+=C1AA14_Align((size_t)dest->vertices*sizeof(*dest->vertex));
   dest->index=(unsigned short*)cursor;cursor+=C1AA14_Align((size_t)dest->indexes*sizeof(*dest->index));
   memcpy(dest->index,source->indexes,(size_t)dest->indexes*sizeof(*dest->index));
  }
 }
 job.mesh=mesh;job.pose=pose;job.dest=frame->surface;job.surfaces=at;
 if(C1J_ParallelFor(vertices,512,C1AA14_SkinJob,&job))return 1;
fallback:C1J_FpRestore(&before,0,0);return 0;
}
#endif

static c1aa14Frame_t *C1AA14_CaptureInto(const c1aa14View_t *r,const cv14Transform *currentBodyWorld,unsigned bodyBones,cnsArena_t *arena,int full,int sealed,const c1aa14Proofs_t *weightProof,const signed char *levels,cnsArena_t *geometry){
 c1dtModelInput_t inputs[C1AA14_PARTS];c1dtTopology_t topology;cv14Transform world[C1DT_MAX_BONES];unsigned char state[C1DT_MAX_BONES];
 c1aa14Frame_t *frame;unsigned char *cursor;size_t bytes,before;unsigned p,s,i,ns=0,at=0,totalVertices=0;int j,k,w,parallelDone=0;float norm;cnSkinPose_t skinPose;
 c1aa14MeshView_t mesh[C1AA14_PARTS];unsigned proofBit=0;size_t metadata,geometryBefore=0;
#if defined(_MSC_VER) && defined(_M_IX86)
 if(weightProof){unsigned short cw;__asm fnstcw cw
  proofBit=(cw&0x0300)==0?2:((cw&0x0300)==0x0200||(cw&0x0300)==0x0300?1:0);
 }
#endif
 if(!r||!currentBodyWorld||!arena||!arena->data||!r->partCount||r->partCount>C1AA14_PARTS||arena->used>arena->capacity||
    (uintptr_t)arena->data>UINTPTR_MAX-arena->capacity||C1AA14_Overlap(arena->data,arena->capacity,r->storage,r->bytes)||C1AA14_Overlap(arena->data,arena->capacity,arena,sizeof(*arena))||
    bodyBones!=(full?r->topology->boneCount:r->part[0]->source.skeleton.boneCount)||!bodyBones||bodyBones>=C1DT_MAX_BONES)return NULL;
 if(sealed)topology=*r->topology;else {
 for(p=0;p<r->partCount;p++){inputs[p].resource=&r->part[p]->source;inputs[p].tagName=r->part[p]->tag;}
 if(C1DT_Build(inputs,r->partCount,&topology)!=C1DT_OK||memcmp(&topology,r->topology,sizeof(topology)))return NULL;
 }
 memset(state,0,sizeof(state));memcpy(world,currentBodyWorld,bodyBones*sizeof(*world));for(i=0;i<bodyBones;i++){if(!C1AA14_TransformValid(&world[i]))return NULL;state[i]=2;}
 if(full)for(i=0;i<bodyBones;i++)if(topology.bones[i].duplicateBone>=0&&memcmp(world+i,world+topology.bones[i].duplicateBone,sizeof(*world)))return NULL;
 for(i=bodyBones;i<topology.boneCount;i++)if(!C1AA14_Bone(r,i,world,state))return NULL;
 bytes=C1AA14_Align(sizeof(*frame));
 for(p=0;p<r->partCount;p++){
  const c1aa14Part_t *part=r->part[p];int lod=levels?levels[p]:0;
  if(!C1AA14_MeshView(part,lod,mesh+p)||part->mesh.bind.n!=(int)part->source.skeleton.boneCount)return NULL;
  if(!sealed){
   unsigned other;
   /* Raw callers still own unselected arrays. No destination may overwrite
    * those allocations while emitting geometry for another level. */
   for(other=0;other<C1AA14_LODS;other++){
    c1aa14MeshView_t keep;
    if((int)other==lod||(other&&!part->alternate[other-1].count))continue;
    if(!C1AA14_MeshView(part,(int)other,&keep))return NULL;
    for(s=0;s<keep.count;s++){
     const cnSourceSurface_t *sf=keep.surfaces+s;
     if(sf->numVerts<1||sf->numVerts>CV14_VERTS||sf->numIndexes<3||sf->numIndexes>CV14_TRIS*3||
        C1AA14_Overlap(arena->data,arena->capacity,sf->verts,(size_t)sf->numVerts*sizeof(*sf->verts))||
        C1AA14_Overlap(arena->data,arena->capacity,sf->indexes,(size_t)sf->numIndexes*sizeof(*sf->indexes)))return NULL;
    }
   }
  }
  ns+=mesh[p].count;
  for(s=0;s<mesh[p].count;s++){
   const cnSourceSurface_t *surface=mesh[p].surfaces+s;
   if(!surface->verts||!surface->indexes||surface->numVerts<1||surface->numVerts>CV14_VERTS||surface->numIndexes<3||surface->numIndexes>CV14_TRIS*3||surface->numIndexes%3||
      !memchr(part->model.skin[lod][s],0,XM14_NAME)||!part->model.skin[lod][s][0]||C1AA14_Overlap(arena->data,arena->capacity,surface->verts,surface->numVerts*sizeof(*surface->verts))||
      C1AA14_Overlap(arena->data,arena->capacity,surface->indexes,surface->numIndexes*sizeof(*surface->indexes))||
      !C1AA14_Add(&bytes,C1AA14_Align((size_t)surface->numVerts*sizeof(c1aa14Vertex_t)))||!C1AA14_Add(&bytes,C1AA14_Align((size_t)surface->numIndexes*sizeof(unsigned short))))return NULL;
   totalVertices+=(unsigned)surface->numVerts;
   if(!sealed)for(j=0;j<surface->numIndexes;j++)if(surface->indexes[j]>=surface->numVerts)return NULL;
   if(!weightProof||!((*weightProof)[lod][p][s]&proofBit))for(j=0;j<surface->numVerts;j++){
    const cnSourceVertex_t *vertex=&surface->verts[j];double sum=0;
    if(!vertex->numWeights||vertex->numWeights>CN_SOURCE_MAX_WEIGHTS||vertex->normalBone>=(unsigned)part->mesh.bind.n)return NULL;
    for(w=0;w<vertex->numWeights;w++){const cnSourceWeight_t *weight=vertex->weight+w;if(weight->bone>=(unsigned)part->mesh.bind.n||!(weight->weight>=0&&weight->weight<=1))return NULL;sum+=weight->weight;}
    if(!(sum>=.999&&sum<=1.001))return NULL;
   }
  }
 }
 if(!ns||!C1AA14_Add(&bytes,C1AA14_Align((size_t)ns*sizeof(c1aa14Surface_t))))return NULL;
 metadata=C1AA14_Align(sizeof(*frame))+C1AA14_Align((size_t)ns*sizeof(*frame->surface));
 before=arena->used;frame=(c1aa14Frame_t*)CNS_Alloc(arena,geometry?metadata:bytes,16);if(!frame)return NULL;
 memset(frame,0,geometry?metadata:bytes);frame->partCount=r->partCount;frame->boneCount=topology.boneCount;frame->surfaceCount=ns;
 memcpy(frame->world,world,topology.boneCount*sizeof(*world));frame->surface=(c1aa14Surface_t*)((unsigned char*)frame+C1AA14_Align(sizeof(*frame)));
 if(geometry){
  geometryBefore=geometry->used;cursor=CNS_Alloc(geometry,bytes-metadata,16);
  if(!cursor)goto bad;
 }else cursor=(unsigned char*)frame+metadata;
 for(k=0;k<3;k++){frame->bounds[0][k]=FLT_MAX;frame->bounds[1][k]=-FLT_MAX;}
#ifdef C1AA14_PARALLEL
 if(totalVertices>512&&C1J_Enabled())parallelDone=C1AA14_TrySkin(r,&topology,world,frame,cursor,totalVertices,mesh);
#endif
 for(p=0;p<r->partCount;p++){
  const c1aa14Part_t *part=r->part[p];unsigned first=topology.models[p].firstBone,firstSurface=at;
  if(!parallelDone){
  frame->firstBone[p]=first;frame->partBones[p]=topology.models[p].boneCount;strcpy(frame->modelName[p],part->source.modelName);
  for(i=0;i<(unsigned)part->mesh.bind.n;i++)strcpy(frame->boneName[first+i],part->mesh.bind.name[i]);
  if(!mesh[p].count)continue;
  if(!CN_SourcePrepareSkinWorld(world+first,part->mesh.bind.n,&skinPose))goto bad;
  for(s=0;s<mesh[p].count;s++,at++){
   const cnSourceSurface_t *source=mesh[p].surfaces+s;c1aa14Surface_t *dest=frame->surface+at;dest->part=p;dest->lod=(unsigned)mesh[p].lod;dest->localSurface=s;strcpy(dest->material,part->model.skin[mesh[p].lod][s]);dest->vertices=source->numVerts;dest->indexes=source->numIndexes;
   dest->vertex=(c1aa14Vertex_t*)cursor;cursor+=C1AA14_Align((size_t)dest->vertices*sizeof(*dest->vertex));dest->index=(unsigned short*)cursor;cursor+=C1AA14_Align((size_t)dest->indexes*sizeof(*dest->index));memcpy(dest->index,source->indexes,(size_t)dest->indexes*sizeof(*dest->index));
  }
  }else at+=mesh[p].count;
   /* Immutable source/pose and disjoint vertex slots until join. Bounds retain
    * the original vertex order, including the tie behaviour of signed zero. */
  for(s=0;s<mesh[p].count;s++){
   const cnSourceSurface_t *source=mesh[p].surfaces+s;c1aa14Surface_t *dest=frame->surface+firstSurface+s;
   for(j=0;j<dest->vertices;j++){
    c1aa14Vertex_t *v=dest->vertex+j;if(!parallelDone){if(!CN_SourceSkinPrepared(source->verts+j,&skinPose,v->xyz,v->normal))goto bad;
    norm=0;for(k=0;k<3;k++)norm+=v->normal[k]*v->normal[k];if(!(norm>1e-15f&&norm<1e15f))goto bad;norm=sqrtf(norm);
    for(k=0;k<3;k++)v->normal[k]/=norm;memcpy(v->uv,source->verts[j].uv,8);}
    for(k=0;k<3;k++){if(v->xyz[k]<frame->bounds[0][k])frame->bounds[0][k]=v->xyz[k];if(v->xyz[k]>frame->bounds[1][k])frame->bounds[1][k]=v->xyz[k];}
   }
  }
 }
 return frame;
bad:arena->used=before;if(geometry)geometry->used=geometryBefore;return NULL;
}
static c1aa14Frame_t *C1AA14_CaptureCheckedMode(const c1aa14Resource_t *r,const cv14Transform *pose,unsigned bones,cnsArena_t *arena,int full,int sealed,const c1aa14Proofs_t *proofs,const signed char *levels){
 c1aa14View_t view;
 if(!C1AA14_RawView(r,&view))return NULL;
 return C1AA14_CaptureInto(&view,pose,bones,arena,full,sealed,proofs,levels,NULL);
}
/* The raw API retains every topology/index check. The registered path is
 * reserved for separately owned OS-protected source allocations. All current
 * pose, arena, skinning and rollback checks remain common. Weight arithmetic
 * can only be elided by the separate read-only exact-arithmetic proof. */
static c1aa14Frame_t *C1AA14_CaptureMode(const c1aa14Resource_t*r,const cv14Transform*pose,unsigned bones,cnsArena_t*arena,int full){return C1AA14_CaptureCheckedMode(r,pose,bones,arena,full,0,NULL,NULL);}
static c1aa14Frame_t *C1AA14_Capture(const c1aa14Resource_t*r,const cv14Transform*body,unsigned bones,cnsArena_t*arena){return C1AA14_CaptureMode(r,body,bones,arena,0);}
/* Version2 supplies every actual ordered DObj bone, including animated HEAD.
 * No secondary bind composition is performed a second time. */
static c1aa14Frame_t *C1AA14_CaptureFull(const c1aa14Resource_t*r,const cv14Transform*pose,unsigned bones,cnsArena_t*arena){return C1AA14_CaptureMode(r,pose,bones,arena,1);}
static int C1AA14_FindTag(const c1aa14Frame_t *frame,unsigned part,const char *name,cv14Transform *out){unsigned i,first;
 if(!frame||!name||!out||part>=frame->partCount||part>=C1AA14_PARTS||frame->boneCount>=C1DT_MAX_BONES||strncmp(name,"tag_",4)||!C1DT_String(name))return 0;first=frame->firstBone[part];
 if(first>frame->boneCount||frame->partBones[part]>frame->boneCount-first)return 0;
 for(i=frame->partBones[part];i>0;i--)if(!strcmp(name,frame->boneName[first+i-1])){*out=frame->world[first+i-1];return 1;}return 0;
}
#endif
