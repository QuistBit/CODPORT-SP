"""Private E0411 vehicle tree ownership on the exact E0410 source."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0409')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0408/candidate-src'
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
assert aggregate(source)['sha256']=='94a57f4672afc8666a63cfb1a2525d07821f4d0975797a1d22b9aedbb6c8b654'
if not stage.exists():shutil.copytree(base,stage)
def before(x,y):return x,y+'\n'+x
def part(name):return (e/(name+'.inc')).read_text(encoding='utf-8').strip()+'\n'
v='game/cod1_gsc/'
apply(v+'gsc_fixture.h',[
 ('uint64_t runtime_identity,catalog_identity,definition_identity;',
  'uint64_t runtime_identity,catalog_identity,definition_identity,program_identity;')])
apply(v+'gsc_fixture.c',[
 before('        r->animation_namespace.identity==q->catalog_identity&&r->now_ms==q->now_ms&&',
        '        q->program_identity&&gsc_runtime_program_identity(r)==q->program_identity&&'),
 before('    q.catalog_identity=r->animation_namespace.identity;q.now_ms=r->now_ms;',
        '    q.program_identity=gsc_runtime_program_identity(r);')])
h='game/gsc_host/'
apply(h+'g_cod1_vehicle_host.inc',[
 ('uint64_t serial,program;', 'uint64_t serial,program,treeRevision;'),
 before('int G_Cod1VehicleThreadCurrent(const GscEntityRef*ref,uint64_t serial){',
  '''static int GscVehicleCommitted(const GscVehicleRow*r,const GscEntityRef*ref,uint64_t serial){
 return r&&r->present&&r->committed&&!r->freeing&&r->serial==serial&&GscVehicleRef(&r->owner,ref);
}'''),
 (' if(!r||!r->committed||r->serial!=serial||r->freeing)return 0;',
  ' if(!GscVehicleCommitted(r,ref,serial))return 0;')])
gt=h+'g_cod1_gsc_test.c'
data=(base/game/gt).read_text(encoding="utf-8")
old=data[data.index('static int GscScriptModelTreeApply('):data.index('#include "g_cod1_actor_methods_game.inc"')]
apply(gt,[
 before('static int GscTreeModelCurrent(',part('vehicle')),
 ('static int GscTreeModelCurrent(const GscTreeModel *m,const GscTreeModel *seal,',
  'static int GscTreeModelCurrent(const GscTreeModel *m,const GscTreeModel *seal,GscVehicleRow *row,'),
 ('''        m->key.lease && (m->script ? G_Cod1ScriptTreeCurrent(&q->entity,m) : m->topology!=0) &&
        G_Cod1EntitySameAllocation(&q->entity) &&''',
  '''        m->key.lease && (row ? GscVehicleTreeCurrent(row,m,q) :
            (m->script && G_Cod1ScriptTreeCurrent(&q->entity,m))) &&'''),
 ('GscTreeModelApply(GscTreeModel *m,const GscSession *s,','GscTreeModelApply(GscTreeModel *m,GscVehicleRow *row,const GscSession *s,'),
 ('GscTreeModelCurrent(m,&seal,s,q,current,ctx,time,frame,0)||\n       current(ctx,q)!=1||!GscTreeModelCurrent(m,&seal,s,q,current,ctx,time,frame,1)',
  'GscTreeModelCurrent(m,&seal,row,s,q,current,ctx,time,frame,0)||\n       current(ctx,q)!=1||!GscTreeModelCurrent(m,&seal,row,s,q,current,ctx,time,frame,1)'),
 ('GscTreeModelCurrent(m,&seal,s,q,current,ctx,time,frame,0)||','GscTreeModelCurrent(m,&seal,row,s,q,current,ctx,time,frame,0)||'),
 ('    m->revision=result.revision;', '    if(row)row->treeRevision=result.revision;\n    else m->revision=result.revision;'),
 (old,part('route')+'\n')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
