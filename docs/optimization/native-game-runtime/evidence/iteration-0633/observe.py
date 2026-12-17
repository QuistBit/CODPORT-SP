from pathlib import Path
import json,re,hashlib,sys
w=Path('build/native-game-runtime/iteration-0633')
ev=Path('docs/optimization/native-game-runtime/evidence')
parent=w.parent/'iteration-0632'
root=parent/'candidate-src/src/game'
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def old(n,k):
    folder=ev/f'iteration-{n:04d}'
    b=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==read(folder/'MANIFEST.json')['files'][k]
    return json.loads(b)
proof=old(632,'BUILD_INPUTS.json')
assert proof==read(parent/'BUILD_INPUTS.json') and proof['experiment']=='E0634'
assert proof['source']['after']['sha256']=='b712ce0ae02070b34cb42e89056dc2b3f6e3444741b21369845d9116229c6f11'
changes={}
def path(k):
    if k=='touch':return 'cod1_gsc/gsc_vm_map_touch.inc'
    if k=='damage':return 'g_cod1_contact_damage.inc'
    return ('gsc_host/g_cod1_'+k+'.inc' if k!='contact' else 'g_cod1_contact_world.inc')
def load(k):return (root/path(k)).read_text('utf-8-sig')
def setfile(k,before,after):
    assert before==load(k) and before!=after
    changes['src/game/'+path(k)]=[[before,after]]
