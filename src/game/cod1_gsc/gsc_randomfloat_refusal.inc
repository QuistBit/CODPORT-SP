/* Failure-only copied diagnostic, captured before dynamic link modes reset.
 * No source text/literal payload, callback, allocation or Program mutation.
 * RF1 numeric codes and wire fields are documented in E0048 evidence. */
enum { RF48_MODE=1,RF48_ARITY,RF48_INDEX,RF48_DEPTH,RF48_LITERAL,
 RF48_SHAPE,RF48_CAST,RF48_NATIVE,RF48_STRUCT,RF48_KIND,RF48_LEGACY,
 RF48_INCONSISTENT };
typedef struct {int kind,op,tag,cls,depth,reason;uint64_t path;unsigned lanes;} RF48Trace;
static void rf48_node(const GscProgram*g,int index,int depth,uint64_t path,RF48Trace*t){
 const Expr*e;uint32_t bits;unsigned exponent,magnitude;int native;
 memset(t,0,sizeof(*t));t->kind=t->tag=-1;t->depth=depth;t->path=path;
 if(!g||index<0||index>=g->expr_count){t->reason=RF48_INDEX;return;}
 if(depth>48){t->reason=RF48_DEPTH;return;}
 e=g->expr+index;t->kind=e->kind;t->op=e->op;
 switch(e->kind){
 case E_NUMBER:
  t->tag=e->integer;memcpy(&bits,&e->number,sizeof(bits));magnitude=bits&UINT32_C(0x7fffffff);exponent=magnitude>>23;
  t->cls=!magnitude?1:!exponent?2:exponent<16?3:exponent<255?4:(magnitude&UINT32_C(0x7fffff))?6:5;
  t->lanes=8u;
  if(float32_randomfloat_literal_bits(g,index,&bits))t->lanes|=1u;
  if(float_arithmetic_literal_bits(g,index,&bits))t->lanes|=2u;
  if(randomfloat_literal_bits(g,index,&bits))t->lanes|=4u;
  t->reason=(t->lanes&7u)?RF48_INCONSISTENT:RF48_LITERAL;return;
 case E_STRING:case E_LOCALIZED_STRING:case E_VECTOR:case E_EMPTY_ARRAY:
 case E_FUNC_REF:case E_ANIM_REF:case E_ANIMTREE_VALUE:
 case E_RAW_STRING:case E_RAW_LOCALIZED_STRING:case E_THREAD_CALL:
  t->reason=RF48_SHAPE;return;
 case E_VAR:case E_FIELD:case E_INDEX:case E_METHOD_CALL:
 case E_SCOPED_CALL:case E_DYNAMIC_CALL:case E_ISDEFINED:
  t->reason=RF48_INCONSISTENT;return;
 case E_CAST:
  t->reason=e->op==GSC_CAST_INT||e->op==GSC_CAST_FLOAT?RF48_INCONSISTENT:RF48_CAST;return;
 case E_UNARY:
  if(e->op=='!'){t->reason=RF48_INCONSISTENT;return;}
  rf48_node(g,e->a,depth+1,path,t);return;
 case E_BINARY:
  if(e->op==T_EQ||e->op==T_NE||e->op==T_LE||e->op==T_GE||
     e->op=='<'||e->op=='>'||e->op==T_AND||e->op==T_OR){t->reason=RF48_INCONSISTENT;return;}
  if(!dynamic_randomfloat_argument(g,e->a,depth+1)){rf48_node(g,e->a,depth+1,path,t);return;}
  if(!dynamic_randomfloat_argument(g,e->b,depth+1)){rf48_node(g,e->b,depth+1,path|(UINT64_C(1)<<depth),t);return;}
  t->reason=RF48_INCONSISTENT;return;
 case E_NATIVE_CALL:
  if(e->module[0]||find_func(g,e->owner_module,e->name)>=0){t->reason=RF48_INCONSISTENT;return;}
  native=native_query_descriptor(g,e->name);
  t->reason=native==GSC_QUERY_CVAR_STRING||native==GSC_QUERY_DIFFICULTY?RF48_NATIVE:
   struct_descriptor(g,e->name)>=0?RF48_STRUCT:RF48_INCONSISTENT;return;
 default:t->reason=RF48_KIND;return;
 }
}
static int rf48_safe(unsigned char c){return(c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||c=='_'||c=='.'||c=='/'||c=='-';}
static void randomfloat_refusal_append(const GscProgram*g,const Expr*e,char*error,size_t cap){
 RF48Trace trace;const char*module=NULL;const char*end;char prefix[49],wire[384];uint32_t hash=UINT32_C(2166136261);
 size_t used,length=0,i,take;unsigned flags=0,modes;int root=-1,op=0,descriptor,n,pass;
 if(!g||!e||e->kind!=E_NATIVE_CALL||!callable_name_equal(g,e->name,"randomfloat")||!error||!cap)return;
 end=memchr(error,0,cap);if(!end)return;used=(size_t)(end-error);
 memset(&trace,0,sizeof(trace));trace.kind=trace.tag=-1;
 if(e->argc>0&&e->args[0]>=0&&e->args[0]<g->expr_count){root=g->expr[e->args[0]].kind;op=g->expr[e->args[0]].op;}
 descriptor=randomfloat_descriptor(g,e->name,e->args,e->argc);
 if(descriptor>=0)trace.reason=RF48_INCONSISTENT;
 else if(!g->randomfloat_mode)trace.reason=RF48_MODE;
 else if(e->argc<0||e->argc>MAX_PARAMS||(!g->dynamic_randomfloat_mode&&e->argc!=1))trace.reason=RF48_ARITY;
 else if(e->argc==0)trace.reason=RF48_INCONSISTENT;
 else if(g->dynamic_randomfloat_mode)rf48_node(g,e->args[0],0,0,&trace);
 else {uint32_t bits;rf48_node(g,e->args[0],0,0,&trace);trace.reason=randomfloat_literal_bits(g,e->args[0],&bits)?RF48_INCONSISTENT:RF48_LEGACY;}
 if(e->owner_module>=0&&e->owner_module<g->module_count&&g->modules){
  module=g->modules[e->owner_module];end=memchr(module,0,MAX_MODULE_PATH);
  length=end?(size_t)(end-module):MAX_MODULE_PATH;if(!end||!length)flags|=4u;
  for(i=0;i<length;i++){hash^=(unsigned char)module[i];hash*=UINT32_C(16777619);}
 }else {flags|=4u;hash=0;}
 modes=(g->randomfloat_mode?1u:0u)|(g->dynamic_randomfloat_mode?2u:0u)|(g->float32_randomfloat_selected?4u:0u)|
  (g->float_arithmetic_selected?8u:0u)|(g->random_range_selected?16u:0u)|(g->r232_source_float_selected?32u:0u)|(g->map_source_float_selected?64u:0u);
 for(pass=0;pass<2;pass++){
  unsigned current_flags=flags;take=length<(pass?16u:48u)?length:(pass?16u:48u);
  if(take<length)current_flags|=1u;
  for(i=0;i<take;i++){unsigned char c=(unsigned char)module[i];if(!rf48_safe(c)){c='_';current_flags|=2u;}prefix[i]=(char)c;}prefix[take]=0;
  if(!take){prefix[0]='-';prefix[1]=0;}
  n=snprintf(wire,sizeof(wire),"\n[NGR48] RF1 m=%d:%s ml=%u mh=%08x mt=%u a=%d k=%d o=%d f=%d fo=%d t=%d c=%d d=%d p=%013llx r=%d l=%u dr=%d mm=%u fp=%u:%u:%d",
   e->owner_module,prefix,(unsigned)length,(unsigned)hash,current_flags,e->argc,root,op,trace.kind,trace.op,trace.tag,trace.cls,trace.depth,(unsigned long long)trace.path,trace.reason,trace.lanes,descriptor,modes,
   g->float32_randomfloat_profile.precision_bits,g->float32_randomfloat_profile.rounding,gsc_float32_randomfloat_profile_valid(&g->float32_randomfloat_profile));
  if(n>=0&&(size_t)n<sizeof(wire)&&(size_t)n<cap-used){memcpy(error+used,wire,(size_t)n+1);return;}
 }
}
