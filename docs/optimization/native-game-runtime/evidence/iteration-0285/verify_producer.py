"""Verify E0287's source-owner map; does not execute or qualify native GAME."""
from pathlib import Path
import argparse,hashlib,json,subprocess

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--proposal-root',type=Path)
    p.add_argument('--log',type=Path)
    p.add_argument('--engine-image',type=Path)
    a=p.parse_args();root=a.root.resolve();here=Path(__file__).parent
    c=read(here/'producer-contract.json');prev=root/'docs/optimization/native-game-runtime/evidence/iteration-0284'
    actual=subprocess.check_output(['git','rev-parse','HEAD:src'],cwd=root,text=True).strip()
    assert actual==c['active_src_tree'],('active source changed',actual)
    for row in c['spans']:
        path=root/row['path'];assert sha(path)==row['file_sha256'],row['path']
        span=b''.join(path.read_bytes().splitlines(keepends=True)[row['first_line']-1:row['last_line']])
        assert hashlib.sha256(span).hexdigest()==row['span_sha256'],row['role']
        text=span.decode('utf-8-sig');pos=-1
        for token in row['ordered_tokens']:
            pos=text.find(token,pos+1);assert pos>=0,(row['role'],token)
    assert sha(prev/'SOURCE_MANIFEST.json')==c['reused']['E0286_manifest_sha256']
    assert sha(prev/'proposal-GAME-build.json')==c['reused']['E0286_build_receipt_sha256']
    manifest=read(prev/'SOURCE_MANIFEST.json')
    if a.proposal_root:
        for row in manifest['proposal_files']:assert sha(a.proposal_root/row['path'])==row['sha256']
        for name in c['native_provider_sources_identical_in_proposal']:assert sha(root/name)==sha(a.proposal_root/name)
        found=[];needle=b'gsc_session_select_initial_actor_late('
        for path in (a.proposal_root/'src').rglob('*'):
            if path.is_file()and path.suffix in ('.c','.h','.inc'):
                for i,line in enumerate(path.read_bytes().splitlines()):
                    if needle in line:found.append(dict(path=path.relative_to(a.proposal_root).as_posix(),line=i+1,text=line.decode('ascii').strip()))
        assert found==c['selected_late_occurrences']
        assert len(found)==2 and all(row['text'].startswith('int '+needle.decode())for row in found)
        guard=c['proposal_selector_guard'];path=a.proposal_root/guard['path']
        assert sha(path)==guard['file_sha256']
        span=b''.join(path.read_bytes().splitlines(keepends=True)[guard['first_line']-1:guard['last_line']])
        assert hashlib.sha256(span).hexdigest()==guard['span_sha256']
        assert all(token.encode()in span for token in guard['required_tokens'])
    if a.log:
        assert sha(a.log)==c['historical_user_log']['sha256']
        lines=a.log.read_text(encoding='utf-8',errors='replace').splitlines()
        for row in c['historical_user_log']['markers']:assert row['marker']in lines[row['line']-1]
    if a.engine_image:assert sha(a.engine_image)==c['next_original_world_task']['saved_ENGINE_image_sha256']
    print(json.dumps(dict(status='PASS_SOURCE_CONTRACT_ONLY',spans=len(c['spans']),
        proposal_checked=a.proposal_root is not None,private_log_checked=a.log is not None,
        saved_ENGINE_image_checked=a.engine_image is not None,native_execution=False,
        positive_native_acceptance=False,production_changed=False)))

if __name__=='__main__':main()
