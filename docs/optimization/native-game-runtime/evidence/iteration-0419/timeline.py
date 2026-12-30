"""Join the continuous trial only. Do not mix the separate safe trial or infer visibility."""
import hashlib,re
from pathlib import Path
import json
e=Path('docs/optimization/native-game-runtime/evidence/iteration-0336')
w=Path('build/native-game-runtime/iteration-0336')
d=json.loads((e/'PRONE_SEQUENCE.json').read_bytes())['port']['actors']
samples=[json.loads(line)for line in (w/'continuous-wire.jsonl').read_text().splitlines()]
here=w.parent/'iteration-0419'
ref=json.loads((e/'NATURAL_CAMPAIGN.json').read_bytes())['e0330-full-continuous']
def pin(p):return hashlib.sha256(p.read_bytes()).hexdigest()
raw=Path('build/native-campaign-runtime/e0330-full-continuous/profile/main/console.log')
assert pin(raw)==ref['logs']['console']['sha256']
assert pin(w/'continuous-wire.jsonl')==json.loads((e/'PRONE_SEQUENCE.json').read_bytes())['port']['sha256']
log=raw.read_bytes()
for n,frames,intervals in [(229,45,44),(273,26,25)]:
 assert re.search(rb'locomotion resource\] ordinal=%d name=\w+ frames=%d intervals=%d fps=30 notes=1'%(n,frames,intervals),log)
receipt={'trial':'e0330-full-continuous','console':pin(raw),'wire':pin(w/'continuous-wire.jsonl'),'compiled':{},'slots':{}}
dll=w.parent/'iteration-0334/course-retirement-game'
receipt['game']=pin(dll/'bin/qagamex86.dll')
assert receipt['game']=='da9cebb05c56ede91f19a080cdbf7f062fcf0c55a96898664ab770c156b2607e' and receipt['game'] in str(ref)
oldpath=dll/'obj/inputs/src/game/cod1_gsc/gsc_fixture.c'
assert Path(json.loads((dll/'obj/game/dependencies/gsc_fixture.c.json').read_bytes())['Data']['Source'])==oldpath.resolve()
for name,begin,end in [('parseConditional','    if (p->tok.type==T_DEV_OPEN)return parse_dev_region(p,g,0,depth);','g->code[skip].dest=g->code_count;'),('developer','static int parse_dev_region(Parser *p,GscProgram *g,int file_scope,int depth) {','block->code_end=g->code_count;')]:
 def fragment(p):
  s=p.read_text(encoding="utf-8")
  start=s.index(begin)
  return s[start:s.index(end,start)+len(end)]
 f=fragment(oldpath)
 assert f==fragment(here/'candidate-src/src/game/cod1_gsc/gsc_fixture.c')
 receipt['compiled'][name]=hashlib.sha256(f.encode()).hexdigest()
assert pin(here/'pose.txt')=='bfbda770825e513c19be2d0cd5200bf70a9421e2ec70bd9c0fe40b593e78bb56'
for name,owner in d.items():
 slot=owner['slot']
 updates=owner['accepted_posture_commands']
 start=updates[0]['host_ms']
 assert len(updates)==4
 for r in updates:
  m=('owner=%d/%d host=%d before=%d after=%d first=282 second=284 rev_before=%d rev_after=%d'%(slot,r['generation'],r['host_ms'],r['tree_before_ms'],r['tree_after_ms'],r['revision_before'],r['revision_after'])).encode()
  assert log.count(m)==1
 stamps=[r['host_ms']-start for r in updates]
 assert stamps[:3]==[0,700,2350]
 pts=[(x['host_ms']-start,r) for x in samples for r in x['actors'] if r['slot']==slot and start<=x['host_ms']<=start+2400 and x['host_ms']==r['tree_tick']]
 assert len(set((r['serial'],r['generation'])for t,r in pts))==1
 def progressing(v):return v['weight']>0 and v['goal']>0 and 0<v['phase']<1
 first=[t for t,r in pts if progressing(r['nodes']['229'])]
 both=[(t,r) for t,r in pts if progressing(r['nodes']['273'])]
 assert both and first and max(first)<min(t for t,r in both)
 assert all(r['nodes']['229'][k]==1 for t,r in both for k in ('phase','weight','goal'))
 offsets=[t-50*round(r['nodes']['273']['phase']*25/(30*.05)) for t,r in both]
 assert min(offsets)>=1400 and max(offsets)<=1450
 receipt['slots'][str(slot)]={'generation':pts[0][1]['generation'],'serial':pts[0][1]['serial'],'first_update':start,'update_offsets':stamps,
   'observed_229_range_ms':[min(first),max(first)],'observed_273_range_ms':[both[0][0],both[-1][0]],'rows_229_at_one_while_273_progresses':len(both),
   'estimated_273_origin_ms_at_rate_one':[min(offsets),max(offsets)]}
assert len(receipt['slots'])==7
print('same-time samples:',sum(o['rows_229_at_one_while_273_progresses'] for o in receipt['slots'].values()))
(here/'PRONE_FLOW.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode())
