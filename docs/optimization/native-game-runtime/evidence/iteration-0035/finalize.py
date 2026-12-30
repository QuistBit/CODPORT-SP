"""Root-reviewed E0037 acceptance, after actual independent readback."""
import ctypes
import datetime
import hashlib
import json
from pathlib import Path
import platform
import statistics
import sys
import winreg

ROOT=Path(r'C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime')
BASE=ROOT/'build/native-game-runtime/iteration-0035'
EV=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0035'
SCRATCH=Path(__file__).parent
PARENT='7eea153f6da40a9f8c7814768ab14178475874c7'
SRC='5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'


def read(path):return json.loads(path.read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def pin(path):return {'path':str(path),'bytes':path.stat().st_size,'sha256':sha(path)}
def save(path,data):path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode('utf-8'))


def main():
    audit=read(EV/'independent-final-readback.json');formal=read(BASE/'series/formal.json')
    functional=read(BASE/'functional-v2/functional.json');protocol=read(BASE/'protocol/protocol.json')
    collected=read(EV/'packed/collection-verdict.json');index=read(EV/'packed/raw-index.json')
    assert audit['status']=='passed' and formal['status']=='PASS_BOUNDED_CONFIGURATION_BASELINE'
    assert formal['post_inputs_unchanged'] and len(formal['runs'])==32
    assert functional['status']=='PASS_BOUNDED_FUNCTIONAL_COVERAGE' and protocol['status']=='PASS_BOUNDED_PROTOCOL'
    assert collected['status']=='COLLECTED_FUNCTIONAL_VERIFIED'
    class Memory(ctypes.Structure):
        _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(n,ctypes.c_ulonglong)for n in ('total','available','pagefile','available_pagefile','virtual','available_virtual','extended')]
    memory=Memory();memory.length=ctypes.sizeof(memory);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory))
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'HARDWARE\DESCRIPTION\System\CentralProcessor\0')as key:
        guest_cpu=winreg.QueryValueEx(key,'ProcessorNameString')[0]
    environment={'schema':1,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'platform':platform.platform(),'guest_cpu_name':guest_cpu,'logical_cpus':__import__('os').cpu_count(),
        'physical_memory_bytes':memory.total,'python':sys.version,'python_bits':ctypes.sizeof(ctypes.c_void_p)*8,
        'MSVC':'14.52.37025 x86','SDK':'10.0.26100.0','gpu_required':False,
        'host_cpu_frequency_and_hypervisor_steal':'Not measured; guest CPU accounting and QPC retained separately',
        'primary_metric':'Scoped GetThreadTimes user+kernel, quantized; no wall-as-CPU assumption',
        'limits':'Python stdlib and implicit CRT library context are not exhaustively byte-pinned; explicit compiler/linker/kernel32/dependencies are pinned.'}
    save(EV/'environment.json',environment)
    metrics={}
    for cell,values in formal['cells'].items():
        route,config=cell.split('/');rows=[r for r in formal['runs']if r['route']==route and r['configuration']==config]
        steps=[];process=[]
        for row in rows:
            report=read(Path(row['report']));steps.append(next(s for s in report['steps']if s['phase']=='native'))
            b=row['benchmark'];process.append((b['scoped_process_user_100ns']+b['scoped_process_kernel_100ns'])/10/row['iterations'])
        metrics[cell]={**values,'median_scoped_process_cpu_us_per_check':statistics.median(process),
            'median_whole_child_cpu_seconds':statistics.median(s['cpu_seconds']for s in steps),
            'median_whole_child_wall_seconds':statistics.median(s['wall_seconds']for s in steps),
            'maximum_peak_working_set_bytes':max(s['peak_working_set_bytes']for s in steps),
            'maximum_peak_pagefile_bytes':max(s['peak_pagefile_bytes']for s in steps),
            'binary':read(BASE/'build-v3'/config/'weapon-registry-cost-manifest.json')['binary']}
    save(EV/'benchmark-summary.json',{'schema':1,'status':'passed','primary':'scoped thread CPU',
        'cells':metrics,'source_parent':PARENT,'production_src_tree':SRC,'production_speed_claim':False,
        'full_tick_claim':False,'original_game_cost_correspondence_claim':False,
        'formal_source':pin(BASE/'series/formal.json'),'freeze':pin(BASE/'series/formal-freeze.json'),
        'raw_logical_definition_bytes_per_successful_check':933120,'formal_query_iterations':176128,
        'notes':['Coupled configurations: plain GL/LTCG versus ASan without LTO; no isolated sanitizer-overhead attribution.',
                 'CPU brackets include counter-call overhead; quantization can make CPU slightly exceed the narrower QPC interval.',
                 'Native whole-child metrics exclude Python archive extraction/verification; runner outer wall is retained separately.',
                 'No call-frequency/full Health/Entity/World/tick or GAME completion inference.']})
    decision='ACCEPTED_BOUNDED_WEAPON_BANK_BASELINE'
    common={'schema':1,'source_parent':PARENT,'production_src_tree':SRC,'production_changed':False,
        'decision':decision,'iteration':35,'experiment':'E0037','production_speed_claim':False,
        'full_E0035_acceptance':False,'full_campaign_claim':False,'full_tick_claim':False,
        'source_task':'NGR-0117B2B2','source_task_status':'DONE','overall_NGR_0117_status':'IN_PROGRESS'}
    save(EV/'decision.json',{**common,'status':'accepted','reason':'Actual-source, ABI/resource-bound component; complete fault domains in both configs and predeclared repeated common-N CPU gates passed.',
        'accepted':'Component fixture, finite functional batching and existing-path paired configuration baseline only.',
        'nonaccepted_attempts':'Initial unresolved Q_stricmpn link; Unicode char/raw-byte extraction compile failure; original4860-byteASan timeout. All retained, never counted as completed coverage.',
        'next':'NGR-0117B3: actual VFS/GSC identity proof and general server actor-module case correction if supported; no shared/client interface change.'})
    save(EV/'validation-summary.json',{**common,'status':'passed','canonical_functional_children':42,
        'functional_counts':functional['counts'],'formal_children':32,'formal_queries':176128,
        'formal_minimum_scoped_thread_cpu_seconds':min(r['scoped_thread_cpu_seconds']for r in formal['runs']),
        'typed_refusals':51,'restored_input_refusals':8,'wrong_resource_refusals':1,'native_cli_refusals':4,
        'counts':collected['all_report_step_counts'],'raw_files':index['raw_file_count'],'raw_bytes':index['raw_bytes'],
        'raw_containers':len(index['containers']),'opaque_files':index['opaque_file_count'],
        'all_resources_cleaned':True,'independent_readback':pin(EV/'independent-final-readback.json'),
        'collection_verdict':pin(EV/'packed/collection-verdict.json'),'benchmark_summary':pin(EV/'benchmark-summary.json'),
        'limits':['Explicit diagnostic Mask binding, not genuine entity/actor/GAME initialization.',
                  'E0035 full ASan graph/equivalence remains incomplete; no Game source candidate or original-GAME correspondence.']})
    table='| Predicate / configuration | N / child; repeats | CPU median [min–max], µs/check | Wall median, µs/check | Whole-child CPU / wall median, s | Max WS / pagefile, MiB |\n|---|---:|---:|---:|---:|---:|\n'
    for cell,m in metrics.items():
        table+=f"| {cell} | {m['iterations_per_child']}; 8 | {m['median_cpu_us_per_check']:.1f} [{m['minimum_cpu_us_per_check']:.1f}–{m['maximum_cpu_us_per_check']:.1f}] | {m['median_scoped_wall_us_per_check']:.1f} | {m['median_whole_child_cpu_seconds']:.4f} / {m['median_whole_child_wall_seconds']:.4f} | {m['maximum_peak_working_set_bytes']/1048576:.2f} / {m['maximum_peak_pagefile_bytes']/1048576:.2f} |\n"
    functional_prose='42 canonical children PASS: plain4 и ASan38. В каждой конфигурации пройден весь диапазон19440 raw bytes последней definition без пропусков/пересечений. Plain дополнительно имеет576 selected-row и72 повторных state cases,20088 recovery pairs; ASan5472/684/25596 соответственно. Все private resource contexts очищены. 51 typed refusals,8 input tamper/точных восстановлений,1 wrong-resource refusal и4 native CLI exit2 PASS. Два preparation build failures и original ASan4860 timeout60s сохранены; диагностический one-byte PASS исключён из canonical coverage. Follow-up512 batching объявлен до jobs, guards/source/timeout не изменены. [Batch plan](evidence/iteration-0035/functional-batches-v2.json) · [Независимая сверка](evidence/iteration-0035/independent-final-readback.json)'
    timing_prose='Formal32 fresh children, восемь alternating A/B и B/A pairs на каждый predicate, PASS. Общий N: CAR5248, Mask5760 для обеих конфигураций;176128 query iterations, minimum scoped thread CPU0.359375s при gate≥0.25s. CPU medians: CAR74.4µs plain /3528.1µs ASan; Mask70.5/3774.7µs. Scoped process CPU, QPC wall и whole-child CPU/wall/WS/pagefile сохранены отдельно. Это coupled build-configuration baseline, не production gain или pure SAN-overhead measurement; broad-chain calls/tick не измерены. Квантизация CPU и чуть более широкий CPU bracket допускают CPU немного выше QPC. Python resource extraction вне native child; outer runner wall сохранён отдельно. [Метрики](evidence/iteration-0035/benchmark-summary.json) · [Окружение](evidence/iteration-0035/environment.json)'
    provenance='Collector и независимая сверка PASS:514 raw files,11494185 restored bytes в5 zlib/base64 containers,10 opaque artifacts только по hash. Сохранены92 reports,4 compile/3 link attempts,88 native executions +4 CLI=92;88 resource contexts очищены. Actual source19files/33 body spans,24 tool/data/Python pins и обе compiler dependency captures проверены; PDB ABI и все48 original resource metadata совпали. Коммерческие payloads не публикуются. [Raw index](evidence/iteration-0035/packed/raw-index.json) · [Collector](evidence/iteration-0035/packed/collection-verdict.json)'
    next_step='NGR-0117B3: проследить original aitype/ally_airborne_BAR_82nd через actual VFS→compiled GSC identity, проверить canonical/casefold aliases, collisions и capacity по всей доступной кампании; при подтверждении реализовать общий server actor-module case fix с автономными regressions. Original GSC, client, shared interfaces и Pathfinder не менять. [Основание](evidence/iteration-0033/bootstrap-blockers.md)'
    facts={'root_final_facts_confirmed':True,'iteration':35,'experiment':'E0037','source_parent':PARENT,
        'decision':decision,'production_speed_claim':False,'full_E0035_acceptance':False,
        'status_label':'принят bounded weapon-bank baseline',
        'current_subtask':'E0037 / NGR-0117B2B2 DONE; общий B2/B2B TESTING, далее NGR-0117B3',
        'done_short':'Actual-source bank fixture:42 functional children,32 formal measurements и64 protocol refusals PASS',
        'unfinished_short':'E0035 full ASan graph/equivalence, B3/B4 и warm provider/full GAME остаются открыты',
        'functional_prose':functional_prose,'timing_prose':timing_prose,'provenance_prose':provenance,
        'next_exact_step':next_step,'task_status':'DONE',
        'task_result':'E0037 ACCEPTED_BOUNDED_WEAPON_BANK_BASELINE: actual48bank/PDB ABI,42 functional children,32 common-N AB/BA measurements и51/8/1/4 protocol PASS. Broad-chain frequency/full graph не приняты; production unchanged.',
        'next_task_row':'','benchmark_rows':table,
        'overview_prose':'E0037 принял bounded existing CW/CAR/Mask weapon-bank baseline:19440-byte cwDef_t,48-row bank и933120 logical compared bytes на check;42 functional children и32 formal measurements PASS. CPU medians CAR74.4/3528.1µs и Mask70.5/3774.7µs plain/ASan относятся к coupled configurations. Source unchanged, whole-chain calls/full tick и E0035 graph completion не заявлены. Далее общий server actor-module identity/case proof. [Evidence](evidence/iteration-0035/validation-summary.json) · [Commands](evidence/iteration-0035/README.md)'}
    save(SCRATCH/'final-facts.json',facts);save(EV/'accepted-facts.json',facts)
    print(json.dumps({'decision':decision,'cells':metrics,'facts':str(SCRATCH/'final-facts.json')},ensure_ascii=False))


if __name__=='__main__':main()
