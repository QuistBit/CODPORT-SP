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
sites=[];contexts=[]
for archive in sorted(q.parent.glob('*.pk3')):
 with zipfile.ZipFile(archive) as z:
  for name in z.namelist():
   if not name.lower().endswith('.gsc'):continue
   raw=z.read(name)
   where=[]
   for line,stmt in enumerate(strip(raw),1):
    for match in rx.finditer(stmt):
     if '::' in stmt[:match.start()][-2:]:continue
     k=match[1].lower();where.append([k,line]);contexts.append((k,name,line,stmt))
   if where:sites.append(dict(file=name.lower(),pk3=archive.name,source=pin(raw),sites=where))
from collections import Counter
counts=dict(Counter(k for k,n,l,s in contexts))
assert counts==dict(allowedstances=82,settargetentity=37,useturret=15,setmode=26,setanimknobrestart=49,shellshock=6,setnormalhealth=21,entercriticalsection=2,leavecriticalsection=2)
assert len(sites)==41
print(counts)
print(Counter(n for k,n,l,s in contexts if k=='setanimknobrestart'))
save('SITES.json',dict(names=selected,counts=counts,files=sites,scope='GSC name and line matches after comment stripping, omitting explicit :: calls. Execution unproved.'))
