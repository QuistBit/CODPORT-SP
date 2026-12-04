import hashlib
import argparse
import json
import shutil
import struct
from datetime import datetime, timezone
from pathlib import Path

root = Path(__file__).parent.resolve()
parser = argparse.ArgumentParser()
parser.add_argument('--candidate', choices=['1', 'bootstrap2'], default='1')
args = parser.parse_args()
binary = root / 'rdpbuild/client/Sample/Release/sfreerdp3.exe'
inputs = [(binary, 'codport-rdp-probe.exe')]
for name in ['libcrypto-3-x64.dll', 'libssl-3-x64.dll']:
    inputs.append((root / 'vcpkg_installed/x64-windows/bin' / name, name))
stage = root / ('stage-bootstrap2' if args.candidate == 'bootstrap2' else 'stage')
stage.mkdir(exist_ok=True)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

records = []
for source, name in inputs:
    source = source.resolve(strict=True)
    assert source.is_relative_to(root)
    dest = stage / name
    if dest.exists() and sha(dest) != sha(source):
        raise RuntimeError(f'Refusing to overwrite unmatched stage: {dest}')
    if not dest.exists():
        shutil.copy2(source, dest)
    data = dest.read_bytes()
    pe = struct.unpack_from('<I', data, 0x3c)[0]
    assert data[:2] == b'MZ' and data[pe:pe+4] == b'PE\0\0'
    machine = struct.unpack_from('<H', data, pe+4)[0]
    assert machine == 0x8664, (name, machine)
    records.append({'name': name, 'source': str(source.relative_to(root)),
                    'bytes': len(data), 'sha256': sha(dest), 'pe_machine': 'AMD64'})

config = {}
cache = root / 'rdpbuild/CMakeCache.txt'
for line in cache.read_text().splitlines():
    if line.startswith(('WITH_', 'WITHOUT_', 'BUILD_SHARED_LIBS:', 'CMAKE_GENERATOR:',
                        'CMAKE_C_COMPILER:', 'CMAKE_CXX_COMPILER:', 'CMAKE_MSVC_RUNTIME_LIBRARY:')):
        key, value = line.split('=', 1)
        config[key] = value

manifest = {
    'created_utc': datetime.now(timezone.utc).isoformat(),
    'candidate': args.candidate,
    'upstream': json.loads((root / 'source-receipt.json').read_text(encoding='utf-8-sig')),
    'dependency_triplet': 'x64-windows',
    'vcpkg_baseline': '6ade29bbd5a4c7e99439ec52adbc63c073953a57',
    'openssl': '3.6.4#1', 'zlib': '1.3.2#2 (bootstrap-built; not a runtime import of this client)',
    'configuration': 'Release', 'actual_cmake_cache_options': config,
    'patch': json.loads((root / 'probe-patch-receipt.json').read_text()),
    'build_validation_scope': 'Build/PE/hash receipt only; connection and neutral-desktop acceptance belong to parent trial',
    'auth_material': 'None held by this build step; upstream stdin auth unchanged',
    'artifacts': records,
    'evidence_hashes': {p: sha(root/p) for p in ['prepare-probe.py', 'configure-build-probe.ps1',
                       'probe.patch', 'configure.log', 'configure-camera-refusal.log', 'build.log', 'vcpkg-install.log',
                       'vcpkg-install-short.log', 'stop-mt-build.json', 'configure-mt.log',
                       'build-mt.log', 'cmake-cache-mt.txt', 'configure-build-probe-mt.ps1']},
}
if args.candidate == 'bootstrap2':
    manifest['previous_candidate_manifest_sha256'] = sha(root/'candidate-1/client-build-manifest.json')
    for name in ['build-bootstrap2.log', 'winsock-probe.cpp', 'winsock-probe.exe',
                 'winsock-probe-build.log', 'winsock-probe-result.json',
                 'bootstrap2-prebuild-guard.patch', 'bootstrap2-prebuild-guard.c']:
        manifest['evidence_hashes'][name] = sha(root/name)
manifest_path = root / ('client-build-bootstrap2-manifest.json' if args.candidate == 'bootstrap2' else 'client-build-manifest.json')
manifest_path.write_text(json.dumps(manifest, indent=2)+'\n')
print(json.dumps({'stage': str(stage), 'artifacts': records,
                  'manifest': str(manifest_path)}, indent=2))
