"""Pin/address corroboration for the manually inspected native firstthink trace.
No retail bytes/disassembly emitted; no native execution or emulator claim.
"""
from pathlib import Path
import argparse,importlib.util,json,hashlib,struct
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',required=True);p.add_argument('--engine',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
source=Path(__file__).parent.parent/'iteration-0110/qualify_pose_contract.py';spec=importlib.util.spec_from_file_location('image',source);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
g=m.Image(a.game,737280,'27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577');e=m.Image(a.engine,21393408,'4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02')
assert e.word(0x44b310+0x3b*4)==0x44a828
assert e.relative_call_sites(0x44a828,0x44a858,0x44e6c0)==['0x44a849']
assert g.span(0x200228f9,0x200228fb)==bytes([0x6a,0x3b])
assert g.span(0x200228d2,0x200228d4)==bytes([0x6a,0x11])
assert g.span(0x2002294b,0x2002294e)==bytes([0x89,0x4a,0x4c])
assert struct.unpack('<f',g.span(0x2009a1b8,0x2009a1bc))[0]==1
assert struct.unpack('<f',g.span(0x2009a49c,0x2009a4a0))[0]==-3
spans=[('GAME-trace-tail',g,0x200228c9,0x20022959),('ENGINE-syscall59-wrapper',e,0x44a828,0x44a858),('ENGINE-pass-table-index',e,0x44e82d,0x44e886)]
r={'status':'PINNED_STATIC_ADDRESS_READBACK','GAME_sha256':g.digest,'ENGINE_sha256':e.digest,'syscall':59,'wrapper':'0x44a828','callee':'0x44e6c0','point_hull':'NULL/NULL normalized to zero vectors','mask':17,'priority_map_address':'0x200a5aec','scheduling_prefix':'handler12, nextthink=GAMEtime+50 before any tag lookup','rays':'indices0..30, pitch=-3*i; first fraction<1 stops','hit_write':'only native turret record+0x4c/restPitch = selected pitch, including negative zero at i0','all_clear':'restPitch unchanged','pass_argument':'GAME entity ushort+6; this ENGINE consumer uses it as entity-table index and reads owner+0xf8, not as DObj-pool pointer','priority_boundary':'Port point lane lacks model-priority map input; native DObj locational narrowphase remains UNAVAILABLE, not a primitive fallback','spans':[{'name':n,'start':hex(x),'end':hex(y),'sha256':hashlib.sha256(im.span(x,y)).hexdigest()}for n,im,x,y in spans],'limits':'Manually read bounded dataflow corroborated by pinned bytes; no runtime numeric/whole-trace equivalence or original GAME execution.'}
a.output.write_text(json.dumps(r,indent=2)+'\n');print(r['status'])
