from pathlib import Path
import json,re,hashlib,sys
w=Path('build/native-game-runtime/iteration-0629')
ev=Path('docs/optimization/native-game-runtime/evidence')
parent=w.parent/'iteration-0628'
root=parent/'candidate-src/src/game'
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def old(n,k):
    folder=ev/f'iteration-{n:04d}'
    b=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==read(folder/'MANIFEST.json')['files'][k]
    return json.loads(b)
proof=old(628,'BUILD_INPUTS.json')
assert proof==read(parent/'BUILD_INPUTS.json') and proof['experiment']=='E0630'
assert proof['source']['after']['sha256']=='02096537c7f14fbd5a5f9cbed6ccef7a1bfee3546a98300d826de1a8b4ded676'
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
extern='extern void E631Mark(unsigned,int);\nextern int E631Gate(unsigned,int,int);\n'

def watch(s,site):
    def marker(m):
        return '{E631Mark(%d,%d);%s}'%(site,1+s.count('\n',0,m.start()),m.group())
    return re.sub(r'return (?:-1|0);|goto (?:done|fail);',marker,s)
def gate(s,key,end,site):
    start=s.index(key)
    stop=s.index(end,start)
    parts=s[start:stop].split('||')
    assert all(x.count('(')==x.count(')')for x in parts),parts
    return s[:start]+'||'.join('E631Gate(%d,%d,!!(%s))'%(site,n,p)for n,p in enumerate(parts,1))+s[stop:]
for site,role in enumerate(('clock','select','record','step','update','record_link','finish','finish_commit'),2):
    k='actor_map_'+role
    original=load(k)
    coded=watch(original,site)
    if site==2:
        coded=sub(coded,'owner=cod1Actors[i].owner;','E631Mark(0,slot);owner=cod1Actors[i].owner;')
        coded=gate(coded,'i>=COD1_ACTOR_CAPACITY||!o->owner.identity','){E631Mark(2,50);',1)
        coded=gate(coded,'!m->initialized||!m->entered','){E631Mark(2,63);',13)
    if site==4:
        coded=sub(coded,'n=o->q.animation.ordinal;','n=o->q.animation.ordinal;E631Mark(15,n);')
    if site==5:
        coded=gate(coded,'!a->dobj.present||a->dobj.busy','){E631Mark(5,49);',41)
    if site==6:
        coded=gate(coded,'o->kind!=C1CTRL_UPDATE||o->inputBytes','){E631Mark(6,17);',42)
    setfile(k,original,extern+coded)
k='actor_scripted_controller'
s=load(k)
start=s.rindex('static int ActorControllerNormalUpdate(')
setfile(k,s,extern+s[:start]+watch(s[start:],14))
k='actor_spawn_sight'
s=load(k)
t=sub(s,' if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||',
''' if(update){E631Mark(18,t->entity.slot+1);E631Mark(19,t->kind);E631Mark(20,j+1);E631Mark(21,p->team);}
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(t)||''')
t=sub(t,' if(required<0)goto done;',r''' if(update){
  E631Mark(22,required+1);E631Mark(23,enemy+1);E631Mark(24,favorite+1);E631Mark(25,goal+1);
  E631Mark(26,o->actor.dobj.summary.boneCount);E631Mark(27,o->actor.modelComposition.descriptorCount);
  E631Mark(28,o->actor.observations.row[j].word[2]);E631Mark(29,o->actor.observations.row[j].word[6]);
 }
 if(required<0)goto done;''')
t=sub(t,' if(update)ActorMapSightMirror(update,a,j,goal);',r''' if(update){
  ActorMapSightMirror(update,a,j,goal);
  E631Mark(30,a->observations.row[j].word[2]);E631Mark(31,a->observations.row[j].word[6]);
  E631Mark(32,a->observations.row[j].word[0]&255);E631Mark(137,a->observations.row[j].word[4]);
 }''')
setfile(k,s,extern+t)
k='actor_point_sight'
s=load(k)
t=sub(s,' status=trap_Cod1SpatialPointSight(&sent,previous,&result);',
''' E631Mark(120,1);E631Mark(121,previous);E631Mark(122,(int)a->nativeVisibilityQueriesF0);
 status=trap_Cod1SpatialPointSight(&sent,previous,&result);
 E631Mark(123,1);E631Mark(124,status);E631Mark(125,result);''')
