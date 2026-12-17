from pathlib import Path
import json,re,hashlib,sys
w=Path('build/native-game-runtime/iteration-0639')
ev=Path('docs/optimization/native-game-runtime/evidence')
parent=w.parent/'iteration-0638'
root=parent/'candidate-src/src/game'
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def old(n,k):
    folder=ev/f'iteration-{n:04d}'
    b=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==read(folder/'MANIFEST.json')['files'][k]
    return json.loads(b)
proof=old(638,'BUILD_INPUTS.json')
assert proof==read(parent/'BUILD_INPUTS.json') and proof['experiment']=='E0640'
assert proof['source']['after']['sha256']=='6fb74944918ae1b01c923f854d99d87d4e5fba7f0acf3b19bbcb7f4f845723a6'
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
extern='extern void E639Mark(unsigned,int);\nextern int E639Gate(unsigned,int,int);\n'

def watch(s,site):
    def marker(m):
        return '{E639Mark(%d,%d);%s}'%(site,1+s.count('\n',0,m.start()),m.group())
    return re.sub(r'return (?:-1|0);|goto (?:done|fail);',marker,s)
def gate(s,key,end,site):
    start=s.index(key)
    stop=s.index(end,start)
    parts=s[start:stop].split('||')
    assert all(x.count('(')==x.count(')')for x in parts),parts
    return s[:start]+'||'.join('E639Gate(%d,%d,!!(%s))'%(site,n,p)for n,p in enumerate(parts,1))+s[stop:]
for site,role in enumerate(('clock','select','record','step','update','record_link','finish','finish_commit'),2):
    k='actor_map_'+role
    original=load(k)
    coded=watch(original,site)
    if site==2:
        coded=sub(coded,'owner=cod1Actors[i].owner;','E639Mark(0,slot);owner=cod1Actors[i].owner;')
        coded=gate(coded,'i>=COD1_ACTOR_CAPACITY||!o->owner.identity','){E639Mark(2,51);',1)
        coded=gate(coded,'!m->initialized||!m->entered','){E639Mark(2,64);',13)
    if site==4:
        coded=sub(coded,'n=o->q.animation.ordinal;','n=o->q.animation.ordinal;E639Mark(15,n);')
    if site==5:
        coded=gate(coded,'!a->dobj.present||a->dobj.busy','){E639Mark(5,49);',41)
    if site==6:
        coded=gate(coded,'o->kind!=C1CTRL_UPDATE||o->inputBytes','){E639Mark(6,17);',42)
    if site==4:
        coded=sub(coded,' memset(&cod1MapTrees.projection[i].queued,0,sizeof(C1MapQueued));',
''' if(s->queued.selection){
  E639Mark(167,(int)record->mapSelection);E639Mark(168,(int)record->mapRegistration);
  E639Mark(169,(int)record->mapSlot);
 }
 memset(&cod1MapTrees.projection[i].queued,0,sizeof(C1MapQueued));''')
    setfile(k,original,extern+coded)
