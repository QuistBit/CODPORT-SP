from pathlib import Path
import sys,subprocess
here=Path(__file__).parent.resolve()
common=here.parents[2]/'tools/tests'
sys.path.insert(0,str(common))
import run_weapon_registry_cost_test as assets
assert Path(assets.__file__).resolve()==common/'run_weapon_registry_cost_test.py'
variant=sys.argv[1]
assert variant in ('base','asan','plain')
folder=here/variant
report={}
with assets.prepare_assets(Path(sys.argv[2]),folder,report) as work:
    child=subprocess.run([str(folder/'test.exe')],cwd=work,timeout=120)
    assert not child.returncode,child.returncode
resource,=report['resource_inputs']
assert resource['cleanup_passed'] and len(resource['resources'])==48
print('verified resources=48 temporary removed=1')
