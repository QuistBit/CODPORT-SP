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
w=Path('build/native-game-runtime/iteration-0504')
base=w.parent/'iteration-0503/candidate-src/src/game'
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
def f32(n):
 return struct.pack('<f',float(n))
classes=(base/'g_cod1_node_registry.inc').read_bytes().decode('latin1')
classes=re.findall(r'"(node_\w+)"',classes.split('static const char *const cod1NodeClasses[]={')[1].split('};')[0])
assert len(classes)==17
files={}
out={'scripts':{},'levels':{},'coverage':{}}
for archive in sorted(q.parent.glob('*.pk3')):
 with zipfile.ZipFile(archive) as z:
  for name in z.namelist():
   if not name.lower().endswith('.gsc'):continue
   d=z.read(name)
   if not re.search(rb'\bsetfriendlychain\s*\(',d,re.I):continue
   assert name not in files and archive==q
   files[name]=d
with zipfile.ZipFile(q) as z:
 utility=z.read('maps/_utility.gsc')
 t=strip(utility)
 for i,pat in [(891,'get_friendly_chain_node'),(893,'getentarray'),(896,'script_chain'),(909,'getnode'),(910,'return node')]:
  assert pat in t[i-1]
 out['utility']=dict(pin=pin(utility),lines=[891,893,896,909,910])
 for path,d in sorted(files.items()):
  ls=strip(d)
  calls=[]
  for j,s in enumerate(ls):
   if not re.search(r'\bsetfriendlychain\s*\(',s,re.I):continue
   assert re.fullmatch(r'level\.player\s+setfriendlychain\s*\(\s*chain\s*\)\s*;',s,re.I),(path,s)
   match=re.search(r'get_friendly_chain_node\s*\(\s*"([^"]+)"\s*\)',ls[j-1],re.I)
   assert match,(path,j)
   calls.append((j+1,match[1]))
  name=path[5:-4]
  out['scripts'][name]=dict(source=pin(d),lines=[i for i,_ in calls])
  bsp=z.read(path[:-3]+'bsp')
  rows=ents(bsp)
  nodes=[r for r in rows if r['classname'] in classes]
  assert not [r for r in rows if r['classname'].startswith('node_') and r not in nodes]
  triggers=[(j,r) for j,r in enumerate(rows) if r['classname']=='trigger_friendlychain']
  targets=[]
  for i,key in calls:
   chosen=[(j,r) for j,r in triggers if r.get('script_chain')==key]
   assert chosen,(path,i)
   index,r=chosen[0]
   found=[k for k,n in enumerate(nodes) if n.get('targetname')==r.get('target')]
   targets.append(dict(line=i,eligible=len(chosen),entity=index,authored=found))
  flat=bytearray()
  ids={}
  def token(s):return ids.setdefault(s,len(ids)+1) if s else 0
  for index,n in enumerate(nodes):
   typ=classes.index(n['classname'])+1
   fl=int(n.get('spawnflags','0'))
   fl=(fl|2 if typ in [16,17] else fl)&0xffff
   record=bytearray(116)
   struct.pack_into('<IHHHHH',record,0x24,typ,index,fl,token(n.get('targetname')),0,token(n.get('target')))
   record[0x48:0x4c]=f32(n.get('radius','0'))
   flat+=record
  facts=[dict(entity=i,flag=int(r.get('spawnflags','0')),matches=[k for k,n in enumerate(nodes) if n.get('targetname')==r.get('target')],field=('script_chain' in r),brush=r.get('model','').startswith('*')) for i,r in triggers]
  out['levels'][name]=dict(source=pin(bsp),entities=len(rows),nodes=len(nodes),triggers=facts,calls=targets,radii=sum('radius' in n for n in nodes),records=pin(flat))
  if __name__=='verify':assert (w/(name+'.bin')).read_bytes()==flat
  else:(w/(name+'.bin')).write_bytes(flat)
out['coverage']=dict(modules=len(files),sites=sum(len(v['lines']) for v in out['scripts'].values()),nodes=sum(r['nodes'] for r in out['levels'].values()),radii=sum(r['radii'] for r in out['levels'].values()),triggers=sum(len(r['triggers']) for r in out['levels'].values()))
assert out['scripts']['pathfinder']['lines']==[2205,2275]
save('SITES.json',out)
print(out['coverage'])
for name,r in out['levels'].items():print(name,sum(len(t['matches'])!=1 for t in r['triggers']),sum(len(t['authored'])!=1 or t['eligible']!=1 for t in r['calls']))
