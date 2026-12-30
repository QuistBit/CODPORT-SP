"""Independent E0043 lossless-pack readback. Root invokes after collection.

No native jobs, commercial resource reads, compiled input edits, or repacking.
Only output: fresh evidence/iteration-0041/packing-readback.json.
"""
import sys
sys.dont_write_bytecode = True
import base64
import hashlib
import json
import re
import subprocess
import zlib
from pathlib import Path
from urllib.parse import unquote

R = Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
B = R / 'build/native-game-runtime/iteration-0041'
S = Path(r'C:/Users/Administrator/Documents/Codex/2026-12-02/new-chat/work/native-automation/iteration-0041')
E = R / 'docs/optimization/native-game-runtime/evidence/iteration-0041'
PACK = E / 'packed'
OUTPUT = E / 'packing-readback.json'
PARENT = 'b87c3f469655a537f4d0df3fc740443f53635340'
TREE = '9a8cbd364c1596a9f3c52b3db6bc90b5027a4b25'
OWNED = {'src/game/cod1_gsc/gsc_session.c', 'src/game/cod1_gsc/gsc_session_animation_namespace.inc', 'src/game/cod1_gsc/gsc_session_root_map.inc', 'src/game/cod1_gsc/gsc_declaration_namespace.h'}
DOCS = [R / 'docs/optimization/native-game-runtime' / name for name in ('STATE.md', 'TASKS.md', 'EXPERIMENTS.md', 'BENCHMARKS.md', 'HANDOFF.md')] + [R / 'docs/optimization/NATIVE_GAME_RUNTIME.md']
LIMIT = 700000
LABELS = ('control-plain', 'candidate-plain', 'candidate-asan', 'control-asan')
COUNTS = {'raw_file_count': 644, 'raw_bytes': 11565553, 'opaque_file_count': 4133}
PROTOCOL_TOTALS = {'positive_groups': 128, 'output_mutation_rejections': 80, 'generated_input_rejections': 12, 'invalid_CLI_exit2': 4, 'semantic_comparisons': 4}


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    path = Path(path).resolve()
    with path.open('rb') as stream:
        sha = hashlib.file_digest(stream, 'sha256').hexdigest()
    return {'path': str(path), 'bytes': path.stat().st_size, 'sha256': sha}


def pinned(row):
    got = pin(row['path'])
    need(all(got[k] == row[k] for k in ('path', 'bytes', 'sha256')), 'Exact pinned bytes: ' + row['path'])
    return got


def unique(pairs):
    out = {}
    for key, value in pairs:
        need(key not in out, 'No duplicate JSON key')
        out[key] = value
    return out


def decode_json(data):
    return json.loads(data.decode('utf-8-sig'), object_pairs_hook=unique, parse_constant=lambda value: (_ for _ in ()).throw(ValueError('NonfiniteJSON')))


def load(path):
    return decode_json(Path(path).read_bytes())


def git(*args):
    return subprocess.check_output(['git', *args], cwd=R)


def source_boundary():
    need(git('branch', '--show-current').decode().strip() == 'optimization/native-game-runtime', 'Owned branch')
    need(subprocess.run(['git', 'merge-base', '--is-ancestor', PARENT, 'HEAD'], cwd=R, stdout=subprocess.PIPE, stderr=subprocess.PIPE).returncode == 0, 'Accepted parent ancestry')
    changed = set(filter(None, git('diff', '--name-only', '-z', PARENT, '--', 'src').decode().split('\0')))
    changed.update(filter(None, git('ls-files', '--others', '--exclude-standard', '-z', '--', 'src').decode().split('\0')))
    need(changed == OWNED, 'Exactly four authorized source paths versus immutable parent')
    sys.path.insert(0, str(R / 'tools/tests'))
    import run_gsc_declaration_namespace_test as namespace
    need(namespace.w.actual_src_tree() == TREE, 'Frozen actual production src tree')
    full = load(B / 'build-manifest.json')
    need(full['status'] == 'passed' and full['source_parent'] == PARENT and full['production_src_tree'] == TREE and {row['file'] for row in full['production_inputs']} == OWNED, 'Fresh fullbuild source boundary')
    for row in full['production_inputs']:
        pinned(row)
    return {'source_parent': PARENT, 'production_src_tree': TREE, 'changed_source_paths': sorted(changed), 'raw_compiler_source_pins': [pin(R / path) for path in sorted(changed)]}


