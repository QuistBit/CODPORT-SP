from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0533')
prev=w.parent/'iteration-0532'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0532/BUILD_INPUTS.json').read_bytes())
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1939
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
edit(v+'gsc_fixture.c',
 ('''    if(e->kind==E_INDEX&&r->arrays_enabled) {
        if(!eval(r,f,e->a,depth+1,&a,line)||!eval(r,f,e->b,depth+1,&b,line))return 0;''',
'''    if(e->kind==E_INDEX&&r->arrays_enabled) {
        if(array_source_active(r)) {
            if(!eval(r,f,e->b,depth+1,&b,line)||!eval(r,f,e->a,depth+1,&a,line))return 0;
        } else if(!eval(r,f,e->a,depth+1,&a,line)||!eval(r,f,e->b,depth+1,&b,line))return 0;'''),
 ('int field_write_target; } Expr;','unsigned char field_write_target, grouped_undefined; } Expr;'),
 ('e.field_write_target=0;', 'e.field_write_target=0;e.grouped_undefined=0;'),
 ('''        } else if(!expect(p,')',"')'"))return -1;
        return postfix(p,g,out,1);''','''        } else if(!expect(p,')',"')'"))return -1;
        else if(g->expr[out].kind==E_VAR&&!strcmp(g->expr[out].name,"undefined"))
            g->expr[out].grouped_undefined=1;
        return postfix(p,g,out,1);'''))
