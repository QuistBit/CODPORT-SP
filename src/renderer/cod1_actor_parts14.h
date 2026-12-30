/* Per-XModel immutable storage. The references live outside protected data.
 * A published composition retains a reference for each occurrence, including
 * repeated parts. No entity, active pose, tag or shader binding is inherited. */
#ifndef COD1_ACTOR_PARTS14_H
#define COD1_ACTOR_PARTS14_H
#include "cod1_actor_sealed14.h"
#include "cod1_actor_bounds575.h"

typedef struct {
 unsigned control;
 cv14Transform world[C1DT_MAX_BONES];
 float bounds[C1AA14_PARTS][2][3];
} c1aa14Initial_t;

typedef struct {
 c1aa14Part_t part;
 size_t bytes,meshBytes;
 unsigned proofControl,bindControl;
 unsigned char proof[C1AA14_LODS][XM14_SURFS];
 /* Bases and tags can change. Only an identical composed bind can reuse
  * the result of the original registration skinning pass. */
 cv14Transform bind[C1DT_MAX_BONES];
 float bound[2][3];
 c1aaBounds575_t local[C1AA14_LODS];
} c1aa14PartData_t;
typedef struct c1aa14PartRef_s {
 struct c1aa14PartRef_s *next;
 const c1aa14PartData_t *data;
 unsigned refs;
} c1aa14PartRef_t;
typedef struct {
 c1aa14View_t view;
 c1dtTopology_t topology;
 c1aa14Proofs_t proofs;
 c1aa14PartRef_t *pin[C1AA14_PARTS];
 size_t sourceBytes;
} c1aa14Composition_t;

/* A different precision, rounding mode, exception mask or FTZ/DAZ state
 * must run the full operation. Sticky exception flags are not controls. */
static unsigned C1AA14_PartControl(void){
#if defined(_MSC_VER) && defined(_M_IX86)
 unsigned short cw;unsigned mx;
 __asm fnstcw cw
 __asm stmxcsr mx
 if((cw&63)==63&&(mx&0x1f80)==0x1f80)
  return (unsigned)cw|((mx&0xffc0u)<<16);
#endif
 return 0;
}
static void *C1AA14_PartAlloc(size_t bytes){
#ifdef _WIN32
 return VirtualAlloc(NULL,bytes,0x3000,0x04);
#else
 (void)bytes;return NULL;
#endif
}
static void C1AA14_PartFree(const void *p){
#ifdef _WIN32
 if(p)VirtualFree((void *)p,0,0x8000);
#else
 (void)p;
#endif
}
static int C1AA14_PartProtect(void *p,size_t bytes){
#ifdef _WIN32
 unsigned long old;
 return VirtualProtect(p,bytes,0x02,&old)!=0;
#else
 (void)p;(void)bytes;return 0;
#endif
}
static int C1AA14_RetainPart(c1aa14PartRef_t *ref){
 if(!ref||!ref->data||!ref->refs||ref->refs==~0u)return 0;
 ++ref->refs;return 1;
}
static void C1AA14_DropPart(c1aa14PartRef_t *ref){
 if(ref&&!--ref->refs){C1AA14_PartFree(ref->data);free(ref);}
}
static void C1AA14_ReleaseView(const c1aa14Composition_t *c){
 unsigned p;
 if(!c)return;
 for(p=0;p<C1AA14_PARTS;p++)C1AA14_DropPart(c->pin[p]);
 C1AA14_PartFree(c);
}

/* This input is the full ordinary bind capture. Reduce each part over the
 * actual stored floats in surface/vertex order, preserving signed-zero ties. */
static void C1AA14_Initial(const c1aa14Frame_t *frame,c1aa14Initial_t *out){
 unsigned p,s,j,k;
 out->control=C1AA14_PartControl();
 if(!out->control)return;
 memcpy(out->world,frame->world,frame->boneCount*sizeof(*frame->world));
 for(p=0;p<frame->partCount;p++)for(k=0;k<3;k++){
  out->bounds[p][0][k]=FLT_MAX;out->bounds[p][1][k]=-FLT_MAX;
 }
 for(s=0;s<frame->surfaceCount;s++){
  const c1aa14Surface_t *sf=frame->surface+s;
  float (*bounds)[3]=out->bounds[sf->part];
  for(j=0;j<(unsigned)sf->vertices;j++)for(k=0;k<3;k++){
   float x=sf->vertex[j].xyz[k];
   if(x<bounds[0][k])bounds[0][k]=x;
   if(x>bounds[1][k])bounds[1][k]=x;
  }
 }
}

