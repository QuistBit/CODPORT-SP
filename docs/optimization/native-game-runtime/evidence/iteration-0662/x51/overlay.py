"""Pure Session and VM overlay for E0659. GAME is deliberately not altered."""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
pins={
  "cod1_gsc/gsc_session.c": "3bef265423c01c50037ffff8a8c702f58d3202b5bff58cc0f10e641fc00f0cdb",
  "cod1_gsc/gsc_fixture.c": "41d8b25ec6b3b3d670d275e6039c0d7d819f35c4527724d602351389e442a7b3",
  "cod1_gsc/gsc_vm_r243_time_root.inc": "2002ba0bb07fc994a4d0237093a9662934c69386c708729c4be37f4ac4f4eaf2",
  "cod1_gsc/gsc_session_map_actor_animations.inc": "de63b31f86911de129bd6a89d98444d2b33c31fb1c8d6309c43e4edc79c57456",
  "cod1_gsc/gsc_vm_r237_frame_buckets.inc": "3b922cb7fc998ae3cc6b520fcc299c60e2aa53224fdf910e59cab2a48d6035e4",
  "cod1_gsc/gsc_vm_r243_controller_driver.inc": "4487eb48033c0bbf90e4916e25a09e5db49898b371da13875ad4d116f70a2da2",
  "cod1_gsc/gsc_fixture.h": "7d464e6a6e57862be499e5fc18a50760cb8dda87fb391cac084e2221c08601db",
  "cod1_gsc/gsc_vm_r243_staged_descriptor.inc": "a1d7359da49bfb8e9786b6386abc11339ffa4d676f3bed9100891c122f78f8d3",
  "cod1_gsc/gsc_session_actor_bootstrap.inc": "0e89166bc546af174b6239590f50940baef69ff269f8a340af05666915ae99d7",
  "cod1_gsc/gsc_session.h": "56980b8e2e32a76302fd9e1fdda206de1f22fa7d28e43aca207e63fa4796615a",
  "cod1_gsc/gsc_vm_lifetime.inc": "c17955bd0912dc7bc7bda06f7ba484a61ccc39341cf3e15ddd61c598f08ca322",
  "cod1_gsc/gsc_vm_state.inc": "0913627a564be73df09983fcb3702304bd01acd2a6b058363256e72a52373e07",
  "gsc_host/g_cod1_actor_thread_authority.inc": "542c7b3e6dcd3c76e50903991a22b0ad4432b64672031143947f31ba743d8131",
  "gsc_host/g_cod1_actor_presence.inc": "6402a9670d2d24edd675eec4f2e850863d722cba0265cf8c7af7cb9f1ee98a6c",
  "gsc_host/g_cod1_actor_bootstrap_host.inc": "1b36523a2b96a98c3d894a19b1090c1b15857a3e2131a571d83923f8ee562571",
  "cod1_gsc/gsc_session_r243_thread_start.inc": "f7bad25b7d4e41d46873cd6608285eabf410883a6dcd2ef11c24583141b5cab4",
  "cod1_gsc/gsc_session_r237_frame_buckets.inc": "12991f2d7b15893dd7cadf079eac2f5f5fc2ee9bc47eec94c2f86ac0d2eaf818",
  "cod1_gsc/gsc_program_function_cache.inc": "869d126adbf9559a9b8c0305e87ae48fbdff1686154ae9a80b2b8bb38438d362"
}
session='cod1_gsc/gsc_session.c'
vm='cod1_gsc/gsc_fixture.c'
def text(name):return (here/name).read_text('utf-8-sig')
def sha(b):return hashlib.sha256(b).hexdigest()
def inputs(game):
 out={}
 for name,digest in pins.items():
  b=(Path(game)/name).read_bytes()
  if sha(b)!=digest:raise ValueError(name)
  out[name]=b.decode('utf-8-sig').replace('\r\n','\n')
 return out
def once(s,mark,new):
 if s.count(mark)!=1:raise ValueError(mark)
 return s.replace(mark,new)
def header():
 return text('request.inc')+'\n'+text('witness.inc')
def candidate(game):
 old=inputs(game)
 m='GscEntityScriptEntry bsp_entries[GSC_AI_ARRAY_CAPACITY];\n};'
 src=once(old[session],m,m[:-2]+'    uint64_t x51Stamp;uint32_t x51Spent[32];\n};')
 m='static void session_clear(GscSession *s) {'
 src=once(src,m,m+'\n    s->x51Stamp=0;memset(s->x51Spent,0,sizeof(s->x51Spent));')
 witness=text('vm.inc')
 proto='extern '+witness[witness.index('X51Witness X51Inspect('):witness.index('{')]+';\n'
 return {session:src+'\n'+header()+proto+text('session.inc'),
         vm:old[vm]+'\n'+header()+witness}
