import json
from pathlib import Path
import sys

ROOT = Path(r'C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime')
sys.path.insert(0, str(ROOT / 'tools/tests'))
from native_game_setanim_assets import PIN, archive_receipt
from run_gsc_native_capability_test import pin

main = Path(r'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main')
expected = {r['name']: r for r in json.loads(PIN.read_bytes())['original_pk3']}
actual = sorted(main.glob('*.pk3'), key=lambda p: p.name.casefold())
assert len(actual) == len(expected) == 16 and {p.name for p in actual} == set(expected)
rows = [archive_receipt(p, expected) for p in actual]
output = ROOT / 'docs/optimization/native-game-runtime/evidence/iteration-0037/original-archive-readback.json'
result = {'status': 'PASS_EXACT_16_ORIGINAL_PK3_IDENTITIES', 'reference': pin(PIN), 'archives': rows, 'resource_payloads_written': False, 'GAME_execution': False, 'scope': 'Read-only final hashes against the existing original installation inventory. No scripts or commercial resources are retained.'}
output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
print(json.dumps({'status': result['status'], 'archives': len(rows)}))
