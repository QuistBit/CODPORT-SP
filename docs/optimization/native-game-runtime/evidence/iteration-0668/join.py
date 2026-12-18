"""Join the checked X100 event receiver with the X102 registration fixture."""
from pathlib import Path
import hashlib, json, sys
if not __debug__:raise RuntimeError('checks required')
lab=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
assert lab.parent==out.parent and not out.exists() and out.name.startswith('joint')
def digest(raw):return hashlib.sha256(raw).hexdigest()
manifest=json.loads((lab/'PROJECTION.json').read_bytes())
for name,q in manifest['inputs'].items():
    raw=(lab/name).read_bytes()
    assert len(raw)==q['bytes'] and digest(raw)==q['sha256'],name
worker=lab/'build/worker'
a=worker/'x100/c'
b=worker/'x102/a'
p=a/'probe.c'
q=b/'probe.c'
assert digest(p.read_bytes())=='db361c7187f54c095d4bc79c85de35a3da36e8beecd63421c79dd727a78c942b'
assert digest(q.read_bytes())=='a683c02d945b5e593ce6609333eeb591f26e53aca9c9f54f7c2ae8d7684ef112'
event=p.read_text('utf-8')
s=q.read_text('utf-8')
def once(needle,replacement):
    global s
    assert s.count(needle)==1,needle
    s=s.replace(needle,replacement)
def span(first,last,replacement):
    i=s.index(first)
    once(s[i:s.index(last,i)],replacement)
left='static void ActorFaceFramePoison('
start='static void setup(void){'
assert event[:event.index(left)]==s[:s.index(start)]
block=event[event.index(left):event.index(start)]
once(start,block+'static unsigned authored;\n'+start)
span('static void first102(', 'static int transfer(', '')
once('static struct { c1XAnimRow_t face,body; } history[2];','')
once('if(n==1660){\n   bank[i].noteCount','if(authored&&n==1660){\n   bank[i].noteCount')
once(' install102(k,r,old,"previous");',''' install102(k,r,old,"previous");
 if(invalid)r->notify->flags[1660].cursor=-1; /* deliberate malformed input */''')
once('  first102(k,r,clip,native);','''  CHECK(C1ANM14_Valid(cod1LocoResources.metadata[1660]));
  CHECK(cod1LocoResources.metadata[1660]->count==1+authored);
  row=C1XAnimGet(&native->tree,1660);
  CHECK(row&&row->flag.token==1661&&row->registrationGeneration==1);
  CHECK(row->flag.cursor==(invalid?-1:0)&&!row->server.phase&&row->server.goalWeight==1);
  row=C1XAnimGet(&native->tree,clip);
  CHECK(row&&row->flag.token==clip+1&&row->registrationGeneration==3);
  CHECK(!row->flag.cursor&&!row->server.phase&&row->server.goalWeight==1);
  exercise(k,old,clip);''')
once('static unsigned refuse,part,invalid;', 'static unsigned refuse,part,invalid,authored;')
once('static unsigned authored;\n'+start,start)
once(' c1atl14Node_t target[46],other[46];',''' c1atl14Node_t target[46],other[46];
 c1XAnimRow_t imported[46][2];
 unsigned dialogue,partialDialogue;''')
once('    CHECK(gen>=89&&part<=2);','''    if(gen<89){
     CHECK(authored&&gen==51&&count==1&&part==1&&!tr->dialogue);
     CHECK(!strcmp(packet.notes[0].payload,"dialogue"));
     tr->partialDialogue=!f->done;
    }else{
     CHECK(part<=2);''')
once('    else CHECK(count==2&&part==1);','    else CHECK(count==2&&part==1);\n    }')
once('p->produced_ms==level.time&&!strcmp(p->payload,"end"));','''p->produced_ms==level.time);
     if(!strcmp(p->payload,"dialogue")){
      CHECK(authored&&p->ordinal==1660&&gen==51&&level.time==17250&&!tr->dialogue);
      ++tr->dialogue;
     }else CHECK(!strcmp(p->payload,"end")&&gen>=89);''')
once('  tr->revision[tick]=r->revision;', '''  for(i=0;i<2;i++){
   unsigned n=i?clip:1660;
   const c1XAnimRow_t *row=C1XAnimGet(&cod1ActorXAnim[1].tree,n);
   CHECK(row&&row->registrationGeneration==(i?3:1)&&row->flag.token==n+1);
   CHECK(!memcmp(&row->server,r->nodes+n,sizeof(row->server)));
   CHECK(!memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag)));
   if(!tick)CHECK(row->server.phase>0&&row->server.currentWeight>0&&!row->flag.cursor);
   tr->imported[tick][i]=*row;
  }
  tr->revision[tick]=r->revision;''')
span(' CHECK(C1ASB14_TowerLoop(clip)?(neighbor==',' level.time=17050;', ''' CHECK(tr->dialogue==authored);
 CHECK(C1ASB14_TowerLoop(clip)?(neighbor==6+authored&&replacement==1&&tr->branches==47+tr->partialDialogue&&tr->attempts==13+2*authored):
                                  (neighbor==5+authored&&replacement==5&&tr->branches==46+tr->partialDialogue&&tr->attempts==15+2*authored));
''')
once('int main(void){','int main(int argc,char **argv){')
once(' unsigned i,j;setup();',''' unsigned i,j;
 CHECK(argc==2&&(!strcmp(argv[1],"implicit")||!strcmp(argv[1],"authored")));
 authored=!strcmp(argv[1],"authored");
 printf("mode=%s\\n",argv[1]);
 setup();''')
s=s[:s.index('  CHECK(!memcmp(history,history+1,')]+'''  compare(pairs[i][0],pairs[i][1]);
  printf("dialogue=%u split=%u first=%llu tick=%d last=%llu imported_ticks=46\\n",tr->dialogue,tr->partialDialogue,
   tr->notes[0].frame_generation,tr->notes[0].produced_ms,tr->notes[tr->accepted-1].frame_generation);
 }
 for(i=1;i<=5;i++)for(j=0;j<2;j++)run(j,900,888,(int)i);
 invalid=1;
 for(j=0;j<2;j++)run(j,900,888,0);
 puts("refused publication=10 malformed_cursor=2");
 return 0;
}
'''
assert 'seed99' not in s and 'first102(' not in s
assert 'fopen(' not in s and 'ActorGenericBuild(' not in s
assert s[:event.index(left)]==event[:event.index(left)]
assert s[s.index(left):s.index('typedef struct {\n unsigned packets,attempts')]==event[event.index(left):event.index('typedef struct {\n unsigned packets,attempts')]
out.mkdir()
for src in b.glob('*.h'):
    assert src.read_bytes()==(a/src.name).read_bytes()
    (out/src.name).write_bytes(src.read_bytes())
(out/'probe.c').write_bytes(s.encode())
m={f.name:dict(bytes=f.stat().st_size,sha256=digest(f.read_bytes()))for f in out.iterdir()}
(out/'prepared.json').write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
print('joint',len(m),m['probe.c'])
