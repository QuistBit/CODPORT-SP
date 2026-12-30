/* Offline campaign inventory. Use the same overlay as the x86 game build.
 * The private read of GscBoundMap enumerates exactly the linked leaves,
 * including independent bindings of one animation in different trees. */
#include "gsc_fixture.c"
#include <fcntl.h>
#include <io.h>
#include "gsc_script_roots.h"

void __cdecl G_Printf(const char *fmt,...) { (void)fmt; }
static int inventory_current(uint64_t a){return a==1;}
static int read_item(char *name,uint32_t cap,char **data,uint32_t *size){
    uint32_t len[2];
    if(fread(len,sizeof(len),1,stdin)!=1||!len[0]||len[0]>=cap||!len[1]||len[1]>1048576u)return 0;
    *data=malloc(len[1]+1);
    if(!*data||fread(name,1,len[0],stdin)!=len[0]||fread(*data,1,len[1],stdin)!=len[1])return 0;
    name[len[0]]=0;(*data)[len[1]]=0;*size=len[1];
    return 1;
}
static int scan_site(void *ctx,const GscLinkAuditSite *s){
    printf("C\t%d\t%d\t%s\t%s\t%s\t%d\t%d\t%d\n",s->site_kind,s->line,
           s->source_function,s->requested_module,s->name,s->argc,
           s->binding==GSC_LINK_SCRIPT_LOCAL,s->binding==GSC_LINK_COMPUTED);
    return 1;
}
static int inventory(uint32_t count){
    for(int k=0;k<GSC_GLOBAL_SCRIPT_ROOT_COUNT;k++)printf("R\tanimscripts/%s\n",gsc_global_script_names[k]);
    while(count--){
        uint32_t size;
        char module[128],why[512]={0},*code=NULL;
        GscLinkAuditSummary summary;
        GscProgram*g=gsc_program_create_with_dynamic_randomfloat();
        if(!read_item(module,sizeof(module),&code,&size)||memchr(code,0,size))return 2;
        if(!g||!gsc_program_select_large_sources(g)||!gsc_program_select_integer_bitwise(g)||
           !gsc_program_select_string_int_concat(g)||!gsc_program_select_vector_arithmetic(g)||
           !gsc_program_select_vector_math(g)||!gsc_program_select_endon(g)||
           !gsc_program_select_waittillmatch(g)||!gsc_program_select_r232_quoted_strings(g)||
           !gsc_program_select_local_identifier_case(g)||
           !gsc_program_select_shared_entity_formals(g))return 3;
        printf("M\t%s\n",module);
        if(!gsc_module_compile(g,module,code,why,sizeof(why))){
            printf("E\t%s\n",why);
        }else{
            int n=gsc_program_link_function_count(g);
            for(int i=0;i<n;++i){
                GscLinkFunctionInfo fn;
                if(!gsc_program_link_function_get(g,i,&fn))return 4;
                printf("D\t%s\t%d\n",fn.name,fn.argc);
            }
#if defined(COD1_GSC_AUDIT_DECIMALS)
            /* Enumerate committed expressions only, never speculative tokens. */
            for(int i=0;i<g->func_count;++i){
                const Func*f=g->funcs+i;
                for(int j=f->expr_start;j<f->expr_end;++j){
                    const Expr*e=g->expr+j;
                    if(e->kind==E_AUDIT_DECIMAL)
                        printf("W\t%s\t%d\t%d\t%s\n",f->name,e->audit_line,e->audit_col,e->name);
                }
            }
#endif
            n=gsc_program_string_literal_count(g);
            for(int i=0;i<n;++i){
                GscStringLiteralInfo literal;
                if(!gsc_program_string_literal_get(g,i,&literal))return 5;
                if(literal.owner_kind==GSC_STRING_OWNER_ANIMTREE)
                    printf("T\t%s\n",literal.decoded);
            }
            if(!gsc_program_audit_links(g,module,scan_site,NULL,&summary,why,sizeof(why)))return 6;
            printf("S\t%d\t%d\n",summary.functions,summary.sites);
        }
        free(code);gsc_program_free(g);
    }
    return 0;
}
/* Ordinary campaign map profile. Selectors alone confer no GAME hosts.
 * A selector error is a test setup failure, distinct from a link error. */
#define SELECT(x) do {if(!(x)){fprintf(stderr,"%s refused\n",#x);return 7;}}while(0)
/* Ask the actual linked program for the same handles used by the Actor
 * cache and node selection. Names in a source inventory do not certify them. */