a=v+'gsc_vm_arrays.inc'
keys=r'''/* The combined sparse, CLEAR and COW profile follows the compiler's two
 * distinct indexed lvalues. The older numeric-only profile remains isolated. */
static int array_source_selected(const GscProgram*g) {
    return g->owned_numeric_delete_selected&&g->r238_array_value_cow_selected;
}
static int array_source_active(const GscRuntime*r) {
    return r->owned_numeric_delete_enabled&&r->sparse_numeric_arrays_enabled&&r->r238_array_value_cow_enabled;
}
/* Defer key-domain errors until the expressions for all subscripts and the
 * receiver have run. Keys are scalar and need no reference across a wait.
 * ENGINE 460090/460750: type 5 in [-0x7e0000,0x7fffff] or type 2. */
static void array_source_key(const Value*v,ArrayKey*out) {
    memset(out,0,sizeof(*out));
    if(v->kind==V_STRING&&memchr(v->str,0,sizeof(v->str))) {
        out->kind=V_STRING;str_copy(out->string,sizeof(out->string),v->str);
    } else if(v->kind==V_NUMBER&&v->integer==1) {
        double n=v->integer_exact?(double)v->integer_value:(double)v->number;
        if(!isfinite(n)||n < -8257536 || n > 8388607 || n!=trunc(n))out->kind=-1;
        else {out->kind=V_NUMBER;out->number=(int)n;}
    }
}
static int array_source_key_valid(GscRuntime*r,const ArrayKey*key,int line) {
    if(key->kind==V_NUMBER||key->kind==V_STRING)return 1;
    return rfail(r,line,key->kind==-1?"array integer key out of range":"array key requires an integer or string");
}
'''
unlink=r'''static int r238_cow_captured_ancestors(GscRuntime*,const Task*,const ArrayLvalue*,int);
/* ENGINE 0x16 follows existing members and 0x17 unlinks on the current
 * container without CopyArray. Every alias of that container sees the edit.
 * All foreign validation ends before examining and changing the live arena. */
static int array_clear_member(GscRuntime*r,Task*task,Frame*f,const ArrayLvalue*path,
                              int state_index,int local_index,int global_root,int line) {
    const Expr*root=&r->program->expr[path->root];Value live,current=path->base;
    int n,index,source=array_source_active(r);
    if(!r->owned_numeric_delete_enabled||(!source&&global_root))
        return rfail(r,line,"owned numeric deletion does not admit persistent game arrays");
    if(path->count<1||path->count>48||(!source&&path->keys[path->count-1].kind!=V_NUMBER))
        return rfail(r,line,"owned numeric deletion requires a final numeric key");
    memset(&live,0,sizeof(live));
    if(global_root)live=r->game_array_root;
    else if(root->kind==E_FIELD) {
        if(state_index>=0&&r->state_fields[state_index].used)live=r->state_fields[state_index].value;
    } else if(local_index>=0&&!frame_local_read(r,f,local_index,&live))return rfail(r,line,"array local unavailable");
    if(current.kind!=V_ARRAY||live.kind!=V_ARRAY||current.array!=live.array||current.object_token!=live.object_token)
        return rfail(r,line,"owned numeric deletion root changed or is absent");
    if(source&&!r238_cow_captured_ancestors(r,task,path,line))return 0;
    for(n=0;n<path->count;n++) {
        const ArrayKey*key=path->keys+n;ArrayContainer*c;int numeric;
        if(current.kind!=V_ARRAY||!array_value_valid(r,current.array)||(source&&!r238_array_value_valid(r,&current)))
            return rfail(r,line,"owned numeric deletion requires existing array parents");
        if(!source&&!array_sparse_unshared(r,current.array,path))
            return rfail(r,line,"owned numeric deletion shared container requires copy-on-write");
        index=array_entry_find(r,current.array,key);
        if(n+1<path->count) {
            if(index<0)return rfail(r,line,"owned numeric deletion missing intermediate parent");
            current=r->array_entries[index].value;continue;
        }
        if(index<0)return 1;
        c=r->arrays+current.array-1;numeric=key->kind==V_NUMBER;
        if(c->count<=0||c->numeric_count<numeric||c->numeric_count>c->count-!numeric)
            return rfail(r,line,"owned numeric deletion count invariant failed");
        c->count--;c->numeric_count-=numeric;
        /* Stable order for CopyArray, collection, and portable traversal. */
        --r->array_entry_count;
        if(index<r->array_entry_count)memmove(r->array_entries+index,r->array_entries+index+1,
            (size_t)(r->array_entry_count-index)*sizeof(*r->array_entries));
        memset(r->array_entries+r->array_entry_count,0,sizeof(*r->array_entries));
        array_index_rebuild55(r);return 1;
    }
    return rfail(r,line,"owned numeric deletion invalid path");
}
'''
edit(a,
 before_line('static int array_key(GscRuntime',keys),
 ('int line,ArrayKey *out) {\n    memset(out,0,sizeof(*out));','''int line,ArrayKey *out) {
    if(array_source_active(r)){array_source_key(value,out);return array_source_key_valid(r,out,line);}
    memset(out,0,sizeof(*out));'''),
 ('ArrayLvalue *out,Value *current) {','ArrayLvalue *out,Value *current,int source) {'),
 before_line('    if(root->kind==E_VAR) {\n        if(!eval(r,f,index,0,&out->base,line))', '''    if(source)for(n=0;n<count;n++) {
        if(!eval(r,f,r->program->expr[chain[n]].b,0,&key,line))return 0;
        array_source_key(&key,&out->keys[count-1-n]);
    }
'''),
 before_line('    *current=out->base;', '''    if(source) {
        for(n=0;n<count;n++)if(!array_source_key_valid(r,out->keys+n,line))return 0;
        return 1;
    }
'''),
 (block(a,'/* Caller already validated','/* No callbacks occur after final owner'),unlink),
 ('return !op && known_value_kind(g,rhs)==V_UNDEFINED;', '''return !op && known_value_kind(g,rhs)==V_UNDEFINED &&
        (!array_source_selected(g)||!g->expr[rhs].grouped_undefined);'''),
 ('if(clear)return array_owned_numeric_delete(r,f,path,','if(clear)return array_clear_member(r,task,f,path,'),
 ('if(value->kind==V_UNDEFINED&&global_root)','if(value->kind==V_UNDEFINED&&global_root&&!array_source_active(r))'),
 ('if(!array_lvalue_capture(r,f,lhs,line,&path,&current))return 0;', '''if(!op&&array_source_active(r)) {
        memset(&result,0,sizeof(result));
        if(!clear&&!eval(r,f,rhs,0,&result,line))return 0;
        if(!array_lvalue_capture(r,f,lhs,line,&path,&current,1))return 0;
        return array_lvalue_commit(r,task,f,&path,&result,clear,line);
    }
    if(!array_lvalue_capture(r,f,lhs,line,&path,&current,0))return 0;'''),
 ('if(e->kind==E_INDEX) {\n            int type=', 'if(e->kind==E_INDEX&&!array_source_selected(g)) {\n            int type='),
 ('g->owned_numeric_delete_selected&&\n               known_value_kind(g,g->expr[i->dest].b)', 'g->owned_numeric_delete_selected&&!array_source_selected(g)&&\n               known_value_kind(g,g->expr[i->dest].b)'),
 ('g->owned_numeric_delete_selected&&\n           known_value_kind(g,g->expr[targets[j]].b)', 'g->owned_numeric_delete_selected&&!array_source_selected(g)&&\n           known_value_kind(g,g->expr[targets[j]].b)'))
