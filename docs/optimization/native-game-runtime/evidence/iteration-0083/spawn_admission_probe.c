/* E0085: authored link-only diagnosis against the unchanged production VM.
 * No original GSC, entity constructor, host mock, or gameplay claim. */
#include "gsc_fixture.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void G_Printf(const char *format,...) {
    (void)format;fputs("unexpected GAME console callback\n",stderr);exit(1);
}

int main(void) {
    static const struct { const char *name, *body; int items, expected; } cases[] = {
        {"origin_three", "main(){e=spawn(\"script_origin\",(1,2,3),1);}",0,1},
        {"model_three", "main(){e=spawn(\"script_model\",(1,2,3),1);}",0,1},
        {"ammo_open_unselected", "main(){e=spawn(\"item_ammo_stielhandgranate_open\",(1,2,3),1);}",0,0},
        {"ammo_open_selected", "main(){e=spawn(\"item_ammo_stielhandgranate_open\",(1,2,3),1);}",1,1},
        {"ammo_closed_unselected", "main(){e=spawn(\"item_ammo_stielhandgranate_closed\",(1,2,3),1);}",0,0},
        {"ammo_closed_selected", "main(){e=spawn(\"item_ammo_stielhandgranate_closed\",(1,2,3),1);}",1,1},
        {"ammo_two_unselected", "main(){e=spawn(\"item_ammo_stielhandgranate_open\",(1,2,3));}",0,1},
        {"unknown_class", "main(){e=spawn(\"__authored_unknown_class__\",(1,2,3),1);}",1,0},
        {"extra_parameter", "main(){e=spawn(\"item_ammo_stielhandgranate_open\",(1,2,3),1,0);}",1,0},
        {"dynamic_flags", "main(){f=1;e=spawn(\"item_ammo_stielhandgranate_open\",(1,2,3),f);}",1,0},
        {"exact_int32_flags", "main(){e=spawn(\"script_origin\",(1,2,3),2147483647);}",0,1}
    };
    size_t i;
    for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++) {
        GscProgram *g=gsc_program_create_with_modules(); char error[512]={0}; int result;
        if(!g || (cases[i].items && !gsc_program_select_r216_items(g)) ||
           !gsc_module_compile(g,"diagnostic/spawn",cases[i].body,error,sizeof(error))) {
            fprintf(stderr,"setup failed: %s %s\n",cases[i].name,error);return 1;
        }
        result=gsc_program_link_with_entities(g,"diagnostic/spawn",error,sizeof(error));
        printf("SPAWN_CASE %s items=%d linked=%d\n",cases[i].name,cases[i].items,result);
        if(result!=cases[i].expected) {fprintf(stderr,"unexpected link result: %s\n",error);return 1;}
        if(!result && !strstr(error,"invalid argument count or literal types")) {
            fprintf(stderr,"unexpected refusal: %s\n",error);return 1;
        }
        gsc_program_free(g);
    }
    puts("SPAWN_RESULT cases=11 passed link_only=1");return 0;
}
