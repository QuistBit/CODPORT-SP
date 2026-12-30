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
    assert(entity_method_descriptor(g,"dropweapon")==1301);
    g->actor_drop_selected=0;
    assert(entity_method_descriptor(g,"dropweapon")==-1);
    assert(entity_method_descriptor(g,"melee")==1215);
    assert(entity_method_arity(1215)==0&&entity_method_argc_valid(1215,3));
    assert(!entity_method_has_result(1215));
    g->actor_look_selected=0;assert(entity_method_descriptor(g,"melee")==-1);
    g->actor_method_selected=0;
    assert(entity_method_descriptor(g,"animcustom")==-1);
    assert(entity_method_descriptor(g,"pushPlayer")==-1);
    assert(entity_method_descriptor(g,"canAttackEnemyNode")==-1);
    assert(entity_method_descriptor(g,"cantAttackFromCover")==-1);
    free(g);
}

/* Read the actual linked profile rather than the synthetic table above. */
void selected_profile(const GscProgram*g,int print){
    assert(g&&g->linked&&g->map_actor_drop_selected&&g->actor_drop_selected);
    assert(!g->turret_animations_selected);
    assert(entity_method_descriptor(g,"DropWeapon")==1301);
    if(print){
        static const char *names[]={
#include "names.inc"
        };
        for(unsigned j=0;j<sizeof(names)/sizeof(names[0]);j++){
            int tag=entity_method_descriptor(g,names[j]);
            printf("profile %s %d\n",names[j],tag);
        }
        printf("profile dropweapon 1301\n");
    }
}
