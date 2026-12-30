"""E0415 isolated opt-in Entity scripted operands in both VM backends and Session."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0413')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0411/candidate-src'
stage=w/'candidate-src'
game=Path('src')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def apply(name, changes):
    p=game/name
    data=(base/p).read_bytes()
    for before,after in changes:
        x=before.encode()
        if x not in data:
            x=x.replace(b'\n',b'\r\n')
        assert data.count(x)==1,(p,before)
        y=after.encode()
        if b'\r\n' in x:y=y.replace(b'\n',b'\r\n')
        data=data.replace(x,y)
    if (stage/p).read_bytes() not in (data,(base/p).read_bytes()):
        raise RuntimeError(f'Preserving different local file {p}')
    (stage/p).write_bytes(data)
source=index(base)
assert aggregate(source)['sha256']=='1c0c6d3eaf372d45c63af5d7a5b10fdcb74992cde3dd1ac8f977a9a706d64e33'
if not stage.exists():shutil.copytree(base,stage)
v='game/cod1_gsc/'
vm=(e/'vm.inc').read_text(encoding="utf-8-sig").strip()
apply(v+'gsc_fixture.h',[
 ('} GscEntityTreeRequest;', '''    /* Present only on the dedicated normal command. High word is
     * the 1-based namespace index, low word is the retained native row. */
    uint32_t argc,clip,root,origin_bits[3],angles_bits[3];
    char animation[64],notify[128];
} GscEntityTreeRequest;
enum {GSC_ENTITY_NORMAL_START=1404,GSC_ENTITY_NORMAL_STOP=1405};'''),
 ('} GscEntityTreeHost;', '''    /* Optional, never routed to the association handler. */
    int (*scripted)(void *,const GscEntityTreeRequest *,char *,size_t,GscEntityTreeCurrent,void *);
} GscEntityTreeHost;
int gsc_program_select_entity_scripted(GscProgram *);
typedef struct {
    uint32_t present,declaration,parent,children,first,flags,implicit_leaf;
    char name[64];
} GscEntityTreeNode;
GscEntityTreeNode gsc_runtime_entity_tree_node(const GscRuntime *,const GscEntityTreeRequest *,
    GscEntityTreeCurrent,void *,const GscAnimationCatalog *,unsigned);''')])
apply(v+'gsc_fixture.c',[
 ('training_rigs_selected,entity_tree_selected;', 'training_rigs_selected,entity_tree_selected,entity_scripted_selected;'),
 ('static int entity_method_descriptor(const GscProgram *g,const char *name) {','''static int entity_normal_method(int d){
    return d==GSC_ENTITY_NORMAL_START||d==GSC_ENTITY_NORMAL_STOP;
}
static int entity_method_descriptor(const GscProgram *g,const char *name) {
    if(g->entity_scripted_selected){
        if(callable_name_equal(g,name,"animscripted"))return GSC_ENTITY_NORMAL_START;
        if(callable_name_equal(g,name,"stopanimscripted"))return GSC_ENTITY_NORMAL_STOP;
    }'''),
 ('if(descriptor==ENTITY_METHOD_SCRIPTED_START||descriptor==ENTITY_METHOD_SCRIPT_STATE||descriptor==ENTITY_METHOD_SCRIPTED_PREFIX||descriptor==ENTITY_METHOD_ACTOR_DROP)return -1;',
  '''if(entity_normal_method(descriptor))return descriptor==GSC_ENTITY_NORMAL_STOP?0:-1;
    if(descriptor==ENTITY_METHOD_SCRIPTED_START||descriptor==ENTITY_METHOD_SCRIPT_STATE||descriptor==ENTITY_METHOD_SCRIPTED_PREFIX||descriptor==ENTITY_METHOD_ACTOR_DROP)return -1;'''),
 ('if(descriptor==ENTITY_METHOD_SCRIPTED_START)return argc>=0&&argc<=6;', '''if(entity_normal_method(descriptor))return descriptor==GSC_ENTITY_NORMAL_START?(argc>=4&&argc<=6):argc==0;
    if(descriptor==ENTITY_METHOD_SCRIPTED_START)return argc>=0&&argc<=6;'''),
 ('if(descriptor==ENTITY_METHOD_SCRIPTED_START||descriptor==ENTITY_METHOD_SCRIPT_STATE||descriptor==ENTITY_METHOD_SCRIPTED_PREFIX||descriptor==ENTITY_METHOD_ACTOR_DROP)return 0;',
  'if(entity_normal_method(descriptor)||descriptor==ENTITY_METHOD_SCRIPTED_START||descriptor==ENTITY_METHOD_SCRIPT_STATE||descriptor==ENTITY_METHOD_SCRIPTED_PREFIX||descriptor==ENTITY_METHOD_ACTOR_DROP)return 0;'),
 ('int gsc_runtime_select_entity_tree(GscRuntime *r,const GscEntityTreeHost *host){','''int gsc_program_select_entity_scripted(GscProgram *g){
    if(!g||!g->entity_tree_selected||g->entity_scripted_selected||g->r243_scripted_prefix_selected||
       g->invalid||g->linked||g->module_count||g->expr_count||g->func_count)return 0;
    g->entity_scripted_selected=1;
    return 1;
}
int gsc_runtime_select_entity_tree(GscRuntime *r,const GscEntityTreeHost *host){'''),
 ('    r->entity_tree=*host;', '''    if(!!host->scripted!=!!r->program->entity_scripted_selected||
       (host->scripted&&(host->scripted==host->invoke||r->program->r243_scripted_prefix_selected)))return 0;
    r->entity_tree=*host;'''),
 ('r->entity_tree.invoke==l->host.invoke&&r->entity_tree.user==l->host.user&&','r->entity_tree.invoke==l->host.invoke&&r->entity_tree.scripted==l->host.scripted&&r->entity_tree.user==l->host.user&&'),
 ('if(q->method==GSC_ANIMATION_STOP_USE_TREE)return !def&&!q->tree_index;', 'if(q->method==GSC_ANIMATION_STOP_USE_TREE||q->method==GSC_ENTITY_NORMAL_STOP)return !def&&!q->tree_index;'),
 ('return q->method==GSC_ANIMATION_USE_TREE&&def&&def->token==c->source_token&&', 'return (q->method==GSC_ANIMATION_USE_TREE||q->method==GSC_ENTITY_NORMAL_START)&&def&&def->token==c->source_token&&'),
 ('static int entity_tree_invoke(GscRuntime *r,const Value *receiver,int descriptor,',vm+'\n\nstatic int entity_tree_invoke(GscRuntime *r,const Value *receiver,int descriptor,'),
 ('    q.method=turret_animation_kind(descriptor);','''    int scripted=entity_normal_method(descriptor);
    if(scripted&&(!r->program->entity_scripted_selected||!r->entity_tree.scripted))
        return rfail(r,line,"scripted Entity provider unavailable");
    q.method=scripted?descriptor:turret_animation_kind(descriptor);'''),
 ('    }else if(q.method!=GSC_ANIMATION_STOP_USE_TREE)return rfail(r,line,"unknown entity tree operation");','''    }else if(q.method==GSC_ENTITY_NORMAL_START){
        if(!entity_scripted_operands(r,args,argc,&q))
            return rfail(r,line,"scripted Entity requires normal mode, vectors and retained clip/root");
    }else if(q.method!=GSC_ANIMATION_STOP_USE_TREE&&q.method!=GSC_ENTITY_NORMAL_STOP)
        return rfail(r,line,"unknown entity tree operation");'''),
 ('accepted=l.host.invoke(l.host.user,&q,error,sizeof(error),entity_tree_current,&l);','accepted=(scripted?l.host.scripted:l.host.invoke)(l.host.user,&q,error,sizeof(error),entity_tree_current,&l);'),
 ('((descriptor==502 || descriptor==COD1_LAUNCH','((entity_normal_method(descriptor)||descriptor==502 || descriptor==COD1_LAUNCH'),
 ('if(!(descriptor==ENTITY_METHOD_SCRIPTED_START?r243_scripted_start_invoke','if(!(entity_normal_method(descriptor)?entity_tree_invoke(r,&v,descriptor,args,i->argc,i->line):descriptor==ENTITY_METHOD_SCRIPTED_START?r243_scripted_start_invoke')])
apply(v+'gsc_vm_results.inc',[
 ('if(!(descriptor==ENTITY_METHOD_SCRIPTED_START?R55B_CALL','if(!(entity_normal_method(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,entity_tree_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line)):descriptor==ENTITY_METHOD_SCRIPTED_START?R55B_CALL')])
apply(v+'gsc_stack_host.inc',[
 ('    if (turret_animation_kind(id)) return turret_animation_invoke','''    if (entity_normal_method(id)) return entity_tree_invoke(r,self,id,args,argc,line);
    if (turret_animation_kind(id)) return turret_animation_invoke''')])
apply(v+'gsc_session_modules.inc',[
 ('    if(s->entity_tree.invoke&&!gsc_program_select_entity_tree(s->program)){','''    if(s->entity_tree.invoke&&(!gsc_program_select_entity_tree(s->program)||
        (s->entity_tree.scripted&&!gsc_program_select_entity_scripted(s->program)))){''')])
apply(v+'gsc_session.h',[
 ('int gsc_session_entity_tree_physical(','''/* Valid only for the current association/start call. No model or resource lease. */
GscEntityTreeNode gsc_session_entity_tree_node(const GscSession *,const GscEntityTreeRequest *,
    GscEntityTreeCurrent,void *,int,unsigned);
int gsc_session_entity_tree_physical(''')])
apply(v+'gsc_session.c',[
 ('static int session_entity_tree_invoke(void *user,','''GscEntityTreeNode gsc_session_entity_tree_node(const GscSession *s,const GscEntityTreeRequest *q,
    GscEntityTreeCurrent current,void *context,int now,unsigned index){
    GscEntityTreeNode empty={0};
    SessionEntityTreeCall *l=context;
    if(!gsc_session_entity_tree_physical(s,q,current,context,now,0)||l->claimed||!l->definition)return empty;
    return gsc_runtime_entity_tree_node(l->runtime,q,l->current,l->context,l->definition,index);
}

static int session_entity_tree_invoke(void *user,'''),
 ('copy.user!=host->user||copy.invoke!=host->invoke)\n        return session_leave_rejected(s,"entity trees','copy.user!=host->user||copy.invoke!=host->invoke||\n       copy.scripted!=host->scripted||copy.scripted==copy.invoke)\n        return session_leave_rejected(s,"entity trees'),
 ('s->entity_tree.invoke==l->host.invoke&&','s->entity_tree.invoke==l->host.invoke&&s->entity_tree.scripted==l->host.scripted&&'),
 ('    ok=l.host.invoke(l.host.user,input,error,cap,session_entity_tree_current,&l);','''    if(input->method==GSC_ENTITY_NORMAL_START||input->method==GSC_ENTITY_NORMAL_STOP)
        ok=l.host.scripted&&l.host.scripted(l.host.user,input,error,cap,session_entity_tree_current,&l)==1;
    else ok=l.host.invoke(l.host.user,input,error,cap,session_entity_tree_current,&l);'''),
 ('static int session_entity_tree_runtime(GscSession *s){\n    GscEntityTreeHost forward={s,session_entity_tree_invoke};','''static int session_scripted_forward(void *user,const GscEntityTreeRequest *q,char *error,
    size_t cap,GscEntityTreeCurrent current,void *context){
    return q&&(q->method==GSC_ENTITY_NORMAL_START||q->method==GSC_ENTITY_NORMAL_STOP)&&
           session_entity_tree_invoke(user,q,error,cap,current,context);
}
static int session_entity_tree_runtime(GscSession *s){
    GscEntityTreeHost forward={s,session_entity_tree_invoke,s->entity_tree.scripted?session_scripted_forward:NULL};''')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
