from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0573')
prev=w.parent/'iteration-0572'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0572/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0574' and b['source']['after']['sha256']=='4515dcfc211daed33452b3a9a7166f0e47e211b3dbf1420bb6fcd3be897a230a'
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
assert aggregate(before)==b['source']['after'] and len(before)==1940
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
edit('src/game/g_main.c',
 ("vmCvar_t g_cod1AIDebugThreat,g_cod1AIDisableSpawn;",
  "vmCvar_t g_cod1AIDebugThreat,g_cod1AIDisableSpawn;\nvmCvar_t g_cod1PlayerNearAccuracy,g_cod1PlayerNearRange,g_cod1PlayerFarAccuracy,g_cod1PlayerFarRange;"),
 ("\t{ &g_cod1AIDebugThreat, \"ai_debugThreat\", \"0\", CVAR_CHEAT, 0, qfalse },",
  "\t{ &g_cod1AIDebugThreat, \"ai_debugThreat\", \"0\", CVAR_CHEAT, 0, qfalse },\n\t{ &g_cod1PlayerNearAccuracy, \"ai_playerNearAccuracy\", \"0.5\", 0, 0, qfalse },\n\t{ &g_cod1PlayerNearRange, \"ai_playerNearRange\", \"800\", 0, 0, qfalse },\n\t{ &g_cod1PlayerFarAccuracy, \"ai_playerFarAccuracy\", \"0.1\", 0, 0, qfalse },\n\t{ &g_cod1PlayerFarRange, \"ai_playerFarRange\", \"2000\", 0, 0, qfalse },"))
edit(h+'g_cod1_actor_registry.inc',
 ("int32_t nativeEnemyDeadline38;",
  "int32_t nativeEnemyDeadline38;\n    /* Sentient +3C. One reference per owner, cleared on retirement. */\n    uint32_t nativeAttackers3c;"),
 ("static void ActorRetireSentient( uint32_t index ) {",
  "static void ActorThreatRelease(cod1SentientRecord_t*,cod1SentientRecord_t*);\nstatic void ActorRetireSentient( uint32_t index ) {"),
 ("if(i==index || other->activation<0)continue;",
  "if(i==index || other->activation<0)continue;\n        ActorThreatRelease(s,other);"))
