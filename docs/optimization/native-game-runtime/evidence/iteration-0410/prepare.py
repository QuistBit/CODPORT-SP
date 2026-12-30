"""Private E0412 map tree provider on the exact E0411 source."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0410')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0409/candidate-src'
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
assert aggregate(source)['sha256']=='edfb602b52da72d20af62228e73d5d66f5866a12b0f1716e67b5d1a636fa58e7'
if not stage.exists():shutil.copytree(base,stage)
v='game/cod1_gsc/'
apply(v+'gsc_declaration_namespace.h',[
 ('/* Private Program half,', '''/* The same intake may instead serve a previously selected map root.
 * The provider must match that exact execution certificate. No independent
 * metadata profile is promoted, and no execution host is implicit. */
int gsc_session_select_required_map_declarations(GscSession *,
    const GscDeclarationNamespaceProvider *,char *,size_t);
/* Private Program half,''')])
apply(v+'gsc_session_animation_namespace.inc',[
 ('int gsc_session_select_required_declarations(GscSession*s,const GscDeclarationNamespaceProvider*input,char*error,size_t cap){',
  '''static int required_declaration_owner(const GscSession*s,const GscMapExecutionCertificate*c,int map){
 return map ? s->root_map_enabled && !s->actor_bootstrap_enabled &&
        s->root_map.receipt==c->receipt && s->root_map.current==c->current : !s->root_map_enabled;
}
static int session_select_required_declarations(GscSession*s,const GscDeclarationNamespaceProvider*input,char*error,size_t cap,int map){'''),
 ('''s->animation_namespace_enabled||s->root_map_enabled||s->start_origin_enabled||s->turret_animations_enabled||
    s->training_rigs||s->function_admission_selected)
  return session_leave_rejected(s,"required declarations need idle independent whole-graph namespace",error,cap);
 if(!session_animation_namespace_certificate(s,&copy.certificate)||memcmp(input,&copy,sizeof(copy)))''',
  '''s->animation_namespace_enabled||!required_declaration_owner(s,&copy.certificate,map)||s->start_origin_enabled||s->turret_animations_enabled||
    s->training_rigs||s->function_admission_selected)
  return session_leave_rejected(s,"required declarations need idle whole-graph namespace and matching authority",error,cap);
 if(!session_animation_namespace_certificate(s,&copy.certificate)||!required_declaration_owner(s,&copy.certificate,map)||
    memcmp(input,&copy,sizeof(copy)))'''),
 ('''s->animation_namespace_map=copy.certificate;s->animation_namespace_enabled=s->declaration_namespace_enabled=1;
 s->busy=0;return 1;
}''','''s->animation_namespace_map=copy.certificate;s->animation_namespace_enabled=1;s->declaration_namespace_enabled=!map;
 s->busy=0;return 1;
}
int gsc_session_select_required_declarations(GscSession*s,const GscDeclarationNamespaceProvider*input,char*error,size_t cap){
 return session_select_required_declarations(s,input,error,cap,0);
}
int gsc_session_select_required_map_declarations(GscSession*s,const GscDeclarationNamespaceProvider*input,char*error,size_t cap){
 return session_select_required_declarations(s,input,error,cap,1);
}'''),
 ('s->animation_namespace_enabled&&s->declaration_namespace_enabled&&!s->root_map_enabled&&',
  's->animation_namespace_enabled&&required_declaration_owner(s,&p->certificate,!s->declaration_namespace_enabled)&&')])
apply(v+'gsc_session.c',[
 ('!s->root_map_enabled||!s->animation_namespace_enabled||!s->map_animation_names.count||',
  '''!s->root_map_enabled||!s->animation_namespace_enabled||
       (!s->map_animation_names.count&&!s->required_declarations_enabled)||'''),
 ('return gsc_runtime_select_entity_tree(s->runtime,&forward);',
  '''return s->root_map_enabled&&!s->declaration_namespace_enabled&&s->map_animation_names.count&&
        s->animation_namespace_map.receipt==s->root_map.receipt&&
        s->animation_namespace_map.current==s->root_map.current&&
        gsc_runtime_select_entity_tree(s->runtime,&forward);''')])
apply(v+'gsc_fixture.c',[
 ('!g->map_animation_names.count||!g->animation_namespace_selected||',
  '''(!g->map_animation_names.count&&!g->automatic_declarations_pending)||
       !g->native_animation_roots_selected||!g->animation_namespace_selected||'''),
 ('!r->program->entity_tree_selected||r->entity_tree.invoke||r->turret_animations_enabled||',
  '''!r->program->entity_tree_selected||r->program->automatic_declarations_pending||
       !r->program->map_animation_names.count||r->entity_tree.invoke||r->turret_animations_enabled||''')])
provider=(e/'provider.inc').read_text(encoding="utf-8").strip()
apply('game/gsc_host/g_cod1_map_animation_namespace.inc',[
 ('#include "../cod1_gsc/move-delta-profile.h"',
  '#include "../cod1_gsc/move-delta-profile.h"\n#include "../cod1_gsc/gsc_declaration_namespace.h"\n'+provider),
 ('gsc_session_select_map_animation_namespace(gscTestSession,&selection,error,size)',
  'GscMapSelectTreeNamespace(&selection,NULL,error,size)')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
