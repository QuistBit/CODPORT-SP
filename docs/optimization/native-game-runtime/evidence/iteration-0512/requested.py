from pathlib import Path
import sys,zipfile,struct,re,hashlib,json
q=Path(sys.argv[1])/'pak4.pk3'
def ents(b):
 assert b[:8]==b'IBSP;\0\0\0'
 n,a=struct.unpack_from('<II',b,8+8*29)
 t=b[a:a+n].rstrip(b'\0').decode('latin1')
 rows=[dict((k.lower(),v) for k,v in re.findall(r'"([^"]*)"\s*"([^"]*)"',r)) for r in re.findall(r'\{([^{}]*)\}',t)]
 assert all('classname' in r for r in rows) and len(rows)==t.count('{')==t.count('}')
 return rows
ev=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0512')
base=w.parent/'iteration-0511/candidate-src/src/game'
def sha(d):return hashlib.sha256(d).hexdigest()
def pin(d):return dict(bytes=len(d),sha256=sha(d))
def save(name,v):
 d=(json.dumps(v,indent=2)+'\n').encode()
 if __name__=='verify':assert (w/name).read_bytes()==d
 else:(w/name).write_bytes(d)
def strip(d):
 s=d.decode('latin1')
 s=re.sub(r'/\*.*?\*/',lambda g:'\n'*g[0].count('\n'),s,flags=re.S)
 return [t.split('//')[0].strip() for t in s.splitlines()]

selected='setanimknobrestart entercriticalsection leavecriticalsection shellshock setnormalhealth allowedstances useturret setmode settargetentity'.split()
rx=re.compile(r'\b('+'|'.join(selected)+r')\s*\(',re.I)

z=zipfile.ZipFile(q.with_name('pak5.pk3'))
roots={}
rows=[]
for f in ('animscripts/cover_left.gsc','animscripts/cover_right.gsc'):
 raw=z.read(f)
 roots[f]=pin(raw)
 for n,t in enumerate(strip(raw),1):
    if 'anim_semiautofire' not in t.lower() or '%' not in t:continue
    where=t.lower().split('["anim_semiautofire"]')[1].split(']')[0][2:-1]
    name=t.lower().split('%')[1].split(';')[0].strip()
    rows.append((f,n,where,name))
gsc=z.read('animscripts/corner.gsc')
roots['animscripts/corner.gsc']=pin(gsc)
for ix,where in enumerate(('left','middle','right')):
 cmd=re.sub(r'\s','',strip(gsc)[82+ix].lower())
 assert cmd=='selfsetanimknobrestart(corneranims["anim_semiautofire"]["'+where+'"],1,.1,0);',cmd
names=[]
for line in strip((w.parent/'iteration-0418/human.atr').read_bytes()):
 if not line:continue
 if line[0] in '{}':continue
 names.append(line.split(':')[0].strip().lower())
print(len(names),len(rows),len(set(k for f,n,a,k in rows)))
assert len(rows)==42
from collections import Counter
print(Counter(a for f,n,a,k in rows))
assert len(names)==2077 and len(set(k for f,n,a,k in rows))==42
assert all(a==('left','middle','right')[i%3] and names.count(k)==1 for i,(f,n,a,k) in enumerate(rows))
items={}
for p in sorted(q.parent.glob('pak*.pk3')):
 with zipfile.ZipFile(p) as arc:
    for x in arc.namelist():
        k=x.lower().replace('\\','/')
        if not k.startswith('xanim/') or k[6:] not in {r[3] for r in rows}:continue
        items[k[6:]]=dict(pk3=p.name,asset=pin(arc.read(x)))
records=[dict(src=f,line=n,channel=a,ordinal=names.index(k)+1,**items[k]) for f,n,a,k in rows]
save('REQUESTED.json',dict(roots=roots,records=records))
print(len(records),sum(item['asset']['bytes'] for item in records))