edit(h+'g_cod1_actor_observation.inc',
 ("static int ActorSpawnNative6BA60(",
  "/* GAME 6B6B0, fresh observer. The signed DWORD arithmetic wraps before\n * comparison. Never depend on a C signed overflow or an unsigned promotion. */\n#include \"../bg_cod1_weapondef.h\"\nextern vmCvar_t g_cod1PlayerNearAccuracy,g_cod1PlayerNearRange,\n                 g_cod1PlayerFarAccuracy,g_cod1PlayerFarRange;\nstatic int32_t ActorThreatSigned(uint32_t n){\n int32_t v;memcpy(&v,&n,4);return v;\n}\n/* 6B650 stores the parabola as float, then adds 2^-30 before nearest\n * integer conversion. Exact half-integers round upward. */\nstatic int ActorThreatDistance(float distance){\n double d;\n float v;\n if(distance>=2000.0f)return 0;\n d=2000.0-distance;v=(float)((d*d)*0.0012499999720603228);\n return (int)((double)v+0.5+0.000000000931322574615478515625);\n}\n/* 56F80 resolves the Actor's +EE text through the live registry. 55BD0\n * reads the two type-6 metadata fields. The player branch instead uses\n * the four per-frame vmCvar floats registered by GAME. No I/O here. */\nstatic int ActorThreatCurve(const cod1ActorLease_t*l,float distance,double*out){\n float nearValue,farValue;\n double fraction;\n if(l->kind==COD1_ACTOR_LEASE_PLAYER){\n  float low=g_cod1PlayerNearAccuracy.value,high=g_cod1PlayerFarAccuracy.value;\n  nearValue=g_cod1PlayerNearRange.value;farValue=g_cod1PlayerFarRange.value;\n  if(!isfinite(low)||!isfinite(high)||!isfinite(nearValue)||!isfinite(farValue))return 0;\n  if(distance<nearValue)*out=(double)low*5.0;\n  else if(distance>farValue)*out=(double)high*5.0;\n  else{\n   if(nearValue==farValue)return 0;\n   fraction=((double)distance-nearValue)/((double)farValue-nearValue);\n   *out=(fraction*((double)high-low)+low)*5.0;\n  }\n }else{\n  const cod1ActorScriptStrings_t*s=&cod1Actors[l->actorIndex].scriptStrings;\n  const cwDef_t*def;\n  const float scale=cod1Sentients[l->sentientIndex].defaults.scariness;\n  int index;\n  if(!s->weaponPresent||!memchr(s->weapon,0,sizeof(s->weapon))||!s->weapon[0]||\n     !CW_RegistryRevision()||(index=CW_Find(s->weapon))<0||index>255||\n     !(def=CW_Get(index))||!isfinite(scale)||!CW_String(def,\"aiEffectiveRange\")[0]||\n     !CW_String(def,\"aiMissRange\")[0])return 0;\n  nearValue=(float)CW_Number(def,\"aiEffectiveRange\");farValue=(float)CW_Number(def,\"aiMissRange\");\n  if(!isfinite(nearValue)||!isfinite(farValue))return 0;\n  if(distance<nearValue)*out=scale;\n  else if(distance>farValue)*out=copysign(0.0,(double)scale);\n  else{\n   if(nearValue==farValue)return 0;\n   fraction=((double)distance-nearValue)/((double)farValue-nearValue);\n   *out=(1.0-fraction)*scale;\n  }\n }\n return isfinite(*out);\n}\ntypedef struct {int32_t value;float difference;int compared;} C1ThreatScore;\nstatic int ActorThreatScore(const cod1ActorLease_t*l,const cod1ActorLease_t*t,\n const c1per14Row_t*row,C1ThreatScore*out){\n const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;\n const cod1SentientRecord_t*s=cod1Sentients+t->sentientIndex;\n const float*base=g_entities[l->entity.slot].r.currentOrigin;\n const uint32_t*w=row->word;\n C1ThreatScore score={INT32_MIN,0,0};\n uint32_t now=(uint32_t)level.time,value=s->defaults.threatbias;\n float delta[3],distance;\n double adjustment;\n unsigned i;\n if(a->nativeData.actor.pacifist&&(!w[5]||ActorThreatSigned(now-w[5])>=a->defaults.allocation.pacifistwait)){\n  *out=score;return 1;\n }\n for(i=0;i<3;i++)delta[i]=(float)((double)ActorFloatFromBits(w[8+i])-base[i]);\n distance=(float)sqrt(((double)delta[2]*delta[2]+(double)delta[1]*delta[1])+(double)delta[0]*delta[0]);\n if(!isfinite(distance))return 0;\n if((w[0]&255u)||ActorThreatSigned(now-w[6])<5000){\n  double from,to;\n  if(!ActorThreatCurve(l,distance,&from)||!ActorThreatCurve(t,distance,&to))return 0;\n  score.difference=(float)((double)(float)from-to);\n  if(!isfinite(score.difference))return 0;\n  score.compared=1;\n  value+=(w[0]&255u)?1000u:700u;\n }\n adjustment=(double)score.difference*(-100.0);\n if(adjustment<=-2147483648.0||adjustment>=2147483648.0)return 0;\n value+=(uint32_t)(adjustment<-500.0?-500:adjustment>1000.0?1000:(int)adjustment);\n value+=(uint32_t)ActorThreatDistance(distance);\n if(cod1Sentients[l->sentientIndex].defaults.team!=2){\n  if(s->nativeAttackers3c>COD1_SENTIENT_CAPACITY)return 0;\n  value-=s->nativeAttackers3c>4?400u:s->nativeAttackers3c*100u;\n }\n score.value=ActorThreatSigned(value);\n *out=score;return 1;\n}\n\ntypedef struct {\n cod1ActorLease_t target;\n int32_t score;\n int delayed;\n} C1ThreatBest;\n/* 6AFCD supplies 1, permitting a deferred candidate until a preferred\n * non-deferred candidate is accepted. Keep physical order on equal scores. */\nstatic int ActorThreatAdvance(const cod1ActorLease_t*l,const cod1ActorLease_t*t,C1ThreatBest*best){\n cod1ActorRecord_t*a=cod1Actors+l->actorIndex;\n const c1per14Row_t*row=a->observations.row+t->sentientIndex;\n const cod1SentientRecord_t*s=cod1Sentients+t->sentientIndex;\n C1ThreatScore score;\n int delay,favorite;\n if(!ActorVisibilityBinding(a,t))return 0;\n if(ActorThreatSigned(row->word[6])<=0)return 1;\n if(t->kind==COD1_ACTOR_LEASE_PLAYER){\n  if(g_entities[t->entity.slot].flags&FL_NOTARGET)return 1;\n }else{\n  const cod1ActorRecord_t*other=cod1Actors+t->actorIndex;\n  if(!other->nativeDataInitialized)return 0;\n  if(other->nativeData.entity.nativeEntityFlags&UINT32_C(2))return 1;\n }\n if(s->ignoreMe30)return 1;\n delay=ActorThreatSigned(row->word[7])>level.time;\n if(delay&&!best->delayed)return 1;\n if(!ActorThreatScore(l,t,row,&score))return 0;\n if(score.value==INT32_MIN)return 1;\n favorite=ActorRefEqual(&a->favoriteEnemy10f8,&t->entity);\n if(score.value>best->score||(best->delayed&&!delay)||favorite){\n  best->score=favorite?INT32_MAX-1:score.value;\n  best->target=*t;best->delayed=delay;\n }\n return 1;\n}\nstatic int ActorThreatTimer(cod1ActorScriptedController_t*m){\n int32_t minimum=ActorThreatSigned((uint32_t)level.time+500u);\n if(m->timer34>=minimum)return 1;\n if(!m->revision||m->revision>=UINT64_MAX-1)return 0;\n m->timer34=minimum;++m->revision;return 1;\n}\n/* 72F60 unlinks the retiring member's own enemy. 4D9D0 clears links\n * from the other Actors, including the independent preferred reference. */\nstatic void ActorThreatRelease(cod1SentientRecord_t*s,cod1SentientRecord_t*other){\n if(ActorRefEqual(&s->enemy,&other->owner)&&other->nativeAttackers3c)--other->nativeAttackers3c;\n if(other->kind==COD1_ACTOR_LEASE_ACTOR&&other->actorIndex<COD1_ACTOR_CAPACITY){\n  cod1ActorRecord_t*a=cod1Actors+other->actorIndex;\n  if(ActorRefEqual(&a->favoriteEnemy10f8,&s->owner))memset(&a->favoriteEnemy10f8,0,sizeof(a->favoriteEnemy10f8));\n  if(ActorRefEqual(&other->enemy,&s->owner)){\n   if(s->nativeAttackers3c)--s->nativeAttackers3c;\n   memset(&other->enemy,0,sizeof(other->enemy));other->nativeEnemyDeadline38=0;\n   if(other->defaults.team==2&&!ActorThreatTimer(&a->scriptedController))a->scriptedController.invalid=1;\n  }\n }else if(ActorRefEqual(&other->enemy,&s->owner))memset(&other->enemy,0,sizeof(other->enemy));\n}\n/* Only a fresh observer is admitted. No expired deadline, replacement or\n * known-enemy branch is silently handled as a new target. All reads and\n * the final stores below are callback-free in the synchronous GAME owner. */\nstatic int ActorThreatFresh(const cod1ActorLease_t*l,unsigned team,unsigned opponent){\n cod1ActorRecord_t*a=cod1Actors+l->actorIndex;\n cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex,*target;\n const uint32_t mask=UINT32_C(1)<<opponent;\n c1per14ScanCell_t cells[C1PER14_SLOTS];\n C1ThreatBest best={0};\n cod1ActorLease_t member;\n unsigned from=0;\n int i;\n if(!a->nativeDataInitialized||!s->enemyKnown||s->enemy.epoch||s->enemy.slot||s->enemy.generation||\n    (s->nativeEnemyDeadline38&&level.time>=s->nativeEnemyDeadline38)||!ActorPerceptionPoolRead(cells))return 0;\n if(a->favoriteEnemy10f8.epoch||a->favoriteEnemy10f8.slot||a->favoriteEnemy10f8.generation){\n  if(!SentientLeaseForEntity(&a->favoriteEnemy10f8,&member)||!ActorLeaseValid(&member))return 0;\n }\n best.score=INT32_MIN+1;best.delayed=1;\n while((i=C1PER14_Scan(cells,from,mask))>=0){\n  if(!ActorPerceptionMemberLease(cod1Sentients+i,&member)||!ActorThreatAdvance(l,&member,&best))return 0;\n  from=(unsigned)i+1;\n }\n if(i!=C1PER14_NONE)return 0;\n if(!best.target.serial)return 1;\n target=cod1Sentients+best.target.sentientIndex;\n if(target->nativeAttackers3c>=COD1_SENTIENT_CAPACITY||\n    (team==2&&!ActorThreatTimer(&a->scriptedController)))return 0;\n a->nativeThreatCount7c8=0;\n ++target->nativeAttackers3c;\n s->nativeEnemyDeadline38=ActorThreatSigned((uint32_t)level.time+1000u);\n s->enemy=best.target.entity;\n return 1;\n}\nstatic int ActorThreatMapOwner(const cod1ActorLease_t*);\nstatic int ActorSpawnNative6BA60("),
 (" index=ActorPerceptionFirstBody(UINT32_C(1)<<opponent[team],&target);",
  " if(ActorThreatMapOwner(l)){\n  if(ActorThreatFresh(l,team,opponent[team]))return 1;\n  EntityError(error,cap,\"spawn native6BA60 fresh selection requires current observations, registry curves and links\");return 0;\n }\n index=ActorPerceptionFirstBody(UINT32_C(1)<<opponent[team],&target);"),
 ("spawn native6BA60 hostile ranking6B6B0 remains unsupported",
  "spawn native6BA60 hostile ranking requires the current returned INIT map owner"))
