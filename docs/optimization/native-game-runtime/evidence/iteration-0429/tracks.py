from pathlib import Path
import struct,hashlib,subprocess,sys,json,zipfile
w=Path('build/native-game-runtime/iteration-0429')
mode=sys.argv[1]
assert mode in ['plain','asan']
pins={}
def resource(n,path):
    with zipfile.ZipFile(Path(sys.argv[2])/f'pak{n}.pk3') as z:data=z.read(path)
    pins[path]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    return data
script=resource(4,'maps/pathfinder.gsc').lower().splitlines()
for line,word in [(836,b'spawn_parachute'),(840,b'tag_player'),(846,b'player_anim'),(1101,b'parachute_animrig'),(1104,b'%player_landing_roll')]:
    assert word in script[line-1]
names=['player_landing_roll','parachute_landing_roll','parachute_landing_firm']
atr=resource(5,'animtrees/animation_rig_parachute.atr').decode('ascii').split()
data=b''
for word in names:
    assert word in atr
    b=resource(0,'xanim/'+word)
    data+=struct.pack('<I',len(b))+b
p=subprocess.run([str((w/('track-'+mode)/'track.exe').resolve())],input=data,stdout=subprocess.PIPE,check=True)
columns=['intervals','bones','found','rotation_keys','translation_keys','changed_rotation','changed_translation']
result={'inputs':pins,'counts':{}}
for line in p.stdout.splitlines():
    k,*values=map(int,line.split())
    assert len(values)==len(columns)
    result['counts'][names[k]]=dict(zip(columns,values))
    print(names[k],values)
assert len(result['counts'])==3
(w/('track-'+mode+'.json')).write_bytes((json.dumps(result,indent=2)+'\n').encode())
