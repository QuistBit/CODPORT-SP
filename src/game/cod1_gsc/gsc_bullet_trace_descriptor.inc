static unsigned bullet_trace_issues(const GscProgram*g,const int*args,int argc){
 int n,k;if(argc<4||argc>MAX_PARAMS)return GSC_LINK_ISSUE_BUILTIN_ARITY;
 for(n=0;args&&n<4;n++){
  k=known_value_kind(g,args[n]);
  if(k>=0&&(n==3?(k!=V_UNDEFINED&&k!=V_ENTITY):k!=(n<2?V_VECTOR:V_NUMBER)))
   return GSC_LINK_ISSUE_BUILTIN_LITERAL;
 }
 return 0;
}
