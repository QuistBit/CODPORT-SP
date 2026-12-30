from pathlib import Path
import json,re,hashlib,sys
w=Path('build/native-game-runtime/iteration-0621')
ev=Path('docs/optimization/native-game-runtime/evidence')
parent=w.parent/'iteration-0620'
root=parent/'candidate-src/src/game'
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def old(n,k):
    folder=ev/f'iteration-{n:04d}'
    b=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==read(folder/'MANIFEST.json')['files'][k]
    return json.loads(b)
proof=old(620,'BUILD_INPUTS.json')
assert proof==read(parent/'BUILD_INPUTS.json') and proof['experiment']=='E0622'
assert proof['source']['after']['sha256']=='1bbd7b29080910db7fdeacf7bff31d0ccbc2c881278ac72f6d0b86aac555a14f'
changes={}
def path(k):return ('gsc_host/g_cod1_'+k+'.inc' if k!='contact' else 'g_cod1_contact_world.inc')
def load(k):return (root/path(k)).read_text('utf-8-sig')
def setfile(k,before,after):
    assert before==load(k) and before!=after
    changes['src/game/'+path(k)]=[[before,after]]
def sub(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
extern='extern void E623Mark(unsigned,int);\nextern int E623Gate(unsigned,int,int);\n'

def watch(s,site):
    def marker(m):
        return '{E623Mark(%d,%d);%s}'%(site,1+s.count('\n',0,m.start()),m.group())
    return re.sub(r'return (?:-1|0);|goto (?:done|fail);',marker,s)
def gate(s,key,end,site):
    start=s.index(key)
    stop=s.index(end,start)
    parts=s[start:stop].split('||')
    assert all(x.count('(')==x.count(')')for x in parts),parts
    return s[:start]+'||'.join('E623Gate(%d,%d,!!(%s))'%(site,n,p)for n,p in enumerate(parts,1))+s[stop:]
for site,role in enumerate(('clock','select','record','step','update','record_link','finish','finish_commit'),2):
    k='actor_map_'+role
    original=load(k)
    coded=watch(original,site)
    if site==2:
        coded=sub(coded,'owner=cod1Actors[i].owner;','E623Mark(0,slot);owner=cod1Actors[i].owner;')
        coded=gate(coded,'i>=COD1_ACTOR_CAPACITY||!o->owner.identity','){E623Mark(2,50);',1)
        coded=gate(coded,'!m->initialized||!m->entered','){E623Mark(2,63);',13)
    if site==4:
        coded=sub(coded,'n=o->q.animation.ordinal;','n=o->q.animation.ordinal;E623Mark(15,n);')
    if site==5:
        coded=gate(coded,'!a->dobj.present||a->dobj.busy','){E623Mark(5,49);',41)
    if site==6:
        coded=gate(coded,'o->kind!=C1CTRL_UPDATE||o->inputBytes','){E623Mark(6,17);',42)
    setfile(k,original,extern+coded)
k='actor_scripted_controller'
s=load(k)
start=s.rindex('static int ActorControllerNormalUpdate(')
setfile(k,s,extern+s[:start]+watch(s[start:],14))
k='actor_spawn_sight'
s=load(k)
t=sub(s,' if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||',
''' if(update){E623Mark(18,t->entity.slot+1);E623Mark(19,t->kind);E623Mark(20,j+1);E623Mark(21,p->team);}
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||''')
t=sub(t,' if(required<0)goto done;',r''' if(update){
  E623Mark(22,required+1);E623Mark(23,enemy+1);E623Mark(24,favorite+1);E623Mark(25,goal+1);
  E623Mark(26,o->actor.dobj.summary.boneCount);E623Mark(27,o->actor.modelComposition.descriptorCount);
  E623Mark(28,o->actor.observations.row[j].word[2]);E623Mark(29,o->actor.observations.row[j].word[6]);
 }
 if(required<0)goto done;''')
t=sub(t,' if(update)ActorMapSightMirror(update,a,j,goal);',r''' if(update){
  ActorMapSightMirror(update,a,j,goal);
  E623Mark(30,a->observations.row[j].word[2]);E623Mark(31,a->observations.row[j].word[6]);
  E623Mark(32,a->observations.row[j].word[0]&255);
 }''')
setfile(k,s,extern+t)
k='actor_map_perception'
s=load(k)
t=sub(s,' if(!ActorThreatFresh(l,team,opponent))return 0;',r''' E623Mark(33,team);E623Mark(34,cod1Sentients[l->sentientIndex].enemy.epoch?1:0);
 E623Mark(35,cod1Sentients[l->sentientIndex].nativeEnemyDeadline38);
 if(!ActorThreatFresh(l,team,opponent))return 0;
 E623Mark(36,cod1Sentients[l->sentientIndex].enemy.epoch?2:1);''')
setfile(k,s,extern+t)
k='actor_map_sight_pose'
s=load(k)
t=watch(s,37)
t=sub(t,'   pose->leaf=(int)bank.count;',r'''   E623Mark(38,i);
   pose->leaf=(int)bank.count;''')
t=sub(t,' *bones=bank.bones;return 1;',r''' E623Mark(39,bank.count);E623Mark(40,count);
 *bones=bank.bones;return 1;''')
setfile(k,s,extern+t)
k='actor_controller_animation'
s=load(k)
t=sub(s,' ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);',
''' E623Mark(43,note->entity.slot+1);
 ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);
 E623Mark(44,ok);''')
t=sub(t,'   ran=ActorMapMethodRun(o);',
'''   {
    const unsigned i=o->lease.actorIndex;
    const cod1ActorRecord_t*a=cod1Actors+i;
    E623Mark(45,iterations);
    E623Mark(46,(int)o->dobj.summary.topologySerial);
    E623Mark(47,a->modelComposition.descriptorCount);
    E623Mark(48,a->registeredAttachments.count);
    E623Mark(49,a->dobj.summary.boneCount);
    E623Mark(50,a->assignedModel.registration.modelIndex);
    E623Mark(51,cod1FaceFrames[i].open);
    E623Mark(52,cod1FaceFrames[i].done);
    ran=ActorMapMethodRun(o);
    E623Mark(53,ran);
    if(ActorLeaseValid(&o->lease)){
    E623Mark(54,1);
    E623Mark(55,(int)a->dobj.summary.topologySerial);
    E623Mark(56,a->modelComposition.descriptorCount);
    E623Mark(57,a->registeredAttachments.count);
    E623Mark(58,a->dobj.summary.boneCount);
    E623Mark(59,a->assignedModel.registration.modelIndex);
    E623Mark(60,cod1FaceFrames[i].open);
    E623Mark(61,cod1FaceFrames[i].done);
    E623Mark(62,o->cancelled);
    E623Mark(63,!!memcmp(&o->dobj,&a->dobj,sizeof(a->dobj)));
    }
   }''')
t=sub(t,'done:memset(o,0,sizeof(*o));','done:E623Mark(64,ok+1);E623Mark(65,iterations);memset(o,0,sizeof(*o));')
setfile(k,s,extern+t)
k='actor_model_methods'
s=load(k)
t=sub(s,'    if(!ActorApplyModel(&base,&composition,&attachments,relink,&assigned,error,size,1))goto done;',
'''    E623Mark(66,lease.entity.slot+1);E623Mark(67,method);E623Mark(68,argc);E623Mark(69,relink);
    E623Mark(70,composition.descriptorCount);E623Mark(71,attachments.count);
    if(!ActorApplyModel(&base,&composition,&attachments,relink,&assigned,error,size,1))goto done;
    E623Mark(72,(int)assigned.topology.topologySerial);''')
t=sub(t,'            if(!ActorApplyModel(&base,&composition,&attachments,0,&assigned,error,size,1))goto done;',
'''            E623Mark(66,lease.entity.slot+1);E623Mark(67,method);E623Mark(68,argc);E623Mark(69,0);
            E623Mark(70,composition.descriptorCount);E623Mark(71,attachments.count);
            if(!ActorApplyModel(&base,&composition,&attachments,0,&assigned,error,size,1))goto done;
            E623Mark(72,(int)assigned.topology.topologySerial);''')
t=sub(t,'    if(completed){*out=result;return (int)result.disposition;}','    if(completed){E623Mark(73,result.mutation);*out=result;return (int)result.disposition;}')
setfile(k,s,extern+t)
k='actor_model_apply'
s=load(k)
t=sub(s,'        a->registeredAttachments=attachments;',
'''        a->registeredAttachments=attachments;
        E623Mark(74,lease.entity.slot+1);E623Mark(75,(int)previousSerial);E623Mark(76,(int)result.topology.topologySerial);
        E623Mark(77,methodOwned);E623Mark(78,composition.descriptorCount);E623Mark(79,attachments.count);''')
setfile(k,s,extern+t)
k='actor_map_attachment'
s=load(k)
t=sub(s,' if(!w||w->before||memcmp(l,&o->lease,sizeof(*l))||!ActorMapMethodFrame(o,w)||',
''' E623Command(0,ref->slot,method,argc,0,0,0,0,0);
 if(!w||w->before||memcmp(l,&o->lease,sizeof(*l))||!ActorMapMethodFrame(o,w)||''')
t=sub(t,' w->before=p;',' w->before=p;E623Mark(81,1);')
t=sub(t,' if(ok)ActorMapMethodCapture(w,a);',
''' E623Command(1,ref->slot,method,argc,disposition,ok,
   result->descriptorIndex,result->assigned.topology.topologySerial,
   argc>1?(!Q_stricmp(result->parameterText[1],"tag_weapon_right")?1:!Q_stricmp(result->parameterText[1],"tag_weapon_left")?2:3):0);
 if(ok)ActorMapMethodCapture(w,a);''')
t=sub(t,' if(ran!=1||w.before||!ActorMapMethodFrame(o,&w)||!ActorMapMethodSame(&w,cod1Actors+o->lease.actorIndex))ran=0;',
''' E623Mark(82,ran);
 if(ran!=1||w.before||!ActorMapMethodFrame(o,&w)||!ActorMapMethodSame(&w,cod1Actors+o->lease.actorIndex))ran=0;''')
t=watch(t,83)
setfile(k,s,extern+'extern void E623Command(int,unsigned,unsigned,int,int,int,unsigned,uint64_t,int);\n'+t)
k='contact'
s=load(k)
head,tail=s.split('/* The unfiltered area')
head=sub(head,' m->live=0;',r''' m->live=0;
 G_Printf("[E0623 COVER] t=%d records=%u matched=%u sealed=%d pending=%d failed=%d record=%u\n",level.time,records,m->matched,m->sealed,m->pending,m->failed,m->records);''')
tail=watch(tail,10)
tail=sub(tail,'if(!touches)continue;','if(!touches)continue;E623Mark(11,i);')
tail=sub(tail,'status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);','status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);E623Mark(16,pass+1);E623Mark(17,n);')
setfile(k,s,extern+head+'/* The unfiltered area'+tail)
k='map_clock_driver'
s=load(k)
t=sub(s,'    gscMapClockCall=&call;','    memset(e623Hit,0,sizeof(e623Hit));gscMapClockCall=&call;')
t=sub(t,'    gscMapClockCall=NULL;',r'''    gscMapClockCall=NULL;
    if(ok!=1||!call.claimed||memcmp(&call.seal,q,sizeof(*q)))E623Failed("clock",q->slot);
    else if(q->stage==C1MC_PREPARE&&out->found&&(q->generation<=2||q->generation%100==0))
        G_Printf("[E0623 CLOCK] t=%d frame=%u slot=%u serial=%u\n",q->now,(unsigned)q->generation,out->prepared.lease.entity.slot,(unsigned)out->prepared.lease.serial);''')
t=sub(t,'    return ok==1&&awakened>=0',r'''    G_Printf("[E0623 EVENT] t=%d slot=%u payload=%s status=%d wakes=%d\n",q->now,q->slot,value.string,ok,awakened);
    return ok==1&&awakened>=0''')
t=sub(t,'work->count>COD1_ACTOR_CAPACITY)return 0;','work->count>COD1_ACTOR_CAPACITY){E623Failed("frame",q->slot);return 0;}')
setfile(k,s,'''/* Test-only observation storage. Never consulted by gameplay. */
static int e623Hit[120];
static unsigned e623Calls[MAX_GENTITIES];
void E623Mark(unsigned site,int line){
 if(site<120)e623Hit[site]=line;
}
int E623Gate(unsigned site,int part,int condition){
 if(condition&&site<120)e623Hit[site]=part;
 return condition;
}
static void E623Sight(unsigned slot){
 if(e623Hit[18]||e623Hit[33]||e623Hit[37])
  G_Printf("[E0623 VISION] t=%d slot=%u target=%d kind=%d index=%d team=%d required=%d enemy=%d favorite=%d goal=%d bones=%d parts=%d prev=%d old=%d stamp=%d last=%d visible=%d side=%d prior=%d deadline=%d result=%d failed=%d source=%d leaves=%d rows=%d\\n",
   level.time,slot,e623Hit[18]-1,e623Hit[19],e623Hit[20]-1,e623Hit[21],e623Hit[22]-1,e623Hit[23]-1,e623Hit[24]-1,e623Hit[25]-1,
   e623Hit[26],e623Hit[27],e623Hit[28],e623Hit[29],e623Hit[30],e623Hit[31],e623Hit[32],e623Hit[33],e623Hit[34],e623Hit[35],
   e623Hit[36]-1,e623Hit[37],e623Hit[38],e623Hit[39],e623Hit[40]);
}
void E623Command(int reply,unsigned slot,unsigned method,int argc,int disposition,int valid,unsigned index,uint64_t serial,int tag){
 unsigned n=(unsigned)e623Hit[80];
 if(!reply){++n;e623Hit[80]=(int)n;}
 if(!n||n>4)return;
 int*p=e623Hit+84+(n-1)*9;
 p[0]=(int)slot;p[1]=(int)method;p[2]=argc;
 if(reply){p[3]=1;p[4]=disposition;p[5]=valid;p[6]=(int)index;p[7]=(int)serial;p[8]=tag;}
}
static void E623Commands(unsigned slot){
 for(int i=0;i<e623Hit[80]&&i<4;++i){
  const int*p=e623Hit+84+i*9;
  G_Printf("[E0623 METHOD] t=%d slot=%u i=%d count=%d target=%d command=%d argc=%d returned=%d disposition=%d valid=%d at=%d serial=%d tag=%d started=%d vm=%d fail=%d\\n",
    level.time,slot,i+1,e623Hit[80],p[0],p[1],p[2],p[3],p[4],p[5],p[6],p[7],p[8],e623Hit[81],e623Hit[82],e623Hit[83]);
 }
}
static void E623Wake(unsigned slot){
 E623Commands(slot);
 if(e623Hit[41]||e623Hit[42]||e623Hit[43]||e623Hit[45]||e623Hit[66]||e623Hit[74]||e623Hit[64]==1){
  G_Printf("[E0623 WAKE] t=%d slot=%u check=%d closed=%d note=%d accepted=%d round=%d from=%d,%d,%d,%d,%d,%d,%d ran=%d owner=%d to=%d,%d,%d,%d,%d,%d,%d cancelled=%d changed=%d result=%d steps=%d\\n",
    level.time,slot,e623Hit[41],e623Hit[42],e623Hit[43]-1,e623Hit[44],e623Hit[45],
    e623Hit[46],e623Hit[47],e623Hit[48],e623Hit[49],e623Hit[50],e623Hit[51],e623Hit[52],e623Hit[53],e623Hit[54],
    e623Hit[55],e623Hit[56],e623Hit[57],e623Hit[58],e623Hit[59],e623Hit[60],e623Hit[61],e623Hit[62],e623Hit[63],e623Hit[64]-1,e623Hit[65]);
  if(e623Hit[66]||e623Hit[74])G_Printf("[E0623 APPLY] t=%d slot=%u methodOwner=%d method=%d argc=%d relink=%d parts=%d extra=%d serial=%d change=%d applyOwner=%d old=%d new=%d owned=%d models=%d attachments=%d\\n",
    level.time,slot,e623Hit[66]-1,e623Hit[67],e623Hit[68],e623Hit[69],e623Hit[70],e623Hit[71],e623Hit[72],e623Hit[73],
    e623Hit[74]-1,e623Hit[75],e623Hit[76],e623Hit[77],e623Hit[78],e623Hit[79]);
 }
}
static void E623Failed(const char*phase,unsigned slot){
 E623Wake(slot);E623Sight(slot);
 G_Printf("[E0623 FAIL] t=%d phase=%s slot=%u scan=%d guard=%d clock=%d select=%d start=%d phase6=%d update=%d link=%d finish=%d clear=%d contacts=%d near=%d init=%d current=%d tail=%d a=%d b=%d c=%d\\n",
  level.time,phase,slot,e623Hit[0],e623Hit[1],e623Hit[2],e623Hit[3],e623Hit[4],e623Hit[5],e623Hit[6],e623Hit[7],
  e623Hit[8],e623Hit[9],e623Hit[10],e623Hit[11],e623Hit[12],e623Hit[13],e623Hit[14],e623Hit[15],e623Hit[16],e623Hit[17]);
}
'''+t)
k='map_controller_frame'
s=load(k)
t=sub(s,'  int ready=G_Cod1MapControllerReady','  memset(e623Hit,0,sizeof(e623Hit));int ready=G_Cod1MapControllerReady')
t=sub(t,'  if(ready<0)return 0;','  if(ready<0){E623Failed("ready",row.lease.entity.slot);return 0;}')
t=sub(t,'!run.main_status)return 0;',r'''!run.main_status){E623Failed("prefix",row.lease.entity.slot);return 0;}
   if(row.lease.entity.slot<MAX_GENTITIES){
     unsigned calls=++e623Calls[row.lease.entity.slot];
     E623Wake(row.lease.entity.slot);
     if(calls==1||calls%20==0||run.source_changed||run.frontier!=3||e623Hit[36]==2)E623Sight(row.lease.entity.slot);
     if(calls==1||calls%20==0||run.source_changed||run.frontier!=3)
      G_Printf("[E0623 CONTROL] t=%d frame=%u slot=%u serial=%u call=%u change=%d selection=%u task=%u receipt=%u frontier=%d present=%d leaf=%d\n",
        now,(unsigned)c->q.generation,row.lease.entity.slot,(unsigned)row.lease.serial,calls,run.source_changed,(unsigned)run.selection_serial,
        (unsigned)run.task_serial,(unsigned)run.main_receipt,run.frontier,run.record_present,e623Hit[15]);
   }''')
setfile(k,s,t)
buf=(json.dumps({'new':[],'edits':changes},sort_keys=True,indent=1)+'\n').encode()
p=w/'edits.json'
if not p.exists() and __name__!='verify':p.write_bytes(buf)
assert p.read_bytes()==buf
print('observations',len(changes),pin(buf))
