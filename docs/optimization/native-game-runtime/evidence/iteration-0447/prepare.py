"""E0449 isolated matched modules proposal. Apply only to the pinned prior candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0447')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0446/candidate-src'
stage=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=index(base)
assert aggregate(source)['sha256']=='af09a94a8970646dd85c01fd69b4f837b9e8a0a264462edea0e5249bbc8bae80'
if not stage.exists() and __name__!='verify':shutil.copytree(base,stage)
def change(name,pairs):
    p=Path(name) if name.startswith('tools/') else Path('src')/name
    data=(base/p).read_bytes()
    for before,after in pairs:
        old=before.encode()
        if old not in data:old=old.replace(b'\n',b'\r\n')
        assert data.count(old)==1,(name,before[:50],data.count(old))
        data=data.replace(old,after.encode())
    if __name__=='verify':assert (stage/p).read_bytes()==data
    else:(stage/p).write_bytes(data)
def body(k):return (e/k).read_text(encoding="utf-8-sig").rstrip()
versions=['tools/source-revisions/'+rev+'/game/q_shared.h' for rev in ('118C','453A')]
for name in versions:assert (base/name).read_bytes()==(base/'src/game/q_shared.h').read_bytes()
for name in ['game/q_shared.h']+versions:
    change(name,[('#define COD1_STATE_PROTOCOL 58 /* R243: selected view-hands playerstate delta field. */',
                  '#define COD1_STATE_PROTOCOL 59 /* usercmd includes temporary stance intent */'),
                 ('    /* PATCH56: CoD sends shot','    byte cod1StanceTemporary; /* native command bit 0x200 */\n    /* PATCH56: CoD sends shot')])
for file,old in [('game/g_main.c','PATCH56: matching WolfSP.exe is required (protocol 54)'),
                 ('cgame/cg_main.c','R129: matching WolfSP.exe is required (protocol 57)')]:
    change(file,[('"'+old+'"','"Matching WolfSP.exe is required (protocol %d)",COD1_STATE_PROTOCOL')])
mark='    int target=held?held:cod1Stance->integer;'
change('client/cl_cod1_stance.h',[(mark,mark+'\n    cmd->cod1StanceTemporary=(byte)(held!=0);')])
lines=[x for x in (base/'src/qcommon/msg.c').read_text(encoding="latin1").splitlines() if 'cod1AimValid' in x]
assert len(lines)==6
change('qcommon/msg.c',[(x,x.replace('cod1AimValid','cod1StanceTemporary')+'\n'+x) for x in lines]+[('key & kbitmask[bits]', 'key & kbitmask[bits - 1]')])
path='game/bg_cod1_stance_move.h'
fit=next(x for x in (base/'src'/path).read_text().splitlines() if x.startswith('static qboolean BG_Cod1Fits('))
change(path,[(fit,body('fit.inc')),
 ('static void BG_Cod1StanceCorrection(pmove_t *m,int stance) {','static void BG_Cod1StanceEvent(pmove_t *m,int stance) {'),
 ('    BG_AddPredictableEventToPlayerstate(event,0,m->ps);','    BG_Cod1StanceEvent(m,stance);'),
 ('    m->cmd.wbuttons&=~WBUTTON_COD1_PRONE;', '''    BG_AddPredictableEventToPlayerstate(event,0,m->ps);
}
static void BG_Cod1StanceCorrection(pmove_t *m,int stance) {
    m->cmd.wbuttons&=~WBUTTON_COD1_PRONE;'''),
 ('float feet,top,oldtop;','float feet;'),('s->mins[2],50,24','s->mins[2],50,30'),
 (''' oldtop=feet+height[old];top=feet+height[want];
 if(top>oldtop && !BG_Cod1Fits(m,top)){
  if(old==2 && want==0 && BG_Cod1Fits(m,feet+height[1]))want=1;
  else want=old;
 }''',''' if(want<old && !BG_Cod1Fits(m,feet+height[want])){
  if(old==2 && want==0 && BG_Cod1Fits(m,feet+height[1]))want=1;
  else {
   want=old;
   if(!m->cmd.cod1StanceTemporary)BG_Cod1StanceEvent(m,old);
  }
 }'''),
 ('m->maxs[2]=feet+height[want];','m->maxs[2]=feet+(want==2?BG_Cod1ProneTop(s,m->cmd.serverTime):height[want]);')])
candidate=index(stage)
manifest={'revision_headers':{k:pin((stage/k).read_bytes()) for k in versions},'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
