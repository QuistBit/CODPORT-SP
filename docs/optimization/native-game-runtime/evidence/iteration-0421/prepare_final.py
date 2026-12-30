"""Direct Actor ownership on the exact E0421 candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0421')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0419/candidate-src'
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
assert aggregate(source)['sha256']=='4d20b4e0080e958d77d724acc2412d9e386952aec7d008cf3e3143f22d90b046'
if not stage.exists():shutil.copytree(base,stage)
def read(name):return (e/name).read_text(encoding="utf-8-sig").rstrip()
def create(name,text):
    p=game/name
    data=text.rstrip().encode()+b'\n'
    assert not (base/p).exists()
    if (stage/p).exists():assert (stage/p).read_bytes()==data
    (stage/p).write_bytes(data)

def body(path,start,end=''):
    raw=(base/game/path).read_text(encoding="utf-8")
    n=raw.index(start)
    return raw[n:raw.index(end,n) if end else len(raw)].rstrip()
v='game/gsc_host/g_cod1_actor_'
r=v+'scripted_record.inc'
j='game/cod1_gsc/'
vm=j+'gsc_vm_r243_scripted_start.inc'
bridge=j+'gsc_session_map_scripted_pair.inc'
apply(j+'gsc_fixture.c',[('int r243_scripted_start_enabled;', 'int r243_scripted_start_enabled;const void *active_scripted_start;')])
apply(j+'gsc_fixture.h',[('} GscActorScriptedStartHost;', '''} GscActorScriptedStartHost;
uint64_t gsc_runtime_scripted_start_owner(GscRuntime*,const GscActorScriptedPrefixRequest*,int(*)(void*),void*);''')])
apply(vm,[('static int r243_scripted_start_invoke(','''uint64_t gsc_runtime_scripted_start_owner(GscRuntime*r,const GscActorScriptedPrefixRequest*q,
 int(*current)(void*),void*ctx){
 const R243ScriptedStartLease*l;
 if(!r||!ctx||ctx!=r->active_scripted_start||current!=r243_scripted_start_current)return 0;
 l=ctx;
 return l->r==r&&q==l->input&&!l->checking&&r243_scripted_start_scope(l)?l->actor:0;
}
static int r243_scripted_start_invoke('''),
 (' accepted=l.host.invoke(', ' r->active_scripted_start=&l;\n accepted=l.host.invoke('),
 ('error[sizeof(error)-1]=0;', 'error[sizeof(error)-1]=0;\n r->active_scripted_start=NULL;')])
apply(j+'gsc_session.h',[('int gsc_session_select_map_scripted_pair(','''/* The selected provider claims once, then checks identity without callbacks.
 * The current callback still validates external lifetimes and must succeed
 * before publication. These functions grant no tree or clock permission. */
uint64_t gsc_session_scripted_start_claim(const GscActorScriptedStartHost*,const GscActorScriptedPrefixRequest*,int(*)(void*),void*);
uint64_t gsc_session_scripted_start_owner(const GscActorScriptedStartHost*,const GscActorScriptedPrefixRequest*,int(*)(void*),void*);
int gsc_session_select_map_scripted_pair(''')])
apply(bridge,[(body(bridge,'static int session_map_start_invoke('),read('lease.inc'))])
header='game/g_cod1_actor_scripted_record.h'
apply(header,[('const GscActorScriptedStartHost*G_Cod1ActorScriptedStartHost(void);','''const GscActorScriptedStartHost*G_Cod1ActorScriptedStartHost(void);
/* Separate strict-map provider. Direct start owns no prefix or state command. */
const GscActorScriptedStartHost*G_Cod1ActorDirectStartHost(void);''')])
old=body(r,' owner=o->q.entity;record=calloc',' if(!ActorNormalCurrent(o)')
apply(r,[
 ('#include "../g_cod1_actor_scripted_record.h"','#include "../g_cod1_actor_scripted_record.h"\n#include "../cod1_gsc/gsc_session.h"'),
 ('} C1NormalOperation;', ''' uint64_t direct,auxRevision;
 C1NormalRecord *previous,before,stage;
} C1NormalOperation;'''),
 ('static const GscActorScriptedStartHost cod1NormalHost=', '''static int ActorNormalDirect(void*,const GscActorScriptedPrefixRequest*,char*,size_t,int(*)(void*),void*);
static const GscActorScriptedStartHost cod1DirectHost={NULL,ActorNormalDirect};
static const GscActorScriptedStartHost cod1NormalHost='''),
 ('if(ActorNormalUpdatePrivate(p,n)||','if(ActorNormalUpdatePrivate(p,n)||ActorOverlap(p,n,&cod1DirectHost,sizeof(cod1DirectHost))||'),
 ('cod1NormalRecords[l.actorIndex]||o->q.now_ms!=level.time||', '''cod1NormalRecords[l.actorIndex]!=o->previous||o->q.now_ms!=level.time||
    (o->direct&&(o->direct!=l.serial||
     gsc_session_scripted_start_owner(&cod1DirectHost,o->input,o->current,o->context)!=o->direct))||'''),
 ('a->record==FRESH_AUX_EMPTY&&a->link==FRESH_LINK_UNATTACHED&&a->prefix==FRESH_PREFIX_QUEUE_COMMITTED;', '''a->link==FRESH_LINK_UNATTACHED&&a->revision==o->auxRevision&&
  a->prefix==(o->direct?FRESH_PREFIX_UNUSED:FRESH_PREFIX_QUEUE_COMMITTED)&&
  a->record==(o->previous?FRESH_AUX_OWNED:FRESH_AUX_EMPTY)&&
  (!o->previous||!memcmp(o->previous,&o->before,sizeof(o->before)));'''),
 ('record->updated=-1;record->revision=1;', 'record->updated=-1;record->revision=o->before.revision+1;'),
 ('static int ActorNormalStart(void*u,const GscActorScriptedPrefixRequest*input,char*error,size_t cap,\n int(*current)(void*),void*ctx){', '''static int ActorNormalInvoke(void*u,const GscActorScriptedPrefixRequest*input,char*error,size_t cap,
 int(*current)(void*),void*ctx,uint64_t direct){'''),
 (' cod1NormalRecords[l.actorIndex]||!ActorScriptedClockSelected(l.actorIndex)', ' (!direct&&cod1NormalRecords[l.actorIndex])||!ActorScriptedClockSelected(l.actorIndex)'),
 (old,''' owner=o->q.entity;o->direct=direct;
 if(direct&&(direct!=l.serial||o->q.animation.ordinal==892))goto done;
 o->auxRevision=cod1Actors[l.actorIndex].scriptedAux.revision;
 o->previous=cod1NormalRecords[l.actorIndex];
 if(o->previous){
  const C1NormalRecord*p=o->previous;
  if(!direct||!p->present||!p->revision||p->revision==UINT64_MAX||p->value.mode||
     p->created>o->q.now_ms||p->updated>o->q.now_ms||memcmp(&p->lease,&l,sizeof(l))||
     p->runtime!=o->q.runtime_identity||p->catalog!=o->q.catalog_identity||
     p->resources!=cod1ScriptedResources.revision||!p->value.clip||!C1ASR14_Record(&p->value))goto done;
  /* Retire may free p in any subsequent callback. Edit only our copy. */
  o->stage=o->before=*p;o->record=&o->stage;
 }else{
  record=calloc(1,sizeof(*record));if(!record)goto done;
  record->lease=l;record->runtime=o->q.runtime_identity;record->catalog=o->q.catalog_identity;
  record->resources=cod1ScriptedResources.revision;o->record=record;
 }
 o->busy=1;'''),
 (' cod1NormalRecords[l.actorIndex]=record;record=NULL;', ''' if(o->previous)*o->previous=o->stage;
 else{cod1NormalRecords[l.actorIndex]=record;record=NULL;}'''),
 (' cod1Actors[l.actorIndex].scriptedAux.prefix=FRESH_PREFIX_UNUSED;\n ++cod1Actors[l.actorIndex].scriptedAux.revision;ok=1;',''),
 (' cod1Actors[l.actorIndex].scriptedAux.record=FRESH_AUX_OWNED;', ''' cod1Actors[l.actorIndex].scriptedAux.record=FRESH_AUX_OWNED;
 if(!direct)cod1Actors[l.actorIndex].scriptedAux.prefix=FRESH_PREFIX_UNUSED;
 ++cod1Actors[l.actorIndex].scriptedAux.revision;ok=1;'''),
 ('const GscActorScriptedStartHost*G_Cod1ActorScriptedStartHost(void)', '''static int ActorNormalStart(void*u,const GscActorScriptedPrefixRequest*q,char*error,size_t cap,
 int(*current)(void*),void*ctx){
 return ActorNormalInvoke(u,q,error,cap,current,ctx,0);
}
static int ActorNormalDirect(void*u,const GscActorScriptedPrefixRequest*q,char*error,size_t cap,
 int(*current)(void*),void*ctx){
 uint64_t serial;
 if(u||!(serial=gsc_session_scripted_start_claim(&cod1DirectHost,q,current,ctx)))return 0;
 return ActorNormalInvoke(u,q,error,cap,current,ctx,serial);
}
const GscActorScriptedStartHost*G_Cod1ActorDirectStartHost(void){return &cod1DirectHost;}
const GscActorScriptedStartHost*G_Cod1ActorScriptedStartHost(void)''')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
