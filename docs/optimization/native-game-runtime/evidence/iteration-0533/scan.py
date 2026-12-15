from pathlib import Path
import sys,hashlib,zipfile,json,re
assets=Path(sys.argv[1])
w=Path('build/native-game-runtime/iteration-0533')
def sha(b):return hashlib.sha256(b).hexdigest()
idx={}
for pak in sorted(assets.glob("pak*.pk3")):
    with zipfile.ZipFile(pak) as z:
        for x in z.infolist():
            name=x.filename.lower().replace('\\','/')
            if name.endswith('.gsc'):idx[name]=(pak.name,z.read(x))
def clean(t):
    return re.sub(r'//[^\n]*|/\*.*?\*/',lambda m:'\n'*m.group(0).count('\n'),t,flags=re.S)

def pin(b):return {'sha256':sha(b),'bytes':len(b)}
groups=[]
rx=re.compile(r'(?i)\[\s*([^\]\n]+?)\s*\]\s*=\s*(\(*)\s*undefined\b')
for name,(pak,b) in sorted(idx.items()):
    t=clean(b.decode('cp1252','replace'))
    matches=[]
    for m in rx.finditer(t):
        line=t.count('\n',0,m.start())+1
        context=t[t.rfind('\n',0,m.start())+1:m.end()].strip()
        head=context.split('[',1)[0].strip().lower()
        matches.append(dict(line=line,owner=head.split('.')[0]if '.'in head or head=='game' else 'local',
            brackets=context.count('['),key='quoted' if '"'in m[1] else 'dynamic',grouped=bool(m[2]),statement=sha(context.encode())))
    if matches and not name.startswith('maps/mp/'):groups.append(dict(module=name,pak=pak,input=pin(b),sites=matches))
face=idx['animscripts/face.gsc'][1]
src=clean(face.decode('cp1252')).splitlines()
assert ''.join(src[301].split()).lower()=='self.facewaiting[self.facewaiting.size-1]=undefined;'
spots=[(p['module'],k['line'])for p in groups for k in p['sites']]
assert [t for t in spots if t[1]==302]==[('animscripts/face.gsc',302)]
assert set([('animscripts/predict.gsc',151),('maps/_anim.gsc',533),('maps/_scripted.gsc',178)])<=set(spots)
summary=dict(indexed=len(idx),sp_files=len(groups),observations=len(spots),
    quoted=sum(k['key']=='quoted'for p in groups for k in p['sites']),
    grouped=sum(k['grouped']for p in groups for k in p['sites']))
print(summary,[x['module']for x in groups])
(w/'SITES.json').write_bytes((json.dumps(dict(summary=summary,files=groups,scope='Comment-stripped one-line candidates by regex. Not a complete compiler listing or a dynamic invocation trace.'),indent=2)+'\n').encode())
