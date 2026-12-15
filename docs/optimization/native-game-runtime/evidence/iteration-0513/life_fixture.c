/* Observe the existing Runtime allocator only during the bind and release. */
#include <stdlib.h>
#include <assert.h>
#include <stdio.h>
static void* watched_alloc(size_t,size_t);
static void watched_free(void*);
#define GSC_RUNTIME_CALLOC watched_alloc
#define GSC_RUNTIME_FREE watched_free
#include "gsc_fixture.c"
static int tracking,num,failAt,owned,nFree;
static void *records[3];
static void* watched_alloc(size_t n,size_t size){
    if(tracking&&++num==failAt)return NULL;
    void*p=calloc(n,size);
    if(tracking&&p){assert(num<=3&&!records[num-1]);records[num-1]=p;++owned;}
    return p;
}
static void watched_free(void*p){
    if(p)for(int i=0;i<3;i++)if(records[i]==p){records[i]=NULL;--owned;++nFree;}
    free(p);
}
void LifeStart(int fail){
    assert(!tracking&&!owned&&!records[0]&&!records[1]&&!records[2]);
    num=nFree=0;failAt=fail;tracking=1;
}
void LifeBound(int expected){
    tracking=0;
    assert(num==(failAt?failAt:3)&&owned==expected);
    if(failAt)assert(nFree==failAt-1);else assert(nFree==1);
}
void LifeStorage(GscBoundMap**slot,GscProgram*g,GscMapAnimationNamespaceSelection selected,GscActorLeafSelection mask){
    GscBoundMap*t=*slot,*wrong=*slot;
    GscMapAnimationNamespaceSelection changed=selected;
    assert(t&&records[0]==t&&t->boundOwner==slot&&records[2]==t->actorIndex.cells&&owned==2);
    assert(!t->runtime_identity&&!t->identity&&mask.definition==t->actorIndex.definition&&mask.program==t->boundProgram);
    assert(gsc_bound_map_overlap(t,t+0,sizeof(t[0]))&&
        gsc_bound_map_overlap(t,t->actorIndex.cells+5u*t->actorIndex.stride-1,sizeof(uint16_t)));
    assert(!gsc_bound_map_overlap(t,&wrong,sizeof(wrong))&&!gsc_bound_map_overlap(t,t,0));
    gsc_bound_map_free(&wrong);assert(wrong==t&&*slot==t&&owned==2);
    assert(!gsc_program_bind_map(g,&selected,slot));
    changed.map_certificate.receipt++;
    assert(!gsc_bound_map_leaves(t,g,&changed).program);
    changed=selected;changed.catalogs[0]=changed.catalogs[1];
    assert(!gsc_bound_map_leaves(t,g,&changed).program);
    changed=selected;changed.catalogs[1]=changed.catalogs[0];
    assert(!gsc_bound_map_leaves(t,g,&changed).program);
    changed=selected;changed.catalogs[1]=NULL;
    assert(!gsc_bound_map_leaves(t,g,&changed).program);
    assert(t->actorIndex.cells==records[2]&&owned==2&&nFree==1);
}
int LifeCallback(GscBoundMap**slot,GscRuntime*r,GscProgram*g,GscMapAnimationNamespaceSelection map){
    GscBoundMap*t=*slot;
    if(!t||!t->selecting)return 0;
    GscBoundMap*wrong=t;
    assert(r&&r->animation_namespace_busy&&r->entity_certificate_busy&&!r->animation_namespace_enabled);
    assert(!gsc_runtime_accept_bound_map(r,&map,&wrong)&&!gsc_runtime_accept_bound_map(r,&map,slot));
    gsc_bound_map_free(slot);
    assert(*slot==t&&t->boundOwner==slot&&records[2]==t->actorIndex.cells&&owned==2);
    assert(!gsc_bound_map_leaves(t,g,&map).program);
    return 1;
}
void LifeInstalled(GscRuntime*r,uint64_t definition){
    assert(r&&r->animation_namespace_enabled&&r->animation_namespace.identity&&
           r->animation_namespace.runtime_identity==r->array_token&&!r->animation_namespace.boundOwner&&
           !r->animation_namespace.selecting&&!r->animation_namespace.boundProgram&&
           r->animation_namespace.actorIndex.definition==definition&&
           r->animation_namespace.actorIndex.cells==records[2]&&r->animation_namespace.actorIndex.cells&&
           runtime_private_overlap(r,records[2],1)&&!records[0]&&owned==1&&nFree==2);
}
void LifeRetired(void){assert(!tracking&&owned==0&&nFree==3);}
