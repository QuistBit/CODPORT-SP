"""Only Session/VM are returned by candidate. Caller glue is opt-in."""
from pathlib import Path
import runpy,hashlib,json
here=Path(__file__).resolve().parent
prior=here.parent/'x51'
x51=runpy.run_path(str(prior/'overlay.py'))
host='gsc_host/g_cod1_gsc_test.c'
session=x51['session']
vm=x51['vm']
pins={
 host:'2eeb496ce8b092bc6ae445409953f574bccb4d3386528f5ffc57980c207775ed',
 'gsc_host/g_cod1_actor_map_clock.inc':'731d2958d6c8d4a1fce50f826efad54cf7fa991491fb58a3874631df900ca63b',
 'gsc_host/g_cod1_actor_spawn_sight.inc':'63765f6ba46bbd1e4f8e3198fe61d55c073f11401987e537f7bf674facf97eae',
 'gsc_host/g_cod1_entity_host.c':'3f9815dace2c1295c06388f1ecda71bb6c38fd2cbaae97ca1d634d5adf2a4f60',
 'g_main.c':'2cf2091fbc31fb9a283a796a0c055dc7f0c23b7cded9ef3bd57275d8999102f8'}
def sha(b):return hashlib.sha256(b).hexdigest()
def text(f):return (here/f).read_text('utf-8-sig')
def checked(game):
 out={}
 for name,digest in pins.items():
  b=(Path(game)/name).read_bytes()
  if sha(b)!=digest:raise ValueError(name)
  out[name]=b.decode('utf-8-sig').replace('\r\n','\n')
 return out
def candidate(game):
 old=checked(game)
 h=old[host]
 start=h.index('typedef struct {\n GscEntityRef ref;\n int previous,now,gameFrame;')
 seal=h[start:h.index('} C141Seal;',start)+len('} C141Seal;')]
 if seal not in old['g_main.c']:raise ValueError('seal')
 files=x51['candidate'](game)
 if {k:sha(v.encode()) for k,v in files.items()}!=json.loads((prior/'receipt.json').read_bytes())['generated']:
  raise ValueError('X51')
 files[session]+='\n'+seal+'\n'+text('session.inc')
 return files
def host_adapter():
 code=text('session.inc')
 start=code.index('int X52BoundRead(')
 return 'extern '+code[start:code.index('{',start)]+';\n'+text('host.inc')
