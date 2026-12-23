/* One genuine resource dependency, explicitly selected before strict link. */
#define START_ORIGIN_STATEMENT_TARGET 13002
#define START_ANGLES_STATEMENT_TARGET 13003
#define CYCLE_OFFSET_STATEMENT_TARGET 13004
static int start_origin_descriptor(const GscProgram *g,const char *name) {
    if((g->start_origin_selected||g->namespace_start_origin_selected)&&callable_name_equal(g,name,"getstartorigin"))return 1;
    if(g->map_start_pose_selected){
        if(callable_name_equal(g,name,"getstartangles"))return 2;
        if(callable_name_equal(g,name,"getcycleoriginoffset"))return 3;
    }
    return 0;
}
static int start_origin_guy(const char *name) {
    const char *expected="training_guy_practicejump";
    while(*expected) {
        unsigned char c=(unsigned char)*name++;
        if(c>='A'&&c<='Z')c+=32;
        if(c!=(unsigned char)*expected++)return 0;
    }
    return !*name;
}
static int start_origin_gear(const char *name){const char *expected="training_gear_practicejump";while(*expected){unsigned char c=(unsigned char)*name++;if(c>='A'&&c<='Z')c+=32;if(c!=(unsigned char)*expected++)return 0;}return !*name;}
static int pose_leaf_argument(int kind){return kind==3?1:2;}
static unsigned start_origin_static_issues(const GscProgram *g,int kind,const int *args,int argc) {
    int i,type,leaf=pose_leaf_argument(kind);
    if(g->map_start_pose_selected?argc<=leaf:argc!=3)return GSC_LINK_ISSUE_BUILTIN_ARITY;
    for(i=0;args&&i<=leaf;++i) {
        const Expr *e;
        if(args[i]<0||args[i]>=g->expr_count)return GSC_LINK_ISSUE_BUILTIN_LITERAL;
        e=&g->expr[args[i]];type=known_value_kind(g,args[i]);
        if(i<leaf) {
            if(type>=0&&type!=V_VECTOR)return GSC_LINK_ISSUE_BUILTIN_LITERAL;
            if(e->kind==E_ANIM_REF||(g->namespace_start_origin_selected&&e->kind==E_ANIMTREE_VALUE))return GSC_LINK_ISSUE_BUILTIN_LITERAL;
        } else {
            if(type>=0)return GSC_LINK_ISSUE_BUILTIN_LITERAL;
            if(g->map_start_pose_selected){if(e->kind==E_ANIMTREE_VALUE||e->kind==E_CAST)return GSC_LINK_ISSUE_BUILTIN_LITERAL;} else if(g->namespace_start_origin_selected){
                if(e->kind==E_ANIMTREE_VALUE||e->kind==E_CAST||
                   (e->kind==E_ANIM_REF&&!start_origin_guy(e->name)&&!start_origin_gear(e->name)))return GSC_LINK_ISSUE_BUILTIN_LITERAL;
            } else if(e->kind==E_ANIM_REF&&!start_origin_guy(e->name))return GSC_LINK_ISSUE_BUILTIN_LITERAL;
        }
    }
    return 0;
}
