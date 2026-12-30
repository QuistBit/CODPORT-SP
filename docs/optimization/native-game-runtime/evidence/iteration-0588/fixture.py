"""Private V59 input and the original failing request. No data are published."""
from pathlib import Path
import runpy,sys,hashlib,json,zipfile,struct,re
w=Path('build/native-game-runtime/iteration-0588')
d=Path('docs/optimization/native-game-runtime/evidence')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def checked(n,name):
    x=d/f'iteration-{n:04d}'
    data=(x/name).read_bytes().replace(b'\r\n',b'\n')
    manifest=json.loads((x/'MANIFEST.json').read_bytes())
    registered=manifest.get('files',manifest)[name]
    assert pin(data)==registered or pin((x/name).read_bytes())==registered
    return data
def write(name,data):
    p=w/name
    if __name__!='verify' and not p.exists():p.write_bytes(data)
    assert p.read_bytes()==data
previous=json.loads(checked(587,'ENTRY.json'))['effect']['first_refusal']
log=(w.parent.parent/'native-campaign-runtime/e0589-scan-observe/profile/main/console.log').read_bytes().decode('latin-1').splitlines()
line=next(l for l in log if l.startswith('[E0589 sight]'))
def point_words(name):
 m=re.search(r' '+name+r'=([a-f0-9]{8},[a-f0-9]{8},[a-f0-9]{8})',line)
 assert m
 return struct.pack('<3I',*(int(v,16) for v in m[1].split(',')))
se=point_words('s')+point_words('e')
assert point_words('o')==bytes(12)==point_words('a')
assert pin(se)['sha256']==previous['input_sha256']=='083bd125aa76ba4894e8f12803db053e8a642a266b2d3404bdbb82b3e0d27900'
write('failed.bin',se)
prior=json.loads((d/'iteration-0036/campaign-module-metadata.json').read_bytes())
rec=sorted((r for r in prior['BSP_members']if r['map_category']!='mp-path'),key=lambda r:r['fs_key'])[12]
assert rec['fs_key'].lower()=='maps/pathfinder.bsp'
if __name__=='verify':raw=(w/'map.bin').read_bytes()
else:
    with zipfile.ZipFile(Path(sys.argv[1])/rec['archive']) as z:raw=z.read(rec['member'])
assert pin(raw)['sha256']==rec['sha256']
write('map.bin',raw)
def lump(n):
    count,offset=struct.unpack_from('<II',raw,8+n*8)
    return raw[offset:offset+count]
table=lump(27)
ranges={i:struct.unpack_from('<6I',table,48*i+24) for i in [26,62,65]}
assert [(m,v[3],v[5]) for m,v in ranges.items()]==[(26,0,1),(62,0,1),(65,1,0)]
sid=struct.unpack_from('<I',lump(23),4*ranges[65][2])[0]
material,kind,_,a,b,_,_=struct.unpack_from('<HBBHHII',lump(24),16*sid)
flags,contents=struct.unpack_from('<II',lump(0),material*72+64)
assert (sid,kind,a,b,contents)==(2891,0,3,3,0x20020000) and (contents&0x02820011)==0x20000
selector=checked(346,'extract_server_sight_sections.py')
select={'__name__':'extract'}
exec(compile(selector,'extract_server_sight_sections.py','exec'),select)
sections=select['extract'](w/'candidate-src/src')
write('server_sections.inc',sections.encode())
for n,name in [(343,'verify_retail_brush_sight.py'),(341,'verify_retail_grenade_engine_paths.py')]:
    checked(n,name)
print('target model=65 surface=2891 curve=3x3 collision_mask=20000')
living=(w/'candidate-src/src/server/sv_cod1_spatial.inc').read_text('utf-8')
cm=(w/'candidate-src/src/qcommon/cm_local.h').read_text('utf-8')
handles=[x for x in cm.splitlines() if x.startswith(('#define BOX_MODEL_HANDLE ','#define CAPSULE_MODEL_HANDLE '))]
assert len(handles)==2
keys=[select['function'](living,k) for k in ('CS_KeyEqual','CS_KeyValid')]
write('target_sections.inc',('\n'.join(handles+keys)+'\n').encode())