def metadata_file(row, pattern):
    need(Path(row['file']).name == row['file'] and re.fullmatch(pattern, row['file']), 'Bounded inventory/container basename')
    path = PACK / row['file']
    need(path.resolve().parent == PACK and not path.is_symlink() and not path.is_junction(), 'Regular local metadata part')
    pinned(row)
    raw = path.read_bytes()
    need(len(raw) <= LIMIT, 'Metadata container <=700000 bytes')
    return decode_json(raw)


def inventory(index, key):
    direct, parts = key + '_files', key + '_inventory_parts'
    if key == 'opaque':
        direct = 'opaque_files'
    if direct in index:
        need(parts not in index, 'One inventory representation')
        return index[direct], []
    need(parts in index and type(index[parts]) is list and index[parts], 'Inventory parts present')
    rows, pins = [], []
    for number, row in enumerate(index[parts], 1):
        need(row['file'] == key + '-inventory-' + str(number).zfill(4) + '.json', 'Contiguous inventory part names')
        value = metadata_file(row, key + r'-inventory-\d{4}\.json')
        need(set(value) == {'schema', 'offset', 'records'} and value['schema'] == 1 and type(value['offset']) is int and value['offset'] == len(rows) and type(value['records']) is list and len(value['records']) == row['records'], 'Exact inventory offsets/counts')
        rows.extend(value['records'])
        pins.append({k: row[k] for k in ('path', 'bytes', 'sha256')})
    return rows, pins


def raw_path(row):
    path = Path(row['path'])
    need(path.is_absolute() and path.resolve() == path and path.is_file() and not path.is_symlink() and not path.is_junction(), 'Regular exact physical raw source path')
    need(not path.is_relative_to(B / 'control-source') and not path.is_relative_to(B / 'windows-x86/obj/inputs') and not path.is_relative_to(R / 'src'), 'No copied or production source tree raw payload')
    need(path.suffix.casefold() not in {'.pk3', '.gsc', '.atr', '.bsp', '.xanim', '.exe', '.dll', '.obj', '.before', '.tar', '.zip', '.7z', '.lib', '.pdb', '.bin'}, 'No original commercial/archive/binary raw payload')
    metadata = {R / 'docs/optimization/native-game-runtime/evidence/iteration-0035/collect.py', R / 'docs/optimization/native-game-runtime/evidence/iteration-0035/toolchain-reference.json', R / 'docs/optimization/native-game-runtime/evidence/iteration-0040/delta-census.json', S.parent / 'iteration-0040/collect_e42.py'}
    need(path.is_relative_to(B) or path.is_relative_to(S) or path.is_relative_to(E) or path.is_relative_to(R / 'tools') or path in metadata, 'Raw input belongs to reviewed metadata/tool roots')
    need(type(row['bytes']) is int and row['bytes'] >= 0 and re.fullmatch('[0-9a-f]{64}', row['sha256']) and type(row['role']) is str, 'Typed raw source descriptor')
    return path


def block(entry, ref):
    need(set(entry) == {'original_path', 'original_sha256', 'ordinal', 'offset', 'bytes', 'sha256', 'encoding', 'content'} and entry['encoding'] == 'zlib+base64', 'Exact bounded compressed chunk schema')
    need(all(type(ref[k]) is int and ref[k] >= 0 for k in ('container_ordinal', 'record_ordinal', 'ordinal', 'offset', 'bytes')) and ref['bytes'] <= 262144, 'Bounded chunk coordinates')
    need(type(entry['content']) is str and len(entry['content']) <= LIMIT and entry['bytes'] == ref['bytes'] and entry['offset'] == ref['offset'] and entry['ordinal'] == ref['ordinal'] and entry['sha256'] == ref['sha256'], 'Chunk descriptor equality')
    packed = base64.b64decode(entry['content'], validate=True)
    decoder = zlib.decompressobj()
    raw = decoder.decompress(packed, ref['bytes'] + 1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and len(raw) == ref['bytes'] and digest(raw) == ref['sha256'], 'Bounded exact chunk decompression/hash')
    return raw