t=sub(t,' memcpy(hit,&result,sizeof(*hit));',' E631Mark(126,1);memcpy(hit,&result,sizeof(*hit));')
setfile(k,s,extern+t)
k='actor_threat_update'
s=load(k)
t=watch(s,127)
t=sub(t,' if(!s->enemy.epoch)return ActorThreatFresh(l,team,opponent);',
''' E631Mark(128,s->enemy.epoch?s->enemy.slot+1:0);
 if(!s->enemy.epoch)return ActorThreatFresh(l,team,opponent);''')
t=sub(t,' if(notify&&!ActorThreatAudience(l,&prior,team,&relay))',
''' E631Mark(129,1);E631Mark(130,best.target.serial?best.target.entity.slot+1:0);
 E631Mark(131,change);E631Mark(132,notify);E631Mark(133,old->nativeAttackers3c);
 if(notify&&!ActorThreatAudience(l,&prior,team,&relay))''')
t=sub(t,' if(change)a->nativeThreatCount7c8=0;',
''' E631Mark(134,1);E631Mark(135,relay.count);
 if(change)a->nativeThreatCount7c8=0;''')
setfile(k,s,extern+t)
k='actor_observation'
s=load(k)
t=sub(s,'   if(displacement<4096.0)return 0;','   if(displacement<4096.0){E631Mark(136,1);return 0;}')
setfile(k,s,extern+t)
k='actor_map_perception'
s=load(k)
t=sub(s,' if(!ActorThreatUpdate(l,team,opponent))return 0;',r''' E631Mark(33,team);E631Mark(34,cod1Sentients[l->sentientIndex].enemy.epoch?1:0);
 E631Mark(35,cod1Sentients[l->sentientIndex].nativeEnemyDeadline38);
 if(!ActorThreatUpdate(l,team,opponent))return 0;
 E631Mark(138,cod1Sentients[l->sentientIndex].enemy.epoch?cod1Sentients[l->sentientIndex].enemy.slot+1:0);
 E631Mark(139,cod1Sentients[l->sentientIndex].nativeEnemyDeadline38);
 E631Mark(36,cod1Sentients[l->sentientIndex].enemy.epoch?2:1);''')
setfile(k,s,extern+t)
k='actor_map_sight_pose'
s=load(k)
t=watch(s,37)
t=sub(t,'   pose->leaf=(int)bank.count;',r'''   E631Mark(38,i);
   pose->leaf=(int)bank.count;''')
t=sub(t,' *bones=bank.bones;return 1;',r''' E631Mark(39,bank.count);E631Mark(40,count);
 *bones=bank.bones;return 1;''')
setfile(k,s,extern+t)
k='actor_controller_animation'
s=load(k)
t=sub(s,' ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);',
''' E631Mark(43,note->entity.slot+1);
 ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);
 E631Mark(44,ok);''')
t=sub(t,'   ran=ActorMapMethodRun(o);',
'''   {
    const unsigned i=o->lease.actorIndex;
    const cod1ActorRecord_t*a=cod1Actors+i;
    E631Mark(45,iterations);
    E631Mark(46,(int)o->dobj.summary.topologySerial);
    E631Mark(47,a->modelComposition.descriptorCount);
    E631Mark(48,a->registeredAttachments.count);
    E631Mark(49,a->dobj.summary.boneCount);
    E631Mark(50,a->assignedModel.registration.modelIndex);
    E631Mark(51,cod1FaceFrames[i].open);
    E631Mark(52,cod1FaceFrames[i].done);
    ran=ActorMapMethodRun(o);
    E631Mark(53,ran);
    if(ActorLeaseValid(&o->lease)){
    E631Mark(54,1);
    E631Mark(55,(int)a->dobj.summary.topologySerial);
    E631Mark(56,a->modelComposition.descriptorCount);
    E631Mark(57,a->registeredAttachments.count);
    E631Mark(58,a->dobj.summary.boneCount);
    E631Mark(59,a->assignedModel.registration.modelIndex);
    E631Mark(60,cod1FaceFrames[i].open);
    E631Mark(61,cod1FaceFrames[i].done);
    E631Mark(62,o->cancelled);
    E631Mark(63,!!memcmp(&o->dobj,&a->dobj,sizeof(a->dobj)));
    }
   }''')
