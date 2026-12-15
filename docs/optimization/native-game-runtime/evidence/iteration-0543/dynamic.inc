/* 0 regular, 1 static-only, 2 scoped placement, 3 unmodified V7 world.
 * Use a distinct world phase so unrelated queries cannot see temporary data. */
enum { C1_NODE_MASKED=2,C1_NODE_NORMAL=3,C1_NODE_PLACING=4 };
static int Cod1PlacementMasked(const GscEntityRef*);
static int Cod1PlacementDynamic(const GscEntityRef*id,const C1PathEntityRecord*r,
 const gentity_t*e,uint32_t flags,int masked){
 if(e->client||!e->r.bmodel||!e->r.linked||e->s.eType!=ET_MOVER||!e->classname||
    !r->present||r->entity.epoch!=id->epoch||r->entity.generation!=id->generation||
    r->entity.slot!=id->slot||r->flags!=flags||r->projected||
    (masked&&!Cod1PlacementMasked(id)))return 0;
 if(r->kind==12)return flags==0x1000u&&e->r.contents==(masked?0:-1);
 return r->kind==0&&flags==0x3000u&&e->r.contents==(masked?0:CONTENTS_SOLID)&&
    !strcmp(e->classname,"script_brushmodel")&&e->model&&r->modelName[0]&&
    !strcmp(e->model,r->modelName)&&e->s.modelindex==r->model&&
    (r->spawnflags&1)&&e->spawnflags==r->spawnflags;
}