def sub(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
extern='extern void E635Mark(unsigned,int);\nextern int E635Gate(unsigned,int,int);\n'

def watch(s,site):
    def marker(m):
        return '{E635Mark(%d,%d);%s}'%(site,1+s.count('\n',0,m.start()),m.group())
    return re.sub(r'return (?:-1|0);|goto (?:done|fail);',marker,s)
def gate(s,key,end,site):
    start=s.index(key)
    stop=s.index(end,start)
    parts=s[start:stop].split('||')
    assert all(x.count('(')==x.count(')')for x in parts),parts
    return s[:start]+'||'.join('E635Gate(%d,%d,!!(%s))'%(site,n,p)for n,p in enumerate(parts,1))+s[stop:]
for site,role in enumerate(('clock','select','record','step','update','record_link','finish','finish_commit'),2):
    k='actor_map_'+role
    original=load(k)
    coded=watch(original,site)
    if site==2:
        coded=sub(coded,'owner=cod1Actors[i].owner;','E635Mark(0,slot);owner=cod1Actors[i].owner;')
        coded=gate(coded,'i>=COD1_ACTOR_CAPACITY||!o->owner.identity','){E635Mark(2,51);',1)
        coded=gate(coded,'!m->initialized||!m->entered','){E635Mark(2,64);',13)
    if site==4:
        coded=sub(coded,'n=o->q.animation.ordinal;','n=o->q.animation.ordinal;E635Mark(15,n);')
    if site==5:
        coded=gate(coded,'!a->dobj.present||a->dobj.busy','){E635Mark(5,49);',41)
    if site==6:
        coded=gate(coded,'o->kind!=C1CTRL_UPDATE||o->inputBytes','){E635Mark(6,17);',42)
    if site==4:
        coded=sub(coded,' memset(&cod1MapTrees.projection[i].queued,0,sizeof(C1MapQueued));',
''' if(s->queued.selection){
  E635Mark(167,(int)record->mapSelection);E635Mark(168,(int)record->mapRegistration);
  E635Mark(169,(int)record->mapSlot);
 }
 memset(&cod1MapTrees.projection[i].queued,0,sizeof(C1MapQueued));''')
    setfile(k,original,extern+coded)
extra='extern void E635Queue(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned,int,int,unsigned);\n'
k='actor_map_previous'
s=load(k)
t=sub(s,'  q->record=c->previousRevision;q->aux=a->scriptedAux.revision+1;q->ordinal=n;',
'''  q->record=c->previousRevision;q->aux=a->scriptedAux.revision+1;q->ordinal=n;
  E635Queue(c->lease.entity.slot,n,(unsigned)q->selection,(unsigned)q->registration,
            (unsigned)q->slot,(unsigned)q->record,old->frame.open,old->frame.done,(unsigned)q->frame);''')
setfile(k,s,extern+extra+watch(t,163))
k='actor_map_queued'
s=load(k)
t=watch(s,164)
setfile(k,s,extern+t)
k='actor_scripted_controller'
s=load(k)
start=s.rindex('static int ActorControllerNormalUpdate(')
t=sub(s,' if(o->map.bank.program&&o->replacing9)o->map.exited9=1;',
' if(o->map.bank.program&&o->replacing9){o->map.exited9=1;E635Mark(166,1);}')
t=sub(t,'  o->replacing9=1;cb.context=o;', '  E635Mark(165,(int)o->map.queued.ordinal);o->replacing9=1;cb.context=o;')
setfile(k,s,extern+t[:t.rindex('static int ActorControllerNormalUpdate(')]+watch(t[t.rindex('static int ActorControllerNormalUpdate('):],14))
k='actor_spawn_sight'
s=load(k)
t=sub(s,' if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||',
''' if(update){E635Mark(18,t->entity.slot+1);E635Mark(19,t->kind);E635Mark(20,j+1);E635Mark(21,p->team);}
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||''')
t=sub(t,' if(required<0)goto done;',r''' if(update){
  E635Mark(22,required+1);E635Mark(23,enemy+1);E635Mark(24,favorite+1);E635Mark(25,goal+1);
  E635Mark(26,o->actor.dobj.summary.boneCount);E635Mark(27,o->actor.modelComposition.descriptorCount);
  E635Mark(28,o->actor.observations.row[j].word[2]);E635Mark(29,o->actor.observations.row[j].word[6]);
 }
 if(required<0)goto done;''')
t=sub(t,' if(update)ActorMapSightMirror(update,a,j,goal);',r''' if(update){
  ActorMapSightMirror(update,a,j,goal);
  E635Mark(30,a->observations.row[j].word[2]);E635Mark(31,a->observations.row[j].word[6]);
  E635Mark(32,a->observations.row[j].word[0]&255);E635Mark(137,a->observations.row[j].word[4]);
 }''')
setfile(k,s,extern+t)
k='actor_point_sight'
s=load(k)
t=sub(s,' status=trap_Cod1SpatialPointSight(&sent,previous,&result);',
''' E635Mark(120,1);E635Mark(121,previous);E635Mark(122,(int)a->nativeVisibilityQueriesF0);
 status=trap_Cod1SpatialPointSight(&sent,previous,&result);
 E635Mark(123,1);E635Mark(124,status);E635Mark(125,result);''')
t=sub(t,' memcpy(hit,&result,sizeof(*hit));',' E635Mark(126,1);memcpy(hit,&result,sizeof(*hit));')
setfile(k,s,extern+t)
k='actor_threat_update'
s=load(k)
t=watch(s,127)
t=sub(t,' if(!s->enemy.epoch)return ActorThreatFresh(l,team,opponent);',
''' E635Mark(128,s->enemy.epoch?s->enemy.slot+1:0);
 if(!s->enemy.epoch)return ActorThreatFresh(l,team,opponent);''')
t=sub(t,' if(notify&&!ActorThreatAudience(l,&prior,team,&relay))',
''' E635Mark(129,1);E635Mark(130,best.target.serial?best.target.entity.slot+1:0);
 E635Mark(131,change);E635Mark(132,notify);E635Mark(133,old->nativeAttackers3c);
 if(notify&&!ActorThreatAudience(l,&prior,team,&relay))''')
t=sub(t,' if(change)a->nativeThreatCount7c8=0;',
''' E635Mark(134,1);E635Mark(135,relay.count);
 if(change)a->nativeThreatCount7c8=0;''')
setfile(k,s,extern+t)
k='actor_observation'
s=load(k)
t=sub(s,'   if(displacement<4096.0)return 0;','   if(displacement<4096.0){E635Mark(136,1);return 0;}')
setfile(k,s,extern+t)
k='actor_map_perception'
s=load(k)
t=sub(s,' if(!ActorThreatUpdate(l,team,opponent))return 0;',r''' E635Mark(33,team);E635Mark(34,cod1Sentients[l->sentientIndex].enemy.epoch?1:0);
 E635Mark(35,cod1Sentients[l->sentientIndex].nativeEnemyDeadline38);
 if(!ActorThreatUpdate(l,team,opponent))return 0;
 E635Mark(138,cod1Sentients[l->sentientIndex].enemy.epoch?cod1Sentients[l->sentientIndex].enemy.slot+1:0);
 E635Mark(139,cod1Sentients[l->sentientIndex].nativeEnemyDeadline38);
 E635Mark(36,cod1Sentients[l->sentientIndex].enemy.epoch?2:1);''')
setfile(k,s,extern+t)
k='actor_map_sight_pose'
s=load(k)
t=watch(s,37)
t=sub(t,'   pose->leaf=(int)bank.count;',r'''   E635Mark(38,i);
   pose->leaf=(int)bank.count;''')
t=sub(t,' *bones=bank.bones;return 1;',r''' E635Mark(39,bank.count);E635Mark(40,count);
 *bones=bank.bones;return 1;''')
setfile(k,s,extern+t)
k='actor_controller_animation'
s=load(k)
t=sub(s,' ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);',
''' E635Mark(43,note->entity.slot+1);
 ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);
 E635Mark(44,ok);''')
t=sub(t,'   ran=ActorMapMethodRun(o);',
'''   {
    const unsigned i=o->lease.actorIndex;
    const cod1ActorRecord_t*a=cod1Actors+i;
    E635Mark(45,iterations);
    E635Mark(46,(int)o->dobj.summary.topologySerial);
    E635Mark(47,a->modelComposition.descriptorCount);
    E635Mark(48,a->registeredAttachments.count);
    E635Mark(49,a->dobj.summary.boneCount);
    E635Mark(50,a->assignedModel.registration.modelIndex);
    E635Mark(51,cod1FaceFrames[i].open);
    E635Mark(52,cod1FaceFrames[i].done);
    ran=ActorMapMethodRun(o);
    E635Mark(53,ran);
    if(ActorLeaseValid(&o->lease)){
    E635Mark(54,1);
    E635Mark(55,(int)a->dobj.summary.topologySerial);
    E635Mark(56,a->modelComposition.descriptorCount);
    E635Mark(57,a->registeredAttachments.count);
    E635Mark(58,a->dobj.summary.boneCount);
    E635Mark(59,a->assignedModel.registration.modelIndex);
    E635Mark(60,cod1FaceFrames[i].open);
    E635Mark(61,cod1FaceFrames[i].done);
    E635Mark(62,o->cancelled);
    E635Mark(63,!!memcmp(&o->dobj,&a->dobj,sizeof(a->dobj)));
    }
   }''')
t=sub(t,'done:memset(o,0,sizeof(*o));','done:E635Mark(64,ok+1);E635Mark(65,iterations);memset(o,0,sizeof(*o));')
setfile(k,s,extern+t)
k='actor_model_methods'
s=load(k)
t=sub(s,'    if(!ActorApplyModel(&base,&composition,&attachments,relink,&assigned,error,size,1))goto done;',
'''    E635Mark(66,lease.entity.slot+1);E635Mark(67,method);E635Mark(68,argc);E635Mark(69,relink);
    E635Mark(70,composition.descriptorCount);E635Mark(71,attachments.count);
    if(!ActorApplyModel(&base,&composition,&attachments,relink,&assigned,error,size,1))goto done;
    E635Mark(72,(int)assigned.topology.topologySerial);''')
t=sub(t,'            if(!ActorApplyModel(&base,&composition,&attachments,0,&assigned,error,size,1))goto done;',
'''            E635Mark(66,lease.entity.slot+1);E635Mark(67,method);E635Mark(68,argc);E635Mark(69,0);
            E635Mark(70,composition.descriptorCount);E635Mark(71,attachments.count);
            if(!ActorApplyModel(&base,&composition,&attachments,0,&assigned,error,size,1))goto done;
            E635Mark(72,(int)assigned.topology.topologySerial);''')
t=sub(t,'    if(completed){*out=result;return (int)result.disposition;}','    if(completed){E635Mark(73,result.mutation);*out=result;return (int)result.disposition;}')
setfile(k,s,extern+t)
k='actor_model_apply'
s=load(k)
t=sub(s,'        a->registeredAttachments=attachments;',
'''        a->registeredAttachments=attachments;
        E635Mark(74,lease.entity.slot+1);E635Mark(75,(int)previousSerial);E635Mark(76,(int)result.topology.topologySerial);
        E635Mark(77,methodOwned);E635Mark(78,composition.descriptorCount);E635Mark(79,attachments.count);''')
setfile(k,s,extern+t)
k='actor_map_attachment'
s=load(k)
t=sub(s,' if(!w||w->before||memcmp(l,&o->lease,sizeof(*l))||!ActorMapMethodFrame(o,w)||',
''' E635Command(0,ref->slot,method,argc,0,0,0,0,0);
 if(!w||w->before||memcmp(l,&o->lease,sizeof(*l))||!ActorMapMethodFrame(o,w)||''')
t=sub(t,' w->before=p;',' w->before=p;E635Mark(81,1);')
t=sub(t,' if(ok)ActorMapMethodCapture(w,a);',
''' E635Command(1,ref->slot,method,argc,disposition,ok,
   result->descriptorIndex,result->assigned.topology.topologySerial,
   argc>1?(!Q_stricmp(result->parameterText[1],"tag_weapon_right")?1:!Q_stricmp(result->parameterText[1],"tag_weapon_left")?2:3):0);
 if(ok)ActorMapMethodCapture(w,a);''')
t=sub(t,' if(ran!=1||w.before||!ActorMapMethodFrame(o,&w)||!ActorMapMethodSame(&w,cod1Actors+o->lease.actorIndex))ran=0;',
''' E635Mark(82,ran);
 if(ran!=1||w.before||!ActorMapMethodFrame(o,&w)||!ActorMapMethodSame(&w,cod1Actors+o->lease.actorIndex))ran=0;''')
t=watch(t,83)
setfile(k,s,extern+'extern void E635Command(int,unsigned,unsigned,int,int,int,unsigned,uint64_t,int);\n'+t)
k='contact'
s=load(k)
head,tail=s.split('/* The unfiltered area')
head=sub(head,' m->live=0;',r''' m->live=0;
 G_Printf("[E0635 COVER] t=%d records=%u matched=%u sealed=%d pending=%d failed=%d record=%u\n",level.time,records,m->matched,m->sealed,m->pending,m->failed,m->records);''')
tail=watch(tail,10)
tail=sub(tail,'if(!touches)continue;','if(!touches)continue;E635Mark(11,i);')
tail=sub(tail,'status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);','status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);E635Mark(16,pass+1);E635Mark(17,n);')
tail=sub(tail,'    if(!notify||damage||v->kind!=25){E635Mark(',
         '    E635Mark(140,v->ref.slot+1);E635Mark(141,v->state.modelindex);E635Mark(142,(int)v->ref.generation);\n'
         '    E635Mark(143,v->kind);E635Mark(144,w->teamMask);E635Mark(145,!!damage);\n'
         '    if(!notify||damage||v->kind!=25){E635Mark(')
tail=sub(tail,' ok=narrow;', ' E635Mark(146,narrow);ok=narrow;')
setfile(k,s,extern+head+'/* The unfiltered area'+tail)
k='damage'
s=load(k)
t=watch(s,147)
t=sub(t,' w->pending=&c;', ' E635Mark(148,1);w->pending=&c;')
t=sub(t,' solid=trap_EntityContactCapsule(lo,hi,g_entities+v->ref.slot);',
         ' solid=trap_EntityContactCapsule(lo,hi,g_entities+v->ref.slot);E635Mark(149,solid+1);')
t=sub(t,'  c.delivering=1;', '  E635Mark(150,1);c.delivering=1;')
t=sub(t,'  c.delivering=0;', '  E635Mark(151,ok+1);c.delivering=0;')
setfile(k,s,extern+t)
k='actor_map_touch'
s=load(k)
t=watch(s,152)
t=sub(t,' return MapSessionControllerTouch(', ' E635Mark(153,1);return MapSessionControllerTouch(')
setfile(k,s,extern+t)
k='touch'
s=load(k)
t=watch(s,154)
t=sub(t,' p.actor=q->entity;', ' E635Mark(155,1);p.actor=q->entity;')
t=sub(t,'  matched=payload_deliver_guarded(', '  E635Mark(156+side,owner->slot+1);E635Mark(158+side,value.entity.slot+1);\n  matched=payload_deliver_guarded(')
t=sub(t,'  if(matched<0||r->error[0])','  E635Mark(160+side,matched+2);\n  if(matched<0||r->error[0])')
t=sub(t,' c->contact=2;', ' E635Mark(162,1);c->contact=2;')
setfile(k,s,extern+t)
k='map_clock_driver'
s=load(k)
t=sub(s,'    gscMapClockCall=&call;','    memset(e635Hit,0,sizeof(e635Hit));gscMapClockCall=&call;')
t=sub(t,'    gscMapClockCall=NULL;',r'''    gscMapClockCall=NULL;
    if(ok!=1||!call.claimed||memcmp(&call.seal,q,sizeof(*q)))E635Failed("clock",q->slot);
    else if(q->stage==C1MC_PREPARE&&out->found&&(q->generation<=2||q->generation%100==0))
        G_Printf("[E0635 CLOCK] t=%d frame=%u slot=%u serial=%u\n",q->now,(unsigned)q->generation,out->prepared.lease.entity.slot,(unsigned)out->prepared.lease.serial);''')
t=sub(t,'    return ok==1&&awakened>=0',r'''    G_Printf("[E0635 EVENT] t=%d slot=%u payload=%s status=%d wakes=%d\n",q->now,q->slot,value.string,ok,awakened);
    return ok==1&&awakened>=0''')
t=sub(t,'work->count>COD1_ACTOR_CAPACITY)return GscMapClockRefuse(q,"admission",error,cap);',
        'work->count>COD1_ACTOR_CAPACITY){E635Failed("frame",q->slot);return GscMapClockRefuse(q,"admission",error,cap);}')
t=sub(t,'            if(error&&cap&&error[0])return 0;',
r'''            E635Queues(q->slot);
            G_Printf("[E0635 CURRENT] t=%d cursor=%d previous=%d\n",q->now,q->slot,e635Hit[163]);
            if(error&&cap&&error[0])return 0;''')
t=sub(t,'        if(!GscVehicleSessionCurrent(c)){','        E635Queues(q->slot);\n        if(!GscVehicleSessionCurrent(c)){')
setfile(k,s,'''/* Test-only observation storage. Never consulted by gameplay. */
static int e635Hit[170];
static unsigned e635Calls[MAX_GENTITIES];
void E635Mark(unsigned site,int line){
 if(site<170)e635Hit[site]=line;
}
int E635Gate(unsigned site,int part,int condition){
 if(condition&&site<170)e635Hit[site]=part;
 return condition;
}
static unsigned e635Repeat[MAX_GENTITIES];
static unsigned e635QueueCount;
static struct {unsigned slot,old,prior,serial,generation,revision;int open,done;unsigned frame;} e635Queue[COD1_ACTOR_CAPACITY];
void E635Queue(unsigned slot,unsigned old,unsigned prior,unsigned serial,unsigned generation,unsigned revision,int open,int done,unsigned frame){
 unsigned i=e635QueueCount;
 if(i>=COD1_ACTOR_CAPACITY)return;
 e635Queue[i].slot=slot;e635Queue[i].old=old;e635Queue[i].prior=prior;e635Queue[i].serial=serial;
 e635Queue[i].generation=generation;e635Queue[i].revision=revision;
 e635Queue[i].open=open;e635Queue[i].done=done;e635Queue[i].frame=frame;
 ++e635QueueCount;
}
static void E635Queues(unsigned cursor){
 for(unsigned i=0;i<e635QueueCount;i++){
   G_Printf("[E0635 QUEUE] t=%d frame=%u cursor=%u slot=%u old=%u selection=%u serial=%u generation=%u revision=%u open=%d done=%d\\n",
    level.time,e635Queue[i].frame,cursor,e635Queue[i].slot,e635Queue[i].old,e635Queue[i].prior,
    e635Queue[i].serial,e635Queue[i].generation,e635Queue[i].revision,e635Queue[i].open,e635Queue[i].done);
 }
 e635QueueCount=0;
}
static void E635Replace(unsigned slot){
 if(e635Hit[164]||e635Hit[165]||e635Hit[166]||e635Hit[167]||e635Hit[168]||e635Hit[169])
   G_Printf("[E0635 REPLACE] t=%d slot=%u old=%d exit=%d selected=%d registration=%d generation=%d clip=%d refusal=%d\\n",
    level.time,slot,e635Hit[165],e635Hit[166],e635Hit[167],e635Hit[168],e635Hit[169],e635Hit[15],e635Hit[164]);
}
static void E635Touch(unsigned slot){
 if(e635Hit[16]||e635Hit[140]||e635Hit[147]||e635Hit[154])
  G_Printf("[E0635 TOUCH] t=%d slot=%u brush=%d model=%d generation=%d kind=%d mask=%x extra=%d capsule=%d solid=%d sending=%d actor=%d vm=%d target1=%d arg1=%d matched1=%d target2=%d arg2=%d matched2=%d done=%d returned=%d areas=%d count=%d narrow=%d fail=%d,%d,%d,%d\\n",
    level.time,slot,e635Hit[140]-1,e635Hit[141],e635Hit[142],e635Hit[143],(unsigned)e635Hit[144],
    e635Hit[145],e635Hit[148],e635Hit[149]-1,e635Hit[150],e635Hit[153],e635Hit[155],e635Hit[156]-1,
    e635Hit[158]-1,e635Hit[160]-2,e635Hit[157]-1,e635Hit[159]-1,e635Hit[161]-2,e635Hit[162],
    e635Hit[151]-1,e635Hit[16],e635Hit[17],e635Hit[146],e635Hit[10],e635Hit[147],e635Hit[152],e635Hit[154]);
}
static void E635Sight(unsigned slot){
 if(e635Hit[120]||e635Hit[33])
  G_Printf("[E0635 TARGET] t=%d slot=%u query=%d cache=%d attempts=%u back=%d status=%d raw=%d accepted=%d stored=%d stage=%d previous=%d scored=%d next=%d change=%d event=%d attackers=%d commit=%d peers=%d graph=%d after=%d due=%d\\n",
   level.time,slot,e635Hit[120],e635Hit[121],(unsigned)e635Hit[122],e635Hit[123],e635Hit[124],e635Hit[125],e635Hit[126],e635Hit[137],
   e635Hit[127],e635Hit[128]-1,e635Hit[129],e635Hit[130]-1,e635Hit[131],e635Hit[132],e635Hit[133],e635Hit[134],e635Hit[135],
   e635Hit[136],e635Hit[138]-1,e635Hit[139]);
 if(e635Hit[18]||e635Hit[33]||e635Hit[37])
  G_Printf("[E0635 VISION] t=%d slot=%u target=%d kind=%d index=%d team=%d required=%d enemy=%d favorite=%d goal=%d bones=%d parts=%d prev=%d old=%d stamp=%d last=%d visible=%d side=%d prior=%d deadline=%d result=%d failed=%d source=%d leaves=%d rows=%d\\n",
   level.time,slot,e635Hit[18]-1,e635Hit[19],e635Hit[20]-1,e635Hit[21],e635Hit[22]-1,e635Hit[23]-1,e635Hit[24]-1,e635Hit[25]-1,
   e635Hit[26],e635Hit[27],e635Hit[28],e635Hit[29],e635Hit[30],e635Hit[31],e635Hit[32],e635Hit[33],e635Hit[34],e635Hit[35],
   e635Hit[36]-1,e635Hit[37],e635Hit[38],e635Hit[39],e635Hit[40]);
}
void E635Command(int reply,unsigned slot,unsigned method,int argc,int disposition,int valid,unsigned index,uint64_t serial,int tag){
 unsigned n=(unsigned)e635Hit[80];
 if(!reply){++n;e635Hit[80]=(int)n;}
 if(!n||n>4)return;
 int*p=e635Hit+84+(n-1)*9;
 p[0]=(int)slot;p[1]=(int)method;p[2]=argc;
 if(reply){p[3]=1;p[4]=disposition;p[5]=valid;p[6]=(int)index;p[7]=(int)serial;p[8]=tag;}
}
static void E635Commands(unsigned slot){
 for(int i=0;i<e635Hit[80]&&i<4;++i){
  const int*p=e635Hit+84+i*9;
  G_Printf("[E0635 METHOD] t=%d slot=%u i=%d count=%d target=%d command=%d argc=%d returned=%d disposition=%d valid=%d at=%d serial=%d tag=%d started=%d vm=%d fail=%d\\n",
    level.time,slot,i+1,e635Hit[80],p[0],p[1],p[2],p[3],p[4],p[5],p[6],p[7],p[8],e635Hit[81],e635Hit[82],e635Hit[83]);
 }
}
static void E635Wake(unsigned slot){
 E635Commands(slot);
 if(e635Hit[41]||e635Hit[42]||e635Hit[43]||e635Hit[45]||e635Hit[66]||e635Hit[74]||e635Hit[64]==1){
  G_Printf("[E0635 WAKE] t=%d slot=%u check=%d closed=%d note=%d accepted=%d round=%d from=%d,%d,%d,%d,%d,%d,%d ran=%d owner=%d to=%d,%d,%d,%d,%d,%d,%d cancelled=%d changed=%d result=%d steps=%d\\n",
    level.time,slot,e635Hit[41],e635Hit[42],e635Hit[43]-1,e635Hit[44],e635Hit[45],
    e635Hit[46],e635Hit[47],e635Hit[48],e635Hit[49],e635Hit[50],e635Hit[51],e635Hit[52],e635Hit[53],e635Hit[54],
    e635Hit[55],e635Hit[56],e635Hit[57],e635Hit[58],e635Hit[59],e635Hit[60],e635Hit[61],e635Hit[62],e635Hit[63],e635Hit[64]-1,e635Hit[65]);
  if(e635Hit[66]||e635Hit[74])G_Printf("[E0635 APPLY] t=%d slot=%u methodOwner=%d method=%d argc=%d relink=%d parts=%d extra=%d serial=%d change=%d applyOwner=%d old=%d new=%d owned=%d models=%d attachments=%d\\n",
    level.time,slot,e635Hit[66]-1,e635Hit[67],e635Hit[68],e635Hit[69],e635Hit[70],e635Hit[71],e635Hit[72],e635Hit[73],
    e635Hit[74]-1,e635Hit[75],e635Hit[76],e635Hit[77],e635Hit[78],e635Hit[79]);
 }
}
static void E635Failed(const char*phase,unsigned slot){
 E635Wake(slot);E635Sight(slot);E635Touch(slot);E635Replace(slot);
 G_Printf("[E0635 FAIL] t=%d phase=%s slot=%u scan=%d guard=%d clock=%d select=%d start=%d phase6=%d update=%d link=%d finish=%d clear=%d contacts=%d near=%d init=%d current=%d tail=%d a=%d b=%d c=%d\\n",
  level.time,phase,slot,e635Hit[0],e635Hit[1],e635Hit[2],e635Hit[3],e635Hit[4],e635Hit[5],e635Hit[6],e635Hit[7],
  e635Hit[8],e635Hit[9],e635Hit[10],e635Hit[11],e635Hit[12],e635Hit[13],e635Hit[14],e635Hit[15],e635Hit[16],e635Hit[17]);
}
'''+t)
k='map_controller_frame'
s=load(k)
t=sub(s,'  int ready=G_Cod1MapControllerReady','  memset(e635Hit,0,sizeof(e635Hit));int ready=G_Cod1MapControllerReady')
t=sub(t,'  if(ready<0)return 0;','  if(ready<0){E635Failed("ready",row.lease.entity.slot);return 0;}')
t=sub(t,'!run.main_status)return 0;',r'''!run.main_status){E635Failed("prefix",row.lease.entity.slot);return 0;}
   if(row.lease.entity.slot<MAX_GENTITIES){
     unsigned calls=++e635Calls[row.lease.entity.slot];
     E635Wake(row.lease.entity.slot);E635Replace(row.lease.entity.slot);
     if(run.source_changed)e635Repeat[row.lease.entity.slot]=calls+1;
     if(calls<=2||calls%20==0||run.source_changed||e635Hit[160]>2||e635Hit[161]>2)E635Touch(row.lease.entity.slot);
     if(calls<=2||calls%20==0||run.source_changed||(run.frontier!=3&&run.frontier!=5)||e635Hit[131]||e635Hit[132]||e635Hit[35]!=e635Hit[139])E635Sight(row.lease.entity.slot);
     if(calls==1||calls==e635Repeat[row.lease.entity.slot]||calls%20==0||run.source_changed||(run.frontier!=3&&run.frontier!=5))
      G_Printf("[E0635 CONTROL] t=%d frame=%u slot=%u serial=%u call=%u change=%d selection=%u task=%u receipt=%u frontier=%d present=%d leaf=%d\n",
        now,(unsigned)c->q.generation,row.lease.entity.slot,(unsigned)row.lease.serial,calls,run.source_changed,(unsigned)run.selection_serial,
        (unsigned)run.task_serial,(unsigned)run.main_receipt,run.frontier,run.record_present,e635Hit[15]);
   }''')
setfile(k,s,t)
buf=(json.dumps({'new':[],'edits':changes},sort_keys=True,indent=1)+'\n').encode()
p=w/'edits.json'
if not p.exists() and __name__!='verify':p.write_bytes(buf)
assert p.read_bytes()==buf
print('observations',len(changes),pin(buf))
