"""Verify native caller/ABI metadata against private, pinned original inputs."""
from pathlib import Path
import argparse,json,struct,hashlib
p=argparse.ArgumentParser();p.add_argument('--game',type=Path,required=True);p.add_argument('--engine-image',type=Path,required=True);p.add_argument('--api-table',type=Path,required=True);a=p.parse_args()
E=Path(__file__).parent;c=json.loads((E/'NATIVE_POSTINIT_CONTRACT.json').read_text());sha=lambda b:hashlib.sha256(b).hexdigest()
data={'GAME':a.game.read_bytes(),'ENGINE':a.engine_image.read_bytes()};api=a.api_table.read_bytes()
for key,blob in data.items():assert len(blob)==c['inputs'][key]['bytes'] and sha(blob)==c['inputs'][key]['sha256']
assert len(api)==408 and sha(api)==c['inputs']['API102']['sha256'];slots=struct.unpack('<102I',api)
game=data['GAME'];pe=struct.unpack_from('<I',game,0x3c)[0];nsec=struct.unpack_from('<H',game,pe+6)[0];opt=struct.unpack_from('<H',game,pe+20)[0];base=struct.unpack_from('<I',game,pe+24+28)[0];sections=[]
for n in range(nsec):
 off=pe+24+opt+n*40;vsz,rva,size,foff=struct.unpack_from('<IIII',game,off+8);sections.append((rva,size,foff))
def at(key,va,size):
 if key=='ENGINE':off=va-0x400000
 else:
  rva=va-base;matches=[foff+rva-start for start,length,foff in sections if start<=rva and rva+size<=start+length];assert len(matches)==1;off=matches[0]
 blob=data[key][off:off+size];assert len(blob)==size;return blob
for row in c['functions']:
 start=int(row['start'],16);end=int(row['end_exclusive'],16);assert sha(at(row['image'],start,end-start))==row['sha256']
 if row['terminal']=='RET':assert at(row['image'],end-1,1)==b'\xc3'
 if row['terminal']=='RET4':assert at(row['image'],end-3,3)==b'\xc2\x04\x00'
for row in c['edges']:
 va=int(row['instruction'],16);raw=at(row['image'],va,6)
 if row['kind']=='direct':assert raw[0]==0xe8 and va+5+struct.unpack_from('<i',raw,1)[0]==int(row['target'],16)
 else:assert raw[:2]==b'\xff\x15' and struct.unpack_from('<I',raw,2)[0]==0x200e9938+row['index']*4 and slots[row['index']]==int(row['target'],16)
for row in c['core_cleanup_tables']:
 raw=at('ENGINE',int(row['address'],16),28);assert sha(raw)==row['sha256'];targets=struct.unpack('<7I',raw);assert list(map(hex,targets))==row['targets'] and all(0x4690b0<=x<0x46933c for x in targets)
print(json.dumps(dict(status='PASS',function_spans=len(c['functions']),caller_edges=len(c['edges']),cleanup_tables=len(c['core_cleanup_tables']),native_instructions_executed=False,original_bytes_published=False)))
