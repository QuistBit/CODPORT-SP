from pathlib import Path
import sys,json,hashlib,subprocess
root=Path.cwd()
w=root/'build/native-game-runtime/iteration-0420'
p=w.parent/'iteration-0335/run_weapon_observer.py'
b=(w/'trace-game/bin/qagamex86.dll')
assert hashlib.sha256(b.read_bytes()).hexdigest()==json.loads((w/'INPUTS.json').read_bytes())['new']['dll']
assert subprocess.check_output(['git','rev-parse','HEAD']).strip()==b'1d8e58adb78cd27b8edf85cbbd999204fc12297e'
s=p.read_text(encoding="utf-8")
s=s.replace('BASE/"iteration-0334/course-retirement-game/bin/qagamex86.dll"','b')
assert '    b,' in s
s=s[:s.index('    question=')]+'''    question="Which owner, task and caller issue both prone animation requests?",
    expected="One condition and two calls if the first returns normally, with the original notify in between.",
    outside_scope="Movement in the original game, effective bank contribution, full campaign and performance are not evaluated.",
    observed_inputs=native.pin(w/"INPUTS.json"),
'''+s[s.index('    source_tree='):]
sys.argv=[str(p),'--out','build/native-campaign-runtime/e0330-e0422-wire','--native-pregame','--experiment','E0422','--seconds','2700']
exec(compile(s,'E0337','exec'),dict(__name__='__main__',__file__=str(p),w=w,b=b))
