from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0580')
prev=w.parent/'iteration-0579'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0579/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0581' and b['source']['after']['sha256']=='eb4d76ab950afd494e7ee29a002b97b891df17bd1c048c7a184449ac7dbb83d8'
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
assert aggregate(before)==b['source']['after'] and len(before)==1942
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
# Disposable observers only. Each report is downstream of its original decision.
client='src/client/cl_cod1_keybinding.inc'
cg='src/cgame/cg_cod1_keybinding.inc'
game=h+'g_cod1_keybinding_host.inc'
record=h+'g_cod1_script_record_visit.inc'
server='src/server/sv_game.c'
sample='src/server/sv_cod1_play_sample.inc'
def mark(name,rows,old,new):
    entry=read(base/name)
    lines=entry.splitlines(True)
    for n in rows:
        lines[n-1]=sub(lines[n-1],old,new.replace('@',str(n)))
    edit(name,(entry,''.join(lines)))
mark(client,[268,270,272],'return 0;',
     'return (Com_Printf("[E0582 CL] site=@ ready=%d generation=%d owner=%d dll=%d active=%d primed=%d started=%d demo=%d server=%d lang=%d\\n",cl_cod1KeyBindingReady,!!cl_cod1KeyBindingGeneration,cgvm&&cgvm==cl_cod1KeyBindingOwner,cgvm&&cgvm->dllHandle&&cgvm->entryPoint,cls.state==CA_ACTIVE,cls.state==CA_PRIMED,!!cls.cgameStarted,!!clc.demoplaying,cl.serverId>0&&cl.serverId==cl_cod1KeyBindingServerId,cl_language?cl_language->integer:-1),0);')
mark(server,[46,48],'return qfalse;',
     'return (Com_Printf("[E0582 SV] site=@ current=%d game=%d restarting=%d loading=%d\\n",gvm&&gvm==currentVM,sv.state==SS_GAME,!!sv.restarting,sv_reloading&&sv_reloading->integer),qfalse);')
mark(cg,[238,241,244,245,247,250,251,252,253,255],'return qfalse;',
     'return (CG_Printf("[E0582 CG] site=@ ready=%d now=%d restart=%d sp=%d\\n",cg_cod1KeyBindingReady,cg.time,!!cg.mapRestart,cgs.gametype==GT_SINGLE_PLAYER),qfalse);')
g=read(base/game)
k=g.splitlines(True)
for n in (20,23,26,30,33):k[n-1]=sub(k[n-1],'goto refuse;','{failedAt='+str(n)+';goto refuse;}')
edit(game,(g,''.join(k)),('int hostTime,accepted;','int hostTime,accepted=-1,failedAt=0;'),
     ('refuse:\n','refuse:\n    G_Printf("[E0582 GAME] site=%d accepted=%d now=%d host=%d mode=%d\\n",failedAt,accepted,now,hostTime,gscTestEntityMode);\n'))
m=read(base/record)
k=m.splitlines(True)
why=''.join(k[7:12]).strip()
assert why.startswith('return level.time') and why.endswith(';')
parts=why[len('return '):-1].split('&&')
assert len(parts)==11,len(parts)
report=''.join('    if(!('+p.strip()+')){recordReason582='+str(j+1)+';return 0;}\n' for j,p in enumerate(parts))
for n in (32,34,36,38,48,53,56,64,67,75,77,92):
    k[n-1]=sub(k[n-1],'return -1;',
        'return (G_Printf("[E0582 record] site='+str(n)+' reason=%d status=%d slot=%d.%u clip=%u cursor=%d live=%d pending=%d loaded=%d now=%d\\n",recordReason582,api582,entity->s.number,(unsigned)r->owner.generation,(unsigned)p->clip,!!p->cursor,!!p->recordLive,!!p->pending,!!r->tree.topology,now),-1);')
for n in (43,61):
    func='trap_Cod1DObjPlayback(&in,NULL,&out,NULL)'
    k[n-1]=sub(k[n-1],func,'(api582='+func+')')
edit(record,(m,''.join(k)),('static int recordVisiting;','static int recordVisiting,recordReason582;'),
     (''.join(k[7:12]),report+'    return 1;\n'),
     ('int end=0,now=level.time,frame=level.framenum;', 'int api582=-1,end=0,now=level.time,frame=level.framenum;\n    recordReason582=0;'))
a=read(base/sample).splitlines(True)
marks=[i+1 for i,line in enumerate(a) if 'return 0;' in line]
assert len(marks)==5,marks
mark(sample,marks,'return 0;',
     'return (Com_Printf("[E0582 sample] site=@ leaf=%u assets=%d play=%d now=%d start=%d prepared=%d stepped=%d updated=%d\\n",leaf,!!a,!!p,q->gameTime,p?p->startTime:-1,p?!!p->prepared:0,p?!!p->stepped:0,p?p->time:-1),0);')
revision_headers=json.loads(prior(579,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==6,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
