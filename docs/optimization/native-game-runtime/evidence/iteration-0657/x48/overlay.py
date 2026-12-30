"""Pure in-memory overlay. Input is X42 candidate(game_root, m49_directory)."""
import hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
vm='cod1_gsc/gsc_fixture.c'
session='cod1_gsc/gsc_session.c'
host='gsc_host/g_cod1_gsc_test.c'
main='g_main.c'
units=(main,host,session,vm)
base={
  "cod1_gsc/gsc_fixture.c": "0e9ae57afe7bb35eba3b4b6e9086b816f9e4d16401076e70e94d6b9eb2202778",
  "cod1_gsc/gsc_session.c": "1b00b588e3bdabf5b03ed65eee8392f9a9d78489852f4eb48844f893b522d83e",
  "cod1_gsc/gsc_session_map_actor_animations.inc": "de63b31f86911de129bd6a89d98444d2b33c31fb1c8d6309c43e4edc79c57456",
  "cod1_gsc/gsc_session_r243_controller.inc": "a7be2d98f2ab14603e8035945d2bb09376bd309a0ec955f8db9316a96285825b",
  "cod1_gsc/gsc_fixture.h": "7d464e6a6e57862be499e5fc18a50760cb8dda87fb391cac084e2221c08601db",
  "cod1_gsc/gsc_vm_r243_controller_driver.inc": "4487eb48033c0bbf90e4916e25a09e5db49898b371da13875ad4d116f70a2da2",
  "cod1_gsc/gsc_session_map_controller_begin.inc": "147ef4f906317a34c6f8858d8f81c8611086cc54617a2e3a69400929cdc63396",
  "g_cod1_actor_thread_authority.h": "2d6a49d5a2c35561e4ced61a5f0800b01a79b2fe4d9ef63860ff6c3ce90c5daf",
  "gsc_host/g_cod1_actor_thread_authority.inc": "542c7b3e6dcd3c76e50903991a22b0ad4432b64672031143947f31ba743d8131"
}
expected={
  "g_main.c": "ebeea346af94faba2a8b66c9f4a333851b675ec8187798550ff5bdb133b6e804",
  "gsc_host/g_cod1_actor_map_clock.inc": "731d2958d6c8d4a1fce50f826efad54cf7fa991491fb58a3874631df900ca63b",
  "gsc_host/g_cod1_entity_host.c": "3f9815dace2c1295c06388f1ecda71bb6c38fd2cbaae97ca1d634d5adf2a4f60",
  "gsc_host/g_cod1_gsc_test.c": "3393123059e9c74a4e2c383d110c958d3d2387d87ec0890be9f2384374bd3b7f"
}

def digest(b):return hashlib.sha256(b).hexdigest()
def need(ok,name):
 if not ok:raise ValueError(name)
def fragment(name):return (here/name).read_text('utf-8-sig')
def once(s,mark,body):
 need(s.count(mark)==1,mark)
 return s.replace(mark,body)
def candidate(game_root,x42):
 root=Path(game_root)
 for k,h in expected.items():
  need(k in x42 and isinstance(x42[k],str) and digest(x42[k].encode())==h,k)
 need(not set(base).intersection(x42),'unexpected earlier VM overlay')
 src={}
 for k,h in base.items():
  b=(root/k).read_bytes()
  need(digest(b)==h,k)
  src[k]=b.decode('utf-8-sig').replace('\r\n','\n')
 owner=fragment('../x47/owner.inc')
 need(digest(owner.encode())=='a5683e681727a1ef4706de88ff8dfb66c7a65e4bd48d35da681e714e559277cd','X47 owner')
 shared=owner[owner.index('enum X47Kind'):owner.index('static X47View x47_read')]
 reader=owner[owner.index('static X47View x47_read'):owner.index('/* Compare ordered')]
 runtime=fragment('runtime.inc')
 bridge=fragment('session.inc')
 def proto(s):return 'extern '+s[:s.index('{')]+';\n'
 out=dict(x42)
 anchor='#include "gsc_vm_r243_controller_driver.inc"'
 out[vm]=once(src[vm],anchor,anchor+'\n'+shared+reader+runtime)
 out[session]=src[session]+'\n'+shared+proto(runtime)+bridge
 marker='int X42Started(int frame){'
 out[host]=once(out[host],marker,shared+proto(bridge)+fragment('host.inc')+'\n'+marker)
 mark='extern int X42Started(int);'
 s=once(out[main],mark,mark+'\nextern void X48AfterSample(const C141Seal*,int);')
 mark=' x42.rc[n]=C141Read(p);'
 out[main]=once(s,mark,mark+'\n if(x42.rc[n]==1)X48AfterSample(p,n);')
 return out
