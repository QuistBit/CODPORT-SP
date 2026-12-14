from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0466')
prev=w.parent/'iteration-0465'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0465/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1934
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def new(name,file):
    put(root/name,(read(w/file).rstrip()+'\n').encode())
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    put(root/name,t.encode())
def add(marker,after):return marker,marker+'\n'+after
def before_line(marker,pre):return marker,pre+'\n'+marker
new(h+'g_cod1_damage_table.inc','table.inc')
edit('src/game/g_cod1_entity_host.h',add('void G_Cod1EntityMapBegin( void );',
    '''int G_Cod1DamageTableBegin(void);
int G_Cod1DamageTableCurrent(uint64_t epoch);'''))
edit('src/game/g_spawn.c',add('G_Cod1MapSpawnBegin(probedMap47);',
    '''#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    if(g_cod1MapEntities&&g_gametype.integer==GT_SINGLE_PLAYER){
        int status=G_Cod1DamageTableBegin();
        if(status!=1){
            if(!status)G_Error("GAME: cannot load info/ai_lochit_dmgtable");
            return;
        }
    }
#endif'''))
entity=h+'g_cod1_entity_host.c'
old=read(base/entity)
reset='    cod1EntityReady = 0;\n    cod1EntityActive = 0;'
assert old.count(reset)==2
put(root/entity,sub(old.replace(reset,reset+'\n    DamageTableReset();'),
    'static int cod1EntityReady, cod1EntityActive;',
    'static int cod1EntityReady, cod1EntityActive;\n#include "g_cod1_damage_table.inc"').encode())
edit(h+'g_cod1_actor_damage_owner.h',('float,const float *,float,C1ScriptDamage *','float,const float *,C1ScriptDamage *'))
edit(h+'g_cod1_actor_damage_owner.inc',
    ('const float *point,float coefficient,C1ScriptDamage *out','const float *point,C1ScriptDamage *out'),
    ('if(!serial||!point||!out||!(a=ActorDamageRecord(ref,serial)))return 0;',
     'if(!serial||!point||!out||!G_Cod1DamageTableCurrent(ref.epoch)||!(a=ActorDamageRecord(ref,serial)))return 0;'),
    ('a->allowDeathCC,coefficient,&q,&p','a->allowDeathCC,cod1DamageTable.values[C1_DAMAGE_SCRIPT_LOCATION],&q,&p'))
edit(h+'g_cod1_damage_command.inc',
    ('Actor eligibility, the current table and the handler','Actor eligibility and the handler'),
    ('int (*acquire)(GscEntityRef,uint64_t,float *);','int (*acquire)(GscEntityRef,uint64_t);'),
    ('G_Cod1ActorDamageIdentity(c->request.owner)==c->serial;', '''G_Cod1DamageTableCurrent(c->request.owner.epoch)&&
           G_Cod1ActorDamageIdentity(c->request.owner)==c->serial;'''),
    ('    float borrowed=-1,coefficient;\n',''),
    ('       !(c.serial=G_Cod1ActorDamageIdentity(c.request.owner))||',
     '       !G_Cod1DamageTableCurrent(c.request.owner.epoch)||!(c.serial=G_Cod1ActorDamageIdentity(c.request.owner))||'),
    ('c.host.acquire(c.request.owner,c.serial,&borrowed)!=1)return 0;\n    coefficient=borrowed;',
     'c.host.acquire(c.request.owner,c.serial)!=1)return 0;'),
    ('q->amount,q->point,coefficient,&plan','q->amount,q->point,&plan'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1935 and len(changes)==7,len(changes)
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
