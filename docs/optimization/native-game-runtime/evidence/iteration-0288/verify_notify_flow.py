"""Verify E0290 source/binary identity; this does not execute original notify."""
from pathlib import Path
import argparse,json,hashlib,struct,subprocess
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--image',type=Path);p.add_argument('--game',type=Path);a=p.parse_args();here=Path(__file__).parent;c=read(here/'NOTIFY_ARGUMENT_FLOW.json');root=a.root.resolve();d=root/'docs/optimization/native-game-runtime'
    assert subprocess.check_output(['git','rev-parse','HEAD:src'],cwd=root,text=True).strip()==c['active_src_tree']
    for row in c['source_pins']:assert sha(root/row['path'])==row['sha256']
    for row in c['reused']:assert sha(d/row['path'])==row['sha256']
    if a.image:
        raw=a.image.read_bytes();assert sha(a.image)==c['original_ENGINE_image_sha256']
        for row in c['ENGINE_spans']:
            at=int(row['address'],16)-0x400000;end=int(row['end_exclusive'],16)-0x400000;assert hashlib.sha256(raw[at:end]).hexdigest()==row['sha256']
        for row in c['selected_VM_opcodes']:assert hex(struct.unpack_from('<I',raw,int(row['table_address'],16)-0x400000)[0])==row['target']
        row=c['statement_AST_dispatch'];assert hashlib.sha256(raw[0x599b4:0x599b4+61]).hexdigest()==row['type_map_sha256'] and hashlib.sha256(raw[0x59950:0x599b4]).hexdigest()==row['jump_table_sha256']
        targets=struct.unpack_from('<25I',raw,0x59950);types=raw[0x599b4:0x599b4+61];assert targets[types[54-2]]==0x459896 and targets[types[56-2]]==0x4598ca
    if a.game:
        raw=a.game.read_bytes();assert sha(a.game)==c['original_GAME_sha256']
        for row in c['event_name_bindings']:
            at=int(row['literal_address'],16)-0x20000000;assert raw[at:raw.find(b'\0',at)].decode()==row['name'];s=row['span'];at=int(s['address'],16)-0x20000000;end=int(s['end_exclusive'],16)-0x20000000;assert hashlib.sha256(raw[at:end]).hexdigest()==s['sha256']
        for row in c['GAME_spans']:
            at=int(row['address'],16)-0x20000000;end=int(row['end_exclusive'],16)-0x20000000;assert hashlib.sha256(raw[at:end]).hexdigest()==row['sha256']
    print(json.dumps(dict(status='PASS_SOURCE_BINARY_CONTRACT_ONLY',ENGINE_spans=10,closed_functions=4,original_image_checked=a.image is not None,original_GAME_checked=a.game is not None,native_execution=False,logical_source_order_accepted=False,production_changed=False)))
if __name__=='__main__':main()
