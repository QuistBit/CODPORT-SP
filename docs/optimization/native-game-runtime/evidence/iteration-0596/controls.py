from pathlib import Path
import hashlib,json,sys,ast
base=Path('build/native-game-runtime/iteration-0335')
root=Path('build/native-campaign-runtime').resolve()
inputs={"collect_stock_grenades.py":"1edc967197fc106cb7345afc99a004f3fe4760b501f9561fbad079bc3f10b497","advance_training_end.py":"cd46b5d727996b817b948d6025376a666c1f2387a03361803488933deda90842","advance_charge.py":"817970ebdc1828cc3282f31dbaeae3af5bd7490d197f3b11ddc46ea04931134f","aim_route.py":"61f68f6138e91f3e90153d24c871124e5e545a92524d770519cbb8c7654f7259","drive_natural_campaign.py":"417b0affd7aecabd18d14733378cac5f9ce468a0085af600db3db8e22db1bea1","throw_stock_grenades.py":"6d73f556938662a6686758d9af13b708dac80edc4d778bdcf551da3a0c365bb3","advance_grenade_entry.py":"f64834253483f20bacf5ac661beaf19df2dc0339746eb2efd783239f86473b55","advance_smg.py":"141164e4ecc9eba5d4c1be70d717f4afa06bf3be4abf7b148c16a26db4c73cbf","walk_to_gate.py":"827904fc4dd91ac9e6934253c2ecf82d129e16ea7123028cd5d5bb6ebe4ea3af","advance_range.py":"5a19a07e7507e7563041cd41b63111f5a08256ae8055b5008f581ecad4677d0f","send_route_step.py":"3848c0f838ff2857866062afb214c9a9e6988e8b452c9de5f327cb46a09742f7","range_driver.py":"fda54a47960c898ad20ce819418c6d8f12e3a42cf44eb233911e51a22d9736a3","advance_sniper.py":"827a87a021e4eff57cf5abd63c85ea2f8a5d0a9d933f63129ed5f245e44042aa"}
def compose(trial):
    assert isinstance(trial,str) and trial.startswith('e0') and len(trial)<60
    assert (root/trial).resolve().parent==root and (root/trial).name==trial
    assert all(c in 'abcdefghijklmnopqrstuvwxyz0123456789-'for c in trial)
    output={}
    for name,pin in inputs.items():
        raw=(base/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==pin
        original=raw.decode('utf-8-sig').replace('\r\n','\n')
        body=original
        if name in ('range_driver.py','send_route_step.py'):
            var='path' if name=='range_driver.py'else 'trial'
            old='not '+var+'.name.startswith("e0330-")'
            assert body.count(old)==1
            body=body.replace(old,var+'.name != '+repr(trial))
        if name=='range_driver.py':
            act='    def send(self, action, milliseconds=0):'
            assert body.count(act)==1
            body=body.replace(act,act+"""
        if b"[R227] sound completion failed:" in self.tail():
            raise RuntimeError("The supervised game already closed the session at R227")""")
        assert not any(term in body for term in ('WriteProcessMemory','ReadProcessMemory','ctypes','taskkill','+spmap','+map '))
        names=[n.value for n in ast.walk(ast.parse(body))if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.endswith('.py')]
        assert all(t in inputs for t in names)
        output[name]=body.encode()
    return output
def export(out,trial):
    assert out.resolve()==out.absolute() and out.name=='controls' and out.parent.parent==Path('build/native-game-runtime').resolve()
    gen=compose(trial);out.mkdir()
    details={}
    for key,body in gen.items():
        p=out/key
        with p.open('xb') as f:f.write(body)
        assert p.read_bytes()==body
        details[key]=hashlib.sha256(body).hexdigest()
    result=dict(trial=trial,locked=inputs,generated=details,changes=sorted(k for k in gen if gen[k].decode()!=(base/k).read_text('utf-8-sig')))
    assert result['changes']==['range_driver.py','send_route_step.py']
    with (out/'inputs.json').open('xb') as f:
        f.write((json.dumps(result,indent=2,sort_keys=True)+'\n').encode())
if __name__=='__main__':export(Path(__file__).parent.resolve()/'controls',sys.argv[1])
