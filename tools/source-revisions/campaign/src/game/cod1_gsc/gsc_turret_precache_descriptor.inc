static unsigned vehicle_precache_issues(const GscProgram*g,const int*args,int argc){
 int kind;
 /* 3ED80 reads string 0. Extra expressions still run at the call site. */
 if(argc<1||argc>MAX_PARAMS)return GSC_LINK_ISSUE_BUILTIN_ARITY;
 if(!args)return 0;
 kind=known_value_kind(g,args[0]);
 return kind<0||kind==V_STRING?0:GSC_LINK_ISSUE_BUILTIN_LITERAL;
}
static unsigned turret_precache_issues(const GscProgram*g,const int*args,int argc){
 (void)g;(void)args;return argc>=0&&argc<=MAX_PARAMS?0:GSC_LINK_ISSUE_BUILTIN_ARITY;
}
