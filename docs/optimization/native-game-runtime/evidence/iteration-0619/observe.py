from pathlib import Path
import json,re,hashlib,sys
w=Path('build/native-game-runtime/iteration-0619')
ev=Path('docs/optimization/native-game-runtime/evidence')
parent=w.parent/'iteration-0618'
root=parent/'candidate-src/src/game'
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def old(n,k):
    folder=ev/f'iteration-{n:04d}'
    b=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==read(folder/'MANIFEST.json')['files'][k]
    return json.loads(b)
proof=old(618,'BUILD_INPUTS.json')
assert proof==read(parent/'BUILD_INPUTS.json') and proof['experiment']=='E0620'
assert proof['source']['after']['sha256']=='3bcb29b7cc02f524cb61474cb5ff9c73b9446622722e19be81779a8668e6eed3'
changes={}
def path(k):return ('gsc_host/g_cod1_'+k+'.inc' if k!='contact' else 'g_cod1_contact_world.inc')
def load(k):return (root/path(k)).read_text('utf-8-sig')
def setfile(k,before,after):
    assert before==load(k) and before!=after
    changes['src/game/'+path(k)]=[[before,after]]
def sub(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
extern='extern void E621Mark(unsigned,int);\nextern int E621Gate(unsigned,int,int);\n'

def watch(s,site):
    def marker(m):
        return '{E621Mark(%d,%d);%s}'%(site,1+s.count('\n',0,m.start()),m.group())
    return re.sub(r'return (?:-1|0);|goto (?:done|fail);',marker,s)
def gate(s,key,end,site):
    start=s.index(key)
    stop=s.index(end,start)
    parts=s[start:stop].split('||')
    assert all(x.count('(')==x.count(')')for x in parts),parts
    return s[:start]+'||'.join('E621Gate(%d,%d,!!(%s))'%(site,n,p)for n,p in enumerate(parts,1))+s[stop:]
for site,role in enumerate(('clock','select','record','step','update','record_link','finish','finish_commit'),2):
    k='actor_map_'+role
    original=load(k)
    coded=watch(original,site)
    if site==2:
        coded=sub(coded,'owner=cod1Actors[i].owner;','E621Mark(0,slot);owner=cod1Actors[i].owner;')
        coded=gate(coded,'i>=COD1_ACTOR_CAPACITY||!o->owner.identity','){E621Mark(2,50);',1)
        coded=gate(coded,'!m->initialized||!m->entered','){E621Mark(2,63);',13)
    if site==4:
        coded=sub(coded,'n=o->q.animation.ordinal;','n=o->q.animation.ordinal;E621Mark(15,n);')
    if site==5:
        coded=gate(coded,'!a->dobj.present||a->dobj.busy','){E621Mark(5,49);',41)
    if site==6:
        coded=gate(coded,'o->kind!=C1CTRL_UPDATE||o->inputBytes','){E621Mark(6,17);',42)
    setfile(k,original,extern+coded)
k='actor_scripted_controller'
s=load(k)
start=s.rindex('static int ActorControllerNormalUpdate(')
setfile(k,s,extern+s[:start]+watch(s[start:],14))
k='actor_spawn_sight'
s=load(k)
t=sub(s,' if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||',
''' if(update){E621Mark(18,t->entity.slot+1);E621Mark(19,t->kind);E621Mark(20,j+1);E621Mark(21,p->team);}
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||''')
t=sub(t,' if(required<0)goto done;',r''' if(update){
  E621Mark(22,required+1);E621Mark(23,enemy+1);E621Mark(24,favorite+1);E621Mark(25,goal+1);
  E621Mark(26,o->actor.dobj.summary.boneCount);E621Mark(27,o->actor.modelComposition.descriptorCount);
  E621Mark(28,o->actor.observations.row[j].word[2]);E621Mark(29,o->actor.observations.row[j].word[6]);
 }
 if(required<0)goto done;''')
t=sub(t,' if(update)ActorMapSightMirror(update,a,j,goal);',r''' if(update){
  ActorMapSightMirror(update,a,j,goal);
  E621Mark(30,a->observations.row[j].word[2]);E621Mark(31,a->observations.row[j].word[6]);
  E621Mark(32,a->observations.row[j].word[0]&255);
 }''')
setfile(k,s,extern+t)
k='actor_map_perception'
s=load(k)
t=sub(s,' if(!ActorThreatFresh(l,team,opponent))return 0;',r''' E621Mark(33,team);E621Mark(34,cod1Sentients[l->sentientIndex].enemy.epoch?1:0);
 E621Mark(35,cod1Sentients[l->sentientIndex].nativeEnemyDeadline38);
 if(!ActorThreatFresh(l,team,opponent))return 0;
 E621Mark(36,cod1Sentients[l->sentientIndex].enemy.epoch?2:1);''')
setfile(k,s,extern+t)
k='actor_map_sight_pose'
s=load(k)
t=watch(s,37)
t=sub(t,'   pose->leaf=(int)bank.count;',r'''   E621Mark(38,i);
   pose->leaf=(int)bank.count;''')
t=sub(t,' *bones=bank.bones;return 1;',r''' E621Mark(39,bank.count);E621Mark(40,count);
 *bones=bank.bones;return 1;''')
setfile(k,s,extern+t)
k='actor_controller_animation'
s=load(k)
t=sub(s,' ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);',
''' E621Mark(43,note->entity.slot+1);
 ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);
 E621Mark(44,ok);''')
t=sub(t,'   o->vm_running=1;ran=o->api.run_current(o->api.context);o->vm_running=0;',
'''   {
    const unsigned i=o->lease.actorIndex;
    const cod1ActorRecord_t*a=cod1Actors+i;
    E621Mark(45,iterations);
    E621Mark(46,(int)o->dobj.summary.topologySerial);
    E621Mark(47,a->modelComposition.descriptorCount);
    E621Mark(48,a->registeredAttachments.count);
    E621Mark(49,a->dobj.summary.boneCount);
    E621Mark(50,a->assignedModel.registration.modelIndex);
    E621Mark(51,cod1FaceFrames[i].open);
    E621Mark(52,cod1FaceFrames[i].done);
    o->vm_running=1;ran=o->api.run_current(o->api.context);o->vm_running=0;
    E621Mark(53,ran);
    if(ActorLeaseValid(&o->lease)){
    E621Mark(54,1);
    E621Mark(55,(int)a->dobj.summary.topologySerial);
    E621Mark(56,a->modelComposition.descriptorCount);
    E621Mark(57,a->registeredAttachments.count);
    E621Mark(58,a->dobj.summary.boneCount);
    E621Mark(59,a->assignedModel.registration.modelIndex);
    E621Mark(60,cod1FaceFrames[i].open);
    E621Mark(61,cod1FaceFrames[i].done);
    E621Mark(62,o->cancelled);
    E621Mark(63,!!memcmp(&o->dobj,&a->dobj,sizeof(a->dobj)));
    }
   }''')
t=sub(t,'done:memset(o,0,sizeof(*o));','done:E621Mark(64,ok+1);E621Mark(65,iterations);memset(o,0,sizeof(*o));')
setfile(k,s,extern+t)
k='actor_model_methods'
s=load(k)
t=sub(s,'    if(!ActorApplyModel(&base,&composition,&attachments,relink,&assigned,error,size,1))goto done;',
'''    E621Mark(66,lease.entity.slot+1);E621Mark(67,method);E621Mark(68,argc);E621Mark(69,relink);
    E621Mark(70,composition.descriptorCount);E621Mark(71,attachments.count);
    if(!ActorApplyModel(&base,&composition,&attachments,relink,&assigned,error,size,1))goto done;
    E621Mark(72,(int)assigned.topology.topologySerial);''')
t=sub(t,'    if(completed){*out=result;return (int)result.disposition;}','    if(completed){E621Mark(73,result.mutation);*out=result;return (int)result.disposition;}')
setfile(k,s,extern+t)
k='actor_model_apply'
s=load(k)
t=sub(s,'        a->registeredAttachments=attachments;',
'''        a->registeredAttachments=attachments;
        E621Mark(74,lease.entity.slot+1);E621Mark(75,(int)previousSerial);E621Mark(76,(int)result.topology.topologySerial);
        E621Mark(77,methodOwned);E621Mark(78,composition.descriptorCount);E621Mark(79,attachments.count);''')
setfile(k,s,extern+t)
k='contact'
s=load(k)
head,tail=s.split('/* The unfiltered area')
head=sub(head,' m->live=0;',r''' m->live=0;
 G_Printf("[E0621 COVER] t=%d records=%u matched=%u sealed=%d pending=%d failed=%d record=%u\n",level.time,records,m->matched,m->sealed,m->pending,m->failed,m->records);''')
tail=watch(tail,10)
tail=sub(tail,'if(!touches)continue;','if(!touches)continue;E621Mark(11,i);')
tail=sub(tail,'status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);','status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);E621Mark(16,pass+1);E621Mark(17,n);')
setfile(k,s,extern+head+'/* The unfiltered area'+tail)
k='map_clock_driver'
s=load(k)
t=sub(s,'    gscMapClockCall=&call;','    memset(e621Hit,0,sizeof(e621Hit));gscMapClockCall=&call;')
t=sub(t,'    gscMapClockCall=NULL;',r'''    gscMapClockCall=NULL;
    if(ok!=1||!call.claimed||memcmp(&call.seal,q,sizeof(*q)))E621Failed("clock",q->slot);
    else if(q->stage==C1MC_PREPARE&&out->found&&(q->generation<=2||q->generation%100==0))
        G_Printf("[E0621 CLOCK] t=%d frame=%u slot=%u serial=%u\n",q->now,(unsigned)q->generation,out->prepared.lease.entity.slot,(unsigned)out->prepared.lease.serial);''')
t=sub(t,'    return ok==1&&awakened>=0',r'''    G_Printf("[E0621 EVENT] t=%d slot=%u payload=%s status=%d wakes=%d\n",q->now,q->slot,value.string,ok,awakened);
    return ok==1&&awakened>=0''')
t=sub(t,'work->count>COD1_ACTOR_CAPACITY)return 0;','work->count>COD1_ACTOR_CAPACITY){E621Failed("frame",q->slot);return 0;}')
setfile(k,s,'''/* Test-only observation storage. Never consulted by gameplay. */
static int e621Hit[80];
static unsigned e621Calls[MAX_GENTITIES];
void E621Mark(unsigned site,int line){
 if(site<80)e621Hit[site]=line;
}
int E621Gate(unsigned site,int part,int condition){
 if(condition&&site<80)e621Hit[site]=part;
 return condition;
}
static void E621Sight(unsigned slot){
 if(e621Hit[18]||e621Hit[33]||e621Hit[37])
  G_Printf("[E0621 VISION] t=%d slot=%u target=%d kind=%d index=%d team=%d required=%d enemy=%d favorite=%d goal=%d bones=%d parts=%d prev=%d old=%d stamp=%d last=%d visible=%d side=%d prior=%d deadline=%d result=%d failed=%d source=%d leaves=%d rows=%d\\n",
   level.time,slot,e621Hit[18]-1,e621Hit[19],e621Hit[20]-1,e621Hit[21],e621Hit[22]-1,e621Hit[23]-1,e621Hit[24]-1,e621Hit[25]-1,
   e621Hit[26],e621Hit[27],e621Hit[28],e621Hit[29],e621Hit[30],e621Hit[31],e621Hit[32],e621Hit[33],e621Hit[34],e621Hit[35],
   e621Hit[36]-1,e621Hit[37],e621Hit[38],e621Hit[39],e621Hit[40]);
}
static void E621Wake(unsigned slot){
 if(e621Hit[41]||e621Hit[42]||e621Hit[43]||e621Hit[45]||e621Hit[66]||e621Hit[74]||e621Hit[64]==1){
  G_Printf("[E0621 WAKE] t=%d slot=%u check=%d closed=%d note=%d accepted=%d round=%d from=%d,%d,%d,%d,%d,%d,%d ran=%d owner=%d to=%d,%d,%d,%d,%d,%d,%d cancelled=%d changed=%d result=%d steps=%d\\n",
    level.time,slot,e621Hit[41],e621Hit[42],e621Hit[43]-1,e621Hit[44],e621Hit[45],
    e621Hit[46],e621Hit[47],e621Hit[48],e621Hit[49],e621Hit[50],e621Hit[51],e621Hit[52],e621Hit[53],e621Hit[54],
    e621Hit[55],e621Hit[56],e621Hit[57],e621Hit[58],e621Hit[59],e621Hit[60],e621Hit[61],e621Hit[62],e621Hit[63],e621Hit[64]-1,e621Hit[65]);
  if(e621Hit[66]||e621Hit[74])G_Printf("[E0621 APPLY] t=%d slot=%u methodOwner=%d method=%d argc=%d relink=%d parts=%d extra=%d serial=%d change=%d applyOwner=%d old=%d new=%d owned=%d models=%d attachments=%d\\n",
    level.time,slot,e621Hit[66]-1,e621Hit[67],e621Hit[68],e621Hit[69],e621Hit[70],e621Hit[71],e621Hit[72],e621Hit[73],
    e621Hit[74]-1,e621Hit[75],e621Hit[76],e621Hit[77],e621Hit[78],e621Hit[79]);
 }
}
static void E621Failed(const char*phase,unsigned slot){
 E621Wake(slot);E621Sight(slot);
 G_Printf("[E0621 FAIL] t=%d phase=%s slot=%u scan=%d guard=%d clock=%d select=%d start=%d phase6=%d update=%d link=%d finish=%d clear=%d contacts=%d near=%d init=%d current=%d tail=%d a=%d b=%d c=%d\\n",
  level.time,phase,slot,e621Hit[0],e621Hit[1],e621Hit[2],e621Hit[3],e621Hit[4],e621Hit[5],e621Hit[6],e621Hit[7],
  e621Hit[8],e621Hit[9],e621Hit[10],e621Hit[11],e621Hit[12],e621Hit[13],e621Hit[14],e621Hit[15],e621Hit[16],e621Hit[17]);
}
'''+t)
k='map_controller_frame'
s=load(k)
t=sub(s,'  int ready=G_Cod1MapControllerReady','  memset(e621Hit,0,sizeof(e621Hit));int ready=G_Cod1MapControllerReady')
t=sub(t,'  if(ready<0)return 0;','  if(ready<0){E621Failed("ready",row.lease.entity.slot);return 0;}')
t=sub(t,'!run.main_status)return 0;',r'''!run.main_status){E621Failed("prefix",row.lease.entity.slot);return 0;}
   if(row.lease.entity.slot<MAX_GENTITIES){
     unsigned calls=++e621Calls[row.lease.entity.slot];
     E621Wake(row.lease.entity.slot);
     if(calls==1||calls%20==0||run.source_changed||run.frontier!=3||e621Hit[36]==2)E621Sight(row.lease.entity.slot);
     if(calls==1||calls%20==0||run.source_changed||run.frontier!=3)
      G_Printf("[E0621 CONTROL] t=%d frame=%u slot=%u serial=%u call=%u change=%d selection=%u task=%u receipt=%u frontier=%d present=%d leaf=%d\n",
        now,(unsigned)c->q.generation,row.lease.entity.slot,(unsigned)row.lease.serial,calls,run.source_changed,(unsigned)run.selection_serial,
        (unsigned)run.task_serial,(unsigned)run.main_receipt,run.frontier,run.record_present,e621Hit[15]);
   }''')
setfile(k,s,t)
buf=(json.dumps({'new':[],'edits':changes},sort_keys=True,indent=1)+'\n').encode()
p=w/'edits.json'
if not p.exists() and __name__!='verify':p.write_bytes(buf)
assert p.read_bytes()==buf
print('observations',len(changes),pin(buf))
