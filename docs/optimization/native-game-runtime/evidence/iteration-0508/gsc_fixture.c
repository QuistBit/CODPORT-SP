#include "cod1_gsc/gsc_fixture.c"
#include <assert.h>
/* Compiler-only upper envelope of name lookups. A standalone descriptor
 * table has no VM, map, runtime, task, callback or execution capability. */
void inventory(void){
    static const char*names[]={
#include "names.inc"
    };
    GscProgram*g=calloc(1,sizeof(*g));
    size_t i;
    assert(g);
#include "switches.inc"
    for(i=0;i<sizeof(names)/sizeof(names[0]);i++){
        const char*name=names[i];
        int tag=entity_method_descriptor(g,name);
        printf("descriptor %s %d %d\n",name,tag,tag<0?-1:entity_method_has_result(tag));
    }
    g->actor_method_selected=0;
    assert(entity_method_descriptor(g,"animcustom")==-1);
    assert(entity_method_descriptor(g,"pushPlayer")==-1);
    assert(entity_method_descriptor(g,"canAttackEnemyNode")==-1);
    assert(entity_method_descriptor(g,"cantAttackFromCover")==-1);
    free(g);
}
int verify_func(GscRuntime*r,GscActorCallable value,const char*name){
    return function_identity_valid(r,&value) && !strcmp(r->program->funcs[value.function].name,name);
}