/* Only after a successful ordinary construction, bind capture and optional
 * LOD load. The old full seal remains available on allocation/protection
 * failure. Partial LOD sets stay eligible for a later ordinary retry. */
static c1aa14PartRef_t *C1AA14_FreezePart(const c1aa14Resource_t *raw,
                                         unsigned p,const c1aa14Initial_t *initial){
 const c1aa14Part_t *src=&raw->part[p];
 const c1dtModel_t *m=raw->topology.models+p;
 size_t bytes=C1AA14_Align(sizeof(c1aa14PartData_t)),meshBytes=0;
 c1aa14PartData_t *data;
 c1aa14PartRef_t *ref;
 unsigned char *cursor;
 unsigned lod,s,j;
 if(m->resource!=&src->source||m->boneCount!=(unsigned)src->mesh.bind.n||
    !m->boneCount||m->boneCount>=C1DT_MAX_BONES||
    m->firstBone>=C1DT_MAX_BONES-m->boneCount)return NULL;
 for(lod=0;lod<C1AA14_LODS;lod++){
  c1aa14MeshView_t mesh;
  if(lod&&!src->alternate[lod-1].count)continue;
  if(!C1AA14_MeshView(src,(int)lod,&mesh))return NULL;
  for(s=0;s<mesh.count;s++){
   const cnSourceSurface_t *sf=mesh.surfaces+s;size_t nv,ni;
   if(!sf->verts||!sf->indexes||sf->numVerts<1||sf->numVerts>CV14_VERTS||
      sf->numIndexes<3||sf->numIndexes>CV14_TRIS*3||sf->numIndexes%3)return NULL;
   nv=(size_t)sf->numVerts*sizeof(*sf->verts);ni=(size_t)sf->numIndexes*sizeof(*sf->indexes);
   if(!C1AA14_Add(&meshBytes,nv)||!C1AA14_Add(&meshBytes,ni)||
      !C1AA14_Add(&bytes,C1AA14_Align(nv))||!C1AA14_Add(&bytes,C1AA14_Align(ni)))return NULL;
   for(j=0;j<(unsigned)sf->numIndexes;j++)if(sf->indexes[j]>=sf->numVerts)return NULL;
  }
 }
 ref=malloc(sizeof(*ref));if(!ref)return NULL;
 data=C1AA14_PartAlloc(bytes);
 if(!data){free(ref);return NULL;}
 data->bytes=bytes;data->meshBytes=meshBytes;
 data->part=*src;memset(data->part.tag,0,sizeof(data->part.tag));
 data->proofControl=C1AA14_PartControl();
 data->bindControl=initial->control;
 if(data->bindControl){
  memcpy(data->bind,initial->world+m->firstBone,m->boneCount*sizeof(*data->bind));
  memcpy(data->bound,initial->bounds[p],sizeof(data->bound));
 }
 cursor=(unsigned char *)data+C1AA14_Align(sizeof(*data));
 for(lod=0;lod<C1AA14_LODS;lod++){
  cnSourceSurface_t *dst=lod?data->part.alternate[lod-1].surfaces:data->part.mesh.surfaces;
  unsigned count=lod?(unsigned)src->alternate[lod-1].count:(unsigned)src->mesh.numSurfaces;
  c1aaBounds575_t *local=&data->local[lod];
  for(s=0;s<count;s++){
   cnSourceSurface_t *sf=dst+s;
   size_t nv=(size_t)sf->numVerts*sizeof(*sf->verts),ni=(size_t)sf->numIndexes*sizeof(*sf->indexes);
   data->proof[lod][s]=C1AA14_WeightProof(sf,m->boneCount);
   memcpy(cursor,sf->verts,nv);sf->verts=(cnSourceVertex_t *)cursor;cursor+=C1AA14_Align(nv);
   memcpy(cursor,sf->indexes,ni);sf->indexes=(unsigned short *)cursor;cursor+=C1AA14_Align(ni);
  }
  memset(dst+count,0,(XM14_SURFS-count)*sizeof(*dst));
  if(!count)continue;
  local->bones=m->boneCount;
  if(C1AA575_Append(&data->part,lod,0,m->boneCount,local))local->resource=&data->part;
 }
 if((size_t)(cursor-(unsigned char*)data)!=bytes||!C1AA14_PartProtect(data,bytes)){
  C1AA14_PartFree(data);free(ref);return NULL;
 }
 ref->next=NULL;ref->data=data;ref->refs=1;return ref;
}