def read_pack(index, private_hashes):
    raw, raw_parts = inventory(index, 'raw')
    opaque, opaque_parts = inventory(index, 'opaque')
    need(len(raw) == index['raw_file_count'] and len(opaque) == index['opaque_file_count'] and sum(row['bytes'] for row in raw) == index['raw_bytes'], 'Raw/opaque inventory cardinalities and bytes')
    need(len({row['path'] for row in raw}) == len(raw) and len({row['path'] for row in opaque}) == len(opaque) and not ({row['path'] for row in raw} & {row['path'] for row in opaque}), 'Unique disjoint raw/opaque source paths')
    containers, used = [], set()
    need(len(index['containers']) == 4 and len(opaque_parts) == 3, 'Frozen four containers and three opaque inventory parts')
    for number, row in enumerate(index['containers'], 1):
        need(row['file'] == 'raw-pack-' + str(number).zfill(4) + '.json', 'Contiguous raw container names')
        value = metadata_file(row, r'raw-pack-\d{4}\.json')
        need(set(value) == {'schema', 'encoding', 'records'} and value['schema'] == 1 and value['encoding'] == 'independent-zlib-base64-chunks' and type(value['records']) is list and len(value['records']) == row['chunk_records'], 'Exact raw container schema/count')
        containers.append(value)
    chunks = 0
    for row in raw:
        path = raw_path(row)
        need(set(row) == {'path', 'bytes', 'sha256', 'role', 'chunks'} and type(row['chunks']) is list and row['chunks'], 'Exact raw inventory row schema')
        pieces, offset = [], 0
        for ordinal, ref in enumerate(row['chunks']):
            need(set(ref) == {'container_ordinal', 'record_ordinal', 'ordinal', 'offset', 'bytes', 'sha256'} and ref['ordinal'] == ordinal and ref['offset'] == offset, 'Contiguous per-file chunk ordering')
            coordinate = (ref['container_ordinal'], ref['record_ordinal'])
            need(coordinate not in used and coordinate[0] < len(containers) and coordinate[1] < len(containers[coordinate[0]]['records']), 'Unique existing raw chunk reference')
            entry = containers[coordinate[0]]['records'][coordinate[1]]
            need(entry['original_path'] == row['path'] and entry['original_sha256'] == row['sha256'], 'Chunk original source identity')
            value = block(entry, ref)
            pieces.append(value)
            offset += len(value)
            chunks += 1
            used.add(coordinate)
        rebuilt = b''.join(pieces)
        need(len(rebuilt) == row['bytes'] and digest(rebuilt) == row['sha256'] and rebuilt == path.read_bytes(), 'Byte-exact whole raw reassembly/current physical source')
        need(row['sha256'] not in private_hashes and not rebuilt.startswith((b'MZ', b'PK\x03\x04', b'7z\xbc\xaf\x27\x1c', b'\x7fELF')), 'No private original ATR or binary magic in raw payload')
        if path.suffix.casefold() == '.json':
            decode_json(rebuilt)
    need(used == {(i, j) for i, value in enumerate(containers) for j in range(len(value['records']))}, 'Every retained container record consumed exactly once')
    for row in opaque:
        need(set(row) == {'path', 'bytes', 'sha256', 'role', 'raw_payload_retained'} and row['raw_payload_retained'] is False and type(row['bytes']) is int and row['bytes'] >= 0 and re.fullmatch('[0-9a-f]{64}', row['sha256']) and type(row['role']) is str, 'Strict opaque hash-only row; no payload/content fields')
        path = Path(row['path'])
        need(path.is_absolute() and path.resolve() == path and path.is_file() and not path.is_symlink() and not path.is_junction() and path.stat().st_size == row['bytes'], 'Opaque physical existence/size; content not reopened')
    return {'raw_files': len(raw), 'raw_bytes': sum(row['bytes'] for row in raw), 'raw_chunks': chunks, 'containers': len(containers), 'raw_inventory_parts': raw_parts, 'opaque_files': len(opaque), 'opaque_inventory_parts': opaque_parts, 'raw_current_bytes_equal': True, 'opaque_payloads_reopened': False, 'opaque_scope': 'Opaque entries retain only strict path/byte-count/SHA256/role metadata; current physical existence/size checked, content not reopened.'}