extra='extern void E639Queue(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned,int,int,unsigned);\n'
k='actor_map_previous'
s=load(k)
t=sub(s,'  q->record=c->previousRevision;q->aux=a->scriptedAux.revision+1;q->ordinal=n;',
'''  q->record=c->previousRevision;q->aux=a->scriptedAux.revision+1;q->ordinal=n;
  E639Queue(c->lease.entity.slot,n,(unsigned)q->selection,(unsigned)q->registration,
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
' if(o->map.bank.program&&o->replacing9){o->map.exited9=1;E639Mark(166,1);}')
t=sub(t,'  o->replacing9=1;cb.context=o;', '  E639Mark(165,(int)o->map.queued.ordinal);o->replacing9=1;cb.context=o;')
setfile(k,s,extern+t[:t.rindex('static int ActorControllerNormalUpdate(')]+watch(t[t.rindex('static int ActorControllerNormalUpdate('):],14))
k='actor_spawn_sight'
s=load(k)
t=sub(s,' if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||',
''' if(update){E639Mark(18,t->entity.slot+1);E639Mark(19,t->kind);E639Mark(20,j+1);E639Mark(21,p->team);}
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||''')
t=sub(t,' if(required<0)goto done;',r''' if(update){
  E639Mark(22,required+1);E639Mark(23,enemy+1);E639Mark(24,favorite+1);E639Mark(25,goal+1);
  E639Mark(26,o->actor.dobj.summary.boneCount);E639Mark(27,o->actor.modelComposition.descriptorCount);
  E639Mark(28,o->actor.observations.row[j].word[2]);E639Mark(29,o->actor.observations.row[j].word[6]);
 }
 if(required<0)goto done;''')
t=sub(t,' if(update)ActorMapSightMirror(update,a,j,goal);',r''' if(update){
  ActorMapSightMirror(update,a,j,goal);
  E639Mark(30,a->observations.row[j].word[2]);E639Mark(31,a->observations.row[j].word[6]);
  E639Mark(32,a->observations.row[j].word[0]&255);E639Mark(137,a->observations.row[j].word[4]);
 }''')
setfile(k,s,extern+t)
k='actor_point_sight'
s=load(k)
t=sub(s,' status=trap_Cod1SpatialPointSight(&sent,previous,&result);',
''' E639Mark(120,1);E639Mark(121,previous);E639Mark(122,(int)a->nativeVisibilityQueriesF0);
 status=trap_Cod1SpatialPointSight(&sent,previous,&result);
 E639Mark(123,1);E639Mark(124,status);E639Mark(125,result);''')
t=sub(t,' memcpy(hit,&result,sizeof(*hit));',' E639Mark(126,1);memcpy(hit,&result,sizeof(*hit));')
setfile(k,s,extern+t)
k='actor_threat_update'
s=load(k)
t=watch(s,127)
t=sub(t,' if(!s->enemy.epoch)return ActorThreatFresh(l,team,opponent);',
''' E639Mark(128,s->enemy.epoch?s->enemy.slot+1:0);
 if(!s->enemy.epoch)return ActorThreatFresh(l,team,opponent);''')
t=sub(t,' if(notify&&!ActorThreatAudience(l,&prior,team,&relay))',
''' E639Mark(129,1);E639Mark(130,best.target.serial?best.target.entity.slot+1:0);
 E639Mark(131,change);E639Mark(132,notify);E639Mark(133,old->nativeAttackers3c);
 if(notify&&!ActorThreatAudience(l,&prior,team,&relay))''')
t=sub(t,' if(change)a->nativeThreatCount7c8=0;',
''' E639Mark(134,1);E639Mark(135,relay.count);
 if(change)a->nativeThreatCount7c8=0;''')
setfile(k,s,extern+t)
k='actor_observation'
s=load(k)
t=sub(s,'   if(displacement<4096.0)return 0;','   if(displacement<4096.0){E639Mark(136,1);return 0;}')
setfile(k,s,extern+t)
k='actor_map_perception'
s=load(k)
t=sub(s,' if(!ActorThreatUpdate(l,team,opponent))return 0;',r''' E639Mark(33,team);E639Mark(34,cod1Sentients[l->sentientIndex].enemy.epoch?1:0);
 E639Mark(35,cod1Sentients[l->sentientIndex].nativeEnemyDeadline38);
 if(!ActorThreatUpdate(l,team,opponent))return 0;
 E639Mark(138,cod1Sentients[l->sentientIndex].enemy.epoch?cod1Sentients[l->sentientIndex].enemy.slot+1:0);
 E639Mark(139,cod1Sentients[l->sentientIndex].nativeEnemyDeadline38);
 E639Mark(36,cod1Sentients[l->sentientIndex].enemy.epoch?2:1);''')
setfile(k,s,extern+t)
k='actor_map_sight_pose'
s=load(k)
t=watch(s,37)
t=sub(t,'   pose->leaf=(int)bank.count;',r'''   E639Mark(38,i);
   pose->leaf=(int)bank.count;''')
t=sub(t,' *bones=bank.bones;return 1;',r''' E639Mark(39,bank.count);E639Mark(40,count);
 *bones=bank.bones;return 1;''')
setfile(k,s,extern+t)
k='actor_controller_animation'
s=load(k)
t=sub(s,' ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);',
''' E639Mark(43,note->entity.slot+1);
 ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);
 E639Mark(44,ok);''')
t=sub(t,'   ran=ActorMapMethodRun(o);',
'''   {
    const unsigned i=o->lease.actorIndex;
    const cod1ActorRecord_t*a=cod1Actors+i;
    E639Mark(45,iterations);
    E639Mark(46,(int)o->dobj.summary.topologySerial);
    E639Mark(47,a->modelComposition.descriptorCount);
    E639Mark(48,a->registeredAttachments.count);
    E639Mark(49,a->dobj.summary.boneCount);
    E639Mark(50,a->assignedModel.registration.modelIndex);
    E639Mark(51,cod1FaceFrames[i].open);
    E639Mark(52,cod1FaceFrames[i].done);
    ran=ActorMapMethodRun(o);
    E639Mark(53,ran);
    if(ActorLeaseValid(&o->lease)){
    E639Mark(54,1);
    E639Mark(55,(int)a->dobj.summary.topologySerial);
    E639Mark(56,a->modelComposition.descriptorCount);
    E639Mark(57,a->registeredAttachments.count);
    E639Mark(58,a->dobj.summary.boneCount);
    E639Mark(59,a->assignedModel.registration.modelIndex);
    E639Mark(60,cod1FaceFrames[i].open);
    E639Mark(61,cod1FaceFrames[i].done);
    E639Mark(62,o->cancelled);
    E639Mark(63,!!memcmp(&o->dobj,&a->dobj,sizeof(a->dobj)));
    }
   }''')
t=sub(t,'done:memset(o,0,sizeof(*o));','done:E639Mark(64,ok+1);E639Mark(65,iterations);memset(o,0,sizeof(*o));')
setfile(k,s,extern+t)
k='actor_model_methods'
s=load(k)
t=sub(s,'    if(!ActorApplyModel(&base,&composition,&attachments,relink,&assigned,error,size,1))goto done;',
'''    E639Mark(66,lease.entity.slot+1);E639Mark(67,method);E639Mark(68,argc);E639Mark(69,relink);
    E639Mark(70,composition.descriptorCount);E639Mark(71,attachments.count);
    if(!ActorApplyModel(&base,&composition,&attachments,relink,&assigned,error,size,1))goto done;
    E639Mark(72,(int)assigned.topology.topologySerial);''')
t=sub(t,'            if(!ActorApplyModel(&base,&composition,&attachments,0,&assigned,error,size,1))goto done;',
'''            E639Mark(66,lease.entity.slot+1);E639Mark(67,method);E639Mark(68,argc);E639Mark(69,0);
            E639Mark(70,composition.descriptorCount);E639Mark(71,attachments.count);
            if(!ActorApplyModel(&base,&composition,&attachments,0,&assigned,error,size,1))goto done;
            E639Mark(72,(int)assigned.topology.topologySerial);''')
t=sub(t,'    if(completed){*out=result;return (int)result.disposition;}','    if(completed){E639Mark(73,result.mutation);*out=result;return (int)result.disposition;}')
setfile(k,s,extern+t)
k='actor_model_apply'
s=load(k)
t=sub(s,'        a->registeredAttachments=attachments;',
'''        a->registeredAttachments=attachments;
        E639Mark(74,lease.entity.slot+1);E639Mark(75,(int)previousSerial);E639Mark(76,(int)result.topology.topologySerial);
        E639Mark(77,methodOwned);E639Mark(78,composition.descriptorCount);E639Mark(79,attachments.count);''')
setfile(k,s,extern+t)
k='actor_map_attachment'
s=load(k)
t=sub(s,' if(!w||w->before||memcmp(l,&o->lease,sizeof(*l))||!ActorMapMethodFrame(o,w)||',
''' E639Command(0,ref->slot,method,argc,0,0,0,0,0);
 if(!w||w->before||memcmp(l,&o->lease,sizeof(*l))||!ActorMapMethodFrame(o,w)||''')
t=sub(t,' w->before=p;',' w->before=p;E639Mark(81,1);')
t=sub(t,' if(ok)ActorMapMethodCapture(w,a);',
''' E639Command(1,ref->slot,method,argc,disposition,ok,
   result->descriptorIndex,result->assigned.topology.topologySerial,
   argc>1?(!Q_stricmp(result->parameterText[1],"tag_weapon_right")?1:!Q_stricmp(result->parameterText[1],"tag_weapon_left")?2:3):0);
 if(ok)ActorMapMethodCapture(w,a);''')
t=sub(t,' if(ran!=1||w.before||!ActorMapMethodFrame(o,&w)||!ActorMapMethodSame(&w,cod1Actors+o->lease.actorIndex))ran=0;',
''' E639Mark(82,ran);
 if(ran!=1||w.before||!ActorMapMethodFrame(o,&w)||!ActorMapMethodSame(&w,cod1Actors+o->lease.actorIndex))ran=0;''')
t=watch(t,83)
setfile(k,s,extern+'extern void E639Command(int,unsigned,unsigned,int,int,int,unsigned,uint64_t,int);\n'+t)
k='contact_item'
s=load(k)
t=watch(s,179)
t=sub(t,' *out=v;', ''' E639Mark(174,v.index);E639Mark(175,v.weapon);E639Mark(176,(int)v.serial);
 E639Mark(177,v.parent.epoch?(int)v.parent.slot+1:0);E639Mark(178,v.named);
 E639Mark(181,(int)v.model);E639Mark(182,(int)v.revision);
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
        G_Printf("[E0639 LINK] t=%d item=%d call=%u status=0 stage=%d parent=%u named=%d\n",
          level.time,slot,calls[slot]+1,stage,cod1EntityLinks[slot].parent.slot,cod1EntityLinks[slot].named);
        return -1;
    }
    if(++calls[slot]<=4||!(calls[slot]%100))
      G_Printf("[E0639 LINK] t=%d item=%d call=%u status=1 stage=6 parent=%u named=%d\n",
         level.time,slot,calls[slot],cod1EntityLinks[slot].parent.slot,cod1EntityLinks[slot].named);''')
setfile(k,s,s[:start]+piece+s[end:])
k='contact'
s=load(k)
head,tail=s.split('/* The unfiltered area')
head=sub(head,' m->live=0;',r''' m->live=0;
 G_Printf("[E0639 COVER] t=%d records=%u matched=%u sealed=%d pending=%d failed=%d record=%u\n",level.time,records,m->matched,m->sealed,m->pending,m->failed,m->records);''')
tail=watch(tail,10)
tail=sub(tail,'if(!touches)continue;','if(!touches)continue;E639Mark(11,i);')
tail=sub(tail,'status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);','status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);E639Mark(16,pass+1);E639Mark(17,n);')
tail=sub(tail,'    if(!notify||damage||v->kind!=25){E639Mark(',
         '    E639Mark(140,v->ref.slot+1);E639Mark(141,v->state.modelindex);E639Mark(142,(int)v->ref.generation);\n'
         '    E639Mark(143,v->kind);E639Mark(144,w->teamMask);E639Mark(145,!!damage);\n'
         '    if(!notify||damage||v->kind!=25){E639Mark(')
tail=sub(tail,'  if(!G_Cod1ContactItemRead(&ref,item)||', '''  E639Mark(170,slot+1);E639Mark(171,(int)ref.generation);E639Mark(172,(int)e->s.eType);E639Mark(173,(int)e->r.contents);
  if(!G_Cod1ContactItemRead(&ref,item)||''')
tail=sub(tail,'  if(v.kind==C1CW_IMMEDIATE_ITEM){','''  if(v.kind==C1CW_IMMEDIATE_ITEM){
   if(prepare)E639Mark(186,1);
   E639Mark(183,(int)v.nativeContents);E639Mark(184,(int)w->teamMask);''')
tail=sub(tail,'    if(v->kind==C1CW_IMMEDIATE_ITEM&&notify)continue;',
              '    if(v->kind==C1CW_IMMEDIATE_ITEM&&notify){E639Mark(185,1);continue;}')
tail=sub(tail,'if(!touches)continue;E639Mark(11,i);','''if(!touches)continue;E639Mark(11,i);
  E639Mark(187,e->s.eType);E639Mark(188,e->r.contents);E639Mark(189,e->r.bmodel);
  E639Mark(190,e->s.modelindex);E639Mark(191,e->s.modelindex2);''')
tail=sub(tail,' ok=narrow;', ' E639Mark(146,narrow);ok=narrow;')
setfile(k,s,extern+head+'/* The unfiltered area'+tail)
k='damage'
s=load(k)
t=watch(s,147)
t=sub(t,' w->pending=&c;', ' E639Mark(148,1);w->pending=&c;')
t=sub(t,' solid=trap_EntityContactCapsule(lo,hi,g_entities+v->ref.slot);',
         ' solid=trap_EntityContactCapsule(lo,hi,g_entities+v->ref.slot);E639Mark(149,solid+1);')
t=sub(t,'  c.delivering=1;', '  E639Mark(150,1);c.delivering=1;')
t=sub(t,'  c.delivering=0;', '  E639Mark(151,ok+1);c.delivering=0;')
setfile(k,s,extern+t)
k='actor_map_touch'
s=load(k)
t=watch(s,152)
t=sub(t,' return MapSessionControllerTouch(', ' E639Mark(153,1);return MapSessionControllerTouch(')
setfile(k,s,extern+t)
k='touch'
s=load(k)
t=watch(s,154)
t=sub(t,' p.actor=q->entity;', ' E639Mark(155,1);p.actor=q->entity;')
t=sub(t,'  matched=payload_deliver_guarded(', '  E639Mark(156+side,owner->slot+1);E639Mark(158+side,value.entity.slot+1);\n  matched=payload_deliver_guarded(')
t=sub(t,'  if(matched<0||r->error[0])','  E639Mark(160+side,matched+2);\n  if(matched<0||r->error[0])')
t=sub(t,' c->contact=2;', ' E639Mark(162,1);c->contact=2;')
setfile(k,s,extern+t)
k='actor_script_fields'
s=load(k)
t=sub(s,'            memcpy(copy.string,surface,length+1);\n        }\n        *out=copy;return 1;',
'''            memcpy(copy.string,surface,length+1);
        }
        E639Read(level.time,lease.entity.slot,lease.entity.generation,(unsigned)lease.serial,runtime,material,copy.type,copy.string);
        *out=copy;return 1;''')
setfile(k,s,"extern void E639Read(int,unsigned,unsigned,unsigned,int,int,int,const char*);\n"+t)
k='script_sound_notify_host'
s=load(k)
t=sub(s,' G_DPrintf("[R194] SOUND_SENT alias=%s path=%s owner=%u\\n",alias,packet.path,owner->slot);',
''' E639Alias(level.time,owner->slot,owner->generation,(unsigned long long)packet.sequence,alias);
 G_DPrintf("[R194] SOUND_SENT alias=%s path=%s owner=%u\\n",alias,packet.path,owner->slot);''')
setfile(k,s,"extern void E639Alias(int,unsigned,unsigned,unsigned long long,const char*);\n"+t)
k='map_clock_driver'
s=load(k)
t=sub(s,'    gscMapClockCall=&call;','    memset(e639Hit,0,sizeof(e639Hit));gscMapClockCall=&call;')
t=sub(t,'    gscMapClockCall=NULL;',r'''    gscMapClockCall=NULL;
    if(ok!=1||!call.claimed||memcmp(&call.seal,q,sizeof(*q)))E639Failed("clock",q->slot);
    else if(q->stage==C1MC_PREPARE&&out->found&&(q->generation<=2||q->generation%100==0))
        G_Printf("[E0639 CLOCK] t=%d frame=%u slot=%u serial=%u\n",q->now,(unsigned)q->generation,out->prepared.lease.entity.slot,(unsigned)out->prepared.lease.serial);''')
t=sub(t,'    return ok==1&&awakened>=0',r'''    G_Printf("[E0639 EVENT] t=%d slot=%u payload=%s status=%d wakes=%d\n",q->now,q->slot,value.string,ok,awakened);
    return ok==1&&awakened>=0''')
t=sub(t,'work->count>COD1_ACTOR_CAPACITY)return GscMapClockRefuse(q,"admission",error,cap);',
        'work->count>COD1_ACTOR_CAPACITY){E639Failed("frame",q->slot);return GscMapClockRefuse(q,"admission",error,cap);}')
t=sub(t,'            if(error&&cap&&error[0])return 0;',
r'''            E639Queues(q->slot);
            G_Printf("[E0639 CURRENT] t=%d cursor=%d previous=%d\n",q->now,q->slot,e639Hit[163]);
            if(error&&cap&&error[0])return 0;''')
t=sub(t,'        if(!GscVehicleSessionCurrent(c)){','        E639Queues(q->slot);\n        if(!GscVehicleSessionCurrent(c)){')
setfile(k,s,'''/* Test-only observation storage. Never consulted by gameplay. */
static int e639Hit[192];
static unsigned e639Calls[MAX_GENTITIES];
void E639Mark(unsigned site,int line){
 if(site==10&&!e639Hit[180])e639Hit[180]=line;
 if(site==186){e639Hit[186]++;return;}
 if(site==185){e639Hit[185]++;return;}
 if(site<192)e639Hit[site]=line;
}
int E639Gate(unsigned site,int part,int condition){
 if(condition&&site<192)e639Hit[site]=part;
 return condition;
}
static unsigned e639Repeat[MAX_GENTITIES];
static unsigned e639QueueCount;
static struct {unsigned slot,old,prior,serial,generation,revision;int open,done;unsigned frame;} e639Queue[COD1_ACTOR_CAPACITY];
void E639Queue(unsigned slot,unsigned old,unsigned prior,unsigned serial,unsigned generation,unsigned revision,int open,int done,unsigned frame){
 unsigned i=e639QueueCount;
 if(i>=COD1_ACTOR_CAPACITY)return;
 e639Queue[i].slot=slot;e639Queue[i].old=old;e639Queue[i].prior=prior;e639Queue[i].serial=serial;
 e639Queue[i].generation=generation;e639Queue[i].revision=revision;
 e639Queue[i].open=open;e639Queue[i].done=done;e639Queue[i].frame=frame;
 ++e639QueueCount;
}
typedef struct { int time,runtime,material,type; unsigned slot,generation,serial; char value[32]; } E639Field;
typedef struct { int time; unsigned slot,generation; unsigned long long seq; char value[128]; } E639Audio;
static E639Field e639Read[64];
static E639Audio e639Sound[64];
static unsigned e639Reads,e639Sounds,e639Overflow;
void E639Read(int now,unsigned slot,unsigned generation,unsigned serial,int runtime,int material,int type,const char*name){
 E639Field*u;
 if(e639Reads>=64||strlen(name)>=sizeof(e639Read[0].value)){e639Overflow++;return;}
 u=e639Read+e639Reads++;u->time=now;u->slot=slot;u->generation=generation;u->serial=serial;
 u->runtime=runtime;u->material=material;u->type=type;memcpy(u->value,name,strlen(name)+1);
}
void E639Alias(int now,unsigned slot,unsigned generation,unsigned long long seq,const char*name){
 E639Audio*u;
 if(e639Sounds>=64||strlen(name)>=sizeof(e639Sound[0].value)){e639Overflow++;return;}
 u=e639Sound+e639Sounds++;u->time=now;u->slot=slot;u->generation=generation;u->seq=seq;
 memcpy(u->value,name,strlen(name)+1);
}
static void E639Queues(unsigned cursor){
 for(unsigned i=0;i<e639Reads;i++){
   const E639Field*u=e639Read+i;
   G_Printf("[E0639 GROUND] t=%d cursor=%u slot=%u generation=%u serial=%u runtime=%d material=%d type=%d value=%s flushed=%d\\n",
    u->time,cursor,u->slot,u->generation,u->serial,u->runtime,u->material,u->type,u->type?u->value:"undefined",level.time);
 }
 for(unsigned i=0;i<e639Sounds;i++){
   const E639Audio*u=e639Sound+i;
   G_Printf("[E0639 ALIAS] t=%d cursor=%u slot=%u generation=%u seq=%llu alias=%s flushed=%d\\n",
    u->time,cursor,u->slot,u->generation,u->seq,u->value,level.time);
 }
 if(e639Overflow)G_Printf("[E0639 OVERFLOW] t=%d lost=%u\\n",level.time,e639Overflow);
 e639Reads=e639Sounds=e639Overflow=0;
 for(unsigned i=0;i<e639QueueCount;i++){
   G_Printf("[E0639 QUEUE] t=%d frame=%u cursor=%u slot=%u old=%u selection=%u serial=%u generation=%u revision=%u open=%d done=%d\\n",
    level.time,e639Queue[i].frame,cursor,e639Queue[i].slot,e639Queue[i].old,e639Queue[i].prior,
    e639Queue[i].serial,e639Queue[i].generation,e639Queue[i].revision,e639Queue[i].open,e639Queue[i].done);
 }
 e639QueueCount=0;
}
static void E639Replace(unsigned slot){
 if(e639Hit[165]||e639Hit[166]||e639Hit[167]||e639Hit[168]||e639Hit[169])
   G_Printf("[E0639 REPLACE] t=%d slot=%u old=%d exit=%d selected=%d registration=%d generation=%d clip=%d refusal=%d\\n",
    level.time,slot,e639Hit[165],e639Hit[166],e639Hit[167],e639Hit[168],e639Hit[169],e639Hit[15],e639Hit[164]);
}
static unsigned e639SeenItem[MAX_GENTITIES];
static int E639Item(unsigned slot,int force){
 int*c=e639Hit;
 if(!c[170]||slot>=MAX_GENTITIES)return 0;
 if(!force){
    unsigned seen=++e639SeenItem[slot];
    if(seen>4&&seen%100)return 0;
 }
 G_Printf("[E0639 ITEM] t=%d slot=%u item=%d generation=%d type=%d contents=%x index=%d weapon=%d serial=%d parent=%d named=%d model=%d revision=%d raw=%x team=%x prepared=%d filtered=%d result=%d areas=%d cause=%d first=%d final=%d\\n",
   level.time,slot,c[170]-1,c[171],c[172],(unsigned)c[173],c[174],c[175],c[176],c[177]-1,c[178],c[181],c[182],
   (unsigned)c[183],(unsigned)c[184],c[186],c[185],c[146],c[16],c[179],c[180],c[10]);
 return 1;
}
static void E639Touch(unsigned slot){
 if(e639Hit[16]||e639Hit[140]||e639Hit[147]||e639Hit[154])
  G_Printf("[E0639 TOUCH] t=%d slot=%u brush=%d model=%d generation=%d kind=%d mask=%x extra=%d capsule=%d solid=%d sending=%d actor=%d vm=%d target1=%d arg1=%d matched1=%d target2=%d arg2=%d matched2=%d done=%d returned=%d areas=%d count=%d narrow=%d fail=%d,%d,%d,%d\\n",
    level.time,slot,e639Hit[140]-1,e639Hit[141],e639Hit[142],e639Hit[143],(unsigned)e639Hit[144],
    e639Hit[145],e639Hit[148],e639Hit[149]-1,e639Hit[150],e639Hit[153],e639Hit[155],e639Hit[156]-1,
    e639Hit[158]-1,e639Hit[160]-2,e639Hit[157]-1,e639Hit[159]-1,e639Hit[161]-2,e639Hit[162],
    e639Hit[151]-1,e639Hit[16],e639Hit[17],e639Hit[146],e639Hit[10],e639Hit[147],e639Hit[152],e639Hit[154]);
}
static void E639Sight(unsigned slot){
 if(e639Hit[120]||e639Hit[33])
  G_Printf("[E0639 TARGET] t=%d slot=%u query=%d cache=%d attempts=%u back=%d status=%d raw=%d accepted=%d stored=%d stage=%d previous=%d scored=%d next=%d change=%d event=%d attackers=%d commit=%d peers=%d graph=%d after=%d due=%d\\n",
   level.time,slot,e639Hit[120],e639Hit[121],(unsigned)e639Hit[122],e639Hit[123],e639Hit[124],e639Hit[125],e639Hit[126],e639Hit[137],
   e639Hit[127],e639Hit[128]-1,e639Hit[129],e639Hit[130]-1,e639Hit[131],e639Hit[132],e639Hit[133],e639Hit[134],e639Hit[135],
   e639Hit[136],e639Hit[138]-1,e639Hit[139]);
 if(e639Hit[18]||e639Hit[33]||e639Hit[37])
  G_Printf("[E0639 VISION] t=%d slot=%u target=%d kind=%d index=%d team=%d required=%d enemy=%d favorite=%d goal=%d bones=%d parts=%d prev=%d old=%d stamp=%d last=%d visible=%d side=%d prior=%d deadline=%d result=%d failed=%d source=%d leaves=%d rows=%d\\n",
   level.time,slot,e639Hit[18]-1,e639Hit[19],e639Hit[20]-1,e639Hit[21],e639Hit[22]-1,e639Hit[23]-1,e639Hit[24]-1,e639Hit[25]-1,
   e639Hit[26],e639Hit[27],e639Hit[28],e639Hit[29],e639Hit[30],e639Hit[31],e639Hit[32],e639Hit[33],e639Hit[34],e639Hit[35],
   e639Hit[36]-1,e639Hit[37],e639Hit[38],e639Hit[39],e639Hit[40]);
}
void E639Command(int reply,unsigned slot,unsigned method,int argc,int disposition,int valid,unsigned index,uint64_t serial,int tag){
 unsigned n=(unsigned)e639Hit[80];
 if(!reply){++n;e639Hit[80]=(int)n;}
 if(!n||n>4)return;
 int*p=e639Hit+84+(n-1)*9;
 p[0]=(int)slot;p[1]=(int)method;p[2]=argc;
 if(reply){p[3]=1;p[4]=disposition;p[5]=valid;p[6]=(int)index;p[7]=(int)serial;p[8]=tag;}
}
static void E639Commands(unsigned slot){
 for(int i=0;i<e639Hit[80]&&i<4;++i){
  const int*p=e639Hit+84+i*9;
  G_Printf("[E0639 METHOD] t=%d slot=%u i=%d count=%d target=%d command=%d argc=%d returned=%d disposition=%d valid=%d at=%d serial=%d tag=%d started=%d vm=%d fail=%d\\n",
    level.time,slot,i+1,e639Hit[80],p[0],p[1],p[2],p[3],p[4],p[5],p[6],p[7],p[8],e639Hit[81],e639Hit[82],e639Hit[83]);
 }
}
static void E639Wake(unsigned slot){
 E639Commands(slot);
 if(e639Hit[41]||e639Hit[42]||e639Hit[43]||e639Hit[45]||e639Hit[66]||e639Hit[74]||e639Hit[64]==1){
  G_Printf("[E0639 WAKE] t=%d slot=%u check=%d closed=%d note=%d accepted=%d round=%d from=%d,%d,%d,%d,%d,%d,%d ran=%d owner=%d to=%d,%d,%d,%d,%d,%d,%d cancelled=%d changed=%d result=%d steps=%d\\n",
    level.time,slot,e639Hit[41],e639Hit[42],e639Hit[43]-1,e639Hit[44],e639Hit[45],
    e639Hit[46],e639Hit[47],e639Hit[48],e639Hit[49],e639Hit[50],e639Hit[51],e639Hit[52],e639Hit[53],e639Hit[54],
    e639Hit[55],e639Hit[56],e639Hit[57],e639Hit[58],e639Hit[59],e639Hit[60],e639Hit[61],e639Hit[62],e639Hit[63],e639Hit[64]-1,e639Hit[65]);
  if(e639Hit[66]||e639Hit[74])G_Printf("[E0639 APPLY] t=%d slot=%u methodOwner=%d method=%d argc=%d relink=%d parts=%d extra=%d serial=%d change=%d applyOwner=%d old=%d new=%d owned=%d models=%d attachments=%d\\n",
    level.time,slot,e639Hit[66]-1,e639Hit[67],e639Hit[68],e639Hit[69],e639Hit[70],e639Hit[71],e639Hit[72],e639Hit[73],
    e639Hit[74]-1,e639Hit[75],e639Hit[76],e639Hit[77],e639Hit[78],e639Hit[79]);
 }
}
static void E639Failed(const char*phase,unsigned slot){
 E639Wake(slot);E639Sight(slot);E639Item(slot,1);E639Touch(slot);E639Replace(slot);
 G_Printf("[E0639 FAIL] t=%d phase=%s slot=%u scan=%d guard=%d clock=%d select=%d start=%d phase6=%d update=%d link=%d finish=%d clear=%d contacts=%d near=%d init=%d current=%d tail=%d a=%d b=%d c=%d first=%d type=%d bits=%x bmodel=%d model=%d secondary=%d\\n",
  level.time,phase,slot,e639Hit[0],e639Hit[1],e639Hit[2],e639Hit[3],e639Hit[4],e639Hit[5],e639Hit[6],e639Hit[7],
  e639Hit[8],e639Hit[9],e639Hit[10],e639Hit[11],e639Hit[12],e639Hit[13],e639Hit[14],e639Hit[15],e639Hit[16],e639Hit[17],e639Hit[180],e639Hit[187],(unsigned)e639Hit[188],e639Hit[189],e639Hit[190],e639Hit[191]);
}
'''+t)
k='map_controller_frame'
s=load(k)
t=sub(s,'  int ready=G_Cod1MapControllerReady','  memset(e639Hit,0,sizeof(e639Hit));int ready=G_Cod1MapControllerReady')
t=sub(t,'  if(ready<0)return 0;','  if(ready<0){E639Failed("ready",row.lease.entity.slot);return 0;}')
t=sub(t,'!run.main_status)return 0;',r'''!run.main_status){E639Failed("prefix",row.lease.entity.slot);return 0;}
   if(row.lease.entity.slot<MAX_GENTITIES){
     unsigned calls=++e639Calls[row.lease.entity.slot];
     E639Wake(row.lease.entity.slot);E639Replace(row.lease.entity.slot);
     if(run.source_changed)e639Repeat[row.lease.entity.slot]=calls+1;
     int withItem=E639Item(row.lease.entity.slot,0);
     if(withItem||calls<=2||calls%20==0||run.source_changed||e639Hit[160]>2||e639Hit[161]>2)E639Touch(row.lease.entity.slot);
     if(withItem||calls<=2||calls%20==0||run.source_changed||(run.frontier!=3&&run.frontier!=5)||e639Hit[131]||e639Hit[132]||e639Hit[35]!=e639Hit[139])E639Sight(row.lease.entity.slot);
     if(withItem||calls==1||calls==e639Repeat[row.lease.entity.slot]||calls%20==0||run.source_changed||(run.frontier!=3&&run.frontier!=5))
      G_Printf("[E0639 CONTROL] t=%d frame=%u slot=%u serial=%u call=%u change=%d selection=%u task=%u receipt=%u frontier=%d present=%d leaf=%d\n",
        now,(unsigned)c->q.generation,row.lease.entity.slot,(unsigned)row.lease.serial,calls,run.source_changed,(unsigned)run.selection_serial,
        (unsigned)run.task_serial,(unsigned)run.main_receipt,run.frontier,run.record_present,e639Hit[15]);
   }''')
setfile(k,s,t)
import runpy
x=runpy.run_path(str(where/'x01.py'),run_name='verify')
clock=x['CLOCK']
loco=x['LOCO']
assert changes[clock][0][1]==(w.parent/'iteration-0637/candidate-src'/clock).read_text('utf-8-sig')
extra=x['plan'](w.parent/'iteration-0637/candidate-src')['edits']
assert loco not in changes
for key,pair in extra.items():
    before,after=[v.replace('\r\n','\n') for v in pair[0]]
    if key==clock:
        assert before==changes[key][0][1]
        changes[key][0][1]=after
    else:
        assert before==(parent/'candidate-src'/key).read_text('utf-8-sig')
        changes[key]=[[before,after]]
k='entity_delete_transaction'
s=load(k)
t=s
def mark(line,phase,extra=''):
    global t
    t=sub(t,line,line+r'''
    G_Printf("[E0641 R204] t=%d slot=%u birth=%u phase='''+phase+extra.split('|')[0]+r'''\n",level.time,(unsigned)request.entity.slot,(unsigned)request.entity.generation'''+(extra.split('|')[1] if extra else '')+');')
mark('request=*input;api=*services;','request',' epoch=%llu|,(unsigned long long)request.entity.epoch')
mark('        scriptItem=1;','capture',' parent=%u parentBirth=%u parentEpoch=%llu linked=%d|,(unsigned)item.link.parent.slot,(unsigned)item.link.parent.generation,(unsigned long long)item.link.parent.epoch,g_entities[request.entity.slot].r.linked')
mark('attempt->notified=1;','death')
mark('cod1DeleteFreeFence.active=1;cod1DeleteFreeFence.isActor=isActor;','validated')
mark('G_FreeEntity(&g_entities[request.entity.slot]);','free',' stage=%d live=%d linked=%d|,cod1DeleteFreeFence.stage,g_entities[request.entity.slot].inuse,g_entities[request.entity.slot].r.linked')
mark('attempt->retired=1;','retired')
mark('    ok=1;\ndone:','result',' ok=%d item=%d|,ok,scriptItem')
mark('refuse:','refused')
t=sub(t,'++cod1DeleteFreeFence.stage;',r'''++cod1DeleteFreeFence.stage;
        G_Printf("[E0641 R204] t=%d slot=%u birth=%u phase=guard stage=%d linked=%d\n",level.time,(unsigned)entity->slot,(unsigned)entity->generation,cod1DeleteFreeFence.stage,g_entities[entity->slot].r.linked);''')
setfile(k,s,t)
for rows in changes.values():rows[0][1]=rows[0][1].replace('E0639','E0641').replace('E639','E641').replace('e639','e641')
buf=(json.dumps({'new':[],'edits':changes},sort_keys=True,indent=1)+'\n').encode()
p=w/'edits.json'
if not p.exists() and __name__!='verify':p.write_bytes(buf)
assert p.read_bytes()==buf
print('observations',len(changes),pin(buf))
