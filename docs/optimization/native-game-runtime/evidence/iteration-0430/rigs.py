from pathlib import Path
import struct,hashlib,subprocess,sys,json,zipfile
w=Path('build/native-game-runtime/iteration-0430')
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
from original import original
model=resource(0,'xmodel/parachute_animrig')
parts=resource(0,'xmodelparts/parachute_animrig1')
other=resource(0,'xmodel/parachute_animrig_churchguy')
lod=resource(0,'xmodelparts/parachute_animrig_churchguy1')
matrix,reference=original(Path(sys.argv[2]).parent,parts,lod)
data=struct.pack('<I',len(model))+model+struct.pack('<I',len(parts))+parts+struct.pack('<I',len(other))+other+struct.pack('<I',len(lod))+lod+matrix
for word in names:
    assert word in atr
    b=resource(0,'xanim/'+word)
    data+=struct.pack('<I',len(b))+b
p=subprocess.run([str((w/('rig-'+mode)/'rig.exe').resolve())],input=data,stdout=subprocess.PIPE,check=True)
result={'inputs':pins,'original':reference,'counts':{}}
for line in p.stdout.decode().splitlines():
    print(line)
    k,*values=line.split()
    if k=='bind':
        result[k]=dict(bones=int(values[0]),index=int(values[1]),required=int(values[2]),max_abs_error=float(values[3]))
    elif k=='tree':
        assert values==['15','1','1','2']
        result[k]=dict(rejected_by_find=15,unbound_catalog_before_playback=True,configstring_change_only_rejected_by_eligible=True,callback_fences=2)
    elif k=='query':result[k]=dict(raw_lookup=list(map(int,values[:3])),fenced=int(values[3]),replacement_index=int(values[4]),restored_index=int(values[5]))
    else:
        columns=['tracks','mapped','missing','chain_tracks','tag_tracks','paired_samples','matrix_bit_changes','different_from_bind']
        assert len(values)==len(columns)
        result['counts'][names[int(k[-1])]]=dict(zip(columns,map(int,values)))
assert len(result['counts'])==3 and result['query']['fenced']==12 and result['bind']['index']==2
(w/('rig-'+mode+'.json')).write_bytes((json.dumps(result,indent=2)+'\n').encode())