edit(h+'g_cod1_actor_spawn_sight.inc',
 ("u now=%d\",\n   why,l->entity.slot,t->entity.slot,j,p->now);\n  EntityError(error,cap,message);\n }\n return ok;\n}",
  "u now=%d\",\n   why,l->entity.slot,t->entity.slot,j,p->now);\n  EntityError(error,cap,message);\n }\n return ok;\n}\n\n/* Native threat selection here is part of the one dynamic post-INIT\n * sequence. Earlier node scans and frame callers have no such grant. */\nstatic int ActorThreatMapOwner(const cod1ActorLease_t*l){\n C1SpawnControllerScope*f=&cod1SpawnControllerScope;\n const cod1ActorScriptedController_t*m=&cod1Actors[l->actorIndex].scriptedController;\n const C1FaceFrame*clock=cod1FaceFrames+l->actorIndex;\n const C1GARecord*r=cod1GenericActors+l->actorIndex;\n return f->active&&!f->cancelled&&!memcmp(&f->lease,l,sizeof(*l))&&\n  !cod1Sight&&!cod1ControllerOperation.busy&&!cod1ActorLookOperation.busy&&\n  f->session&&f->id&&f->id==cod1GenericMapOwner.id&&f->program&&f->program==cod1GenericMapOwner.program&&\n  ActorSpawnControllerCurrent(f)&&G_Cod1ActorPlacedMapDataCurrent(&cod1GenericMapOwner,C1GA_COUNT-1)&&\n  m->initialized&&!m->invalid&&m->entered&&m->actorSerial==l->serial&&m->revision&&\n  m->initTask==f->run.task_serial&&m->entered_ms==level.time&&m->runtime==r->runtime&&m->catalog==r->catalog&&\n  r->used&&r->tick==level.time&&!memcmp(&r->lease,l,sizeof(*l))&&\n  clock->selected&&clock->scripted&&!clock->open&&clock->tick==level.time&&clock->gameFrame==level.framenum&&\n  !memcmp(&clock->lease,l,sizeof(*l));\n}"))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1940 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
