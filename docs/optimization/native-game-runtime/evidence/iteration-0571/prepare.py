from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0571')
prev=w.parent/'iteration-0570'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0570/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0572' and b['source']['after']['sha256']=='47d979240356aaeb20fe8ec501ebd0fbbad9f69d5b034466ff8af72191ec66fb'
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
assert aggregate(before)==b['source']['after'] and len(before)==1939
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
edit(h+'g_cod1_actor_observation.inc',
 ("static int ActorSpawnNative6AA70(const cod1ActorLease_t*l,char*error,size_t cap){\n static const unsigned opponent[5]={0,2,1,0,0};unsigned team;cod1ActorLease_t target;int index;\n if(!ActorPerceptionTailTeam(l,&team))return 0;\n if(!opponent[team])return 1; /* Original direct exit, before any pool/F0 read. */\n index=ActorPerceptionFirstBody(UINT32_C(1)<<opponent[team],&target);\n if(index!=C1PER14_NONE){EntityError(error,cap,index==C1PER14_INVALID?\n  \"spawn native6AA70 requires its complete current Sentient pool\":\n  \"spawn native6AA70 hostile perception6A2B0 remains unsupported\");return 0;}\n {volatile uint32_t count=cod1Actors[l->actorIndex].nativeVisibilityQueriesF0;(void)count;}\n return 1; /* Genuine exhausted native scan; no persistent store or callback. */\n}\n",
  "/* GAME 6AA70. A work item is an index into this invocation's pinned\n * Sentient identities, not an entity number, object pointer or live grant. */\ntypedef struct {uint32_t index,priority;} C1VisibilityPair;\ntypedef struct {\n cod1ActorLease_t observer,owners[C1PER14_SLOTS];\n C1VisibilityPair list[C1PER14_SLOTS];\n unsigned count,cursor,team;\n uint32_t queries,mask;\n int now,frame;\n} C1VisibilityPlan;\nstatic int ActorVisibilityRank(const float base[3],const float target[3],\n uint32_t now,uint32_t last,uint32_t*out){\n /* AB00 stores only X as binary32. The distance at AB4F remains live\n  * at x87 PC53. Its rounded copy seeds the reciprocal square root. */\n float x=(float)((double)target[0]-base[0]);\n double y=(double)target[1]-base[1],z=(double)target[2]-base[2];\n double square=(z*z+y*y)+(double)x*x;\n uint32_t raw,elapsed=now-last-100u;\n float packed=(float)square,seed,value;\n double correction;\n memcpy(&raw,&packed,4);\n if(raw>=UINT32_C(0x7f800000))return 0;\n raw=UINT32_C(0x5f3759df)-(raw>>1);\n memcpy(&seed,&raw,4);\n if(elapsed>INT32_MAX)elapsed=0;\n correction=1.5-((square*0.5)*seed)*seed;\n value=(float)((correction*seed)*elapsed);\n memcpy(&raw,&value,4);\n if(raw>=UINT32_C(0x7f800000))return 0;\n *out=raw;return 1;\n}\n/* 6AA60 subtracts the two bit patterns in descending order. They are\n * nonnegative and finite. Preserve 74920's tie permutation, including its\n * <=8 shortsort. Same partition as the qualified C1NRSort with equal keys. */\nstatic int ActorVisibilityCompare(const C1VisibilityPair*p,int a,int b){\n return (int32_t)p[b].priority-(int32_t)p[a].priority;\n}\nstatic void ActorVisibilitySwap(C1VisibilityPair*p,int a,int b){C1VisibilityPair v=p[a];p[a]=p[b];p[b]=v;}\nstatic void ActorVisibilitySort(C1VisibilityPair*p,unsigned count){\n int lo=0,hi,mid,l,r,max,i,n=0,los[32],his[32];if(count<2)return;hi=(int)count-1;\n for(;;){\n  if(hi-lo+1<=8){\n   while(hi>lo){max=lo;for(i=lo+1;i<=hi;i++)if(ActorVisibilityCompare(p,i,max)>0)max=i;ActorVisibilitySwap(p,max,hi);hi--;}\n  }else{\n   mid=lo+(hi-lo+1)/2;\n   if(ActorVisibilityCompare(p,lo,mid)>0)ActorVisibilitySwap(p,lo,mid);\n   if(ActorVisibilityCompare(p,lo,hi)>0)ActorVisibilitySwap(p,lo,hi);\n   if(ActorVisibilityCompare(p,mid,hi)>0)ActorVisibilitySwap(p,mid,hi);\n   l=lo;r=hi;\n   for(;;){\n    if(mid>l){do{l++;}while(l<mid&&ActorVisibilityCompare(p,l,mid)<=0);}\n    if(mid<=l){do{l++;}while(l<=hi&&ActorVisibilityCompare(p,l,mid)<=0);}\n    do{r--;}while(r>mid&&ActorVisibilityCompare(p,r,mid)>0);\n    if(l>r)break;\n    ActorVisibilitySwap(p,l,r);if(mid==r)mid=l;\n   }\n   r++;\n   if(mid<r){do{r--;}while(r>mid&&ActorVisibilityCompare(p,r,mid)==0);}\n   if(mid>=r){do{r--;}while(r>lo&&ActorVisibilityCompare(p,r,mid)==0);}\n   if(r-lo>=hi-l){if(lo<r){los[n]=lo;his[n++]=r;}if(l<hi){lo=l;continue;}}\n   else{if(l<hi){los[n]=l;his[n++]=hi;}if(lo<r){hi=r;continue;}}\n  }\n  if(!n)break;--n;lo=los[n];hi=his[n];\n }\n}\n\nstatic int ActorVisibilityBinding(const cod1ActorRecord_t*a,const cod1ActorLease_t*t){\n const Cod1ObservationTarget*b=a->observationTargets+t->sentientIndex;\n const c1per14Row_t*r=a->observations.row+t->sentientIndex;\n if(b->serial)return b->serial==t->serial&&ActorRefEqual(&b->owner,&t->entity);\n /* Allocation-zero rows have no transferable history. Do not assign a\n  * previous occupant's retained timestamp to a new target. */\n if(b->owner.epoch||b->owner.generation||b->owner.slot)return 0;\n {unsigned j;for(j=0;j<C1PER14_WORDS;j++)if(r->word[j])return 0;}\n return 1;\n}\nstatic int ActorVisibilityCollect(const cod1ActorLease_t*l,C1VisibilityPlan*p){\n static const unsigned opponent[5]={0,2,1,0,0};\n c1per14ScanCell_t cells[C1PER14_SLOTS];\n const cod1ActorRecord_t*a;\n const float*base;\n unsigned from=0;\n int i;\n if(!p||!ActorPerceptionTailTeam(l,&p->team))return 0;\n p->count=p->cursor=p->mask=0;p->observer=*l;p->now=level.time;p->frame=level.framenum;\n if(!opponent[p->team])return 1; /* Before pool access and the +F0 snapshot. */\n p->mask=UINT32_C(1)<<opponent[p->team];\n if(!ActorPerceptionPoolRead(cells))return 0;\n a=cod1Actors+l->actorIndex;base=g_entities[l->entity.slot].r.currentOrigin;\n while((i=C1PER14_Scan(cells,from,p->mask))>=0){\n  C1VisibilityPair*item=p->list+p->count;\n  cod1ActorLease_t*t=p->owners+i;\n  if(!ActorPerceptionMemberLease(cod1Sentients+i,t)||!ActorVisibilityBinding(a,t)||\n     !ActorVisibilityRank(base,g_entities[t->entity.slot].r.currentOrigin,\n       (uint32_t)p->now,a->observations.row[i].word[2],&item->priority))return 0;\n  item->index=(unsigned)i;++p->count;from=(unsigned)i+1;\n }\n if(i!=C1PER14_NONE)return 0;\n ActorVisibilitySort(p->list,p->count);\n p->queries=a->nativeVisibilityQueriesF0;\n return 1;\n}\n/* Consume live +08 in the sorted order. A zero stamp is always eligible,\n * including time zero. After a query the original stops on any +F0 change. */\nstatic int ActorVisibilityNext(C1VisibilityPlan*p,cod1ActorLease_t*out){\n const cod1ActorRecord_t*a;\n unsigned team;\n if(!p||!out||p->count>C1PER14_SLOTS||p->cursor>p->count||\n    !ActorPerceptionTailTeam(&p->observer,&team)||p->team!=team||\n    p->now!=level.time||p->frame!=level.framenum)return C1PER14_INVALID;\n if(!p->mask)return C1PER14_NONE;\n a=cod1Actors+p->observer.actorIndex;\n if(p->queries!=a->nativeVisibilityQueriesF0)return C1PER14_NONE;\n while(p->cursor<p->count){\n  unsigned i=p->list[p->cursor++].index;\n  cod1ActorLease_t current;\n  int32_t checked;\n  if(i>=C1PER14_SLOTS||!ActorPerceptionMemberLease(cod1Sentients+i,&current)||\n     memcmp(&current,p->owners+i,sizeof(current))||!ActorVisibilityBinding(a,&current)||\n     !(p->mask&(UINT32_C(1)<<(cod1Sentients[i].defaults.team&31u))))return C1PER14_INVALID;\n  memcpy(&checked,a->observations.row[i].word+2,4);\n  if(checked&&checked>=p->now)continue;\n  *out=current;return (int)i;\n }\n return C1PER14_NONE;\n}\nstatic int ActorSpawnNative6AA70(const cod1ActorLease_t*l,char*error,size_t cap){\n C1VisibilityPlan plan;\n cod1ActorLease_t target;\n int index;\n if(!ActorVisibilityCollect(l,&plan)||(index=ActorVisibilityNext(&plan,&target))==C1PER14_INVALID){\n  EntityError(error,cap,\"spawn native6AA70 requires a current pool, observation owners and finite priorities\");return 0;\n }\n if(index==C1PER14_NONE)return 1;\n /* A nonempty work list does not imply a trace or even a visible target. */\n {\n  char message[192];\n  Com_sprintf(message,sizeof(message),\n   \"spawn native6A2B0 eye query required: observer=%u target=%u kind=%u index=%u due=%u/%u now=%d\",\n   l->entity.slot,target.entity.slot,(unsigned)target.kind,(unsigned)index,plan.cursor,plan.count,plan.now);\n  EntityError(error,cap,message);\n }\n return 0;\n}"))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==1,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