t=sub(t,'done:memset(o,0,sizeof(*o));','done:E631Mark(64,ok+1);E631Mark(65,iterations);memset(o,0,sizeof(*o));')
setfile(k,s,extern+t)
k='actor_model_methods'
s=load(k)
t=sub(s,'    if(!ActorApplyModel(&base,&composition,&attachments,relink,&assigned,error,size,1))goto done;',
'''    E631Mark(66,lease.entity.slot+1);E631Mark(67,method);E631Mark(68,argc);E631Mark(69,relink);
    E631Mark(70,composition.descriptorCount);E631Mark(71,attachments.count);
    if(!ActorApplyModel(&base,&composition,&attachments,relink,&assigned,error,size,1))goto done;
    E631Mark(72,(int)assigned.topology.topologySerial);''')
t=sub(t,'            if(!ActorApplyModel(&base,&composition,&attachments,0,&assigned,error,size,1))goto done;',
'''            E631Mark(66,lease.entity.slot+1);E631Mark(67,method);E631Mark(68,argc);E631Mark(69,0);
            E631Mark(70,composition.descriptorCount);E631Mark(71,attachments.count);
            if(!ActorApplyModel(&base,&composition,&attachments,0,&assigned,error,size,1))goto done;
            E631Mark(72,(int)assigned.topology.topologySerial);''')
t=sub(t,'    if(completed){*out=result;return (int)result.disposition;}','    if(completed){E631Mark(73,result.mutation);*out=result;return (int)result.disposition;}')
setfile(k,s,extern+t)
k='actor_model_apply'
s=load(k)
t=sub(s,'        a->registeredAttachments=attachments;',
'''        a->registeredAttachments=attachments;
        E631Mark(74,lease.entity.slot+1);E631Mark(75,(int)previousSerial);E631Mark(76,(int)result.topology.topologySerial);
        E631Mark(77,methodOwned);E631Mark(78,composition.descriptorCount);E631Mark(79,attachments.count);''')
setfile(k,s,extern+t)
k='actor_map_attachment'
s=load(k)
t=sub(s,' if(!w||w->before||memcmp(l,&o->lease,sizeof(*l))||!ActorMapMethodFrame(o,w)||',
''' E631Command(0,ref->slot,method,argc,0,0,0,0,0);
 if(!w||w->before||memcmp(l,&o->lease,sizeof(*l))||!ActorMapMethodFrame(o,w)||''')
t=sub(t,' w->before=p;',' w->before=p;E631Mark(81,1);')
t=sub(t,' if(ok)ActorMapMethodCapture(w,a);',
''' E631Command(1,ref->slot,method,argc,disposition,ok,
   result->descriptorIndex,result->assigned.topology.topologySerial,
   argc>1?(!Q_stricmp(result->parameterText[1],"tag_weapon_right")?1:!Q_stricmp(result->parameterText[1],"tag_weapon_left")?2:3):0);
 if(ok)ActorMapMethodCapture(w,a);''')
t=sub(t,' if(ran!=1||w.before||!ActorMapMethodFrame(o,&w)||!ActorMapMethodSame(&w,cod1Actors+o->lease.actorIndex))ran=0;',
''' E631Mark(82,ran);
 if(ran!=1||w.before||!ActorMapMethodFrame(o,&w)||!ActorMapMethodSame(&w,cod1Actors+o->lease.actorIndex))ran=0;''')
t=watch(t,83)
setfile(k,s,extern+'extern void E631Command(int,unsigned,unsigned,int,int,int,unsigned,uint64_t,int);\n'+t)
k='contact'
s=load(k)
head,tail=s.split('/* The unfiltered area')
head=sub(head,' m->live=0;',r''' m->live=0;
 G_Printf("[E0631 COVER] t=%d records=%u matched=%u sealed=%d pending=%d failed=%d record=%u\n",level.time,records,m->matched,m->sealed,m->pending,m->failed,m->records);''')
