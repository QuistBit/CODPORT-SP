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
w=Path('build/native-game-runtime/iteration-0508')
base=w.parent/'iteration-0507/candidate-src/src/game'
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

audit=json.loads((ev/'iteration-0402/BINDINGS.json').read_bytes())['sites']
all_sites={row['name'].lower():row for row in audit}
methods=list(all_sites)
sources={f.relative_to(base).as_posix():f.read_bytes().lower() for f in (base/'cod1_gsc').rglob('*') if f.is_file() and f.suffix in ('.inc','.h','.c')}
literal={key:[name for name,d in sources.items() if b'"'+key.encode()+b'"' in d] for key in methods}

assert len(methods)==59
selected=['melee','animcustom','pushplayer']
sites={};contexts=[]
for archive in sorted(q.parent.glob('*.pk3')):
 with zipfile.ZipFile(archive) as z:
  for name in z.namelist():
   if not name.lower().endswith('.gsc'):continue
   raw=z.read(name)
   where=[]
   for line,stmt in enumerate(strip(raw),1):
    for k in selected:
     if re.search(r'\b'+k+r'\s*\(',stmt,re.I):
      where.append([k,line]);contexts.append((k,name,line,stmt))
   if where:sites[name.lower()]={'pk3':archive.name,'source':pin(raw),'sites':where}
from collections import Counter
counts=dict(Counter(k for k,n,l,s in contexts))
assert counts==dict(animcustom=15,pushplayer=7,melee=1)
assert all('::' in s or k!='animcustom' for k,n,l,s in contexts)
aliases=[row for row in audit if row['name'].lower() in selected]
assert len(aliases)==3
save('SITES.json',dict(symbols=aliases,sites=sites,counts=counts))
print(counts)