edit(v+'gsc_vm_array_cow_r238.inc',
 ('if(global_root&&key.kind==V_NUMBER&&key.number!=s->containers[owner-1].numeric_count)', 'if(global_root&&!array_source_active(r)&&key.kind==V_NUMBER&&key.number!=s->containers[owner-1].numeric_count)'))
res=v+'gsc_vm_results.inc'
def push(node,operand):
    return 'if(!results_node_push(r,task,frame,e->'+node+','+operand+',line))return 0;continuationChecked=nativeRead;continue;'
def index_first(n,old,arg,other,arg2):
    expr='node->phase='+str(n)+';'
    original=block(res,'          case E_BINARY:case E_INDEX:', '            memset(&value,0,sizeof(value));\n            if(!(e->kind==E_INDEX?array_index_read')
    old_line=expr+push(old,arg)
    assert original.count(old_line)==1
    return old_line,expr+'''
                if(e->kind==E_INDEX&&array_source_active(r)) {
                    if(!results_node_push(r,task,frame,e->'''+other+','+arg2+''',line))return 0;
                } else if(!results_node_push(r,task,frame,e->'''+old+','+arg+''',line))return 0;
                continuationChecked=nativeRead;continue;'''
orig=block(res,'          case E_BINARY:case E_INDEX:', '            memset(&value,0,sizeof(value));\n            if(!(e->kind==E_INDEX?array_index_read')
repl=orig
for args in ((1,'a','-1','b','-2'),(2,'b','-2','a','-1')):repl=sub(repl,*index_first(*args))
edit(res,
 (orig,repl),
 ('const Expr *e=&r->program->expr[lhs];int status,n,index;Value key,next,result;',
  '''const Expr *e=&r->program->expr[lhs];int status,n,index;Value key,next,result;
    int ordered=e->kind==E_INDEX&&!op&&array_source_active(r);'''),
 ('p->path.root=index;\n        } else if(!flow_lvalue_valid', 'p->path.root=index;p->key_index=0;\n        } else if(!flow_lvalue_valid'),
 ('''        if(p->assign_phase==0) {
            if(root->kind==E_FIELD) {''', '''        /* ENGINE 4584E5/456806: evaluate the value (except bare CLEAR),
         * then subscripts outside in. Only now resolve the current owner.
         * The pending value is a GC/COW root throughout a yielding key. */
        if(ordered&&p->assign_phase==0) {
            if(array_assignment_clear(r->program,rhs,op))memset(&p->value,0,sizeof(p->value));
            else {
                status=R55B_CALL(r,R55B_EVAL,results_eval_checked(r,task,f,rhs,&p->value,line,budget,entryRead));
                if(status!=1)return status;
            }
            p->assign_phase=1;continue;
        }
        if(ordered&&p->assign_phase==1&&p->key_index<p->path.count) {
            n=p->key_index;
            status=R55B_CALL(r,R55B_EVAL,results_eval_checked(r,task,f,r->program->expr[p->chain[n]].b,&key,line,budget,entryRead));
            if(status!=1)return status;
            array_source_key(&key,&p->path.keys[p->path.count-1-n]);
            p->key_index++;continue;
        }
        if(p->assign_phase==0||(ordered&&p->assign_phase==1)) {
            if(root->kind==E_FIELD) {'''),
 before_line('            if(e->kind==E_INDEX)p->path_ready=1;', '''            if(ordered) {
                for(n=0;n<p->path.count;n++) {
                    if(!array_source_key_valid(r,&p->path.keys[n],line))return 0;
                    if(p->current.kind!=V_UNDEFINED&&!r238_array_value_valid(r,&p->current))
                        return rfail(r,line,"indexed write requires array containers");
                    if(n+1==p->path.count)break;
                    memset(&next,0,sizeof(next));
                    if(p->current.kind==V_ARRAY&&!array_read_key(r,p->current.array,&p->path.keys[n],line,&next))return 0;
                    p->ancestors[n]=results_capture_ancestor(&next);p->current=next;
                }
                p->path_ready=1;p->assign_phase=4;continue;
            }
'''))
edit(h+'g_cod1_gsc_test.c',before_line('            if(mapActors&&!gsc_session_select_r243_animtime(',r'''            if(mapActors&&(!gsc_session_select_sparse_numeric_arrays(gscTestSession,error,sizeof(error))||
                !gsc_session_select_r233_owned_numeric_delete(gscTestSession,error,sizeof(error))||
                !gsc_session_select_r238_array_value_cow(gscTestSession,error,sizeof(error)))){
                G_Printf("[Campaign] array selection refused: %s\n",error);GscTestDrop();GscTestLeave();return;
            }
'''))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==5,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
