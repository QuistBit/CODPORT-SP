"""Pin structural receiver evidence only. No script bodies are exported."""
from pathlib import Path
import sys,hashlib,zipfile,json,re
w=Path('build/native-game-runtime/iteration-0409')
e=Path('docs/optimization/native-game-runtime/evidence')
pin=json.loads((e/'iteration-0403/ORIGINAL.json').read_bytes())['resources']['maps/pathfinder.gsc']
with zipfile.ZipFile(Path(sys.argv[1])/'main/pak4.pk3') as z:
    data=z.read('maps/pathfinder.gsc')
assert hashlib.sha256(data).hexdigest()==pin['sha256']
lines=data.decode('latin1').splitlines()
def line(n):return re.sub(r'\s+','',lines[n-1].split('//')[0].lower())
def calls(symbol):return [n for n in range(1,len(lines)+1) if symbol+'(' in line(n)]
assert calls('useanimtree')==[646,1105,1170,1407]
assert line(625).startswith('plane=spawnvehicle("xmodel/c47"')
assert 'planeattachpath(' in line(627) and 'planestartpath(' in line(630)
assert line(631)=='planethreadplane_animation();' and line(643)=='plane_animation()'
assert line(637)=='planedelete();'
for n,target in [(646,'self'),(1170,'self'),(1407,'chess_pieces')]:
    assert line(n)==target+'useanimtree(level.scr_animtree['+target+'.animname]);'
assert line(1102)=='parachute.animtree=#animtree;' and line(1105)=='parachuteuseanimtree(parachute.animtree);'
assert calls('assignanimtree')==[948,1168,1180,1192]
for n,owner in [(946,'spawn'),(1099,'parachute'),(1177,'spawn'),(1188,'parachute'),(1402,'chess_pieces')]:
    assert line(n).startswith(owner+'=spawn("script_model",')
for n in (948,1180,1192):
    assert line(n)==('parachute' if n==1192 else 'spawn')+'assignanimtree();'
assert all('setmodel(' in line(n) for n in (1101,1191,1403))
record=dict(sha256=pin['sha256'],kind='Static receiver sites only. No executed ordering inferred.',
    sites=calls('useanimtree'),vehicle=dict(spawn=625,attach=627,start=630,thread=631,selection=646,delete=637),
    field=dict(spawn=1099,setmodel=1101,store=1102,selection=1105),
    lookup=[646,1170,1407],helper=dict(entry=1168,callers=[948,1180,1192],script_model=[946,1177,1188]),
    direct=dict(spawn=1402,setmodel=1403,selection=1407))
(w/'SITES.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
print(record)
