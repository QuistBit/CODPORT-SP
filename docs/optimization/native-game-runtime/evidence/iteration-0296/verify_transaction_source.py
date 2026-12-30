"""Verify pinned original inputs and current production identity, without execution."""
from pathlib import Path
import argparse,json,hashlib,struct
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--game',type=Path,required=True);p.add_argument('--image',type=Path,required=True);p.add_argument('--api-table',type=Path,required=True);a=p.parse_args();here=Path(__file__).parent
 def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
 def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
 c=read(here/'TRANSACTION_CONTRACT.json');m=read(here/'SOURCE_MANIFEST.json')
 assert sha(a.game)==c['original_GAME_sha256']and sha(a.image)==c['original_ENGINE_image_sha256']and sha(a.api_table)==c['captured_API_table_sha256']
 assert struct.unpack_from('<I',a.api_table.read_bytes(),39*4)[0]==int(c['activation_gate']['target'],16)
 data={'GAME':(a.game.read_bytes(),0x20000000),'ENGINE':(a.image.read_bytes(),0x400000)}
 for x in c['spans']:
  b,base=data[x['input']];start=int(x['address'],16);end=int(x['end_exclusive'],16);assert hashlib.sha256(b[start-base:end-base]).hexdigest()==x['sha256']
 for x in c['reused']:assert sha(a.root/'docs/optimization/native-game-runtime'/x['path'])==x['sha256']
 for x in m['production_files']:assert sha(a.root/x['path'])==x['sha256']
 for x in m['test_sources']:assert sha(a.root/x['path'])==x['sha256']
 print(json.dumps(dict(status='PASS_SOURCE_BINARY_IDENTITIES',spans=len(c['spans']),closed_functions=c['closed_functions'],original_native_execution=False)))
if __name__=='__main__':main()