/* Build an independent topology for every definition. Part-local proof bits
 * follow the new order. Source limits remain those of the raw constructor. */
static c1aa14Composition_t *C1AA14_Compose(c1aa14PartRef_t *const *pins,
                                           const c1aa14PartInput_t *inputs,unsigned count){
 c1aa14Composition_t *c;
 c1dtModelInput_t in[C1AA14_PARTS];unsigned p,l;
 size_t total=sizeof(c1aa14Resource_t);
 size_t sealed=C1AA14_Align(total)+C1AA14_Align(sizeof(c1aa14Proofs_t));
 if(!count||count>C1AA14_PARTS)return NULL;
 c=C1AA14_PartAlloc(sizeof(*c));if(!c)return NULL;
 c->view.storage=c;c->view.bytes=sizeof(*c);c->view.topology=&c->topology;c->view.partCount=count;
 for(p=0;p<count;p++){
  const c1aa14PartData_t *data;
  if(!C1AA14_RetainPart(pins[p]))goto bad;
  c->pin[p]=pins[p];data=pins[p]->data;
  if(!inputs[p].modelName||!inputs[p].partsName||
     strcmp(data->part.source.modelName,inputs[p].modelName)||
     strcmp(data->part.source.partsName,inputs[p].partsName)||
     !C1AA14_Add(&total,data->meshBytes)||
     !C1AA14_Add(&sealed,data->bytes-C1AA14_Align(sizeof(*data))))goto bad;
  c->view.part[p]=&data->part;
  for(l=0;l<C1AA14_LODS;l++)memcpy(c->proofs[l][p],data->proof[l],sizeof(data->proof[l]));
  in[p].resource=&data->part.source;in[p].tagName=inputs[p].tag;
 }
 c->sourceBytes=total;
 if(C1DT_Build(in,count,&c->topology)!=C1DT_OK||c->topology.modelCount!=count||
    c->topology.missingTagInputMask||c->topology.unmeldedRootInputMask||
    !C1AA14_PartProtect(c,sizeof(*c)))goto bad;
 return c;
bad:C1AA14_ReleaseView(c);return NULL;
}

static int C1AA14_ViewOverlap(const c1aa14Composition_t *c,const void *ptr,size_t bytes){
 unsigned p;
 if(C1AA14_Overlap(ptr,bytes,c,sizeof(*c)))return 1;
 for(p=0;p<c->view.partCount;p++){
  const c1aa14PartRef_t *ref=c->pin[p];
  if(C1AA14_Overlap(ptr,bytes,ref,sizeof(*ref))||
     C1AA14_Overlap(ptr,bytes,ref->data,ref->data->bytes))return 1;
 }
 return 0;
}
/* Compact scratch and optional frame arenas must miss every owned span,
 * including invisible parts and all LODs. Never leave a source pointer in
 * backend geometry. */
static c1aa14Frame_t *C1AA14_CaptureParts(const c1aa14Composition_t *c,
 const cv14Transform *pose,unsigned bones,cnsArena_t *scratch,cnsArena_t *geometry,
 int full,const signed char *levels,const unsigned *enabled){
 const cnsArena_t *areas[2];unsigned i;
 if(!c||!scratch||scratch==geometry||c->view.storage!=c||c->view.topology!=&c->topology||
    !c->view.partCount||c->view.partCount>C1AA14_PARTS)return NULL;
 areas[0]=scratch;areas[1]=geometry;
 for(i=0;i<(geometry?2u:1u);i++){
  const cnsArena_t *a=areas[i];
  if(!a->data||a->used>a->capacity||(uintptr_t)a->data>UINTPTR_MAX-a->capacity||
     C1AA14_ViewOverlap(c,a,sizeof(*a))||C1AA14_ViewOverlap(c,a->data,a->capacity)||
     C1AA14_Overlap(a->data,a->capacity,scratch,sizeof(*scratch))||
     C1AA14_Overlap(a->data,a->capacity,geometry,sizeof(*geometry)))return NULL;
 }
 if(geometry&&C1AA14_Overlap(scratch->data,scratch->capacity,geometry->data,geometry->capacity))return NULL;
 if(levels&&enabled)for(i=0;i<c->view.partCount;i++){
  int lod=levels[i];
  if(lod>=C1AA14_LODS||(lod>0&&!(enabled[i]&(1u<<lod))))return NULL;
 }
 return C1AA14_CaptureInto(&c->view,pose,bones,scratch,full,1,&c->proofs,levels,geometry);
}

