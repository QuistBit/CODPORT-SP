/* This index owns one reference per published XModel. It expires on reset.
 * Pending frames keep only the independent references of their composition.
 * Only committed registrations can populate a bucket. */
#define R_ACTOR_PART_BUCKETS 128
static c1aa14PartRef_t *actorPartIndex[R_ACTOR_PART_BUCKETS];
static unsigned R_ActorBucket(const char *name){
 unsigned h=0;
 while(*name)h=h*33u+(unsigned char)*name++;
 return h%R_ACTOR_PART_BUCKETS;
}
static c1aa14PartRef_t *R_FindActorPin(const char *name){
 c1aa14PartRef_t *pin;
 for(pin=actorPartIndex[R_ActorBucket(name)];pin;pin=pin->next)
  if(!strcmp(pin->data->part.source.modelName,name))return pin;
 return NULL;
}
static void R_IndexActorParts(const c1aa14Composition_t *c){
 unsigned p;
 if(!c)return;
 for(p=0;p<c->view.partCount;p++){
  c1aa14PartRef_t *pin=c->pin[p];
  const char *name=pin->data->part.source.modelName;
  unsigned bucket;
  if(R_FindActorPin(name)||!C1AA14_RetainPart(pin))continue;
  bucket=R_ActorBucket(name);pin->next=actorPartIndex[bucket];actorPartIndex[bucket]=pin;
 }
}
static void R_ClearActorIndex(void){
 unsigned i;
 for(i=0;i<R_ACTOR_PART_BUCKETS;i++){
  c1aa14PartRef_t *pin=actorPartIndex[i],*next;
  actorPartIndex[i]=NULL;
  for(;pin;pin=next){next=pin->next;pin->next=NULL;C1AA14_DropPart(pin);}
 }
}
static void R_ClearActorPins(c1aa14PartRef_t **pins){
 unsigned i;
 for(i=0;i<C1AA14_PARTS;i++)C1AA14_DropPart(pins[i]);
}
static int R_ActorComplete(const c1aa14Part_t *part){
 unsigned l;
 for(l=1;l<C1AA14_LODS;l++){
  if(part->model.lod[l][0]&&part->model.ns[l]>0&&part->model.ns[l]<=XM14_SURFS&&
     part->alternate[l-1].count!=part->model.ns[l])return 0;
 }
 return 1;
}
/* After all file calls, retain only the positive entries actually selected.
 * A miss in any slot uses the ordinary checked file/registered assembly. */
static int R_TryActorParts(cod1TurretActorModel_t *r,const c1aa14PartInput_t *inputs,
                            const c1aa14Part_t *const *selected,c1aa14PartRef_t **pins){
 unsigned p,n=(unsigned)r->definition.partCount,ready=0;
 for(p=0;p<n;p++)if(selected[p]){
  c1aa14PartRef_t *ref=R_FindActorPin(inputs[p].modelName);
  if(ref&& &ref->data->part==selected[p]&&C1AA14_RetainPart(ref)){
   pins[p]=ref;ready++;
  }
 }
 if(ready!=n)return 0;
 r->parts=C1AA14_Compose(pins,inputs,n);
 return r->parts!=NULL;
}
/* Duplicate names in one cold request may have separate file receipts.
 * Only merge positive, byte-equal geometry. Tags belong to the assembly. */
static int R_ActorSameMesh(const c1aa14Part_t *a,const c1aa14Part_t *b){
 unsigned l,s;
 if(memcmp(&a->source,&b->source,sizeof(a->source))||
    memcmp(&a->model,&b->model,sizeof(a->model))||
    memcmp(&a->mesh.bind,&b->mesh.bind,sizeof(a->mesh.bind)))return 0;
 for(l=0;l<C1AA14_LODS;l++){
  c1aa14MeshView_t x,y;
  if(l&&!a->alternate[l-1].count&&!b->alternate[l-1].count)continue;
  if(!C1AA14_MeshView(a,l,&x)||!C1AA14_MeshView(b,l,&y)||x.count!=y.count)return 0;
  for(s=0;s<x.count;s++){
   const cnSourceSurface_t *u=x.surfaces+s,*v=y.surfaces+s;
   if(u->numVerts!=v->numVerts||u->numIndexes!=v->numIndexes||
      memcmp(u->verts,v->verts,(size_t)u->numVerts*sizeof(*u->verts))||
      memcmp(u->indexes,v->indexes,(size_t)u->numIndexes*sizeof(*u->indexes)))return 0;
  }
 }
 return 1;
}

/* Called only on the ordinary path. No file or shader callback is made in
 * the conversion. The old owner is still intact on every failed conversion. */
static int R_StoreActorParts(cod1TurretActorModel_t *r,const c1aa14PartInput_t *inputs,
                              const c1aa14Initial_t *initial,c1aa14PartRef_t **pins){
 c1aa14Resource_t *raw=r->resource;
 const c1aa14Composition_t *c;
 c1dtTopology_t expected;
 unsigned p,l;
 for(p=0;p<raw->partCount;p++)if(!R_ActorComplete(raw->part+p))return 0;
 for(p=0;p<raw->partCount;p++){
  unsigned q;
  if(!pins[p])for(q=0;q<p;q++)if(!strcmp(inputs[p].modelName,inputs[q].modelName)){
   if(!R_ActorSameMesh(raw->part+p,raw->part+q)||!C1AA14_RetainPart(pins[q]))return 0;
   pins[p]=pins[q];break;
  }
  if(!pins[p])pins[p]=C1AA14_FreezePart(raw,p,initial);
  if(!pins[p])return 0;
 }
 c=C1AA14_Compose(pins,inputs,raw->partCount);if(!c)return 0;
 expected=raw->topology;
 for(p=0;p<raw->partCount;p++)expected.models[p].resource=&c->view.part[p]->source;
 if(c->sourceBytes!=raw->sourceBytes||memcmp(&expected,&c->topology,sizeof(expected))){
  C1AA14_ReleaseView(c);return 0;
 }
 for(p=0;p<raw->partCount;p++)for(l=1;l<C1AA14_LODS;l++)
  if(raw->part[p].alternate[l-1].count)r->enabled[p]|=1u<<l;
 r->parts=c;r->resource=NULL;C1AA14_Free(raw);
 return 1;
}

static int R_InitialActorParts(cod1TurretActorModel_t *r){
 const c1aa14Composition_t *c=r->parts;
 cv14Skeleton bind=c->view.part[0]->mesh.bind;
 cv14Pose empty={0};cv14Transform identity;
 c1aa14Frame_t *frame;cnsArena_t arena={0};size_t bytes;
 CV14_Identity(&identity);CV14_ApplyPose(&bind,&empty,&identity);
 bytes=C1AA14_BindBytes(c);if(!bytes)return 0;
 if(bytes<=16u*1024u*1024u-15u&&C1AA14_Rebind(c,bind.world,bind.n,r->bounds))
  return R_ReserveActorSkinScratch(bytes+15);
 arena.capacity=bytes<=16u*1024u*1024u-15u?bytes+15:16u*1024u*1024u;
 arena.data=malloc(arena.capacity);if(!arena.data)return 0;
 frame=C1AA14_CaptureParts(c,bind.world,bind.n,&arena,NULL,0,NULL,NULL);
 if(!frame){free(arena.data);return 0;}
 memcpy(r->bounds,frame->bounds,sizeof(r->bounds));free(arena.data);
 return R_ReserveActorSkinScratch(arena.used+15);
}
