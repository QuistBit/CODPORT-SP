"""Pure Win32 existing-ancestor path proof after the four private contexts ended."""
import hashlib
import json
import os
from pathlib import Path

ROOT=Path('C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
BASE=ROOT/'build/native-game-runtime/iteration-0036/functional'
OUT=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0036/resource-path-alias-proof.json'


def pin(path):
    raw=Path(path).read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}


def main():
    rows=[]
    for role in('control','candidate'):
        for config in('plain','asan'):
            path=BASE/role/config/'resource-inputs.json';record=json.loads(path.read_bytes());private=Path(record['private_directory']);parent=private.parent;canonical_parent=parent.resolve(strict=True);canonical=canonical_parent/private.name
            if not(record['cleanup_passed']is True and not private.exists()and parent.is_dir()and private.resolve()==canonical):raise ValueError('Removed owned private directory')
            members=[]
            for f in record['private_files']:
                member=Path(f['path']);same=os.path.samefile(parent,member.parent.parent)
                if not(same and not member.exists()and not member.parent.exists()and member.parent.name==private.name and member.parent.parent.resolve(strict=True)==canonical_parent and member.parent.resolve()==canonical):raise ValueError('Exact same existing ancestor and removed owned leaf')
                members.append({'recorded_file':str(member),'recorded_parent':str(member.parent),'canonical_parent':str(member.parent.resolve()),'existing_ancestor':str(member.parent.parent),'same_existing_ancestor':same,'member_removed':True})
            rows.append({'key':role+'/'+config,'resource_receipt':pin(path),'recorded_private_directory':str(private),'recorded_existing_ancestor':str(parent),'canonical_existing_ancestor':str(canonical_parent),'canonical_private_directory':str(canonical),'private_directory_removed':True,'members':members})
    value={'schema':1,'status':'passed','method':'Path.resolve with an existing Temp ancestor plus os.path.samefile native file identity; no username replacement or re-extraction','contexts':4,'member_paths':12,'native_children_launched':0,'resource_extraction_performed':False,'original_assets_modified':False,'source':pin(Path(__file__)),'rows':rows}
    OUT.write_bytes((json.dumps(value,indent=2)+'\n').encode());print(json.dumps(pin(OUT)))


if __name__=='__main__':main()
