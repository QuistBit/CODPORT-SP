from pathlib import Path
import json,re,hashlib,sys
w=Path('build/native-game-runtime/iteration-0635')
ev=Path('docs/optimization/native-game-runtime/evidence')
parent=w.parent/'iteration-0634'
root=parent/'candidate-src/src/game'
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def old(n,k):
    folder=ev/f'iteration-{n:04d}'
    b=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==read(folder/'MANIFEST.json')['files'][k]
    return json.loads(b)
proof=old(634,'BUILD_INPUTS.json')
assert proof==read(parent/'BUILD_INPUTS.json') and proof['experiment']=='E0636'
assert proof['source']['after']['sha256']=='47c20b2dc989fe9aca1aaae7852c033e54a03ce54c4bd1b9c82ce450d3340b39'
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
extern='extern void E637Mark(unsigned,int);\nextern int E637Gate(unsigned,int,int);\n'

def watch(s,site):
    def marker(m):
        return '{E637Mark(%d,%d);%s}'%(site,1+s.count('\n',0,m.start()),m.group())
    return re.sub(r'return (?:-1|0);|goto (?:done|fail);',marker,s)
def gate(s,key,end,site):
    start=s.index(key)
    stop=s.index(end,start)
    parts=s[start:stop].split('||')
    assert all(x.count('(')==x.count(')')for x in parts),parts
    return s[:start]+'||'.join('E637Gate(%d,%d,!!(%s))'%(site,n,p)for n,p in enumerate(parts,1))+s[stop:]
for site,role in enumerate(('clock','select','record','step','update','record_link','finish','finish_commit'),2):
    k='actor_map_'+role
    original=load(k)
    coded=watch(original,site)
    if site==2:
        coded=sub(coded,'owner=cod1Actors[i].owner;','E637Mark(0,slot);owner=cod1Actors[i].owner;')
        coded=gate(coded,'i>=COD1_ACTOR_CAPACITY||!o->owner.identity','){E637Mark(2,51);',1)
        coded=gate(coded,'!m->initialized||!m->entered','){E637Mark(2,64);',13)
    if site==4:
        coded=sub(coded,'n=o->q.animation.ordinal;','n=o->q.animation.ordinal;E637Mark(15,n);')
    if site==5:
        coded=gate(coded,'!a->dobj.present||a->dobj.busy','){E637Mark(5,49);',41)
    if site==6:
        coded=gate(coded,'o->kind!=C1CTRL_UPDATE||o->inputBytes','){E637Mark(6,17);',42)
    if site==4:
        coded=sub(coded,' memset(&cod1MapTrees.projection[i].queued,0,sizeof(C1MapQueued));',
''' if(s->queued.selection){
  E637Mark(167,(int)record->mapSelection);E637Mark(168,(int)record->mapRegistration);
  E637Mark(169,(int)record->mapSlot);
 }
 memset(&cod1MapTrees.projection[i].queued,0,sizeof(C1MapQueued));''')
    setfile(k,original,extern+coded)
