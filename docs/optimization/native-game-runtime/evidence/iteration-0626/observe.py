from pathlib import Path
import json,re,hashlib,sys
w=Path('build/native-game-runtime/iteration-0626')
ev=Path('docs/optimization/native-game-runtime/evidence')
parent=w.parent/'iteration-0625'
root=parent/'candidate-src/src/game'
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def old(n,k):
    folder=ev/f'iteration-{n:04d}'
    b=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==read(folder/'MANIFEST.json')['files'][k]
    return json.loads(b)
proof=old(625,'BUILD_INPUTS.json')
assert proof==read(parent/'BUILD_INPUTS.json') and proof['experiment']=='E0627'
assert proof['source']['after']['sha256']=='124540113c21ae461d6e0d18bd5b714fbf158939142a54dbe79ee05d39d94636'
changes={}
def path(k):return ('gsc_host/g_cod1_'+k+'.inc' if k!='contact' else 'g_cod1_contact_world.inc')
def load(k):return (root/path(k)).read_text('utf-8-sig')
def setfile(k,before,after):
    assert before==load(k) and before!=after
    changes['src/game/'+path(k)]=[[before,after]]
def sub(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
extern='extern void E628Mark(unsigned,int);\nextern int E628Gate(unsigned,int,int);\n'

def watch(s,site):
    def marker(m):
        return '{E628Mark(%d,%d);%s}'%(site,1+s.count('\n',0,m.start()),m.group())
    return re.sub(r'return (?:-1|0);|goto (?:done|fail);',marker,s)
def gate(s,key,end,site):
    start=s.index(key)
    stop=s.index(end,start)
    parts=s[start:stop].split('||')
    assert all(x.count('(')==x.count(')')for x in parts),parts
    return s[:start]+'||'.join('E628Gate(%d,%d,!!(%s))'%(site,n,p)for n,p in enumerate(parts,1))+s[stop:]
for site,role in enumerate(('clock','select','record','step','update','record_link','finish','finish_commit'),2):
    k='actor_map_'+role
    original=load(k)
    coded=watch(original,site)
    if site==2:
        coded=sub(coded,'owner=cod1Actors[i].owner;','E628Mark(0,slot);owner=cod1Actors[i].owner;')
        coded=gate(coded,'i>=COD1_ACTOR_CAPACITY||!o->owner.identity','){E628Mark(2,50);',1)
        coded=gate(coded,'!m->initialized||!m->entered','){E628Mark(2,63);',13)
    if site==4:
        coded=sub(coded,'n=o->q.animation.ordinal;','n=o->q.animation.ordinal;E628Mark(15,n);')
    if site==5:
        coded=gate(coded,'!a->dobj.present||a->dobj.busy','){E628Mark(5,49);',41)
    if site==6:
        coded=gate(coded,'o->kind!=C1CTRL_UPDATE||o->inputBytes','){E628Mark(6,17);',42)
    setfile(k,original,extern+coded)
k='actor_scripted_controller'
s=load(k)
start=s.rindex('static int ActorControllerNormalUpdate(')
setfile(k,s,extern+s[:start]+watch(s[start:],14))
k='actor_spawn_sight'
s=load(k)
t=sub(s,' if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||',
''' if(update){E628Mark(18,t->entity.slot+1);E628Mark(19,t->kind);E628Mark(20,j+1);E628Mark(21,p->team);}
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||''')
t=sub(t,' if(required<0)goto done;',r''' if(update){
  E628Mark(22,required+1);E628Mark(23,enemy+1);E628Mark(24,favorite+1);E628Mark(25,goal+1);
  E628Mark(26,o->actor.dobj.summary.boneCount);E628Mark(27,o->actor.modelComposition.descriptorCount);
  E628Mark(28,o->actor.observations.row[j].word[2]);E628Mark(29,o->actor.observations.row[j].word[6]);
 }
 if(required<0)goto done;''')
t=sub(t,' if(update)ActorMapSightMirror(update,a,j,goal);',r''' if(update){
  ActorMapSightMirror(update,a,j,goal);
  E628Mark(30,a->observations.row[j].word[2]);E628Mark(31,a->observations.row[j].word[6]);
  E628Mark(32,a->observations.row[j].word[0]&255);E628Mark(137,a->observations.row[j].word[4]);
 }''')
setfile(k,s,extern+t)
k='actor_point_sight'
s=load(k)
t=sub(s,' status=trap_Cod1SpatialPointSight(&sent,previous,&result);',
''' E628Mark(120,1);E628Mark(121,previous);E628Mark(122,(int)a->nativeVisibilityQueriesF0);
 status=trap_Cod1SpatialPointSight(&sent,previous,&result);
 E628Mark(123,1);E628Mark(124,status);E628Mark(125,result);''')
t=sub(t,' memcpy(hit,&result,sizeof(*hit));',' E628Mark(126,1);memcpy(hit,&result,sizeof(*hit));')
setfile(k,s,extern+t)
k='actor_threat_update'
s=load(k)
t=watch(s,127)
t=sub(t,' if(!s->enemy.epoch)return ActorThreatFresh(l,team,opponent);',
''' E628Mark(128,s->enemy.epoch?s->enemy.slot+1:0);
 if(!s->enemy.epoch)return ActorThreatFresh(l,team,opponent);''')
t=sub(t,' if(notify&&!ActorThreatAudience(l,&prior,team,&relay))',
''' E628Mark(129,1);E628Mark(130,best.target.serial?best.target.entity.slot+1:0);
 E628Mark(131,change);E628Mark(132,notify);E628Mark(133,old->nativeAttackers3c);
 if(notify&&!ActorThreatAudience(l,&prior,team,&relay))''')
t=sub(t,' if(change)a->nativeThreatCount7c8=0;',
''' E628Mark(134,1);E628Mark(135,relay.count);
 if(change)a->nativeThreatCount7c8=0;''')
setfile(k,s,extern+t)
k='actor_observation'
s=load(k)
t=sub(s,'   if(displacement<4096.0)return 0;','   if(displacement<4096.0){E628Mark(136,1);return 0;}')
setfile(k,s,extern+t)
k='actor_map_perception'
s=load(k)
t=sub(s,' if(!ActorThreatUpdate(l,team,opponent))return 0;',r''' E628Mark(33,team);E628Mark(34,cod1Sentients[l->sentientIndex].enemy.epoch?1:0);
 E628Mark(35,cod1Sentients[l->sentientIndex].nativeEnemyDeadline38);
 if(!ActorThreatUpdate(l,team,opponent))return 0;
 E628Mark(138,cod1Sentients[l->sentientIndex].enemy.epoch?cod1Sentients[l->sentientIndex].enemy.slot+1:0);
 E628Mark(139,cod1Sentients[l->sentientIndex].nativeEnemyDeadline38);
 E628Mark(36,cod1Sentients[l->sentientIndex].enemy.epoch?2:1);''')
setfile(k,s,extern+t)
k='actor_map_sight_pose'
s=load(k)
t=watch(s,37)
t=sub(t,'   pose->leaf=(int)bank.count;',r'''   E628Mark(38,i);
   pose->leaf=(int)bank.count;''')
t=sub(t,' *bones=bank.bones;return 1;',r''' E628Mark(39,bank.count);E628Mark(40,count);
 *bones=bank.bones;return 1;''')
setfile(k,s,extern+t)
k='actor_controller_animation'
s=load(k)
t=sub(s,' ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);',
''' E628Mark(43,note->entity.slot+1);
 ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);
 E628Mark(44,ok);''')
t=sub(t,'   ran=ActorMapMethodRun(o);',
'''   {
    const unsigned i=o->lease.actorIndex;
    const cod1ActorRecord_t*a=cod1Actors+i;
    E628Mark(45,iterations);
    E628Mark(46,(int)o->dobj.summary.topologySerial);
    E628Mark(47,a->modelComposition.descriptorCount);
    E628Mark(48,a->registeredAttachments.count);
    E628Mark(49,a->dobj.summary.boneCount);
    E628Mark(50,a->assignedModel.registration.modelIndex);
    E628Mark(51,cod1FaceFrames[i].open);
    E628Mark(52,cod1FaceFrames[i].done);
    ran=ActorMapMethodRun(o);
    E628Mark(53,ran);
    if(ActorLeaseValid(&o->lease)){
    E628Mark(54,1);
    E628Mark(55,(int)a->dobj.summary.topologySerial);
    E628Mark(56,a->modelComposition.descriptorCount);
    E628Mark(57,a->registeredAttachments.count);
    E628Mark(58,a->dobj.summary.boneCount);
    E628Mark(59,a->assignedModel.registration.modelIndex);
    E628Mark(60,cod1FaceFrames[i].open);
    E628Mark(61,cod1FaceFrames[i].done);
    E628Mark(62,o->cancelled);
    E628Mark(63,!!memcmp(&o->dobj,&a->dobj,sizeof(a->dobj)));
    }
   }''')
t=sub(t,'done:memset(o,0,sizeof(*o));','done:E628Mark(64,ok+1);E628Mark(65,iterations);memset(o,0,sizeof(*o));')
setfile(k,s,extern+t)
k='actor_model_methods'
s=load(k)
t=sub(s,'    if(!ActorApplyModel(&base,&composition,&attachments,relink,&assigned,error,size,1))goto done;',
'''    E628Mark(66,lease.entity.slot+1);E628Mark(67,method);E628Mark(68,argc);E628Mark(69,relink);
    E628Mark(70,composition.descriptorCount);E628Mark(71,attachments.count);
    if(!ActorApplyModel(&base,&composition,&attachments,relink,&assigned,error,size,1))goto done;
    E628Mark(72,(int)assigned.topology.topologySerial);''')
t=sub(t,'            if(!ActorApplyModel(&base,&composition,&attachments,0,&assigned,error,size,1))goto done;',
'''            E628Mark(66,lease.entity.slot+1);E628Mark(67,method);E628Mark(68,argc);E628Mark(69,0);
            E628Mark(70,composition.descriptorCount);E628Mark(71,attachments.count);
            if(!ActorApplyModel(&base,&composition,&attachments,0,&assigned,error,size,1))goto done;
            E628Mark(72,(int)assigned.topology.topologySerial);''')
t=sub(t,'    if(completed){*out=result;return (int)result.disposition;}','    if(completed){E628Mark(73,result.mutation);*out=result;return (int)result.disposition;}')
setfile(k,s,extern+t)
k='actor_model_apply'
s=load(k)
t=sub(s,'        a->registeredAttachments=attachments;',
'''        a->registeredAttachments=attachments;
        E628Mark(74,lease.entity.slot+1);E628Mark(75,(int)previousSerial);E628Mark(76,(int)result.topology.topologySerial);
        E628Mark(77,methodOwned);E628Mark(78,composition.descriptorCount);E628Mark(79,attachments.count);''')
setfile(k,s,extern+t)
k='actor_map_attachment'
s=load(k)
t=sub(s,' if(!w||w->before||memcmp(l,&o->lease,sizeof(*l))||!ActorMapMethodFrame(o,w)||',
''' E628Command(0,ref->slot,method,argc,0,0,0,0,0);
 if(!w||w->before||memcmp(l,&o->lease,sizeof(*l))||!ActorMapMethodFrame(o,w)||''')
t=sub(t,' w->before=p;',' w->before=p;E628Mark(81,1);')
t=sub(t,' if(ok)ActorMapMethodCapture(w,a);',
''' E628Command(1,ref->slot,method,argc,disposition,ok,
   result->descriptorIndex,result->assigned.topology.topologySerial,
   argc>1?(!Q_stricmp(result->parameterText[1],"tag_weapon_right")?1:!Q_stricmp(result->parameterText[1],"tag_weapon_left")?2:3):0);
 if(ok)ActorMapMethodCapture(w,a);''')
t=sub(t,' if(ran!=1||w.before||!ActorMapMethodFrame(o,&w)||!ActorMapMethodSame(&w,cod1Actors+o->lease.actorIndex))ran=0;',
''' E628Mark(82,ran);
 if(ran!=1||w.before||!ActorMapMethodFrame(o,&w)||!ActorMapMethodSame(&w,cod1Actors+o->lease.actorIndex))ran=0;''')
t=watch(t,83)
setfile(k,s,extern+'extern void E628Command(int,unsigned,unsigned,int,int,int,unsigned,uint64_t,int);\n'+t)
k='contact'
s=load(k)
head,tail=s.split('/* The unfiltered area')
head=sub(head,' m->live=0;',r''' m->live=0;
 G_Printf("[E0628 COVER] t=%d records=%u matched=%u sealed=%d pending=%d failed=%d record=%u\n",level.time,records,m->matched,m->sealed,m->pending,m->failed,m->records);''')
tail=watch(tail,10)
tail=sub(tail,'if(!touches)continue;','if(!touches)continue;E628Mark(11,i);')
tail=sub(tail,'status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);','status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);E628Mark(16,pass+1);E628Mark(17,n);')
setfile(k,s,extern+head+'/* The unfiltered area'+tail)
k='map_clock_driver'
s=load(k)
t=sub(s,'    gscMapClockCall=&call;','    memset(e628Hit,0,sizeof(e628Hit));gscMapClockCall=&call;')
t=sub(t,'    gscMapClockCall=NULL;',r'''    gscMapClockCall=NULL;
    if(ok!=1||!call.claimed||memcmp(&call.seal,q,sizeof(*q)))E628Failed("clock",q->slot);
    else if(q->stage==C1MC_PREPARE&&out->found&&(q->generation<=2||q->generation%100==0))
        G_Printf("[E0628 CLOCK] t=%d frame=%u slot=%u serial=%u\n",q->now,(unsigned)q->generation,out->prepared.lease.entity.slot,(unsigned)out->prepared.lease.serial);''')
t=sub(t,'    return ok==1&&awakened>=0',r'''    G_Printf("[E0628 EVENT] t=%d slot=%u payload=%s status=%d wakes=%d\n",q->now,q->slot,value.string,ok,awakened);
    return ok==1&&awakened>=0''')
t=sub(t,'work->count>COD1_ACTOR_CAPACITY)return 0;','work->count>COD1_ACTOR_CAPACITY){E628Failed("frame",q->slot);return 0;}')
setfile(k,s,'''/* Test-only observation storage. Never consulted by gameplay. */
static int e628Hit[140];
static unsigned e628Calls[MAX_GENTITIES];
void E628Mark(unsigned site,int line){
 if(site<140)e628Hit[site]=line;
}
int E628Gate(unsigned site,int part,int condition){
 if(condition&&site<140)e628Hit[site]=part;
 return condition;
}
static void E628Sight(unsigned slot){
 if(e628Hit[120]||e628Hit[33])
  G_Printf("[E0628 TARGET] t=%d slot=%u query=%d cache=%d attempts=%u back=%d status=%d raw=%d accepted=%d stored=%d stage=%d previous=%d scored=%d next=%d change=%d event=%d attackers=%d commit=%d peers=%d graph=%d after=%d due=%d\\n",
   level.time,slot,e628Hit[120],e628Hit[121],(unsigned)e628Hit[122],e628Hit[123],e628Hit[124],e628Hit[125],e628Hit[126],e628Hit[137],
   e628Hit[127],e628Hit[128]-1,e628Hit[129],e628Hit[130]-1,e628Hit[131],e628Hit[132],e628Hit[133],e628Hit[134],e628Hit[135],
   e628Hit[136],e628Hit[138]-1,e628Hit[139]);
 if(e628Hit[18]||e628Hit[33]||e628Hit[37])
  G_Printf("[E0628 VISION] t=%d slot=%u target=%d kind=%d index=%d team=%d required=%d enemy=%d favorite=%d goal=%d bones=%d parts=%d prev=%d old=%d stamp=%d last=%d visible=%d side=%d prior=%d deadline=%d result=%d failed=%d source=%d leaves=%d rows=%d\\n",
   level.time,slot,e628Hit[18]-1,e628Hit[19],e628Hit[20]-1,e628Hit[21],e628Hit[22]-1,e628Hit[23]-1,e628Hit[24]-1,e628Hit[25]-1,
   e628Hit[26],e628Hit[27],e628Hit[28],e628Hit[29],e628Hit[30],e628Hit[31],e628Hit[32],e628Hit[33],e628Hit[34],e628Hit[35],
   e628Hit[36]-1,e628Hit[37],e628Hit[38],e628Hit[39],e628Hit[40]);
}
void E628Command(int reply,unsigned slot,unsigned method,int argc,int disposition,int valid,unsigned index,uint64_t serial,int tag){
 unsigned n=(unsigned)e628Hit[80];
 if(!reply){++n;e628Hit[80]=(int)n;}
 if(!n||n>4)return;
 int*p=e628Hit+84+(n-1)*9;
 p[0]=(int)slot;p[1]=(int)method;p[2]=argc;
 if(reply){p[3]=1;p[4]=disposition;p[5]=valid;p[6]=(int)index;p[7]=(int)serial;p[8]=tag;}
}
static void E628Commands(unsigned slot){
 for(int i=0;i<e628Hit[80]&&i<4;++i){
  const int*p=e628Hit+84+i*9;
  G_Printf("[E0628 METHOD] t=%d slot=%u i=%d count=%d target=%d command=%d argc=%d returned=%d disposition=%d valid=%d at=%d serial=%d tag=%d started=%d vm=%d fail=%d\\n",
    level.time,slot,i+1,e628Hit[80],p[0],p[1],p[2],p[3],p[4],p[5],p[6],p[7],p[8],e628Hit[81],e628Hit[82],e628Hit[83]);
 }
}
static void E628Wake(unsigned slot){
 E628Commands(slot);
 if(e628Hit[41]||e628Hit[42]||e628Hit[43]||e628Hit[45]||e628Hit[66]||e628Hit[74]||e628Hit[64]==1){
  G_Printf("[E0628 WAKE] t=%d slot=%u check=%d closed=%d note=%d accepted=%d round=%d from=%d,%d,%d,%d,%d,%d,%d ran=%d owner=%d to=%d,%d,%d,%d,%d,%d,%d cancelled=%d changed=%d result=%d steps=%d\\n",
    level.time,slot,e628Hit[41],e628Hit[42],e628Hit[43]-1,e628Hit[44],e628Hit[45],
    e628Hit[46],e628Hit[47],e628Hit[48],e628Hit[49],e628Hit[50],e628Hit[51],e628Hit[52],e628Hit[53],e628Hit[54],
    e628Hit[55],e628Hit[56],e628Hit[57],e628Hit[58],e628Hit[59],e628Hit[60],e628Hit[61],e628Hit[62],e628Hit[63],e628Hit[64]-1,e628Hit[65]);
  if(e628Hit[66]||e628Hit[74])G_Printf("[E0628 APPLY] t=%d slot=%u methodOwner=%d method=%d argc=%d relink=%d parts=%d extra=%d serial=%d change=%d applyOwner=%d old=%d new=%d owned=%d models=%d attachments=%d\\n",
    level.time,slot,e628Hit[66]-1,e628Hit[67],e628Hit[68],e628Hit[69],e628Hit[70],e628Hit[71],e628Hit[72],e628Hit[73],
    e628Hit[74]-1,e628Hit[75],e628Hit[76],e628Hit[77],e628Hit[78],e628Hit[79]);
 }
}
static void E628Failed(const char*phase,unsigned slot){
 E628Wake(slot);E628Sight(slot);
 G_Printf("[E0628 FAIL] t=%d phase=%s slot=%u scan=%d guard=%d clock=%d select=%d start=%d phase6=%d update=%d link=%d finish=%d clear=%d contacts=%d near=%d init=%d current=%d tail=%d a=%d b=%d c=%d\\n",
  level.time,phase,slot,e628Hit[0],e628Hit[1],e628Hit[2],e628Hit[3],e628Hit[4],e628Hit[5],e628Hit[6],e628Hit[7],
  e628Hit[8],e628Hit[9],e628Hit[10],e628Hit[11],e628Hit[12],e628Hit[13],e628Hit[14],e628Hit[15],e628Hit[16],e628Hit[17]);
}
'''+t)
k='map_controller_frame'
s=load(k)
t=sub(s,'  int ready=G_Cod1MapControllerReady','  memset(e628Hit,0,sizeof(e628Hit));int ready=G_Cod1MapControllerReady')
t=sub(t,'  if(ready<0)return 0;','  if(ready<0){E628Failed("ready",row.lease.entity.slot);return 0;}')
t=sub(t,'!run.main_status)return 0;',r'''!run.main_status){E628Failed("prefix",row.lease.entity.slot);return 0;}
   if(row.lease.entity.slot<MAX_GENTITIES){
     unsigned calls=++e628Calls[row.lease.entity.slot];
     E628Wake(row.lease.entity.slot);
     if(calls<=2||calls%20==0||run.source_changed||run.frontier!=3||e628Hit[131]||e628Hit[132]||e628Hit[35]!=e628Hit[139])E628Sight(row.lease.entity.slot);
     if(calls==1||calls%20==0||run.source_changed||run.frontier!=3)
      G_Printf("[E0628 CONTROL] t=%d frame=%u slot=%u serial=%u call=%u change=%d selection=%u task=%u receipt=%u frontier=%d present=%d leaf=%d\n",
        now,(unsigned)c->q.generation,row.lease.entity.slot,(unsigned)row.lease.serial,calls,run.source_changed,(unsigned)run.selection_serial,
        (unsigned)run.task_serial,(unsigned)run.main_receipt,run.frontier,run.record_present,e628Hit[15]);
   }''')
setfile(k,s,t)
buf=(json.dumps({'new':[],'edits':changes},sort_keys=True,indent=1)+'\n').encode()
p=w/'edits.json'
if not p.exists() and __name__!='verify':p.write_bytes(buf)
assert p.read_bytes()==buf
print('observations',len(changes),pin(buf))
