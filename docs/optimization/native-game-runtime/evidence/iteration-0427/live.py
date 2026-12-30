"""Fresh, isolated startup only. Do not treat this as a transition."""
from pathlib import Path
import json
p=Path('docs/optimization/native-game-runtime/evidence/iteration-0401/run_contact_entry.py')
w=Path('build/native-game-runtime/iteration-0427')
b=json.loads((w/'BUILD_INPUTS.json').read_bytes())
a=p.read_text(encoding="utf-8")
def sub(old,new):
    global a
    assert a.count(old)==1,old
    a=a.replace(old,new)
sub('iteration-0401','iteration-0427')
sub('iteration-0386/engine-candidate','iteration-0417/engine-paired')
sub('4f328fbcd88c28bf6dabb6999d0ab842b7a71824c398c388b1f950ae675b0594',b['artifacts']['game-final/bin/qagamex86.dll']['sha256'])
sub('84b3419c9c6fd8653bfea89d29e7de8a7a180e338ef8185c3d60088e02ea5922',b['artifacts']['engine-paired/bin/WolfSP.exe']['sha256'])
sub('ABI 78','ABI 82')
sub('E0403','E0429')
sub('Does the full prediction family pass E0390 death:352 in the current physical GAME binding pass?',
    'Does the real map Actor plan select the mixed scripted pair and stop, load the Session data and pass scripted:14?')
sub('Pass BeginPrediction and EndPrediction and record the next actual runtime preparation stop, or initial root evidence.',
    'Identify the prepared VM catalog or the next real refusal. A source receipt grants no clock.')
sub('No campaign transition, hardware measurement or runtime prediction claim.',
    'No forced transition, campaign acceptance, hardware measurement or general NPC readiness claim.')
sub('dc8ee1186e481bb6fe761b2dd44fe6f0b5cdfcc4',b['parent'])
sub('8e0b5d957ce1f74d737f132708723fa6c7d054f8fd7d6bcbf7f18191a4477050',b['source']['source_hash_set']['sha256'])
sub('manifest_path.write_text(', 'assert not manifest_path.exists()\nmanifest_path.write_text(')
sub('plan=native.make_plan(config)',"""assert native.git("rev-parse","HEAD")==b['parent']
assert not out.with_name(out.name+'-commands').exists()
plan=native.make_plan(config)""")
exec(a)
