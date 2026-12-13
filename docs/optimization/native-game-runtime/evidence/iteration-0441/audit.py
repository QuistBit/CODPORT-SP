"""Identify the actual port seams in the five-file E0442 candidate, including the save layout."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0441')
s=w.parent/'iteration-0440/candidate-src'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
files={p.relative_to(s).as_posix():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
tree=pin(json.dumps(files,sort_keys=True,separators=(',',':')).encode())
assert len(files)==1912 and tree['sha256']=='73dbc9545ae7a6e6cd878efebef6f3e75ea3aa5c2673cab01f5b1abd5998c5a1'
markers={
 'game/g_cod1_player_lifetime.inc':{307:'r->link.accumulated',380:'r->link.mode=t.mode',385:'memcpy(ps->origin'},
 'game/q_shared.h':{1107:'struct playerState_s',1109:'pm_type',1128:'delta_angles',1268:'cod1EyeHeight',1279:'playerState_t;'},
 'game/bg_public.h':{285:'PM_NORMAL,',286:'PM_NOCLIP,',288:'PM_DEAD,',290:'PM_INTERMISSION'},
 'game/bg_pmove.c':{4594:'PM_NOCLIP',4604:'PM_INTERMISSION'},
 'server/sv_snapshot.c':{199:'&oldframe->ps',201:'NULL, &frame->ps',600:'frame->ps = *ps'},
 'qcommon/msg.c':{1622:'PSF( pm_type ), 8',1715:'PSF( cod1EyeHeight ), 0',1722:'cod1ViewHands',1731:'MSG_WriteDeltaPlayerstate',2056:'MSG_ReadDeltaPlayerstate'},
 'client/cl_parse.c':{271:'&old->ps',273:'NULL, &newSnap.ps'},
 'client/cl_cgame.c':{187:'snapshot->ps = clSnap->ps',757:'CG_GETSNAPSHOT',765:'CG_COD1_SETWEAPONANGLES',766:'cl.cgameCod1AimValid',771:'CG_SETUSERCMDVALUE'},
 'cgame/cg_public.h':{160:'CG_GETSNAPSHOT',220:'CG_COD1_SETWEAPONANGLES'},
 'cgame/cg_syscalls.c':{451:'CG_SETUSERCMDVALUE',595:'CG_COD1_SETWEAPONANGLES'},
 'cgame/cg_predict.c':{255:'CG_InterpolatePlayerState',265:'cg.snap->ps',569:'CG_InterpolatePlayerState( qfalse',576:'CG_InterpolatePlayerState( qtrue',634:'cg.nextSnap->ps',637:'cg.snap->ps',779:'Pmove('},
 'cgame/cg_view.c':{749:'cod1EyeHeight',1250:'ps->viewangles'},
 'client/cl_input.c':{613:'ANGLE2SHORT( cl.viewangles[i] )'},
 'game/g_save.c':{651:'G_Save_Encode',705:'memcpy( client, &temp, size',1437:'sizeof( gclient_t )',1753:'size != sizeof( gclient_t )',1755:'layout mismatch'}
}
sources={}
for name,rows in markers.items():
    path='src/'+name
    data=(s/path).read_bytes().decode('latin1')
    lines=data.split('\n')
    for num,needle in rows.items():
        assert needle in lines[num-1],(name,num,needle,lines[num-1])
    sources[path]=dict(raw=files[path],locations=rows)
assert 'cl.viewangles' not in (s/'src/client/cl_cgame.c').read_text(encoding='latin1')
for f in ['src/game/q_shared.h','src/qcommon/msg.c','src/cgame/cg_predict.c','src/cgame/cg_view.c']:
    data=(s/f).read_text(encoding='latin1').lower()
    assert all(t not in data for t in ('cod1link','cod1playerlink','cod1accumulated'))
report=dict(experiment='E0443',candidate='E0442',source_count=len(files),tree=tree,sources=sources)
(w/'PORT.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
print(len(sources),sum(map(len,markers.values())))
