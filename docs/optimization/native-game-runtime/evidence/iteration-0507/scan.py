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
w=Path('build/native-game-runtime/iteration-0507')
base=w.parent/'iteration-0506/candidate-src/src/game'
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
incoming={};calls={};meta={}
for archive in sorted(q.parent.glob('*.pk3')):
 with zipfile.ZipFile(archive) as z:
  for name in z.namelist():
   if not name.lower().endswith('.gsc'):continue
   raw=z.read(name)
   where=[]
   for line,stmt in enumerate(strip(raw),1):
    for k in ('cantattackfromcover','issuppressed','canattackenemynode'):
     if re.search(r'\b'+k+r'\s*\(',stmt,re.I):where.append([k,line])
   if where:incoming[name.lower()]={'pk3':archive.name,'source':pin(raw),'sites':where}
for name,x in incoming.items():
 for k,line in x['sites']:calls.setdefault(k,[]).append([name,line])
print('patterns',[(k,len(v)) for k,v in calls.items()])
program=(base/'cod1_gsc/gsc_fixture.c').read_text(encoding="utf-8-sig")
t=program[program.index('static int entity_method_descriptor('):program.index('static int entity_method_arity(')]
for f in ['gsc_player_descriptor.inc','gsc_vehicle_methods_descriptor.inc']:
 t+='\n'+(base/'cod1_gsc'/f).read_text(encoding='utf-8-sig')
flags=sorted(set(re.findall(r'g->(\w+)',t))|set('names_syntax actor_method_selected turret_animations_selected turrets_selected actor_look_selected entity_links_selected'.split()))

def put(n,t):
 data=t.encode()
 if __name__=='verify':assert (w/n).read_bytes()==data
 else:(w/n).write_bytes(data)
assert all(re.fullmatch(r'[a-z0-9_]+',k) for k in methods)
assert {k:len(v) for k,v in calls.items()}==dict(issuppressed=14,cantattackfromcover=1,canattackenemynode=1)
save('SITES.json',dict(original=pin((ev/'iteration-0402/BINDINGS.json').read_bytes().replace(b'\r\n',b'\n')),inputs=incoming,prior_literal=literal,switches=flags,order=methods))
put('names.inc',',\n'.join('"'+k+'"' for k in methods)+'\n')
put('switches.inc',''.join('    g->'+k+'='+('7' if k=='actor_float_selected' else '2' if k in ['entity_collision_selected','actor_goal_selected','stance_selected','carbine_items_selected'] else '1')+';\n' for k in flags))