extra='extern void E637Queue(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned,int,int,unsigned);\n'
k='actor_map_previous'
s=load(k)
t=sub(s,'  q->record=c->previousRevision;q->aux=a->scriptedAux.revision+1;q->ordinal=n;',
'''  q->record=c->previousRevision;q->aux=a->scriptedAux.revision+1;q->ordinal=n;
  E637Queue(c->lease.entity.slot,n,(unsigned)q->selection,(unsigned)q->registration,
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
' if(o->map.bank.program&&o->replacing9){o->map.exited9=1;E637Mark(166,1);}')
t=sub(t,'  o->replacing9=1;cb.context=o;', '  E637Mark(165,(int)o->map.queued.ordinal);o->replacing9=1;cb.context=o;')
setfile(k,s,extern+t[:t.rindex('static int ActorControllerNormalUpdate(')]+watch(t[t.rindex('static int ActorControllerNormalUpdate('):],14))
k='actor_spawn_sight'
s=load(k)
t=sub(s,' if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||',
''' if(update){E637Mark(18,t->entity.slot+1);E637Mark(19,t->kind);E637Mark(20,j+1);E637Mark(21,p->team);}
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||''')
t=sub(t,' if(required<0)goto done;',r''' if(update){
  E637Mark(22,required+1);E637Mark(23,enemy+1);E637Mark(24,favorite+1);E637Mark(25,goal+1);
  E637Mark(26,o->actor.dobj.summary.boneCount);E637Mark(27,o->actor.modelComposition.descriptorCount);
  E637Mark(28,o->actor.observations.row[j].word[2]);E637Mark(29,o->actor.observations.row[j].word[6]);
 }
 if(required<0)goto done;''')
t=sub(t,' if(update)ActorMapSightMirror(update,a,j,goal);',r''' if(update){
  ActorMapSightMirror(update,a,j,goal);
  E637Mark(30,a->observations.row[j].word[2]);E637Mark(31,a->observations.row[j].word[6]);
  E637Mark(32,a->observations.row[j].word[0]&255);E637Mark(137,a->observations.row[j].word[4]);
 }''')
setfile(k,s,extern+t)
k='actor_point_sight'
s=load(k)
t=sub(s,' status=trap_Cod1SpatialPointSight(&sent,previous,&result);',
''' E637Mark(120,1);E637Mark(121,previous);E637Mark(122,(int)a->nativeVisibilityQueriesF0);
 status=trap_Cod1SpatialPointSight(&sent,previous,&result);
 E637Mark(123,1);E637Mark(124,status);E637Mark(125,result);''')
t=sub(t,' memcpy(hit,&result,sizeof(*hit));',' E637Mark(126,1);memcpy(hit,&result,sizeof(*hit));')
setfile(k,s,extern+t)
k='actor_threat_update'
s=load(k)
t=watch(s,127)
t=sub(t,' if(!s->enemy.epoch)return ActorThreatFresh(l,team,opponent);',
''' E637Mark(128,s->enemy.epoch?s->enemy.slot+1:0);
 if(!s->enemy.epoch)return ActorThreatFresh(l,team,opponent);''')
t=sub(t,' if(notify&&!ActorThreatAudience(l,&prior,team,&relay))',
''' E637Mark(129,1);E637Mark(130,best.target.serial?best.target.entity.slot+1:0);
 E637Mark(131,change);E637Mark(132,notify);E637Mark(133,old->nativeAttackers3c);
 if(notify&&!ActorThreatAudience(l,&prior,team,&relay))''')
t=sub(t,' if(change)a->nativeThreatCount7c8=0;',
''' E637Mark(134,1);E637Mark(135,relay.count);
 if(change)a->nativeThreatCount7c8=0;''')
setfile(k,s,extern+t)
k='actor_observation'
s=load(k)
t=sub(s,'   if(displacement<4096.0)return 0;','   if(displacement<4096.0){E637Mark(136,1);return 0;}')
setfile(k,s,extern+t)
k='actor_map_perception'
s=load(k)
t=sub(s,' if(!ActorThreatUpdate(l,team,opponent))return 0;',r''' E637Mark(33,team);E637Mark(34,cod1Sentients[l->sentientIndex].enemy.epoch?1:0);
 E637Mark(35,cod1Sentients[l->sentientIndex].nativeEnemyDeadline38);
 if(!ActorThreatUpdate(l,team,opponent))return 0;
 E637Mark(138,cod1Sentients[l->sentientIndex].enemy.epoch?cod1Sentients[l->sentientIndex].enemy.slot+1:0);
 E637Mark(139,cod1Sentients[l->sentientIndex].nativeEnemyDeadline38);
 E637Mark(36,cod1Sentients[l->sentientIndex].enemy.epoch?2:1);''')
setfile(k,s,extern+t)
k='actor_map_sight_pose'
s=load(k)
t=watch(s,37)
t=sub(t,'   pose->leaf=(int)bank.count;',r'''   E637Mark(38,i);
   pose->leaf=(int)bank.count;''')
t=sub(t,' *bones=bank.bones;return 1;',r''' E637Mark(39,bank.count);E637Mark(40,count);
 *bones=bank.bones;return 1;''')
setfile(k,s,extern+t)
k='actor_controller_animation'
s=load(k)
t=sub(s,' ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);',
''' E637Mark(43,note->entity.slot+1);
 ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);
 E637Mark(44,ok);''')
t=sub(t,'   ran=ActorMapMethodRun(o);',
'''   {
    const unsigned i=o->lease.actorIndex;
    const cod1ActorRecord_t*a=cod1Actors+i;
    E637Mark(45,iterations);
    E637Mark(46,(int)o->dobj.summary.topologySerial);
    E637Mark(47,a->modelComposition.descriptorCount);
    E637Mark(48,a->registeredAttachments.count);
    E637Mark(49,a->dobj.summary.boneCount);
    E637Mark(50,a->assignedModel.registration.modelIndex);
    E637Mark(51,cod1FaceFrames[i].open);
    E637Mark(52,cod1FaceFrames[i].done);
    ran=ActorMapMethodRun(o);
    E637Mark(53,ran);
    if(ActorLeaseValid(&o->lease)){
    E637Mark(54,1);
    E637Mark(55,(int)a->dobj.summary.topologySerial);
    E637Mark(56,a->modelComposition.descriptorCount);
    E637Mark(57,a->registeredAttachments.count);
    E637Mark(58,a->dobj.summary.boneCount);
    E637Mark(59,a->assignedModel.registration.modelIndex);
    E637Mark(60,cod1FaceFrames[i].open);
    E637Mark(61,cod1FaceFrames[i].done);
    E637Mark(62,o->cancelled);
    E637Mark(63,!!memcmp(&o->dobj,&a->dobj,sizeof(a->dobj)));
    }
   }''')
t=sub(t,'done:memset(o,0,sizeof(*o));','done:E637Mark(64,ok+1);E637Mark(65,iterations);memset(o,0,sizeof(*o));')
setfile(k,s,extern+t)
k='actor_model_methods'
s=load(k)
t=sub(s,'    if(!ActorApplyModel(&base,&composition,&attachments,relink,&assigned,error,size,1))goto done;',
'''    E637Mark(66,lease.entity.slot+1);E637Mark(67,method);E637Mark(68,argc);E637Mark(69,relink);
    E637Mark(70,composition.descriptorCount);E637Mark(71,attachments.count);
    if(!ActorApplyModel(&base,&composition,&attachments,relink,&assigned,error,size,1))goto done;
    E637Mark(72,(int)assigned.topology.topologySerial);''')
t=sub(t,'            if(!ActorApplyModel(&base,&composition,&attachments,0,&assigned,error,size,1))goto done;',
'''            E637Mark(66,lease.entity.slot+1);E637Mark(67,method);E637Mark(68,argc);E637Mark(69,0);
            E637Mark(70,composition.descriptorCount);E637Mark(71,attachments.count);
            if(!ActorApplyModel(&base,&composition,&attachments,0,&assigned,error,size,1))goto done;
            E637Mark(72,(int)assigned.topology.topologySerial);''')
t=sub(t,'    if(completed){*out=result;return (int)result.disposition;}','    if(completed){E637Mark(73,result.mutation);*out=result;return (int)result.disposition;}')
setfile(k,s,extern+t)
k='actor_model_apply'
s=load(k)
t=sub(s,'        a->registeredAttachments=attachments;',
'''        a->registeredAttachments=attachments;
        E637Mark(74,lease.entity.slot+1);E637Mark(75,(int)previousSerial);E637Mark(76,(int)result.topology.topologySerial);
        E637Mark(77,methodOwned);E637Mark(78,composition.descriptorCount);E637Mark(79,attachments.count);''')
setfile(k,s,extern+t)
k='actor_map_attachment'
s=load(k)
t=sub(s,' if(!w||w->before||memcmp(l,&o->lease,sizeof(*l))||!ActorMapMethodFrame(o,w)||',
''' E637Command(0,ref->slot,method,argc,0,0,0,0,0);
 if(!w||w->before||memcmp(l,&o->lease,sizeof(*l))||!ActorMapMethodFrame(o,w)||''')
t=sub(t,' w->before=p;',' w->before=p;E637Mark(81,1);')
t=sub(t,' if(ok)ActorMapMethodCapture(w,a);',
''' E637Command(1,ref->slot,method,argc,disposition,ok,
   result->descriptorIndex,result->assigned.topology.topologySerial,
   argc>1?(!Q_stricmp(result->parameterText[1],"tag_weapon_right")?1:!Q_stricmp(result->parameterText[1],"tag_weapon_left")?2:3):0);
 if(ok)ActorMapMethodCapture(w,a);''')
t=sub(t,' if(ran!=1||w.before||!ActorMapMethodFrame(o,&w)||!ActorMapMethodSame(&w,cod1Actors+o->lease.actorIndex))ran=0;',
''' E637Mark(82,ran);
 if(ran!=1||w.before||!ActorMapMethodFrame(o,&w)||!ActorMapMethodSame(&w,cod1Actors+o->lease.actorIndex))ran=0;''')
t=watch(t,83)
setfile(k,s,extern+'extern void E637Command(int,unsigned,unsigned,int,int,int,unsigned,uint64_t,int);\n'+t)
k='contact_item'
s=load(k)
t=watch(s,179)
t=sub(t,' *out=v;', ''' E637Mark(174,v.index);E637Mark(175,v.weapon);E637Mark(176,(int)v.serial);
 E637Mark(177,v.parent.epoch?(int)v.parent.slot+1:0);E637Mark(178,v.named);
 E637Mark(181,(int)v.model);E637Mark(182,(int)v.revision);
 *out=v;''')
setfile(k,s,extern+t)
k='entity_links'
s=load(k)
start=s.index('int G_Cod1ScriptItemLinkFrame(')
end=s.index('#include "g_cod1_contact_item.inc"')
piece=s[start:end]
piece=sub(piece,'    if(e!=g_entities+slot||!G_Cod1EntityCapture(e,&ref)||','''    static unsigned calls[MAX_GENTITIES];
    int stage=1;
    if(e!=g_entities+slot||!G_Cod1EntityCapture(e,&ref)||''')
piece=sub(piece,'       !ScriptItemAttached(&ref)||!ScriptItemBody(&ref)||',
'''       (stage=2,!ScriptItemAttached(&ref))||(stage=3,!ScriptItemBody(&ref))||''')
piece=sub(piece,'       !G_Cod1EntityLinkRunEntity(e)||!ScriptItemBody(&ref))return -1;',
r'''       (stage=4,!G_Cod1EntityLinkRunEntity(e))||(stage=5,!ScriptItemBody(&ref))){
        G_Printf("[E0637 LINK] t=%d item=%d call=%u status=0 stage=%d parent=%u named=%d\n",
          level.time,slot,calls[slot]+1,stage,cod1EntityLinks[slot].parent.slot,cod1EntityLinks[slot].named);
        return -1;
    }
    if(++calls[slot]<=4||!(calls[slot]%100))
      G_Printf("[E0637 LINK] t=%d item=%d call=%u status=1 stage=6 parent=%u named=%d\n",
         level.time,slot,calls[slot],cod1EntityLinks[slot].parent.slot,cod1EntityLinks[slot].named);''')
setfile(k,s,s[:start]+piece+s[end:])
k='contact'
s=load(k)
head,tail=s.split('/* The unfiltered area')
head=sub(head,' m->live=0;',r''' m->live=0;
 G_Printf("[E0637 COVER] t=%d records=%u matched=%u sealed=%d pending=%d failed=%d record=%u\n",level.time,records,m->matched,m->sealed,m->pending,m->failed,m->records);''')
tail=watch(tail,10)
tail=sub(tail,'if(!touches)continue;','if(!touches)continue;E637Mark(11,i);')
tail=sub(tail,'status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);','status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);E637Mark(16,pass+1);E637Mark(17,n);')
tail=sub(tail,'    if(!notify||damage||v->kind!=25){E637Mark(',
         '    E637Mark(140,v->ref.slot+1);E637Mark(141,v->state.modelindex);E637Mark(142,(int)v->ref.generation);\n'
         '    E637Mark(143,v->kind);E637Mark(144,w->teamMask);E637Mark(145,!!damage);\n'
         '    if(!notify||damage||v->kind!=25){E637Mark(')
tail=sub(tail,'  if(!G_Cod1ContactItemRead(&ref,item)||', '''  E637Mark(170,slot+1);E637Mark(171,(int)ref.generation);E637Mark(172,(int)e->s.eType);E637Mark(173,(int)e->r.contents);
  if(!G_Cod1ContactItemRead(&ref,item)||''')
tail=sub(tail,'  if(v.kind==C1CW_IMMEDIATE_ITEM){','''  if(v.kind==C1CW_IMMEDIATE_ITEM){
   if(prepare)E637Mark(186,1);
   E637Mark(183,(int)v.nativeContents);E637Mark(184,(int)w->teamMask);''')
tail=sub(tail,'    if(v->kind==C1CW_IMMEDIATE_ITEM&&notify)continue;',
              '    if(v->kind==C1CW_IMMEDIATE_ITEM&&notify){E637Mark(185,1);continue;}')
tail=sub(tail,'if(!touches)continue;E637Mark(11,i);','''if(!touches)continue;E637Mark(11,i);
  E637Mark(187,e->s.eType);E637Mark(188,e->r.contents);E637Mark(189,e->r.bmodel);
  E637Mark(190,e->s.modelindex);E637Mark(191,e->s.modelindex2);''')
tail=sub(tail,' ok=narrow;', ' E637Mark(146,narrow);ok=narrow;')
setfile(k,s,extern+head+'/* The unfiltered area'+tail)
k='damage'
s=load(k)
t=watch(s,147)
t=sub(t,' w->pending=&c;', ' E637Mark(148,1);w->pending=&c;')
t=sub(t,' solid=trap_EntityContactCapsule(lo,hi,g_entities+v->ref.slot);',
         ' solid=trap_EntityContactCapsule(lo,hi,g_entities+v->ref.slot);E637Mark(149,solid+1);')
t=sub(t,'  c.delivering=1;', '  E637Mark(150,1);c.delivering=1;')
t=sub(t,'  c.delivering=0;', '  E637Mark(151,ok+1);c.delivering=0;')
setfile(k,s,extern+t)
k='actor_map_touch'
s=load(k)
t=watch(s,152)
t=sub(t,' return MapSessionControllerTouch(', ' E637Mark(153,1);return MapSessionControllerTouch(')
setfile(k,s,extern+t)
k='touch'
s=load(k)
t=watch(s,154)
t=sub(t,' p.actor=q->entity;', ' E637Mark(155,1);p.actor=q->entity;')
t=sub(t,'  matched=payload_deliver_guarded(', '  E637Mark(156+side,owner->slot+1);E637Mark(158+side,value.entity.slot+1);\n  matched=payload_deliver_guarded(')
t=sub(t,'  if(matched<0||r->error[0])','  E637Mark(160+side,matched+2);\n  if(matched<0||r->error[0])')
t=sub(t,' c->contact=2;', ' E637Mark(162,1);c->contact=2;')
setfile(k,s,extern+t)
k='map_clock_driver'
s=load(k)
t=sub(s,'    gscMapClockCall=&call;','    memset(e637Hit,0,sizeof(e637Hit));gscMapClockCall=&call;')
t=sub(t,'    gscMapClockCall=NULL;',r'''    gscMapClockCall=NULL;
    if(ok!=1||!call.claimed||memcmp(&call.seal,q,sizeof(*q)))E637Failed("clock",q->slot);
    else if(q->stage==C1MC_PREPARE&&out->found&&(q->generation<=2||q->generation%100==0))
        G_Printf("[E0637 CLOCK] t=%d frame=%u slot=%u serial=%u\n",q->now,(unsigned)q->generation,out->prepared.lease.entity.slot,(unsigned)out->prepared.lease.serial);''')
t=sub(t,'    return ok==1&&awakened>=0',r'''    G_Printf("[E0637 EVENT] t=%d slot=%u payload=%s status=%d wakes=%d\n",q->now,q->slot,value.string,ok,awakened);
    return ok==1&&awakened>=0''')
t=sub(t,'work->count>COD1_ACTOR_CAPACITY)return GscMapClockRefuse(q,"admission",error,cap);',
        'work->count>COD1_ACTOR_CAPACITY){E637Failed("frame",q->slot);return GscMapClockRefuse(q,"admission",error,cap);}')
t=sub(t,'            if(error&&cap&&error[0])return 0;',
r'''            E637Queues(q->slot);
            G_Printf("[E0637 CURRENT] t=%d cursor=%d previous=%d\n",q->now,q->slot,e637Hit[163]);
            if(error&&cap&&error[0])return 0;''')
t=sub(t,'        if(!GscVehicleSessionCurrent(c)){','        E637Queues(q->slot);\n        if(!GscVehicleSessionCurrent(c)){')
setfile(k,s,'''/* Test-only observation storage. Never consulted by gameplay. */
static int e637Hit[192];
static unsigned e637Calls[MAX_GENTITIES];
void E637Mark(unsigned site,int line){
 if(site==10&&!e637Hit[180])e637Hit[180]=line;
 if(site==186){e637Hit[186]++;return;}
 if(site==185){e637Hit[185]++;return;}
 if(site<192)e637Hit[site]=line;
}
int E637Gate(unsigned site,int part,int condition){
 if(condition&&site<192)e637Hit[site]=part;
 return condition;
}
static unsigned e637Repeat[MAX_GENTITIES];
static unsigned e637QueueCount;
static struct {unsigned slot,old,prior,serial,generation,revision;int open,done;unsigned frame;} e637Queue[COD1_ACTOR_CAPACITY];
void E637Queue(unsigned slot,unsigned old,unsigned prior,unsigned serial,unsigned generation,unsigned revision,int open,int done,unsigned frame){
 unsigned i=e637QueueCount;
 if(i>=COD1_ACTOR_CAPACITY)return;
 e637Queue[i].slot=slot;e637Queue[i].old=old;e637Queue[i].prior=prior;e637Queue[i].serial=serial;
 e637Queue[i].generation=generation;e637Queue[i].revision=revision;
 e637Queue[i].open=open;e637Queue[i].done=done;e637Queue[i].frame=frame;
 ++e637QueueCount;
}
static void E637Queues(unsigned cursor){
 for(unsigned i=0;i<e637QueueCount;i++){
   G_Printf("[E0637 QUEUE] t=%d frame=%u cursor=%u slot=%u old=%u selection=%u serial=%u generation=%u revision=%u open=%d done=%d\\n",
    level.time,e637Queue[i].frame,cursor,e637Queue[i].slot,e637Queue[i].old,e637Queue[i].prior,
    e637Queue[i].serial,e637Queue[i].generation,e637Queue[i].revision,e637Queue[i].open,e637Queue[i].done);
 }
 e637QueueCount=0;
}
static void E637Replace(unsigned slot){
 if(e637Hit[165]||e637Hit[166]||e637Hit[167]||e637Hit[168]||e637Hit[169])
   G_Printf("[E0637 REPLACE] t=%d slot=%u old=%d exit=%d selected=%d registration=%d generation=%d clip=%d refusal=%d\\n",
    level.time,slot,e637Hit[165],e637Hit[166],e637Hit[167],e637Hit[168],e637Hit[169],e637Hit[15],e637Hit[164]);
}
static unsigned e637SeenItem[MAX_GENTITIES];
static int E637Item(unsigned slot,int force){
 int*c=e637Hit;
 if(!c[170]||slot>=MAX_GENTITIES)return 0;
 if(!force){
    unsigned seen=++e637SeenItem[slot];
    if(seen>4&&seen%100)return 0;
 }
 G_Printf("[E0637 ITEM] t=%d slot=%u item=%d generation=%d type=%d contents=%x index=%d weapon=%d serial=%d parent=%d named=%d model=%d revision=%d raw=%x team=%x prepared=%d filtered=%d result=%d areas=%d cause=%d first=%d final=%d\\n",
   level.time,slot,c[170]-1,c[171],c[172],(unsigned)c[173],c[174],c[175],c[176],c[177]-1,c[178],c[181],c[182],
   (unsigned)c[183],(unsigned)c[184],c[186],c[185],c[146],c[16],c[179],c[180],c[10]);
 return 1;
}
static void E637Touch(unsigned slot){
 if(e637Hit[16]||e637Hit[140]||e637Hit[147]||e637Hit[154])
  G_Printf("[E0637 TOUCH] t=%d slot=%u brush=%d model=%d generation=%d kind=%d mask=%x extra=%d capsule=%d solid=%d sending=%d actor=%d vm=%d target1=%d arg1=%d matched1=%d target2=%d arg2=%d matched2=%d done=%d returned=%d areas=%d count=%d narrow=%d fail=%d,%d,%d,%d\\n",
    level.time,slot,e637Hit[140]-1,e637Hit[141],e637Hit[142],e637Hit[143],(unsigned)e637Hit[144],
    e637Hit[145],e637Hit[148],e637Hit[149]-1,e637Hit[150],e637Hit[153],e637Hit[155],e637Hit[156]-1,
    e637Hit[158]-1,e637Hit[160]-2,e637Hit[157]-1,e637Hit[159]-1,e637Hit[161]-2,e637Hit[162],
    e637Hit[151]-1,e637Hit[16],e637Hit[17],e637Hit[146],e637Hit[10],e637Hit[147],e637Hit[152],e637Hit[154]);
}
static void E637Sight(unsigned slot){
 if(e637Hit[120]||e637Hit[33])
  G_Printf("[E0637 TARGET] t=%d slot=%u query=%d cache=%d attempts=%u back=%d status=%d raw=%d accepted=%d stored=%d stage=%d previous=%d scored=%d next=%d change=%d event=%d attackers=%d commit=%d peers=%d graph=%d after=%d due=%d\\n",
   level.time,slot,e637Hit[120],e637Hit[121],(unsigned)e637Hit[122],e637Hit[123],e637Hit[124],e637Hit[125],e637Hit[126],e637Hit[137],
   e637Hit[127],e637Hit[128]-1,e637Hit[129],e637Hit[130]-1,e637Hit[131],e637Hit[132],e637Hit[133],e637Hit[134],e637Hit[135],
   e637Hit[136],e637Hit[138]-1,e637Hit[139]);
 if(e637Hit[18]||e637Hit[33]||e637Hit[37])
  G_Printf("[E0637 VISION] t=%d slot=%u target=%d kind=%d index=%d team=%d required=%d enemy=%d favorite=%d goal=%d bones=%d parts=%d prev=%d old=%d stamp=%d last=%d visible=%d side=%d prior=%d deadline=%d result=%d failed=%d source=%d leaves=%d rows=%d\\n",
   level.time,slot,e637Hit[18]-1,e637Hit[19],e637Hit[20]-1,e637Hit[21],e637Hit[22]-1,e637Hit[23]-1,e637Hit[24]-1,e637Hit[25]-1,
   e637Hit[26],e637Hit[27],e637Hit[28],e637Hit[29],e637Hit[30],e637Hit[31],e637Hit[32],e637Hit[33],e637Hit[34],e637Hit[35],
   e637Hit[36]-1,e637Hit[37],e637Hit[38],e637Hit[39],e637Hit[40]);
}
void E637Command(int reply,unsigned slot,unsigned method,int argc,int disposition,int valid,unsigned index,uint64_t serial,int tag){
 unsigned n=(unsigned)e637Hit[80];
 if(!reply){++n;e637Hit[80]=(int)n;}
 if(!n||n>4)return;
 int*p=e637Hit+84+(n-1)*9;
 p[0]=(int)slot;p[1]=(int)method;p[2]=argc;
 if(reply){p[3]=1;p[4]=disposition;p[5]=valid;p[6]=(int)index;p[7]=(int)serial;p[8]=tag;}
}
static void E637Commands(unsigned slot){
 for(int i=0;i<e637Hit[80]&&i<4;++i){
  const int*p=e637Hit+84+i*9;
  G_Printf("[E0637 METHOD] t=%d slot=%u i=%d count=%d target=%d command=%d argc=%d returned=%d disposition=%d valid=%d at=%d serial=%d tag=%d started=%d vm=%d fail=%d\\n",
    level.time,slot,i+1,e637Hit[80],p[0],p[1],p[2],p[3],p[4],p[5],p[6],p[7],p[8],e637Hit[81],e637Hit[82],e637Hit[83]);
 }
}
static void E637Wake(unsigned slot){
 E637Commands(slot);
 if(e637Hit[41]||e637Hit[42]||e637Hit[43]||e637Hit[45]||e637Hit[66]||e637Hit[74]||e637Hit[64]==1){
  G_Printf("[E0637 WAKE] t=%d slot=%u check=%d closed=%d note=%d accepted=%d round=%d from=%d,%d,%d,%d,%d,%d,%d ran=%d owner=%d to=%d,%d,%d,%d,%d,%d,%d cancelled=%d changed=%d result=%d steps=%d\\n",
    level.time,slot,e637Hit[41],e637Hit[42],e637Hit[43]-1,e637Hit[44],e637Hit[45],
    e637Hit[46],e637Hit[47],e637Hit[48],e637Hit[49],e637Hit[50],e637Hit[51],e637Hit[52],e637Hit[53],e637Hit[54],
    e637Hit[55],e637Hit[56],e637Hit[57],e637Hit[58],e637Hit[59],e637Hit[60],e637Hit[61],e637Hit[62],e637Hit[63],e637Hit[64]-1,e637Hit[65]);
  if(e637Hit[66]||e637Hit[74])G_Printf("[E0637 APPLY] t=%d slot=%u methodOwner=%d method=%d argc=%d relink=%d parts=%d extra=%d serial=%d change=%d applyOwner=%d old=%d new=%d owned=%d models=%d attachments=%d\\n",
    level.time,slot,e637Hit[66]-1,e637Hit[67],e637Hit[68],e637Hit[69],e637Hit[70],e637Hit[71],e637Hit[72],e637Hit[73],
    e637Hit[74]-1,e637Hit[75],e637Hit[76],e637Hit[77],e637Hit[78],e637Hit[79]);
 }
}
static void E637Failed(const char*phase,unsigned slot){
 E637Wake(slot);E637Sight(slot);E637Item(slot,1);E637Touch(slot);E637Replace(slot);
 G_Printf("[E0637 FAIL] t=%d phase=%s slot=%u scan=%d guard=%d clock=%d select=%d start=%d phase6=%d update=%d link=%d finish=%d clear=%d contacts=%d near=%d init=%d current=%d tail=%d a=%d b=%d c=%d first=%d type=%d bits=%x bmodel=%d model=%d secondary=%d\\n",
  level.time,phase,slot,e637Hit[0],e637Hit[1],e637Hit[2],e637Hit[3],e637Hit[4],e637Hit[5],e637Hit[6],e637Hit[7],
  e637Hit[8],e637Hit[9],e637Hit[10],e637Hit[11],e637Hit[12],e637Hit[13],e637Hit[14],e637Hit[15],e637Hit[16],e637Hit[17],e637Hit[180],e637Hit[187],(unsigned)e637Hit[188],e637Hit[189],e637Hit[190],e637Hit[191]);
}
'''+t)
k='map_controller_frame'
s=load(k)
t=sub(s,'  int ready=G_Cod1MapControllerReady','  memset(e637Hit,0,sizeof(e637Hit));int ready=G_Cod1MapControllerReady')
t=sub(t,'  if(ready<0)return 0;','  if(ready<0){E637Failed("ready",row.lease.entity.slot);return 0;}')
t=sub(t,'!run.main_status)return 0;',r'''!run.main_status){E637Failed("prefix",row.lease.entity.slot);return 0;}
   if(row.lease.entity.slot<MAX_GENTITIES){
     unsigned calls=++e637Calls[row.lease.entity.slot];
     E637Wake(row.lease.entity.slot);E637Replace(row.lease.entity.slot);
     if(run.source_changed)e637Repeat[row.lease.entity.slot]=calls+1;
     int withItem=E637Item(row.lease.entity.slot,0);
     if(withItem||calls<=2||calls%20==0||run.source_changed||e637Hit[160]>2||e637Hit[161]>2)E637Touch(row.lease.entity.slot);
     if(withItem||calls<=2||calls%20==0||run.source_changed||(run.frontier!=3&&run.frontier!=5)||e637Hit[131]||e637Hit[132]||e637Hit[35]!=e637Hit[139])E637Sight(row.lease.entity.slot);
     if(withItem||calls==1||calls==e637Repeat[row.lease.entity.slot]||calls%20==0||run.source_changed||(run.frontier!=3&&run.frontier!=5))
      G_Printf("[E0637 CONTROL] t=%d frame=%u slot=%u serial=%u call=%u change=%d selection=%u task=%u receipt=%u frontier=%d present=%d leaf=%d\n",
        now,(unsigned)c->q.generation,row.lease.entity.slot,(unsigned)row.lease.serial,calls,run.source_changed,(unsigned)run.selection_serial,
        (unsigned)run.task_serial,(unsigned)run.main_receipt,run.frontier,run.record_present,e637Hit[15]);
   }''')
setfile(k,s,t)
buf=(json.dumps({'new':[],'edits':changes},sort_keys=True,indent=1)+'\n').encode()
p=w/'edits.json'
if not p.exists() and __name__!='verify':p.write_bytes(buf)
assert p.read_bytes()==buf
print('observations',len(changes),pin(buf))