static int root_handles(const GscProgram *g){
    static const char *const labels[]={"main","precache","spawner"};
    uint32_t handles[3],count,requests=0;
    if(fread(&count,4,1,stdin)!=1||count>96)return -1;
    while(count--){
        char module[128],*tag=NULL;
        uint32_t n,width;
        if(!read_item(module,sizeof(module),&tag,&n))return -1;
        width=n==1&&*tag=='a'?3:n==1&&*tag=='m'?1:0;
        free(tag);
        if(!width)return -1;
        gsc_program_script_function_handles(g,module,labels,handles,width);
        for(unsigned k=0;k<width;k++){
            if(!handles[k]){
                printf("handles\t%s\t%s\n",module,labels[k]);return -2;
            }
            requests++;
        }
    }
    return (int)requests;
}
static int bundle(uint32_t count,const char*entry){
    GscMapAnimationNames names={0},declared,provided={0};
    GscMapAnimationNamespaceSelection resources={0};
    GscAnimationCatalog*catalogs[GSC_MAP_ANIMATION_CATALOGS]={0};
    GscBoundMap*bound=NULL;
    GscDeveloperScriptSelection dev={0,{1,inventory_current}};
    uint32_t size,n;
    char *bytes=NULL,why[512]={0},module[128];
    GscProgram*g=gsc_program_create_with_dynamic_randomfloat();
    if(!g||fread(&n,4,1,stdin)!=1||n>GSC_MAP_ANIMATION_CATALOGS||!n)return 8;
    resources.map_certificate=dev.certificate;names.count=1;strcpy(names.names[0],"generic_human");provided.count=n;
    for(uint32_t i=0;i<n;i++){
        if(!read_item(provided.names[i],64,&bytes,&size))return 9;
        catalogs[i]=gsc_animation_catalog_parse(provided.names[i],bytes,size,why,sizeof(why));
        free(bytes);
        if(!catalogs[i]){printf("catalog\t%s\t%s\n",provided.names[i],why);goto done;}
        resources.catalogs[i]=catalogs[i];
    }
    SELECT(gsc_program_select_anim_data(g));
    SELECT(gsc_program_select_map_animation_namespace(g, &names));
    SELECT(gsc_program_select_entity_tree(g));
    SELECT(gsc_program_select_entity_scripted(g));
    SELECT(R243ProgramSelectMoveDelta(g));
    SELECT(R243ProgramSelectActorFloat(g, 7u));
    SELECT(R243ProgramSelectStance(g));
    SELECT(Cod1ProgramSelectStanceWrite(g));
    SELECT(R243ProgramSelectAnimTime(g));
    SELECT(gsc_program_select_map_start_pose(g));
    SELECT(gsc_program_select_entity_model_methods(g));
    SELECT(gsc_program_select_spawner_team_method(g));
    SELECT(gsc_program_select_attachment_queries(g));
    SELECT(gsc_program_select_large_sources(g));
    SELECT(gsc_program_select_integer_bitwise(g));
    SELECT(gsc_program_select_string_int_concat(g));
    SELECT(gsc_program_select_vector_arithmetic(g));
    SELECT(gsc_program_select_vector_math(g));
    SELECT(gsc_program_select_endon(g));
    SELECT(gsc_program_select_waittillmatch(g));
    SELECT(gsc_program_select_console_int32_display(g));
    SELECT(gsc_program_select_player_natives(g));
    SELECT(gsc_program_select_player_normal_health(g));
    SELECT(gsc_program_select_map_player_methods(g));
    SELECT(gsc_program_select_player_stance_permissions(g));
    SELECT(gsc_program_select_player_max_ammo(g));
    SELECT(gsc_program_select_player_viewmodel(g));
    SELECT(gsc_program_select_entity_operations(g));
    SELECT(gsc_program_select_entity_coordinates(g));
    SELECT(gsc_program_select_damage(g));
    SELECT(gsc_program_select_magicbullet(g));
    SELECT(gsc_program_select_badplace(g));
    SELECT(gsc_program_select_blast_player_filter(g));
    SELECT(gsc_program_select_scene_commands(g,GSC_SCENE_SUPPORTED));
    SELECT(gsc_program_select_hints(g));
    SELECT(gsc_program_select_entity_links(g));
    SELECT(gsc_program_select_delete_transactions(g));
    SELECT(gsc_program_select_loop_fx(g));
    SELECT(gsc_program_select_spatial_natives(g));
    SELECT(gsc_program_select_ai_arrays(g));
    SELECT(gsc_program_select_r216_items(g));
    SELECT(gsc_program_select_r216_yaw(g));
    SELECT(gsc_program_select_vehicle_nodes(g));
    SELECT(gsc_program_select_node_queries(g));
    SELECT(gsc_program_select_map_turret_commands(g));
    SELECT(gsc_program_select_map_turret_events(g));
    SELECT(gsc_program_select_map_actor_animations(g));
    SELECT(gsc_program_select_integer_range(g));
    SELECT(gsc_program_select_map_source_float(g));
    SELECT(gsc_program_select_r232_quoted_strings(g));
    SELECT(gsc_program_select_vehicle_methods(g));
    SELECT(gsc_program_select_vehicle_reads(g));
    SELECT(gsc_program_select_bullet_trace(g));
    SELECT(gsc_program_select_vehicle_spawn(g));
    SELECT(gsc_program_select_turret_precache(g));
    SELECT(gsc_program_select_vehicle_precache(g));
    SELECT(gsc_program_select_turret_spawn(g));
    SELECT(gsc_program_select_model_part(g));
    SELECT(gsc_program_select_weapon_classname(g));
    SELECT(gsc_program_select_weapon_model_query(g));
    SELECT(gsc_program_select_map_actor_drop(g));
    SELECT(gsc_program_select_actor_presence(g));
    SELECT(gsc_program_select_actor_method(g));
    SELECT(gsc_program_select_map_actor_look(g));
    SELECT(gsc_program_select_r233_owned_numeric_delete(g));
    SELECT(gsc_program_select_r233_flagged_all_restart(g));
    SELECT(R243ProgramSelectFlaggedAll(g));
    SELECT(gsc_program_select_actor_critical_methods(g));
    SELECT(gsc_program_select_map_animation_length(g));
    SELECT(gsc_program_select_map_developer_script(g, &dev));
    SELECT(gsc_program_select_map_moveto(g));
    SELECT(gsc_program_select_r222_actor_goal(g));
    SELECT(gsc_program_select_entity_goal(g));
    SELECT(gsc_program_select_map_actor_goal(g));
    SELECT(gsc_program_select_hud_elements(g));
    SELECT(gsc_program_select_entity_collision(g));
    SELECT(gsc_program_select_connectpaths(g));
    SELECT(gsc_program_select_disconnectpaths(g));
    SELECT(gsc_program_select_local_identifier_case(g));
    SELECT(gsc_program_select_shared_entity_formals(g));
    SELECT(gsc_program_select_loop_sound(g));
    SELECT(gsc_program_select_script_sound(g));
    SELECT(gsc_program_select_sound_notify(g));
    SELECT(gsc_program_select_r243_script_state(g));
    SELECT(gsc_program_select_r243_scripted_prefix(g));
    SELECT(gsc_program_select_r243_scripted_start(g));
    while(count--){
        if(!read_item(module,sizeof(module),&bytes,&size)||memchr(bytes,0,size))return 10;
        int valid=gsc_module_compile(g,module,bytes,why,sizeof(why));
        free(bytes);
        if(!valid){printf("compile\t%s\t%s\n",module,why);goto done;}
    }
    if(!gsc_program_linked_map_declarations(g,&declared)||
       !gsc_program_publish_map_catalogs(g,&declared,&provided,why,sizeof(why))){
        printf("declarations\t%s\n",why[0]?why:"compiled catalog order, capacity or spelling refused");goto done;
    }
    SELECT(gsc_program_select_owned_wait_delivery(g));
    SELECT(gsc_program_select_r238_array_value_cow(g));
    SELECT(gsc_program_select_r239_mixed_scalar_equality(g));
    SELECT(gsc_program_select_r237_frame_buckets(g));
    SELECT(gsc_program_select_r243_thread_start(g));
    SELECT(gsc_program_select_configured_precache_interval(g));
    SELECT(gsc_program_select_r243_same_bucket_wait(g));
    if(!gsc_program_link_with_dynamic_randomfloat(g,entry,why,sizeof(why))){
        printf("link\t%s\n",why);goto done;
    }
    int resolved=root_handles(g);
    if(resolved==-1)return 15;
    if(resolved<0)goto done;
    if(!gsc_program_bind_map(g,&resources,&bound)){
        printf("binding\tdeclared trees or referenced leaves refused\n");goto done;
    }
    unsigned unconverted=0;
#if defined(COD1_GSC_AUDIT_DECIMALS)
    for(int i=0;i<g->expr_count;i++)unconverted+=g->expr[i].kind==E_AUDIT_DECIMAL;
#endif
    if(unconverted)printf("decimal audit\t%d\t%d\t%d\t%u\n",gsc_program_link_function_count(g),
                          bound->entry_count,resolved,unconverted);
    else printf("bound\t%d\t%d\t%d\n",gsc_program_link_function_count(g),bound->entry_count,resolved);
    /* The receiver preflight deliberately permits an unbound name. Inspect
     * the committed IR, including expression receivers, after all profile
     * selectors and local/qualified shadowing decisions have run. */
    unsigned methods=0,expressions=0,rejected=0;
    for(int i=0;i<g->func_count;i++){
        const Func *fn=g->funcs+i;
        for(int j=fn->start;j<fn->end;j++){
            const Instr *v=g->code+j;
            if(v->kind!=I_METHOD&&v->kind!=I_METHOD_THREAD)continue;
            methods++;
            if(v->receiver_binding_kind==GSC_RECEIVER_TARGET_NONE){
                printf("!deferred\t%s\t%s\t%d\t%d\t%s\t%d\t%s\n",
                       g->modules[fn->module],fn->name,v->line,v->col,v->name,v->argc,
                       v->kind==I_METHOD?"statement":"thread");
                rejected++;
            }
        }
        for(int j=fn->expr_start;j<fn->expr_end;j++){
            const Expr *v=g->expr+j;
            if(v->kind!=E_METHOD_CALL)continue;
            expressions++;
            if(v->receiver_binding_kind==GSC_RECEIVER_TARGET_NONE){
                printf("!deferred\t%s\t%s\t%d\t%d\t%s\t%d\texpression\n",
                       g->modules[fn->module],fn->name,v->audit_line,v->audit_col,v->name,v->argc);
                rejected++;
            }
        }
    }
    printf("!receivers\t%u\t%u\t%u\n",methods,expressions,rejected);
    for(int i=0;i<g->func_count;i++){
        const Func *fn=g->funcs+i;
        if(fn->missing_map_tree)
            printf("!held\t%s\t%s\t%s\n",g->modules[fn->module],fn->name,
                g->missing_map_trees.names[fn->missing_map_tree-1]);
    }
    for(int i=0;i<bound->entry_count;i++){
        const AnimationNamespaceEntry *e=bound->entries+i;
        if(!e->declaration.flags&&e->declaration.ordinal)
            printf("%s\t%u\t%s\n",bound->catalogs[e->catalog].tree,e->declaration.ordinal,e->declaration.name);
    }
done:
    gsc_bound_map_free(&bound);
    for(uint32_t i=0;i<n;i++)gsc_animation_catalog_free(catalogs[i]);
    gsc_program_free(g);
    return 0;
}
int inventory_bsp(char*,uint32_t);
int inventory_weapon(const char*,const char*,uint32_t);
static int bsp_rows(uint32_t count,int weapons){
    char name[128],*text=NULL;
    uint32_t size;
    int result;
    if(!count||(!weapons&&count!=1))return 13;
    while(count--){
        if(!read_item(name,sizeof(name),&text,&size))return 14;
        result=weapons?inventory_weapon(name,text,size):inventory_bsp(text,size);
        free(text);
        if(result)return result;
    }
    return 0;
}
static int decimal_profile_check(void){
#if defined(COD1_GSC_AUDIT_DECIMALS)
    static const char *values[]={"2147483648","9999999999","100000000000"};
#endif
    static const char code[]="main(){ /* 9999999999 */ s=\"2147483648\";\n"
        "x=2147483647; y=7777777777.0; a=2147483648; b=(9999999999); c=-100000000000; }";
    char why[512]={0};
    GscProgram*g=gsc_compile("main(){x=2147483647;}",why,sizeof(why));
    if(!g||g->expr_count!=1||g->expr[0].kind!=E_NUMBER||!g->expr[0].integer||
       g->expr[0].integer_value!=INT_MAX)return 15;
#if defined(COD1_GSC_AUDIT_DECIMALS)
    if(gsc_runtime_new(g,NULL,NULL,why,sizeof(why))||!strstr(why,"offline decimal inventory"))return 16;
#endif
    gsc_program_free(g);
    if(gsc_compile("main(){x=9999999999e+;}",why,sizeof(why))||!strstr(why,"bad numeric exponent"))return 17;
    if(gsc_compile("main(){x=1e+90;}",why,sizeof(why))||!strstr(why,"outside float32 range"))return 18;
    g=gsc_compile(code,why,sizeof(why));
#if defined(COD1_GSC_AUDIT_DECIMALS)
    if(!g){fprintf(stderr,"%s\n",why);return 19;}
    int n=0;
    for(int j=0;j<g->expr_count;j++)if(g->expr[j].kind==E_AUDIT_DECIMAL){
        const Expr*e=g->expr+j;
        if(n>=3||strcmp(e->name,values[n])||e->integer||e->audit_line!=2||
           e->audit_col!=(strstr(strchr(code,'\n'),values[n])-strchr(code,'\n')))return 20;
        n++;
    }
    if(n!=3||gsc_runtime_new(g,NULL,NULL,why,sizeof(why))||!strstr(why,"offline decimal inventory"))return 21;
    gsc_program_free(g);
#else
    static const int32_t want[]={INT32_MAX,INT32_MIN,1410065407,1215752192};
    int n=0,floats=0;
    if(!g)return 22;
    for(int j=0;j<g->expr_count;j++)if(g->expr[j].kind==E_NUMBER){
        const Expr*e=g->expr+j;
        if(!e->integer){
            if(e->number!=7777777777.0f)return 23;
            ++floats;
        }else{
            if(n>=4||e->integer_value!=want[n]||e->number!=(float)want[n])return 24;
            ++n;
        }
    }
    if(n!=4||floats!=1)return 25;
    gsc_program_free(g);
    {
        static const struct {const char*text;int32_t expected;} checks[]={
            {"010",10},{"09",9},{"0000000000000000002147483648",INT32_MIN},
            {"2147483649",INT32_MIN+1},{"4294967295",-1},{"4294967296",0},
            {"4294967297",1},{"18446744073709551615",-1},{"18446744073709551616",0},
            {"9999999999999999999999999999999999999999999999999999999999999999",-1}
        };
        char source[180];
        for(size_t i=0;i<sizeof(checks)/sizeof(checks[0]);i++){
            snprintf(source,sizeof(source),"main(){a=%s;}",checks[i].text);
            g=gsc_compile(source,why,sizeof(why));
            if(!g||g->expr_count!=1||g->expr[0].kind!=E_NUMBER||!g->expr[0].integer||
               g->expr[0].integer_value!=checks[i].expected)return 26;
            gsc_program_free(g);
        }
        snprintf(source,sizeof(source),"main(){a=%0127d;}",9);
        g=gsc_compile(source,why,sizeof(why));
        if(!g||g->expr_count!=1||g->expr[0].integer_value!=9)return 27;
        gsc_program_free(g);
        snprintf(source,sizeof(source),"main(){a=%0128d;}",9);
        if(gsc_compile(source,why,sizeof(why))||!strstr(why,"number too long"))return 28;
        if(gsc_compile("main(){a=0x10;}",why,sizeof(why)))return 29;
        if(gsc_compile("main(){a=4294967296invalid;}",why,sizeof(why)))return 30;
        if(gsc_compile("main(){a=999999999999999999999999999999999999999999999999.0;}",why,sizeof(why))||
           !strstr(why,"outside float32 range"))return 31;
        g=gsc_program_create_with_names();
        if(!g||!gsc_module_compile(g,"wide","main(){switch(1){case -2147483648:break;}}",why,sizeof(why))||
           g->case_count!=1||g->cases[0].integer!=INT32_MIN)return 32;
        gsc_program_free(g);
        g=gsc_program_create_with_names();
        if(!g||gsc_module_compile(g,"alias","main(){switch(1){case 1:break;case 4294967297:break;}}",why,sizeof(why))||
           !strstr(why,"duplicate case label"))return 33;
        gsc_program_free(g);
    }
#endif
    return 0;
}
int main(int argc,char**argv){
    uint32_t count;
    if(argc==2&&!strcmp(argv[1],"--check-profile"))return decimal_profile_check();
    _setmode(_fileno(stdin),_O_BINARY);
    if(fread(&count,4,1,stdin)!=1)return 11;
    if(argc==1)return inventory(count);
    if(argc==2&&!strcmp(argv[1],"--bsp"))return bsp_rows(count,0);
    if(argc==2&&!strcmp(argv[1],"--weapons"))return bsp_rows(count,1);
    if(argc==2)return bundle(count,argv[1]);
    return 12;
}