def retention(index_pin):
    path = E / 'retention-verdict.json'
    value = load(path)
    need(value['schema'] == 1 and value['status'] == 'passed' and value['raw_index'] == index_pin and value['counts'] == COUNTS and value['containers'] == 4, 'Exact PASS retention/index/counts')
    need(value['native_jobs'] == value['original_resource_reads'] == value['generated_input_mutations'] == 0 and not value['commercial_payloads_retained'] and not value['copied_source_tree_payloads_retained'] and not value['final_experiment_decision'], 'Retention pure bounded scope')
    need(len(value['components']) == 4 and [row['label'] for row in value['components']] == list(LABELS) and sum(row['groups'] for row in value['components']) == 128, 'Four accepted namespace-v4 components128')
    private_hashes = set()
    for row in value['components']:
        need(Path(row['directory']).resolve() == (B / (row['label'] + '-v4')).resolve() and row['groups'] == (52 if row['label'].startswith('candidate-') else 12), 'Final namespace side/config/count')
        pinned(row['manifest'])
        pinned(row['report'])
        report = load(row['report']['path'])
        need(report['status'] == 'passed' and report['validation']['result']['groups'] == row['groups'], 'Passed final namespace native result')
        for resource in report['resource_inputs']:
            need(resource['cleanup_passed'] and resource['post_original_check_passed'] and resource['post_private_check_passed'] and not resource['original_payload_published'] and not Path(resource['private_directory']).exists(), 'Removed metadata-only original context')
            private_hashes.add(resource['private_file']['sha256'])
    owners = value['fresh_owners']
    need(len(owners) == 2 and [row['configuration'] for row in owners] == ['plain', 'asan'] and sum(row['cases'] for row in owners) == 58, 'Two fresh GAME owner components58')
    for row in owners:
        pinned(row['manifest'])
        pinned(row['report'])
        report = load(row['report']['path'])
        need(report['status'] == 'passed' and report['validation']['result']['cases'] == row['cases'] == 29 and report['inputs']['manifest']['identity']['production_src_tree'] == TREE, 'Fresh exact-source GAME owner positive')
    need(value['protocol']['totals'] == PROTOCOL_TOTALS, 'Retention exact protocol80/12/4/4')
    pinned(value['protocol']['report'])
    protocol = load(value['protocol']['report']['path'])
    need(protocol['status'] == 'passed' and protocol['totals'] == PROTOCOL_TOTALS and len(protocol['output_mutations']) == 80 and len(protocol['input_mutations']) == 12 and len(protocol['invalid_native_CLI']) == 4 and len(protocol['comparisons']) == 4, 'Retained exact bounded protocol inventories')
    need(value['full_build_modules'] == 4 and value['fresh_GAME_objects'] == 60 and value['regression']['compile_steps'] == 4 and value['regression']['run_steps'] == 5, 'Fresh four-module/60-object and broader4/5 retention scope')
    pinned(value['full_build'])
    return {'verdict': pin(path), 'namespace_groups': 128, 'owner_cases': 58, 'protocol_totals': PROTOCOL_TOTALS, 'full_build_modules': 4, 'fresh_GAME_objects': 60, 'broader_compile_steps': 4, 'broader_run_steps': 5}, private_hashes