tail=watch(tail,10)
tail=sub(tail,'if(!touches)continue;','if(!touches)continue;E631Mark(11,i);')
tail=sub(tail,'status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);','status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);E631Mark(16,pass+1);E631Mark(17,n);')
tail=sub(tail,'    if(!notify||damage||v->kind!=25){E631Mark(',
         '    E631Mark(140,v->ref.slot+1);E631Mark(141,v->state.modelindex);E631Mark(142,(int)v->ref.generation);\n'
         '    E631Mark(143,v->kind);E631Mark(144,w->teamMask);E631Mark(145,!!damage);\n'
         '    if(!notify||damage||v->kind!=25){E631Mark(')
tail=sub(tail,' ok=narrow;', ' E631Mark(146,narrow);ok=narrow;')
setfile(k,s,extern+head+'/* The unfiltered area'+tail)
k='damage'
s=load(k)
t=watch(s,147)
t=sub(t,' w->pending=&c;', ' E631Mark(148,1);w->pending=&c;')
t=sub(t,' solid=trap_EntityContactCapsule(lo,hi,g_entities+v->ref.slot);',
         ' solid=trap_EntityContactCapsule(lo,hi,g_entities+v->ref.slot);E631Mark(149,solid+1);')
t=sub(t,'  c.delivering=1;', '  E631Mark(150,1);c.delivering=1;')
t=sub(t,'  c.delivering=0;', '  E631Mark(151,ok+1);c.delivering=0;')
setfile(k,s,extern+t)
k='actor_map_touch'
s=load(k)
t=watch(s,152)
t=sub(t,' return MapSessionControllerTouch(', ' E631Mark(153,1);return MapSessionControllerTouch(')
setfile(k,s,extern+t)
k='touch'
s=load(k)
t=watch(s,154)
t=sub(t,' p.actor=q->entity;', ' E631Mark(155,1);p.actor=q->entity;')
t=sub(t,'  matched=payload_deliver_guarded(', '  E631Mark(156+side,owner->slot+1);E631Mark(158+side,value.entity.slot+1);\n  matched=payload_deliver_guarded(')
t=sub(t,'  if(matched<0||r->error[0])','  E631Mark(160+side,matched+2);\n  if(matched<0||r->error[0])')
t=sub(t,' c->contact=2;', ' E631Mark(162,1);c->contact=2;')
setfile(k,s,extern+t)
k='map_clock_driver'
s=load(k)
t=sub(s,'    gscMapClockCall=&call;','    memset(e631Hit,0,sizeof(e631Hit));gscMapClockCall=&call;')
t=sub(t,'    gscMapClockCall=NULL;',r'''    gscMapClockCall=NULL;
    if(ok!=1||!call.claimed||memcmp(&call.seal,q,sizeof(*q)))E631Failed("clock",q->slot);
    else if(q->stage==C1MC_PREPARE&&out->found&&(q->generation<=2||q->generation%100==0))
        G_Printf("[E0631 CLOCK] t=%d frame=%u slot=%u serial=%u\n",q->now,(unsigned)q->generation,out->prepared.lease.entity.slot,(unsigned)out->prepared.lease.serial);''')
t=sub(t,'    return ok==1&&awakened>=0',r'''    G_Printf("[E0631 EVENT] t=%d slot=%u payload=%s status=%d wakes=%d\n",q->now,q->slot,value.string,ok,awakened);
    return ok==1&&awakened>=0''')
