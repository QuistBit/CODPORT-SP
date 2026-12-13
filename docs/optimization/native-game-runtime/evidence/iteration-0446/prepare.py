"""E0448 isolated matched modules proposal. Apply only to the pinned prior candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0446')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0445/candidate-src'
stage=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=index(base)
assert aggregate(source)['sha256']=='9614f8435c7f262303b7d44cf84931e99cfb6a40fcf52e60e47eecc97c40b7c6'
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
p='client/cl_cod1_stance.h'
old=(base/'src'/p).read_text(encoding="latin1")
mark='static void CL_Cod1StanceCommands(void){'
change(p,[(old[:old.index(mark)],body('input.inc')+'\n'),(mark,mark+'''
 cod1Stance=Cvar_Get("cl_stance","0",CVAR_TEMP);
 Cvar_Get("cl_stanceTemp","0",CVAR_TEMP);
 CL_Cod1UpdateTemp();''')])
change('client/cl_input.c',[
    ('"+moveup",IN_UpDown','"+moveup",IN_Cod1MoveUp'),
    ('"+movedown",IN_DownDown','"+movedown",IN_Cod1DownDown'),
    ('"-movedown",IN_DownUp','"-movedown",IN_Cod1DownUp'),
    ('memset( kb, 0, sizeof( kb ) );','memset( kb, 0, sizeof( kb ) );\n    CL_Cod1ClearHolds();')])
events=['EV_COD1_STANCE_'+k for k in ('STAND','CROUCH','PRONE')]
mark='EV_MAX_EVENTS   // just added'
change('game/bg_public.h',[(mark,',\n    '.join(events)+',\n    '+mark)])
change('game/bg_misc.c',[('"EV_MAX_EVENTS"',',\n    '.join('"'+k+'"' for k in events)+',\n    "EV_MAX_EVENTS"')])
mark='static qboolean BG_Cod1Fits('
change('game/bg_cod1_stance_move.h',[(mark,body('correction.inc')+'\n'+mark),
    ('want=BG_Cod1PermittedStance((unsigned)s->stats[STAT_COD1_MODE]>>COD1_STANCE_PERMISSION_SHIFT,old,want);',
     'if(!(s->pm_flags&PMF_IGNORE_INPUT) && !(m->cmd.buttons&BUTTON_TALK) && (m->cmd.wbuttons&WBUTTON_COD1_STANCE))\n  want=BG_Cod1OrdinaryRequest(m,old,want);')])
mark='void CG_EntityEvent( centity_t *cent, vec3_t position ) {'
event='event = es->event & ~EV_EVENT_BITS;'
change('cgame/cg_event.c',[(mark,body('receive.inc')+'\n\n'+mark),
    (event,event+'''
    if(event>=EV_COD1_STANCE_STAND && event<=EV_COD1_STANCE_PRONE) {
        CG_Cod1StanceEvent(cent,event);
        return;
    }''')])
candidate=index(stage)
manifest={'revision_headers':{k:pin((stage/k).read_bytes()) for k in versions},'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