LINK = re.compile(r'(?<!!)\[[^\]]*\]\((<[^>]*>|[^)\s]+)(?:\s+"[^"]*")?\)')


def local_targets(text, document):
    targets = {}
    for match in LINK.finditer(text):
        target = unquote(match.group(1).strip('<>'))
        if not target or target.startswith(('#', '//')) or re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:', target) and not re.match(r'^[A-Za-z]:[\\/]', target):
            continue
        filename = re.sub(r':\d+$', '', target.split('#', 1)[0].split('?', 1)[0])
        path = R / filename.lstrip('/') if filename.startswith('/') else Path(filename) if Path(filename).is_absolute() else document.parent / filename
        targets[target] = path.resolve()
    return targets


def document_readback():
    rows = []
    for path in DOCS:
        data = path.read_bytes()
        text = data.decode('utf-8-sig')
        need('\ufffd' not in text, 'Six documents contain valid unreplaced UTF-8')
        old = git('show', PARENT + ':' + path.relative_to(R).as_posix()).decode('utf-8-sig')
        current, previous = local_targets(text, path), local_targets(old, path)
        new = set(current) - set(previous)
        missing_new = [{'target': target, 'resolved': str(current[target])} for target in sorted(new) if not current[target].exists()]
        need(not missing_new, 'New local Markdown link resolves in ' + path.name + ': ' + str(missing_new))
        missing_historical = [{'target': target, 'resolved': str(current[target])} for target in sorted(set(current) & set(previous)) if not current[target].exists()]
        rows.append({'document': pin(path), 'UTF8': 'passed', 'new_local_targets': [{'target': target, 'resolved': str(current[target])} for target in sorted(new)], 'missing_new_local_targets': missing_new, 'missing_historical_local_targets_report_only': missing_historical})
    return rows


def main():
    need(not OUTPUT.exists() and OUTPUT.parent == E and E.is_dir(), 'Only fresh fixed packing-readback.json output')
    result = {'schema': 1, 'status': 'running', 'experiment': 'E0043', 'source': pin(__file__), 'native_jobs': 0, 'compiled_input_mutations': 0, 'original_resource_reads': 0}
    try:
        index_path = PACK / 'raw-index.json'
        index_pin = pin(index_path)
        need(index_pin['bytes'] <= LIMIT, 'Bounded raw-index metadata')
        index = load(index_path)
        need(index['schema'] == 1 and index['maximum_container_bytes'] == LIMIT and index['lossless_readback'] is True and {key: index[key] for key in COUNTS} == COUNTS, 'Exact collected index format/frozen counts')
        for flag in ('commercial_or_copied_source_tree_payloads_retained', 'commercial_payloads_retained', 'copied_source_tree_payloads_retained', 'original_resource_payloads_retained'):
            need(index[flag] is False, 'Explicit no copied/commercial payload flag')
        prior = load(E / 'independent-final-readback.json')
        need(prior['status'] == 'passed' and prior['source_boundary']['production_src_tree'] == TREE, 'Prior accepted independent exact-source proof')
        result['accepted_source_proof'] = pin(E / 'independent-final-readback.json')
        result['retention'], private_hashes = retention(index_pin)
        result['packing'] = read_pack(index, private_hashes)
        result['six_documents'] = document_readback()
        need(pin(index_path) == index_pin and pinned(result['retention']['verdict']) == result['retention']['verdict'], 'Index and retention unchanged through independent readback')
        result.update(status='passed', raw_index=index_pin, limits=['No native jobs or regenerated-input mutation in this readback.','Opaque artifact content remains hash-only and is not reopened.','Historical pre-existing broken document targets are reported, not accepted as new links.','No performance/full-tick/full-campaign/genuine-Actor-world acceptance is inferred from packing.'])
    except BaseException as ex:
        result.update(status='failed', error=type(ex).__name__ + ': ' + str(ex))
        raise
    finally:
        OUTPUT.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print('PASS ' + str(OUTPUT))


if __name__ == '__main__':
    main()