t=sub(t,'work->count>COD1_ACTOR_CAPACITY)return 0;','work->count>COD1_ACTOR_CAPACITY){E631Failed("frame",q->slot);return 0;}')
setfile(k,s,'''/* Test-only observation storage. Never consulted by gameplay. */
static int e631Hit[163];
static unsigned e631Calls[MAX_GENTITIES];
void E631Mark(unsigned site,int line){
 if(site<163)e631Hit[site]=line;
}
int E631Gate(unsigned site,int part,int condition){
 if(condition&&site<163)e631Hit[site]=part;
 return condition;
}
static void E631Touch(unsigned slot){
 if(e631Hit[16]||e631Hit[140]||e631Hit[147]||e631Hit[154])
  G_Printf("[E0631 TOUCH] t=%d slot=%u brush=%d model=%d generation=%d kind=%d mask=%x extra=%d capsule=%d solid=%d sending=%d actor=%d vm=%d target1=%d arg1=%d matched1=%d target2=%d arg2=%d matched2=%d done=%d returned=%d areas=%d count=%d narrow=%d fail=%d,%d,%d,%d\\n",
    level.time,slot,e631Hit[140]-1,e631Hit[141],e631Hit[142],e631Hit[143],(unsigned)e631Hit[144],
    e631Hit[145],e631Hit[148],e631Hit[149]-1,e631Hit[150],e631Hit[153],e631Hit[155],e631Hit[156]-1,
    e631Hit[158]-1,e631Hit[160]-2,e631Hit[157]-1,e631Hit[159]-1,e631Hit[161]-2,e631Hit[162],
    e631Hit[151]-1,e631Hit[16],e631Hit[17],e631Hit[146],e631Hit[10],e631Hit[147],e631Hit[152],e631Hit[154]);
}
static void E631Sight(unsigned slot){
 if(e631Hit[120]||e631Hit[33])
  G_Printf("[E0631 TARGET] t=%d slot=%u query=%d cache=%d attempts=%u back=%d status=%d raw=%d accepted=%d stored=%d stage=%d previous=%d scored=%d next=%d change=%d event=%d attackers=%d commit=%d peers=%d graph=%d after=%d due=%d\\n",
   level.time,slot,e631Hit[120],e631Hit[121],(unsigned)e631Hit[122],e631Hit[123],e631Hit[124],e631Hit[125],e631Hit[126],e631Hit[137],
   e631Hit[127],e631Hit[128]-1,e631Hit[129],e631Hit[130]-1,e631Hit[131],e631Hit[132],e631Hit[133],e631Hit[134],e631Hit[135],
   e631Hit[136],e631Hit[138]-1,e631Hit[139]);
 if(e631Hit[18]||e631Hit[33]||e631Hit[37])
  G_Printf("[E0631 VISION] t=%d slot=%u target=%d kind=%d index=%d team=%d required=%d enemy=%d favorite=%d goal=%d bones=%d parts=%d prev=%d old=%d stamp=%d last=%d visible=%d side=%d prior=%d deadline=%d result=%d failed=%d source=%d leaves=%d rows=%d\\n",
   level.time,slot,e631Hit[18]-1,e631Hit[19],e631Hit[20]-1,e631Hit[21],e631Hit[22]-1,e631Hit[23]-1,e631Hit[24]-1,e631Hit[25]-1,
   e631Hit[26],e631Hit[27],e631Hit[28],e631Hit[29],e631Hit[30],e631Hit[31],e631Hit[32],e631Hit[33],e631Hit[34],e631Hit[35],
   e631Hit[36]-1,e631Hit[37],e631Hit[38],e631Hit[39],e631Hit[40]);
}
void E631Command(int reply,unsigned slot,unsigned method,int argc,int disposition,int valid,unsigned index,uint64_t serial,int tag){
 unsigned n=(unsigned)e631Hit[80];
 if(!reply){++n;e631Hit[80]=(int)n;}
 if(!n||n>4)return;
 int*p=e631Hit+84+(n-1)*9;
 p[0]=(int)slot;p[1]=(int)method;p[2]=argc;
 if(reply){p[3]=1;p[4]=disposition;p[5]=valid;p[6]=(int)index;p[7]=(int)serial;p[8]=tag;}
}
static void E631Commands(unsigned slot){
 for(int i=0;i<e631Hit[80]&&i<4;++i){
  const int*p=e631Hit+84+i*9;
  G_Printf("[E0631 METHOD] t=%d slot=%u i=%d count=%d target=%d command=%d argc=%d returned=%d disposition=%d valid=%d at=%d serial=%d tag=%d started=%d vm=%d fail=%d\\n",
    level.time,slot,i+1,e631Hit[80],p[0],p[1],p[2],p[3],p[4],p[5],p[6],p[7],p[8],e631Hit[81],e631Hit[82],e631Hit[83]);
 }
}
static void E631Wake(unsigned slot){
 E631Commands(slot);
 if(e631Hit[41]||e631Hit[42]||e631Hit[43]||e631Hit[45]||e631Hit[66]||e631Hit[74]||e631Hit[64]==1){
  G_Printf("[E0631 WAKE] t=%d slot=%u check=%d closed=%d note=%d accepted=%d round=%d from=%d,%d,%d,%d,%d,%d,%d ran=%d owner=%d to=%d,%d,%d,%d,%d,%d,%d cancelled=%d changed=%d result=%d steps=%d\\n",
    level.time,slot,e631Hit[41],e631Hit[42],e631Hit[43]-1,e631Hit[44],e631Hit[45],
    e631Hit[46],e631Hit[47],e631Hit[48],e631Hit[49],e631Hit[50],e631Hit[51],e631Hit[52],e631Hit[53],e631Hit[54],
    e631Hit[55],e631Hit[56],e631Hit[57],e631Hit[58],e631Hit[59],e631Hit[60],e631Hit[61],e631Hit[62],e631Hit[63],e631Hit[64]-1,e631Hit[65]);
  if(e631Hit[66]||e631Hit[74])G_Printf("[E0631 APPLY] t=%d slot=%u methodOwner=%d method=%d argc=%d relink=%d parts=%d extra=%d serial=%d change=%d applyOwner=%d old=%d new=%d owned=%d models=%d attachments=%d\\n",
    level.time,slot,e631Hit[66]-1,e631Hit[67],e631Hit[68],e631Hit[69],e631Hit[70],e631Hit[71],e631Hit[72],e631Hit[73],
    e631Hit[74]-1,e631Hit[75],e631Hit[76],e631Hit[77],e631Hit[78],e631Hit[79]);
 }
}
static void E631Failed(const char*phase,unsigned slot){
 E631Wake(slot);E631Sight(slot);E631Touch(slot);
 G_Printf("[E0631 FAIL] t=%d phase=%s slot=%u scan=%d guard=%d clock=%d select=%d start=%d phase6=%d update=%d link=%d finish=%d clear=%d contacts=%d near=%d init=%d current=%d tail=%d a=%d b=%d c=%d\\n",
  level.time,phase,slot,e631Hit[0],e631Hit[1],e631Hit[2],e631Hit[3],e631Hit[4],e631Hit[5],e631Hit[6],e631Hit[7],
  e631Hit[8],e631Hit[9],e631Hit[10],e631Hit[11],e631Hit[12],e631Hit[13],e631Hit[14],e631Hit[15],e631Hit[16],e631Hit[17]);
}
'''+t)
k='map_controller_frame'
s=load(k)
t=sub(s,'  int ready=G_Cod1MapControllerReady','  memset(e631Hit,0,sizeof(e631Hit));int ready=G_Cod1MapControllerReady')
t=sub(t,'  if(ready<0)return 0;','  if(ready<0){E631Failed("ready",row.lease.entity.slot);return 0;}')
t=sub(t,'!run.main_status)return 0;',r'''!run.main_status){E631Failed("prefix",row.lease.entity.slot);return 0;}
   if(row.lease.entity.slot<MAX_GENTITIES){
     unsigned calls=++e631Calls[row.lease.entity.slot];
     E631Wake(row.lease.entity.slot);
     if(calls<=2||calls%20==0||run.source_changed||e631Hit[160]>2||e631Hit[161]>2)E631Touch(row.lease.entity.slot);
     if(calls<=2||calls%20==0||run.source_changed||(run.frontier!=3&&run.frontier!=5)||e631Hit[131]||e631Hit[132]||e631Hit[35]!=e631Hit[139])E631Sight(row.lease.entity.slot);
     if(calls==1||calls%20==0||run.source_changed||(run.frontier!=3&&run.frontier!=5))
      G_Printf("[E0631 CONTROL] t=%d frame=%u slot=%u serial=%u call=%u change=%d selection=%u task=%u receipt=%u frontier=%d present=%d leaf=%d\n",
        now,(unsigned)c->q.generation,row.lease.entity.slot,(unsigned)row.lease.serial,calls,run.source_changed,(unsigned)run.selection_serial,
        (unsigned)run.task_serial,(unsigned)run.main_receipt,run.frontier,run.record_present,e631Hit[15]);
   }''')
setfile(k,s,t)
buf=(json.dumps({'new':[],'edits':changes},sort_keys=True,indent=1)+'\n').encode()
p=w/'edits.json'
if not p.exists() and __name__!='verify':p.write_bytes(buf)
assert p.read_bytes()==buf
print('observations',len(changes),pin(buf))
