"""Verify the cue, its four possible triggers, and the original animation length."""
from pathlib import Path
import sys,json,hashlib,zipfile,struct
w=Path('build/native-game-runtime/iteration-0605')
assets=Path(sys.argv[1])
files={
'maps/pathfinder.gsc':'7d42c29df4d94e5801984a5c0bf31f039bf31c03145d6e120b21a4164a36a984',
'maps/pathfinder_anim.gsc':'758311517645a5d7906b5299d10a84525d9119a067e7aa46b3a8bc516c9c6fd1',
'maps/_anim.gsc':'47ff164b8e5e3f65100129fd904058434bca13ec10eabc2f0216f5de07e879b7',
'maps/_utility.gsc':'ce4816bfbcfe2bf9d34e4994b208971624221e9ce7bd696e8a582e8f3ae37e27',
'xanim/pisser_pissidle':'805769e90b2614a936894c4a5dc5ead2384acc71fdb9d5f475cce6fc2d0b60f4'}
seen={}
for arch in sorted(assets.glob("pak*.pk3"),reverse=True):
    with zipfile.ZipFile(arch) as pack:
        for path in pack.namelist():
            k=path.casefold()
            if k in files and k not in seen:
                raw=pack.read(path)
                assert hashlib.sha256(raw).hexdigest()==files[k],k
                seen[k]=raw
assert seen.keys()==files.keys()
def tokens(k,n,*values):
    line=seen['maps/'+k+'.gsc'].splitlines()[n-1]
    assert all(v.encode() in line for v in values),(k,n)
tokens('pathfinder',30,'ambient_track','before battle','ambient_pathfinder_quiet')
tokens('pathfinder',32,'thread','set_ambient','before battle')
tokens('_utility',832,'ambientPlay','ambient_track',', 2)')
for n,why in enumerate(('fight','all done','pain','death'),1555):tokens('pathfinder',n,'thread','piss_stop',why)
tokens('pathfinder',1568,'playloopsound','Pissing_Guy')
tokens('pathfinder',1630,'waittill','notifier')
tokens('pathfinder',1633,'stoploopsound','Pissing_Guy')
tokens('pathfinder',1660,'anim_single','idle')
tokens('pathfinder',1661,'notify','all done')
tokens('pathfinder',1662,'anim_single','shakeout')
tokens('pathfinder_anim',88,'idle','pisser_pissidle')
tokens('_anim',235,'animscripted','single anim')
tokens('_anim',266,'anim_animationEndNotify')
tokens('_anim',267,'waittill','anime')
tokens('_anim',301,'waittillmatch','single anim','end')
tokens('_anim',302,'notify','anime')
version,frames,bones,flags,fps=struct.unpack_from('<HHHBB',seen['xanim/pisser_pissidle'])
assert (version,frames,bones,flags,fps)==(14,301,54,2,30)
scope=w/'candidate-src/src/game/gsc_host/g_cod1_actor_generic_host.inc'
assert b'root->intervals!=root->frames-1+(root->flags&1u)' in scope.read_bytes()
intervals=frames-1+(flags&1)
assert intervals==10*fps
night=json.loads((w/'MEDIA.json').read_bytes())['resource_pins']['sound/ambient/amb_night03.wav']
assert night['frames']==692224 and night['rate']==44100
record=dict(inputs=files,opening=[30,32],utility=832,scheduled=[1555,1556,1557,1558],play=1568,
    stop_wait=1630,stop=1633,idle=1660,notify=1661,selection=88,animation_wait=[266,267,301,302],
    frames=frames,intervals=intervals,rate=fps,length_ms=1000*intervals//fps,
    ambient_frames=night['frames'],ambient_rate=night['rate'],cause_proven_in_live_game=False)
o=w/'CUES.json'
if not o.exists() and __name__!='verify':
    with o.open('xb') as f:f.write((json.dumps(record,indent=2,sort_keys=True)+'\n').encode())
assert json.loads(o.read_bytes())==record
print('cue',record['length_ms'],'ms','ambient',round(1000*night['frames']/night['rate'],1),'ms')