static int C1AA14_ComposeBounds(const c1aa14Composition_t *c,const unsigned *enabled,
                                 unsigned levels,c1aaBounds575_t *out){
 unsigned p,l,j,k,control=C1AA14_PartControl();
 memset(out,0,sizeof(*out));out->bones=c->topology.boneCount;
 for(p=0;p<c->view.partCount;p++){
  const c1aa14PartData_t *data=c->pin[p]->data;
  const c1dtModel_t *m=c->topology.models+p;
  for(l=0;l<levels;l++){
   const c1aaBounds575_t *local=&data->local[l];
   if(l&&!(enabled[p]&(1u<<l)))continue;
   if(!control||control!=data->proofControl){
    if(!C1AA575_Append(&data->part,l,m->firstBone,m->boneCount,out))return 0;
    continue;
   }
   if(local->resource!=&data->part||local->bones!=m->boneCount)return 0;
   for(j=0;j<m->boneCount;j++)if(local->used[j]){
    unsigned b=m->firstBone+j;
    for(k=0;k<3;k++){
     if(!out->used[b]||local->offset[j][0][k]<out->offset[b][0][k])out->offset[b][0][k]=local->offset[j][0][k];
     if(!out->used[b]||local->offset[j][1][k]>out->offset[b][1][k])out->offset[b][1][k]=local->offset[j][1][k];
    }
    out->used[b]=1;
   }
  }
 }
 out->resource=c;return 1;
}

/* Model-space registration bind only. A changed attachment can move an
 * otherwise identical part. Always rebuild its world transforms first.
 * A miss falls back to actual C1AA14_CaptureInto for the new composition. */
static int C1AA14_Rebind(const c1aa14Composition_t *c,const cv14Transform *body,
                            unsigned n,float bounds[2][3]){
 unsigned p,i,k,control=C1AA14_PartControl();
 unsigned char state[C1DT_MAX_BONES]={0};
 cv14Transform world[C1DT_MAX_BONES];
 if(!control||!n||n!=c->topology.models[0].boneCount)return 0;
 memcpy(world,body,n*sizeof(*world));
 for(i=0;i<n;i++){if(!C1AA14_TransformValid(world+i))return 0;state[i]=2;}
 for(i=n;i<c->topology.boneCount;i++)if(!C1AA14_Bone(&c->view,i,world,state))return 0;
 for(k=0;k<3;k++){bounds[0][k]=FLT_MAX;bounds[1][k]=-FLT_MAX;}
 for(p=0;p<c->view.partCount;p++){
  const c1aa14PartData_t *data=c->pin[p]->data;
  const c1dtModel_t *m=c->topology.models+p;
  if(data->bindControl!=control||
     memcmp(world+m->firstBone,data->bind,m->boneCount*sizeof(*world)))return 0;
  for(k=0;k<3;k++){
   if(data->bound[0][k]<bounds[0][k])bounds[0][k]=data->bound[0][k];
   if(data->bound[1][k]>bounds[1][k])bounds[1][k]=data->bound[1][k];
  }
 }
 return 1;
}

static size_t C1AA14_BindBytes(const c1aa14Composition_t *c){
 unsigned p,s,count=0;size_t bytes=C1AA14_Align(sizeof(c1aa14Frame_t));
 for(p=0;p<c->view.partCount;p++){
  const c1aa14PartData_t *data=c->pin[p]->data;
  for(s=0;s<(unsigned)data->part.mesh.numSurfaces;s++){
   const cnSourceSurface_t *sf=data->part.mesh.surfaces+s;
   count++;
   if(!C1AA14_Add(&bytes,C1AA14_Align((size_t)sf->numVerts*sizeof(c1aa14Vertex_t)))||
      !C1AA14_Add(&bytes,C1AA14_Align((size_t)sf->numIndexes*sizeof(unsigned short))))return 0;
  }
 }
 if(!count||!C1AA14_Add(&bytes,C1AA14_Align(count*sizeof(c1aa14Surface_t)))||
    bytes>16u*1024u*1024u)return 0;
 return bytes;
}
#endif
