from pathlib import Path
import json,re,hashlib,sys
w=Path('build/native-game-runtime/iteration-0617')
ev=Path('docs/optimization/native-game-runtime/evidence')
parent=w.parent/'iteration-0616'
root=parent/'candidate-src/src/game'
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def old(n,k):
    folder=ev/f'iteration-{n:04d}'
    b=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==read(folder/'MANIFEST.json')['files'][k]
    return json.loads(b)
proof=old(616,'BUILD_INPUTS.json')
assert proof==read(parent/'BUILD_INPUTS.json') and proof['experiment']=='E0618'
assert proof['source']['after']['sha256']=='5cd3d54f0d28ecd637b94e26be353eaa4eb959343ee219c54af8e81fb22eaf24'
changes={}
def path(k):return ('gsc_host/g_cod1_'+k+'.inc' if k!='contact' else 'g_cod1_contact_world.inc')
def load(k):return (root/path(k)).read_text('utf-8-sig')
def setfile(k,before,after):
    assert before==load(k) and before!=after
    changes['src/game/'+path(k)]=[[before,after]]
def sub(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
extern='extern void E619Mark(unsigned,int);\nextern int E619Gate(unsigned,int,int);\n'

def watch(s,site):
    def marker(m):
        return '{E619Mark(%d,%d);%s}'%(site,1+s.count('\n',0,m.start()),m.group())
    return re.sub(r'return (?:-1|0);|goto (?:done|fail);',marker,s)
def gate(s,key,end,site):
    start=s.index(key)
    stop=s.index(end,start)
    parts=s[start:stop].split('||')
    assert all(x.count('(')==x.count(')')for x in parts),parts
    return s[:start]+'||'.join('E619Gate(%d,%d,!!(%s))'%(site,n,p)for n,p in enumerate(parts,1))+s[stop:]
for site,role in enumerate(('clock','select','record','step','update','record_link','finish','finish_commit'),2):
    k='actor_map_'+role
    original=load(k)
    coded=watch(original,site)
    if site==2:
        coded=sub(coded,'owner=cod1Actors[i].owner;','E619Mark(0,slot);owner=cod1Actors[i].owner;')
        coded=gate(coded,'i>=COD1_ACTOR_CAPACITY||!o->owner.identity','){E619Mark(2,50);',1)
        coded=gate(coded,'!m->initialized||!m->entered','){E619Mark(2,63);',13)
    if site==4:
        coded=sub(coded,'n=o->q.animation.ordinal;','n=o->q.animation.ordinal;E619Mark(15,n);')
    setfile(k,original,extern+coded)
k='actor_scripted_controller'
s=load(k)
start=s.rindex('static int ActorControllerNormalUpdate(')
setfile(k,s,extern+s[:start]+watch(s[start:],14))
k='actor_spawn_sight'
s=load(k)
t=sub(s,' if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||',
''' if(update){E619Mark(18,t->entity.slot+1);E619Mark(19,t->kind);E619Mark(20,j+1);E619Mark(21,p->team);}
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||''')
t=sub(t,' if(required<0)goto done;',r''' if(update){
  E619Mark(22,required+1);E619Mark(23,enemy+1);E619Mark(24,favorite+1);E619Mark(25,goal+1);
  E619Mark(26,o->actor.dobj.summary.boneCount);E619Mark(27,o->actor.modelComposition.descriptorCount);
  E619Mark(28,o->actor.observations.row[j].word[2]);E619Mark(29,o->actor.observations.row[j].word[6]);
 }
 if(required<0)goto done;''')
t=sub(t,' if(update)ActorMapSightMirror(update,a,j,goal);',r''' if(update){
  ActorMapSightMirror(update,a,j,goal);
  E619Mark(30,a->observations.row[j].word[2]);E619Mark(31,a->observations.row[j].word[6]);
  E619Mark(32,a->observations.row[j].word[0]&255);
 }''')
setfile(k,s,extern+t)
k='actor_map_perception'
s=load(k)
t=sub(s,' if(!ActorThreatFresh(l,team,opponent))return 0;',r''' E619Mark(33,team);E619Mark(34,cod1Sentients[l->sentientIndex].enemy.epoch?1:0);
 E619Mark(35,cod1Sentients[l->sentientIndex].nativeEnemyDeadline38);
 if(!ActorThreatFresh(l,team,opponent))return 0;
 E619Mark(36,cod1Sentients[l->sentientIndex].enemy.epoch?2:1);''')
setfile(k,s,extern+t)
k='actor_map_sight_pose'
s=load(k)
t=watch(s,37)
t=sub(t,'   pose->leaf=(int)bank.count;',r'''   E619Mark(38,i);
   pose->leaf=(int)bank.count;''')
t=sub(t,' *bones=bank.bones;return 1;',r''' E619Mark(39,bank.count);E619Mark(40,count);
 *bones=bank.bones;return 1;''')
setfile(k,s,extern+t)
k='contact'
s=load(k)
head,tail=s.split('/* The unfiltered area')
head=sub(head,' m->live=0;',r''' m->live=0;
 G_Printf("[E0619 COVER] t=%d records=%u matched=%u sealed=%d pending=%d failed=%d record=%u\n",level.time,records,m->matched,m->sealed,m->pending,m->failed,m->records);''')
tail=watch(tail,10)
tail=sub(tail,'if(!touches)continue;','if(!touches)continue;E619Mark(11,i);')
tail=sub(tail,'status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);','status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);E619Mark(16,pass+1);E619Mark(17,n);')
setfile(k,s,extern+head+'/* The unfiltered area'+tail)
k='map_clock_driver'
s=load(k)
t=sub(s,'    gscMapClockCall=&call;','    memset(e619Hit,0,sizeof(e619Hit));gscMapClockCall=&call;')
t=sub(t,'    gscMapClockCall=NULL;',r'''    gscMapClockCall=NULL;
    if(ok!=1||!call.claimed||memcmp(&call.seal,q,sizeof(*q)))E619Failed("clock",q->slot);
    else if(q->stage==C1MC_PREPARE&&out->found&&(q->generation<=2||q->generation%100==0))
        G_Printf("[E0619 CLOCK] t=%d frame=%u slot=%u serial=%u\n",q->now,(unsigned)q->generation,out->prepared.lease.entity.slot,(unsigned)out->prepared.lease.serial);''')
t=sub(t,'    return ok==1&&awakened>=0',r'''    G_Printf("[E0619 EVENT] t=%d slot=%u payload=%s status=%d wakes=%d\n",q->now,q->slot,value.string,ok,awakened);
    return ok==1&&awakened>=0''')
t=sub(t,'work->count>COD1_ACTOR_CAPACITY)return 0;','work->count>COD1_ACTOR_CAPACITY){E619Failed("frame",q->slot);return 0;}')
setfile(k,s,'''/* Test-only observation storage. Never consulted by gameplay. */
static int e619Hit[41];
static unsigned e619Calls[MAX_GENTITIES];
void E619Mark(unsigned site,int line){
 if(site<41)e619Hit[site]=line;
}
int E619Gate(unsigned site,int part,int condition){
 if(condition&&site<41)e619Hit[site]=part;
 return condition;
}
static void E619Sight(unsigned slot){
 if(e619Hit[18]||e619Hit[33]||e619Hit[37])
  G_Printf("[E0619 VISION] t=%d slot=%u target=%d kind=%d index=%d team=%d required=%d enemy=%d favorite=%d goal=%d bones=%d parts=%d prev=%d old=%d stamp=%d last=%d visible=%d side=%d prior=%d deadline=%d result=%d failed=%d source=%d leaves=%d rows=%d\\n",
   level.time,slot,e619Hit[18]-1,e619Hit[19],e619Hit[20]-1,e619Hit[21],e619Hit[22]-1,e619Hit[23]-1,e619Hit[24]-1,e619Hit[25]-1,
   e619Hit[26],e619Hit[27],e619Hit[28],e619Hit[29],e619Hit[30],e619Hit[31],e619Hit[32],e619Hit[33],e619Hit[34],e619Hit[35],
   e619Hit[36]-1,e619Hit[37],e619Hit[38],e619Hit[39],e619Hit[40]);
}
static void E619Failed(const char*phase,unsigned slot){
 E619Sight(slot);
 G_Printf("[E0619 FAIL] t=%d phase=%s slot=%u scan=%d guard=%d clock=%d select=%d start=%d phase6=%d update=%d link=%d finish=%d clear=%d contacts=%d near=%d init=%d current=%d tail=%d a=%d b=%d c=%d\\n",
  level.time,phase,slot,e619Hit[0],e619Hit[1],e619Hit[2],e619Hit[3],e619Hit[4],e619Hit[5],e619Hit[6],e619Hit[7],
  e619Hit[8],e619Hit[9],e619Hit[10],e619Hit[11],e619Hit[12],e619Hit[13],e619Hit[14],e619Hit[15],e619Hit[16],e619Hit[17]);
}
'''+t)
k='map_controller_frame'
s=load(k)
t=sub(s,'  int ready=G_Cod1MapControllerReady','  memset(e619Hit,0,sizeof(e619Hit));int ready=G_Cod1MapControllerReady')
t=sub(t,'  if(ready<0)return 0;','  if(ready<0){E619Failed("ready",row.lease.entity.slot);return 0;}')
t=sub(t,'!run.main_status)return 0;',r'''!run.main_status){E619Failed("prefix",row.lease.entity.slot);return 0;}
   if(row.lease.entity.slot<MAX_GENTITIES){
     unsigned calls=++e619Calls[row.lease.entity.slot];
     if(calls==1||calls%20==0||run.source_changed||run.frontier!=3||e619Hit[36]==2)E619Sight(row.lease.entity.slot);
     if(calls==1||calls%20==0||run.source_changed||run.frontier!=3)
      G_Printf("[E0619 CONTROL] t=%d frame=%u slot=%u serial=%u call=%u change=%d selection=%u task=%u receipt=%u frontier=%d present=%d leaf=%d\n",
        now,(unsigned)c->q.generation,row.lease.entity.slot,(unsigned)row.lease.serial,calls,run.source_changed,(unsigned)run.selection_serial,
        (unsigned)run.task_serial,(unsigned)run.main_receipt,run.frontier,run.record_present,e619Hit[15]);
   }''')
setfile(k,s,t)
buf=(json.dumps({'new':[],'edits':changes},sort_keys=True,indent=1)+'\n').encode()
p=w/'edits.json'
if not p.exists() and __name__!='verify':p.write_bytes(buf)
assert p.read_bytes()==buf
print('observations',len(changes),pin(buf))
